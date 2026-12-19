-- ════════════════════════════════════════════════════════════════════════════
-- 026 : audience des sites (contrat § 56). Idempotent, compatible avec le code déployé avant elle (quatre tables
-- neuves). À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- audience_settings : fuseau des jours, réseaux à ne pas compter (visites internes), sites masqués de la page.
-- audience_hits     : pages vues par visiteur, par jour et par hôte, lues dans les journaux d'accès. `visitor` est
--                     l'empreinte HMAC de l'adresse et de l'agent utilisateur : ni adresse ni agent. Gardé 3 jours.
-- audience_daily    : audience d'un jour et d'un site. kind 'rum' : visites mesurées (site = numéro de l'application
--                     RUM) ; kind 'http' : visites estimées d'après les journaux (site = hôte). Aucune donnée
--                     personnelle. Gardé 25 mois.
-- audience_top      : premières valeurs d'un jour et d'une application RUM (pages, sources, campagnes, appareils,
--                     langues, hôtes). Gardé 25 mois.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

CREATE TABLE IF NOT EXISTS hypha.audience_settings (
  org_id      bigint PRIMARY KEY REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  tz          text NOT NULL DEFAULT 'Europe/Paris',
  exclude     text[] NOT NULL DEFAULT '{}',
  hidden      text[] NOT NULL DEFAULT '{}',
  updated_by  bigint REFERENCES hypha.users(id) ON DELETE SET NULL,
  updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS hypha.audience_hits (
  org_id      bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  day         date NOT NULL,
  host        text NOT NULL,
  visitor     text NOT NULL,
  first_seen  timestamptz NOT NULL,
  last_seen   timestamptz NOT NULL,
  visits      int NOT NULL DEFAULT 1,
  pages       int NOT NULL DEFAULT 0,
  assets      int NOT NULL DEFAULT 0,
  is_bot      boolean NOT NULL DEFAULT false,
  mobile      boolean NOT NULL DEFAULT false,
  PRIMARY KEY (org_id, day, host, visitor)
);

CREATE TABLE IF NOT EXISTS hypha.audience_daily (
  org_id      bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  day         date NOT NULL,
  kind        text NOT NULL CHECK (kind IN ('rum', 'http')),
  site        text NOT NULL,
  visits      int NOT NULL DEFAULT 0,
  visitors    int NOT NULL DEFAULT 0,
  pages       int NOT NULL DEFAULT 0,
  mobile      int NOT NULL DEFAULT 0,
  bots        int NOT NULL DEFAULT 0,
  bot_pages   int NOT NULL DEFAULT 0,
  PRIMARY KEY (org_id, day, kind, site)
);

CREATE TABLE IF NOT EXISTS hypha.audience_top (
  org_id      bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  day         date NOT NULL,
  app_id      bigint NOT NULL,
  dim         text NOT NULL CHECK (dim IN ('page', 'source', 'campaign', 'device', 'lang', 'host')),
  value       text NOT NULL,
  visits      int NOT NULL DEFAULT 0,
  pages       int NOT NULL DEFAULT 0,
  PRIMARY KEY (org_id, day, app_id, dim, value)
);

-- Robots qui se nomment dans un agent de navigateur (« (compatible; nom/version) », « +https://… ») et comptés
-- jusqu'ici en visiteurs : reclassés, cibles comprises. Le code de la même version les reconnaît dès l'arrivée.
WITH c AS (
  SELECT org_id, session_key FROM hypha.user_sessions
   WHERE kind = 'visitor' AND NOT coalesce(agent_bot, false)
     AND user_agent ~* 'compatible;(?! ?MSIE)|\+https?://|googleother|google-adstxt|google-read-aloud'
   ORDER BY org_id, session_key
   FOR UPDATE)
UPDATE hypha.user_sessions u SET agent_bot = true, is_bot = true
  FROM c WHERE u.org_id = c.org_id AND u.session_key = c.session_key;
WITH c AS (
  SELECT t.ctid FROM hypha.user_session_targets t
    JOIN hypha.user_sessions u ON u.org_id = t.org_id AND u.session_key = t.session_key
   WHERE u.kind = 'visitor' AND u.agent_bot AND NOT t.is_bot
   ORDER BY t.org_id, t.session_key, t.app, t.proxy, t.backend, t.server
   FOR UPDATE OF t)
UPDATE hypha.user_session_targets t SET is_bot = true FROM c WHERE t.ctid = c.ctid;
