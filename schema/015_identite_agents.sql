-- 015 : identité des agents et actions signées (revue de sécurité du 01/12/2026, A2, A4, A5).
-- Purement additive et rejouable : colonnes nullables, table neuve. Le code de la 0.15.2 l'ignore,
-- elle se joue avant le déploiement du code qui s'en sert. Exécuté par hypha_owner.
SET search_path TO hypha, public;
SET LOCAL lock_timeout = '10s';

-- A4 : secret propre à chaque agent. Seule son empreinte (SHA-256) est gardée ; le secret n'est
-- livré qu'une fois, par le canal de contrôle. Il n'est exigé qu'après sa première présentation
-- valide (secret_confirmed_at) : un agent qui a perdu la réponse d'émission n'est pas verrouillé.
ALTER TABLE hypha.agents ADD COLUMN IF NOT EXISTS secret_hash bytea;
ALTER TABLE hypha.agents ADD COLUMN IF NOT EXISTS secret_issued_at timestamptz;
ALTER TABLE hypha.agents ADD COLUMN IF NOT EXISTS secret_confirmed_at timestamptz;

-- A2 : signature Ed25519 posée à l'approbation, livrée telle quelle à l'agent. signed_payload est
-- le JSON exact signé : l'agent vérifie ces octets et n'exécute que ce qu'ils contiennent.
ALTER TABLE hypha.agent_actions ADD COLUMN IF NOT EXISTS signed_payload text;
ALTER TABLE hypha.agent_actions ADD COLUMN IF NOT EXISTS signature text;
ALTER TABLE hypha.agent_actions ADD COLUMN IF NOT EXISTS signing_key_id text;

-- A2 : clé d'approbation de chaque organisation. La clé privée n'est jamais en clair : chiffrée
-- (AES-256-GCM, nonce de 12 octets en tête) par une clé dérivée de HYPHA_SECRET (HKDF-SHA256,
-- contexte propre), liée à l'organisation par les données associées.
CREATE TABLE IF NOT EXISTS hypha.org_signing_keys (
    org_id           bigint PRIMARY KEY REFERENCES hypha.orgs(id) ON DELETE CASCADE,
    key_id           text NOT NULL,
    algorithm        text NOT NULL DEFAULT 'ed25519' CHECK (algorithm = 'ed25519'),
    public_key       text NOT NULL,            -- 32 octets en base64
    private_key_enc  bytea NOT NULL,           -- nonce || chiffré || étiquette
    created_at       timestamptz NOT NULL DEFAULT now()
);

INSERT INTO hypha.schema_version (version) VALUES (15) ON CONFLICT (version) DO NOTHING;
