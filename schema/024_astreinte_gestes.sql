-- ════════════════════════════════════════════════════════════════════════════
-- 024 : agent d'astreinte, lot 2 : gestes sur accord permanent (contrat § 55). Idempotent, compatible avec
-- le code déployé avant elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- oncall_grants : accord donné d'avance par un administrateur en session (geste, machines, unités, heures,
--   nombre par jour, échéance). Un accord ne se modifie pas : il se révoque, et un autre se crée.
-- oncall_settings : mode « act » et coupe-circuit (breaker_at : gestes arrêtés, armed_at : dernière remise en route).
-- oncall_runs : geste parti (action_id, grant_id), motif quand il n'est pas parti (held), résultat (outcome).
-- agent_actions : geste reset_failed, et accord qui l'a fait partir.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.agent_actions DROP CONSTRAINT IF EXISTS agent_actions_kind_check;
ALTER TABLE hypha.agent_actions ADD CONSTRAINT agent_actions_kind_check CHECK (kind IN
  ('restart_service','start_service','stop_service','reset_failed','run_script','update_agent'));

ALTER TABLE hypha.oncall_settings DROP CONSTRAINT IF EXISTS oncall_settings_mode_check;
ALTER TABLE hypha.oncall_settings ADD CONSTRAINT oncall_settings_mode_check CHECK (mode IN ('off', 'observe', 'act'));
ALTER TABLE hypha.oncall_settings ADD COLUMN IF NOT EXISTS breaker_at timestamptz;
ALTER TABLE hypha.oncall_settings ADD COLUMN IF NOT EXISTS armed_at timestamptz;

CREATE TABLE IF NOT EXISTS hypha.oncall_grants (
  id              bigserial PRIMARY KEY,
  org_id          bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  gesture         text NOT NULL CHECK (gesture IN ('reset_failed', 'restart_service')),
  hosts           text[] NOT NULL DEFAULT '{}',   -- vide : toutes les machines
  excluded_hosts  text[] NOT NULL DEFAULT '{}',
  units           text[] NOT NULL DEFAULT '{}',   -- motifs ; vide : toutes les unités que l'agent admet
  from_hour       smallint CHECK (from_hour BETWEEN 0 AND 23),
  to_hour         smallint CHECK (to_hour BETWEEN 0 AND 23),
  tz              text NOT NULL DEFAULT 'UTC',
  max_per_day     int NOT NULL CHECK (max_per_day BETWEEN 1 AND 50),
  expires_at      timestamptz NOT NULL,
  created_by      bigint REFERENCES hypha.users(id) ON DELETE SET NULL,
  created_at      timestamptz NOT NULL DEFAULT now(),
  revoked_by      bigint REFERENCES hypha.users(id) ON DELETE SET NULL,
  revoked_at      timestamptz,
  CHECK ((from_hour IS NULL) = (to_hour IS NULL))
);
CREATE INDEX IF NOT EXISTS oncall_grants_org ON hypha.oncall_grants (org_id, id DESC);

ALTER TABLE hypha.agent_actions ADD COLUMN IF NOT EXISTS grant_id bigint REFERENCES hypha.oncall_grants(id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS agent_actions_grant ON hypha.agent_actions (org_id, created_at DESC) WHERE grant_id IS NOT NULL;

ALTER TABLE hypha.oncall_runs ADD COLUMN IF NOT EXISTS action_id bigint REFERENCES hypha.agent_actions(id) ON DELETE SET NULL;
ALTER TABLE hypha.oncall_runs ADD COLUMN IF NOT EXISTS grant_id bigint REFERENCES hypha.oncall_grants(id) ON DELETE SET NULL;
ALTER TABLE hypha.oncall_runs ADD COLUMN IF NOT EXISTS held text;
ALTER TABLE hypha.oncall_runs ADD COLUMN IF NOT EXISTS outcome text
  CHECK (outcome IN ('cleared', 'solved', 'unsolved', 'refused', 'failed', 'back'));
ALTER TABLE hypha.oncall_runs ADD COLUMN IF NOT EXISTS outcome_at timestamptz;
CREATE INDEX IF NOT EXISTS oncall_runs_acted ON hypha.oncall_runs (org_id, alert_ts DESC) WHERE action_id IS NOT NULL;
