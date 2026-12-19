-- ════════════════════════════════════════════════════════════════════════════
-- 025 : agent d'astreinte, retenue des notifications (contrat § 55). Idempotent, compatible avec le code
-- déployé avant elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- oncall_settings.hold_minutes : en mode « act », une alerte qu'un accord peut traiter attend au plus ce délai
--   avant de prévenir quelqu'un (0 = elle prévient tout de suite).
-- monitor_states.held_until : notification retenue jusqu'à cet instant au plus tard ; vide = rien de retenu.
--   L'état, l'historique et l'affichage de l'alerte ne changent pas.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.oncall_settings ADD COLUMN IF NOT EXISTS hold_minutes smallint NOT NULL DEFAULT 20
  CHECK (hold_minutes BETWEEN 0 AND 60);
ALTER TABLE hypha.monitor_states ADD COLUMN IF NOT EXISTS held_until timestamptz;
