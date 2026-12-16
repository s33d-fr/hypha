-- ════════════════════════════════════════════════════════════════════════════
-- 023 : agent d'astreinte, lot 1 (contrat § 55). Idempotent. Trois tables neuves : compatible avec le code
-- déployé avant elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- oncall_settings : mode de l'espace (off, observe) et langue des comptes rendus. Pas de ligne = off.
-- oncall_runs : une enquête par moniteur et fenêtre ; les autres groupes de la même alerte y sont rattachés
--   (groups). Le verdict du modèle n'a aucun effet sur l'alerte : seul le moniteur la referme.
-- oncall_steps : lectures faites pendant l'enquête, résultats masqués et bornés.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

CREATE TABLE IF NOT EXISTS hypha.oncall_settings (
  org_id      bigint PRIMARY KEY REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  mode        text NOT NULL DEFAULT 'off' CHECK (mode IN ('off', 'observe')),
  lang        text NOT NULL DEFAULT 'fr',
  updated_by  bigint REFERENCES hypha.users(id) ON DELETE SET NULL,
  updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS hypha.oncall_runs (
  id           bigserial PRIMARY KEY,
  org_id       bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  monitor_id   bigint NOT NULL REFERENCES hypha.monitors(id) ON DELETE CASCADE,
  group_key    text NOT NULL,
  groups       text[] NOT NULL DEFAULT '{}',
  host_id      bigint REFERENCES hypha.hosts(id) ON DELETE SET NULL,
  hostname     text,
  alert_ts     timestamptz NOT NULL,
  mode         text NOT NULL,
  status       text NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'running', 'done', 'failed')),
  cause        text,
  evidence     jsonb NOT NULL DEFAULT '[]',
  gesture      text,
  target       text,
  detail       text,
  confidence   text,
  missing      text,
  error        text,
  model        text,
  tokens       int NOT NULL DEFAULT 0,
  attempts     int NOT NULL DEFAULT 0,
  created_at   timestamptz NOT NULL DEFAULT now(),
  started_at   timestamptz,
  finished_at  timestamptz,
  review       text CHECK (review IN ('right', 'wrong')),
  review_note  text NOT NULL DEFAULT '',
  reviewed_by  bigint REFERENCES hypha.users(id) ON DELETE SET NULL,
  reviewed_at  timestamptz
);
CREATE INDEX IF NOT EXISTS oncall_runs_org ON hypha.oncall_runs (org_id, alert_ts DESC);
CREATE INDEX IF NOT EXISTS oncall_runs_monitor ON hypha.oncall_runs (monitor_id, alert_ts DESC);
CREATE INDEX IF NOT EXISTS oncall_runs_open ON hypha.oncall_runs (id) WHERE status IN ('queued', 'running');

CREATE TABLE IF NOT EXISTS hypha.oncall_steps (
  run_id   bigint NOT NULL REFERENCES hypha.oncall_runs(id) ON DELETE CASCADE,
  n        int NOT NULL,
  ts       timestamptz NOT NULL DEFAULT now(),
  note     text NOT NULL DEFAULT '',
  tool     text NOT NULL,
  args     jsonb NOT NULL DEFAULT '{}',
  result   text NOT NULL DEFAULT '',
  PRIMARY KEY (run_id, n)
);
