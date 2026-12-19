-- ════════════════════════════════════════════════════════════════════════════
-- 028 : outils de tickets (contrat § 57). Idempotent, compatible avec le code déployé avant elle.
-- À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- Canaux « servicenow » et « jira » : un problème ouvre un ticket, la reprise le résout. Contrairement aux autres
-- canaux, l'envoi n'est pas fait à la volée : le worker écrit la demande dans ticket_outbox DANS la transaction du
-- changement d'état, puis la file est vidée sur l'actif seul (un worker qui tombe ne perd aucune ouverture).
-- ticket_links : un objet HYPHA (« <moniteur>:<groupe> ») et son ticket chez l'outil. Un seul lien vivant
-- (en création ou ouvert) par canal et par objet : c'est l'index unique qui empêche deux tickets pour une panne.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.notification_channels DROP CONSTRAINT IF EXISTS notification_channels_kind_check;
ALTER TABLE hypha.notification_channels ADD CONSTRAINT notification_channels_kind_check CHECK (kind IN
  ('email','webhook','slack','teams','telegram','discord','googlechat','mattermost','ntfy','pagerduty','opsgenie',
   'push','glpi','servicenow','jira'));

CREATE TABLE IF NOT EXISTS hypha.ticket_links (
    id            bigserial PRIMARY KEY,
    org_id        bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
    channel_id    bigint NOT NULL REFERENCES hypha.notification_channels(id) ON DELETE CASCADE,
    object_type   text NOT NULL DEFAULT 'alert' CHECK (object_type IN ('alert')),
    object_key    text NOT NULL,                 -- « <monitor_id>:<groupe> »
    monitor_id    bigint REFERENCES hypha.monitors(id) ON DELETE SET NULL,
    group_key     text NOT NULL DEFAULT '*',
    ref           text NOT NULL,                 -- HYPHA-xxxxxxxxxx, écrite dans le ticket (recherche avant création)
    state         text NOT NULL DEFAULT 'pending' CHECK (state IN ('pending','open','resolved','closed','abandoned')),
    ext_id        text,                          -- identifiant chez l'outil (sys_id, id Jira)
    ext_key       text,                          -- numéro affiché (INC0010001, OPS-42)
    ext_url       text,
    ext_status    text,                          -- statut tel que l'outil le nomme
    ext_category  text CHECK (ext_category IN ('new','active','done')),
    ext_assignee  text,
    last_error    text,
    created_at    timestamptz NOT NULL DEFAULT now(),
    updated_at    timestamptz NOT NULL DEFAULT now(),
    resolved_at   timestamptz,
    synced_at     timestamptz
);
CREATE UNIQUE INDEX IF NOT EXISTS ticket_links_vivant
    ON hypha.ticket_links (channel_id, object_type, object_key) WHERE state IN ('pending','open');
CREATE INDEX IF NOT EXISTS ticket_links_objet ON hypha.ticket_links (org_id, monitor_id, group_key);
CREATE INDEX IF NOT EXISTS ticket_links_a_relire ON hypha.ticket_links (synced_at NULLS FIRST) WHERE state = 'open';

CREATE TABLE IF NOT EXISTS hypha.ticket_outbox (
    id          bigserial PRIMARY KEY,
    org_id      bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
    channel_id  bigint NOT NULL REFERENCES hypha.notification_channels(id) ON DELETE CASCADE,
    object_key  text NOT NULL,
    notice      jsonb NOT NULL,                  -- état, valeur, message, adresses ; jamais un secret
    created_at  timestamptz NOT NULL DEFAULT now(),
    next_at     timestamptz NOT NULL DEFAULT now(),
    attempts    integer NOT NULL DEFAULT 0,
    done_at     timestamptz,
    outcome     text                             -- détail du dernier essai (envoyé, erreur, abandonné)
);
CREATE INDEX IF NOT EXISTS ticket_outbox_a_faire ON hypha.ticket_outbox (next_at, id) WHERE done_at IS NULL;
CREATE INDEX IF NOT EXISTS ticket_outbox_canal ON hypha.ticket_outbox (channel_id, object_key, id) WHERE done_at IS NULL;
