-- ════════════════════════════════════════════════════════════════════════════
-- 022 : une session née avant le compte des fichiers statiques est jugée sur ses seules requêtes postérieures.
-- requests_avant : requêtes déjà comptées quand le compte des statiques a commencé pour la ligne (0 pour une
-- ligne insérée par un code qui compte les statiques). La règle des visiteurs sans trace exige deux requêtes
-- au moins après ce point, sans un seul fichier statique ; la 021 écartait ces lignes pour toujours.
-- Idempotent, compatible avec le code déployé avant elle (colonne neuve à défaut constant, que ce code
-- n'écrit pas). À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.user_sessions ADD COLUMN IF NOT EXISTS requests_avant integer NOT NULL DEFAULT 0;

-- Lignes nées avant le compte (assets_connus faux, 021) : leur passé ne compte pas. Verrous pris dans l'ordre
-- de la clé, comme l'écriture des sessions.
WITH c AS (
  SELECT org_id, session_key FROM hypha.user_sessions
   WHERE NOT assets_connus AND requests_avant = 0
   ORDER BY org_id, session_key
   FOR UPDATE)
UPDATE hypha.user_sessions u SET requests_avant = u.requests
  FROM c
 WHERE u.org_id = c.org_id AND u.session_key = c.session_key;
