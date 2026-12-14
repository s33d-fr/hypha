-- 020 : visiteurs sans trace classés en robots (contrat § 54). Idempotent, compatible avec le code
-- déployé avant elle (deux colonnes neuves, l'une nulle, l'autre à défaut constant : aucune réécriture
-- de la table). À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- assets    : requêtes de fichiers statiques (scripts, styles, images, polices…) de la session.
-- agent_bot : robot d'après l'agent utilisateur seul. NULL sur les lignes écrites avant cette version :
--             le code lit alors is_bot, qui avait ce sens.
-- is_bot vaut désormais : agent_bot, ou visiteur sans cookie ni RUM, à agent de navigateur, venu au moins
-- deux fois sans charger un seul fichier statique (rotation d'agents par des proxys loués). La session
-- redevient humaine dès qu'un fichier statique arrive.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.user_sessions ADD COLUMN IF NOT EXISTS agent_bot boolean;
ALTER TABLE hypha.user_sessions ADD COLUMN IF NOT EXISTS assets integer NOT NULL DEFAULT 0;
