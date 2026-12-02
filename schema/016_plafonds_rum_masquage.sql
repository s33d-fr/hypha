-- 016 : revue de sécurité du 01/12/2026 (lot B). Idempotent. Compatible avec le code déployé avant
-- lui : colonnes ajoutées avec une valeur par défaut, une table neuve, aucune colonne retirée ni
-- renommée. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--   C3 : compteurs quotidiens des signaux qui n'avaient pas de plafond, et des refus.
--   C5 : réglages d'une application RUM (origines admises) et compteur quotidien par application.
--   D3 : règle « secrets » activée pour les espaces antérieurs à la migration 006, si personne ne l'a
--        jamais touchée ; chaque activation est inscrite au journal d'audit de l'espace.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

-- ── C3 : consommation par jour (contrat § 30) ────────────────────────────────────
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS events bigint NOT NULL DEFAULT 0;
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS processes bigint NOT NULL DEFAULT 0;
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS connections bigint NOT NULL DEFAULT 0;
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS containers bigint NOT NULL DEFAULT 0;
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS inventory bigint NOT NULL DEFAULT 0;     -- paquets écrits
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS dbm_queries bigint NOT NULL DEFAULT 0;
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS refused_rows bigint NOT NULL DEFAULT 0;  -- plafonds quotidiens
ALTER TABLE hypha.usage_daily ADD COLUMN IF NOT EXISTS refused_series bigint NOT NULL DEFAULT 0;

-- ── C5 : applications RUM ────────────────────────────────────────────────────────
-- {"allowed_origins": ["https://www.example.fr", …]} : vide = toute origine (jeton public seul).
ALTER TABLE hypha.rum_apps ADD COLUMN IF NOT EXISTS settings jsonb NOT NULL DEFAULT '{}';

CREATE TABLE IF NOT EXISTS hypha.rum_app_daily (
  app_id   bigint NOT NULL REFERENCES hypha.rum_apps(id) ON DELETE CASCADE,
  day      date NOT NULL,
  org_id   bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  events   bigint NOT NULL DEFAULT 0,
  refused  bigint NOT NULL DEFAULT 0,
  PRIMARY KEY (app_id, day)
);

-- ── D3 : règle « secrets » des espaces antérieurs à la 006 ───────────────────────
-- Activée seulement si elle n'a jamais été modifiée : updated_at égal à created_at (toute écriture
-- par l'API le change, réordonnancement compris) et aucune ligne d'audit sur elle. Une règle qu'un
-- humain a désactivée reste désactivée. Les autres règles (phone_fr…) ne sont pas touchées.
WITH v AS (SELECT applied_at FROM hypha.schema_version WHERE version = 6),
cible AS (
  SELECT r.id
    FROM hypha.sensitive_rules r
    JOIN hypha.orgs o ON o.id = r.org_id
    CROSS JOIN v
   WHERE r.builtin = 'secrets' AND NOT r.enabled
     AND o.created_at < v.applied_at
     AND r.updated_at = r.created_at
     AND NOT EXISTS (SELECT 1 FROM hypha.audit_log a
                      WHERE a.org_id = r.org_id AND a.object_type = 'sensitive_rule' AND a.object_id = r.id::text)
),
fait AS (
  UPDATE hypha.sensitive_rules r SET enabled = true, updated_at = now()
    FROM cible WHERE r.id = cible.id
  RETURNING r.id, r.org_id
)
INSERT INTO hypha.audit_log (org_id, actor, action, object_type, object_id, summary, diff)
SELECT org_id, 'système', 'update', 'sensitive_rule', id::text,
       'règle de masquage « secrets » activée par la migration 016 (espace antérieur à la 0.4.0, '
       || 'règle jamais modifiée) : jetons, mots de passe et clés sont désormais masqués à l''arrivée',
       '{"avant": {"enabled": false}, "apres": {"enabled": true}}'::jsonb
  FROM fait;

INSERT INTO hypha.schema_version (version) VALUES (16) ON CONFLICT (version) DO NOTHING;
