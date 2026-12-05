-- 018 : textes de l'agent dans la langue de l'interface. Idempotent. Une table neuve, rien d'autre :
-- compatible avec le code déployé avant elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- L'agent envoie ses messages en français et, à côté, leur forme traduisible (clé de gabarit et
-- valeurs). Les contrôles se répètent (3,2 millions par jour pour 73 000 textes distincts) : la forme
-- est gardée une fois par texte distinct d'un espace, clé = MD5 du texte français tel qu'il est stocké.
-- `garde` : date jusqu'à laquelle la garder (texte d'un contrôle : deux jours après sa dernière venue,
-- d'un résultat de test synthétique : 92 jours, d'un événement : 400 jours) ; le worker efface ce qui est échu.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

CREATE TABLE IF NOT EXISTS hypha.textes_i18n (
  org_id  bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  h       uuid   NOT NULL,
  forme   jsonb  NOT NULL,
  garde   date   NOT NULL,
  PRIMARY KEY (org_id, h)
);
CREATE INDEX IF NOT EXISTS textes_i18n_garde ON hypha.textes_i18n (garde);
