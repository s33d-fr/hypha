-- ════════════════════════════════════════════════════════════════════════════
-- 030 : journaux par tranches de trois heures, index trigramme construit d'un bloc (contrat § 11).
-- Idempotent. À jouer AVANT le code qui s'en sert (avec l'ancien worker, l'index attend). Exécuté par hypha_owner.
--
-- Tenu à chaque ligne reçue, l'index trigramme écrivait dans le journal de la base plus que tout le reste des
-- journaux. Trois heures de lignes, mesurées à part : 3 900 Mo au fil de l'eau, 150 Mo quand l'index est construit
-- d'un bloc sur une tranche finie. Une liste d'attente GIN plus grande n'y change rien.
--
-- - `logs` passe au pas « 3h » : tranches de trois heures, calées sur minuit UTC, créées trois jours d'avance.
--   Une tranche naît SANS index trigramme ; tant qu'elle n'en a pas, une recherche la lit en entier.
-- - `index_closed_logs()`, appelée par le worker, indexe les tranches finies depuis vingt minutes, une par appel.
-- - Une partition journalière déjà entamée garde ses bornes et son index. Celles des jours à venir, vides, partent.
-- - Purge à la journée, comme avant : la conservation longue copie un jour entier avant sa purge.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.partition_policy DROP CONSTRAINT IF EXISTS partition_policy_step_check;
ALTER TABLE hypha.partition_policy ADD CONSTRAINT partition_policy_step_check CHECK (step IN ('3h', 'day', 'month'));

CREATE OR REPLACE FUNCTION hypha.maintain_partitions() RETURNS text
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = hypha, public, pg_temp
SET timezone = 'UTC'
AS $$
DECLARE
    p         record;
    r         record;
    i         int;
    premier   int;
    pas       interval;
    base      timestamptz;
    masque    text;
    start_ts  timestamptz;
    end_ts    timestamptz;
    created   int := 0;
    dropped   int := 0;
BEGIN
    FOR p IN SELECT * FROM hypha.partition_policy LOOP
        -- Un jour en arrière au moins : un agent qui revient vide son tampon.
        IF p.step = '3h' THEN
            pas := interval '3 hours'; premier := -8; masque := 'YYYYMMDDHH24';
            base := date_bin('3 hours', now(), timestamptz '2000-01-01 00:00:00+00');
        ELSIF p.step = 'day' THEN
            pas := interval '1 day'; premier := -1; masque := 'YYYYMMDD';
            base := date_trunc('day', now());
        ELSE
            pas := interval '1 month'; premier := -1; masque := 'YYYYMM';
            base := date_trunc('month', now());
        END IF;
        FOR i IN premier..p.premake LOOP
            start_ts := base + i * pas;
            end_ts   := start_ts + pas;
            -- Déjà couvert, y compris par une partition d'un autre pas (passage du jour aux trois heures).
            CONTINUE WHEN EXISTS (
                SELECT 1
                  FROM pg_inherits inh
                  JOIN pg_class c ON c.oid = inh.inhrelid
                 WHERE inh.inhparent = to_regclass('hypha.' || p.parent)
                   AND substring(pg_get_expr(c.relpartbound, c.oid) from 'FROM \(''([^'']+)''\)')::timestamptz < end_ts
                   AND substring(pg_get_expr(c.relpartbound, c.oid) from 'TO \(''([^'']+)''\)')::timestamptz > start_ts);
            EXECUTE format('CREATE TABLE hypha.%I PARTITION OF hypha.%I FOR VALUES FROM (%L) TO (%L)',
                           p.parent || '_p' || to_char(start_ts, masque), p.parent, start_ts, end_ts);
            created := created + 1;
        END LOOP;

        FOR r IN
            SELECT c.relname, pg_get_expr(c.relpartbound, c.oid) AS bound
              FROM pg_inherits inh
              JOIN pg_class c      ON c.oid = inh.inhrelid
              JOIN pg_class pc     ON pc.oid = inh.inhparent
              JOIN pg_namespace n  ON n.oid = pc.relnamespace
             WHERE n.nspname = 'hypha' AND pc.relname = p.parent
        LOOP
            end_ts := substring(r.bound from 'TO \(''([^'']+)''\)')::timestamptz;
            IF p.step = '3h' THEN                          -- fin du jour de la tranche
                end_ts := date_trunc('day', end_ts - interval '1 microsecond') + interval '1 day';
            END IF;
            IF end_ts IS NOT NULL AND end_ts < now() - p.retention THEN
                EXECUTE format('DROP TABLE hypha.%I', r.relname);
                dropped := dropped + 1;
            END IF;
        END LOOP;
    END LOOP;
    RETURN format('partitions créées %s, supprimées %s', created, dropped);
END $$;

-- La plus ancienne tranche finie sans index trigramme, une par appel. La construction retient les seules écritures
-- de cette tranche-là (lignes en retard). lock_timeout : jamais en file devant l'ingestion.
CREATE OR REPLACE FUNCTION hypha.index_closed_logs() RETURNS text
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = hypha, public, pg_temp
SET timezone = 'UTC'
SET lock_timeout = '5s'
AS $$
DECLARE
    tranche  text;
BEGIN
    SELECT t.relname INTO tranche
      FROM (SELECT c.oid, c.relname,
                   substring(pg_get_expr(c.relpartbound, c.oid) from 'TO \(''([^'']+)''\)')::timestamptz AS fin
              FROM pg_inherits inh
              JOIN pg_class c ON c.oid = inh.inhrelid
             WHERE inh.inhparent = 'hypha.logs'::regclass AND c.relkind = 'r') t
     WHERE t.fin <= now() - interval '20 minutes'
       AND NOT EXISTS (SELECT 1 FROM pg_index x JOIN pg_class ic ON ic.oid = x.indexrelid
                        WHERE x.indrelid = t.oid AND ic.relname = t.relname || '_msg_trgm')
     ORDER BY t.fin
     LIMIT 1;
    IF tranche IS NULL THEN
        RETURN 'rien à indexer';
    END IF;
    EXECUTE format('CREATE INDEX %I ON hypha.%I USING gin (lower(message) public.gin_trgm_ops)',
                   tranche || '_msg_trgm', tranche);
    RETURN 'indexée : ' || tranche;
END $$;

DO $$
DECLARE
    r     record;
    vide  boolean;
BEGIN
    FOR r IN
        SELECT c.relname
          FROM pg_inherits inh
          JOIN pg_class c ON c.oid = inh.inhrelid
         WHERE inh.inhparent = 'hypha.logs'::regclass AND c.relkind = 'r' AND c.relname ~ '^logs_p[0-9]{8}$'
           AND substring(pg_get_expr(c.relpartbound, c.oid) from 'FROM \(''([^'']+)''\)')::timestamptz > now()
         ORDER BY c.relname
    LOOP
        EXECUTE format('LOCK TABLE hypha.%I IN ACCESS EXCLUSIVE MODE', r.relname);
        EXECUTE format('SELECT NOT EXISTS (SELECT 1 FROM hypha.%I)', r.relname) INTO vide;
        IF vide THEN
            EXECUTE format('DROP TABLE hypha.%I', r.relname);
        END IF;
    END LOOP;
END $$;

UPDATE hypha.partition_policy SET step = '3h', premake = 24 WHERE parent = 'logs' AND step = 'day';
SELECT hypha.maintain_partitions();
INSERT INTO schema_version (version) VALUES (30) ON CONFLICT (version) DO NOTHING;
