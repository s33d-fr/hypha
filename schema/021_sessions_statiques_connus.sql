-- ════════════════════════════════════════════════════════════════════════════
-- 021 : la règle des visiteurs sans trace (020) ne juge que les sessions dont tous les fichiers statiques ont
-- été comptés. Une ligne née avant le compte porte assets = 0 sans que ce zéro prouve quoi que ce soit : un
-- navigateur qui a chargé ses scripts avant la mise à jour y passait pour un robot, et la purge des robots à
-- 48 h aurait effacé sa session. Idempotent, compatible avec le code déployé avant elle (colonne neuve à défaut
-- constant, que ce code n'écrit pas). À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- assets_connus : vrai sur les lignes insérées par un code qui compte les statiques dès la première requête ;
--                 faux sur toutes les lignes existantes, qui ne sont donc jamais jugées par la règle.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.user_sessions ADD COLUMN IF NOT EXISTS assets_connus boolean NOT NULL DEFAULT false;

-- Visiteurs que la règle de la 020 a classés sur un compte de statiques inconnu : rendus à leur classement
-- d'avant (agent_bot faux = l'agent seul ne les désignait pas comme robots), cibles comprises.
WITH r AS (
  UPDATE hypha.user_sessions SET is_bot = false
   WHERE NOT assets_connus AND kind = 'visitor' AND agent_bot = false AND is_bot
  RETURNING org_id, session_key)
UPDATE hypha.user_session_targets t SET is_bot = false
  FROM r
 WHERE t.org_id = r.org_id AND t.session_key = r.session_key AND t.is_bot;
