-- 019 : sessions des utilisateurs (contrat § 54). Idempotent. Trois tables neuves et un index :
-- compatible avec le code déployé avant elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- user_sessions : une ligne par session (RUM du navigateur ou d'une application mobile, ou session
--   reconstituée à partir des journaux d'accès). Clé : identifiant RUM (32 hexadécimaux), « k: » +
--   empreinte HMAC du cookie de session de l'application, ou « v: » + empreinte de l'adresse et de
--   l'agent utilisateur. Aucune valeur de cookie n'est gardée.
-- user_session_targets : requêtes et erreurs d'une session par cible (hôte demandé, proxy, backend,
--   serveur) ; base des utilisateurs à l'instant T par application, nœud et serveur.
-- session_secrets : secret HMAC de chaque espace (empreintes des cookies et des visiteurs).
-- Purge par le worker : 30 jours après la dernière venue, comme les événements RUM.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

CREATE TABLE IF NOT EXISTS hypha.session_secrets (
  org_id      bigint PRIMARY KEY REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  secret      bytea NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS hypha.user_sessions (
  org_id       bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  session_key  text NOT NULL,
  kind         text NOT NULL CHECK (kind IN ('rum', 'cookie', 'visitor')),
  first_seen   timestamptz NOT NULL,
  last_seen    timestamptz NOT NULL,
  rum_app_id   bigint,
  app          text,
  platform     text,
  user_id      text,
  client_ip    text,
  country      text,
  user_agent   text,
  browser      text,
  os           text,
  device       text,
  is_bot       boolean NOT NULL DEFAULT false,
  cookie_fp    text,
  views        int NOT NULL DEFAULT 0,
  actions      int NOT NULL DEFAULT 0,
  errors       int NOT NULL DEFAULT 0,
  requests     int NOT NULL DEFAULT 0,
  http_errors  int NOT NULL DEFAULT 0,
  last_url     text,
  PRIMARY KEY (org_id, session_key)
);
CREATE INDEX IF NOT EXISTS user_sessions_last ON hypha.user_sessions (org_id, last_seen DESC);
CREATE INDEX IF NOT EXISTS user_sessions_user ON hypha.user_sessions (org_id, user_id, last_seen DESC)
  WHERE user_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS user_sessions_cookie ON hypha.user_sessions (org_id, cookie_fp) WHERE cookie_fp IS NOT NULL;
CREATE INDEX IF NOT EXISTS user_sessions_ip ON hypha.user_sessions (org_id, client_ip, last_seen DESC);

CREATE TABLE IF NOT EXISTS hypha.user_session_targets (
  org_id       bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  session_key  text NOT NULL,
  app          text NOT NULL DEFAULT '',
  proxy        text NOT NULL DEFAULT '',
  backend      text NOT NULL DEFAULT '',
  server       text NOT NULL DEFAULT '',
  first_seen   timestamptz NOT NULL,
  last_seen    timestamptz NOT NULL,
  requests     int NOT NULL DEFAULT 0,
  errors       int NOT NULL DEFAULT 0,
  is_bot       boolean NOT NULL DEFAULT false,
  PRIMARY KEY (org_id, session_key, app, proxy, backend, server)
);
CREATE INDEX IF NOT EXISTS user_session_targets_last ON hypha.user_session_targets (org_id, last_seen DESC);

-- Chronologie d'une session RUM : événements d'une session dans l'ordre.
CREATE INDEX IF NOT EXISTS rum_events_session ON hypha.rum_events (org_id, session_id, ts);
