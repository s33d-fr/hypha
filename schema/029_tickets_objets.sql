-- ════════════════════════════════════════════════════════════════════════════
-- 029 : outils de tickets, lot 2 (contrat § 58). Idempotent, compatible avec le code déployé avant elle.
-- À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- - Trois objets ont un ticket : un problème (« alert », clé <moniteur>:<groupe>), un incident déclaré
--   (« incident », clé incident:<id>) et une maintenance planifiée (« downtime », clé downtime:<id>, un changement
--   chez l'outil). La file porte le type de l'objet ; le lien garde l'identifiant de l'incident ou de la maintenance
--   (relecture : un incident résolu ou une maintenance finie clôt son ticket).
-- - Nouveaux outils : GLPI passe par la file (il ouvrait ses tickets à la volée), iTop, Znuny, Redmine.
-- - Les canaux GLPI existants gardent leur seuil d'origine (un avertissement et l'absence de données ouvraient un
--   ticket) : `min_state` posé à WARN quand il n'existe pas.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.notification_channels DROP CONSTRAINT IF EXISTS notification_channels_kind_check;
ALTER TABLE hypha.notification_channels ADD CONSTRAINT notification_channels_kind_check CHECK (kind IN
  ('email','webhook','slack','teams','telegram','discord','googlechat','mattermost','ntfy','pagerduty','opsgenie',
   'push','glpi','servicenow','jira','itop','znuny','redmine'));

ALTER TABLE hypha.ticket_links DROP CONSTRAINT IF EXISTS ticket_links_object_type_check;
ALTER TABLE hypha.ticket_links ADD CONSTRAINT ticket_links_object_type_check
  CHECK (object_type IN ('alert', 'incident', 'downtime'));
ALTER TABLE hypha.ticket_links ADD COLUMN IF NOT EXISTS object_id bigint;

ALTER TABLE hypha.ticket_outbox ADD COLUMN IF NOT EXISTS object_type text NOT NULL DEFAULT 'alert';
ALTER TABLE hypha.ticket_outbox DROP CONSTRAINT IF EXISTS ticket_outbox_object_type_check;
ALTER TABLE hypha.ticket_outbox ADD CONSTRAINT ticket_outbox_object_type_check
  CHECK (object_type IN ('alert', 'incident', 'downtime'));

UPDATE hypha.notification_channels SET config = config || '{"min_state": "WARN"}'::jsonb
 WHERE kind = 'glpi' AND NOT (config ? 'min_state');
