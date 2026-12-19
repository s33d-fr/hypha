-- ════════════════════════════════════════════════════════════════════════════
-- 027 : audience, provenance annoncée dans le lien (contrat § 56). Idempotent, compatible avec le code déployé avant
-- elle. À jouer AVANT le code qui s'en sert. Exécuté par hypha_owner.
--
-- audience_hits.tag : première étiquette utm_ vue dans l'adresse d'une page (« source · medium · campaign »), ou ''.
-- audience_tags     : visiteurs estimés d'un jour et d'un hôte, par étiquette. Aucune donnée personnelle. Gardé 25 mois.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

ALTER TABLE hypha.audience_hits ADD COLUMN IF NOT EXISTS tag text NOT NULL DEFAULT '';

CREATE TABLE IF NOT EXISTS hypha.audience_tags (
  org_id      bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
  day         date NOT NULL,
  host        text NOT NULL,
  value       text NOT NULL,
  visitors    int NOT NULL DEFAULT 0,
  PRIMARY KEY (org_id, day, host, value)
);
