-- 014 : hébergement (§ 53). Un fournisseur (l'espace S33D) range chaque VM qu'il loue dans un
-- espace géré du client qui la loue : espaces gérés (orgs.managed_by), routes des ressources,
-- clés « provider ». Idempotent. Exécuté par hypha_owner.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

-- Espace géré : créé par un fournisseur pour un de ses clients (le client en est propriétaire).
-- Seul ce fournisseur y agit par sa clé ; un espace que le client a créé lui-même n'est jamais géré.
ALTER TABLE hypha.orgs ADD COLUMN IF NOT EXISTS managed_by bigint REFERENCES hypha.orgs(id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS orgs_managed_by ON hypha.orgs (managed_by) WHERE managed_by IS NOT NULL;

-- Clé « provider » : API du fournisseur (/api/v1/provider/*) et, avec X-Hypha-Tenant, l'API de
-- l'interface au nom d'un espace géré (rôle member).
ALTER TABLE hypha.api_keys DROP CONSTRAINT IF EXISTS api_keys_kind_check;
ALTER TABLE hypha.api_keys ADD CONSTRAINT api_keys_kind_check CHECK (kind IN ('ingest', 'app', 'provider'));

-- Route : la ressource `resource` publiée dans l'espace du fournisseur (hôte sans agent, par
-- exemple la VM s33d-vm-42 lue sur son hyperviseur) s'écrit aussi dans l'espace du client, sous
-- le nom `hostname` (celui que le client lui a donné), sans les étiquettes du fournisseur.
CREATE TABLE IF NOT EXISTS hypha.provider_routes (
    provider_org_id  bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
    resource         text NOT NULL,
    tenant_org_id    bigint NOT NULL REFERENCES hypha.orgs(id) ON DELETE CASCADE,
    hostname         text NOT NULL,
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (provider_org_id, resource)
);
CREATE INDEX IF NOT EXISTS provider_routes_tenant ON hypha.provider_routes (tenant_org_id);

INSERT INTO hypha.schema_version (version) VALUES (14) ON CONFLICT (version) DO NOTHING;
