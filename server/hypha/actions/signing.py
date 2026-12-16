"""Signature des actions approuvées (revue de sécurité A2).

Chaque organisation a une clé d'approbation Ed25519, créée par le serveur au premier besoin (agent
qui accepte des actions, approbation, page des réglages). La clé privée n'est jamais en clair en
base ni dans un journal : chiffrée en AES-256-GCM par une clé dérivée de HYPHA_SECRET (HKDF-SHA256,
contexte propre à cet usage), liée à l'organisation par les données associées.

À l'approbation, le serveur signe un JSON canonique (id, organisation, agent, hôte, geste,
paramètres, échéance, approbateur, auteur, identifiant de clé) et range les octets signés tels
quels : l'agent les vérifie avec la clé épinglée, puis n'exécute que ce qu'ils contiennent.

Limite (risque restant) : qui tient le processus de l'API et HYPHA_SECRET peut encore signer. La
base seule ne suffit plus : une ligne `approved` posée en SQL n'a pas de signature valable.
Sans HYPHA_SECRET (kit auto-hébergé sans OIDC), aucune clé n'est créée ni annoncée : les actions
partent non signées, comme avant (avertissement au journal).
"""
import base64
import hashlib
import json
import logging
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from ..db import fetch_one
from ..runtime import rt
from ..util import TTLCache, dt_to_ms

log = logging.getLogger("hypha.actions")

HKDF_SALT = b"hypha/org-signing-keys"
HKDF_INFO = b"hypha/actions-signing-key/v1"
PAYLOAD_VERSION = 1
# Geste parti sur un accord permanent (§ 55) : un agent qui ne connaît pas ses vérifications refuse cette version.
GRANT_PAYLOAD_VERSION = 2
MIN_SECRET_BYTES = 16

KEY_SQL = "SELECT key_id, public_key, private_key_enc FROM org_signing_keys WHERE org_id = %s"
INSERT_SQL = """
    INSERT INTO org_signing_keys (org_id, key_id, public_key, private_key_enc)
    VALUES (%s, %s, %s, %s) ON CONFLICT (org_id) DO NOTHING
"""

_warned = {"no_secret": False}


def _public() -> TTLCache:
    """Clés publiques annoncées, par organisation (cache du nœud, porté par le runtime)."""
    cache = getattr(rt(), "signing_public", None)
    if cache is None:
        cache = rt().signing_public = TTLCache(300)
    return cache


class SigningUnavailable(Exception):
    """Signature impossible alors que l'organisation a une clé : l'approbation est refusée."""


def enabled(settings) -> bool:
    return len(settings.secret or b"") >= MIN_SECRET_BYTES


def _warn_disabled() -> None:
    if not _warned["no_secret"]:
        _warned["no_secret"] = True
        log.warning("HYPHA_SECRET absent : actions à distance non signées (clé d'approbation ni créée "
                    "ni annoncée) ; poser HYPHA_SECRET pour les signer")


def _kek(secret: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=HKDF_SALT, info=HKDF_INFO).derive(secret)


def _aad(org_id: int) -> bytes:
    return f"hypha:org-signing-key:{org_id}".encode()


def encrypt_private(secret: bytes, org_id: int, raw: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(_kek(secret)).encrypt(nonce, raw, _aad(org_id))


def decrypt_private(secret: bytes, org_id: int, blob) -> bytes:
    blob = bytes(blob)
    return AESGCM(_kek(secret)).decrypt(blob[:12], blob[12:], _aad(org_id))


def key_id_of(public_raw: bytes) -> str:
    return "ed25519:" + hashlib.sha256(public_raw).hexdigest()[:16]


def canonical(payload: dict) -> str:
    """JSON canonique : clés triées, sans espaces, ASCII seul (aucune ambiguïté d'échappement)."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


async def get_key(conn, org_id: int) -> dict | None:
    return await fetch_one(conn, KEY_SQL, (org_id,))


async def ensure_key(conn, org_id: int, settings) -> dict:
    row = await get_key(conn, org_id)
    if row is not None:
        return row
    priv = Ed25519PrivateKey.generate()
    raw = priv.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                             serialization.NoEncryption())
    pub = priv.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    await conn.execute(INSERT_SQL, (org_id, key_id_of(pub), base64.b64encode(pub).decode(),
                                    encrypt_private(settings.secret, org_id, raw)))
    # Relire : un autre nœud a pu écrire la sienne juste avant (ON CONFLICT DO NOTHING).
    row = await get_key(conn, org_id)
    if row is None:
        raise SigningUnavailable("clé d'approbation de l'organisation non enregistrée")
    log.info("clé d'approbation créée pour l'organisation %s (%s)", org_id, row["key_id"])
    return row


def public_view(row: dict) -> dict:
    return {"key_id": row["key_id"], "public_key": row["public_key"], "algorithm": "ed25519"}


def holds_private(settings, org_id: int, row: dict) -> bool:
    """Vrai si la partie privée de la ligne se déchiffre et redonne exactement la clé publique et
    l'identifiant annoncés : une ligne écrite en base avec une autre clé publique n'est jamais annoncée."""
    try:
        raw = decrypt_private(settings.secret, org_id, row["private_key_enc"])
        pub = Ed25519PrivateKey.from_private_bytes(raw).public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    except Exception:
        return False
    return base64.b64encode(pub).decode() == row["public_key"] and key_id_of(pub) == row["key_id"]


async def announce(conn, org_id: int, settings, create: bool) -> dict | None:
    """Clé publique annoncée dans le canal de contrôle (et montrée dans les réglages), ou None :
    signature coupée, aucune clé et rien qui la rende nécessaire, ou clé dont le serveur ne détient
    pas la partie privée (journal ERROR)."""
    if not enabled(settings):
        _warn_disabled()
        return None
    cached = _public().get(org_id)
    if cached is not None:
        return cached
    row = await (ensure_key(conn, org_id, settings) if create else get_key(conn, org_id))
    if row is None:
        return None
    if not holds_private(settings, org_id, row):
        log.error("clé d'approbation de l'organisation %s incohérente ou indéchiffrable : non annoncée "
                  "(ligne org_signing_keys modifiée hors du serveur, ou HYPHA_SECRET changé)", org_id)
        return None
    view = public_view(row)
    _public().set(org_id, view)
    return view


def delivery_refusal(view: dict | None, a: dict, org_id: int, agent_id: str) -> str:
    """Signature active : motif pour ne pas livrer une action approuvée, ou "". Une ligne passée à
    « approved » en base sans signature valable de la clé de l'organisation n'atteint aucun agent,
    pas même un agent 0.15.x ou pas encore épinglé."""
    if view is None:
        return "aucune clé d'approbation valable pour l'organisation : action non livrée"
    if not a.get("signature") or not a.get("signed_payload"):
        return "action approuvée sans signature (hors de l'interface ?) : non livrée"
    if a.get("signing_key_id") != view["key_id"]:
        return "action signée par une autre clé que celle de l'organisation : non livrée"
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(view["public_key"])).verify(
            base64.b64decode(a["signature"]), a["signed_payload"].encode("ascii"))
        p = json.loads(a["signed_payload"])
    except Exception:
        return "signature de l'action fausse : non livrée"
    if p.get("id") != a["id"] or p.get("org_id") != org_id or str(p.get("agent_id", "")).lower() != agent_id.lower():
        return "contenu signé d'une autre action : non livrée"
    return ""


async def sign_action(conn, org_id: int, settings, action: dict) -> tuple[str, str, str] | None:
    """(octets signés, signature base64, identifiant de clé) d'une action qui vient d'être approuvée ;
    None si la signature est coupée (HYPHA_SECRET absent et aucune clé). SigningUnavailable si
    l'organisation a une clé qu'on ne peut pas utiliser : approuver sans signer laisserait les
    agents épinglés refuser l'action, et créer une autre clé leur ferait refuser toutes les suivantes."""
    if not enabled(settings):
        if await get_key(conn, org_id) is not None:
            raise SigningUnavailable("clé d'approbation présente mais HYPHA_SECRET absent : approbation refusée")
        _warn_disabled()
        return None
    row = await ensure_key(conn, org_id, settings)
    try:
        raw = decrypt_private(settings.secret, org_id, row["private_key_enc"])
    except (InvalidTag, ValueError):
        log.error("clé d'approbation de l'organisation %s indéchiffrable (HYPHA_SECRET changé ?)", org_id)
        raise SigningUnavailable("clé d'approbation indéchiffrable (HYPHA_SECRET changé ?) : approbation refusée")
    priv = Ed25519PrivateKey.from_private_bytes(raw)
    payload = {
        "v": PAYLOAD_VERSION,
        "id": action["id"],
        "org_id": org_id,
        "agent_id": str(action["agent_id"]),
        "host_id": action.get("host_id"),
        "kind": action["kind"],
        "params": action.get("params") or {},
        "expires_at": dt_to_ms(action["expires_at"]),
        "approved_by": action.get("approved_by"),
        "approved_at": dt_to_ms(action.get("approved_at")),
        "proposed_by": action.get("proposed_by"),
        "key_id": row["key_id"],
    }
    if action.get("grant_id"):
        payload.update(v=GRANT_PAYLOAD_VERSION, grant_id=action["grant_id"])
    text = canonical(payload)
    signature = base64.b64encode(priv.sign(text.encode("ascii"))).decode()
    return text, signature, row["key_id"]


def delivered(a: dict) -> dict:
    """Action telle que livrée à l'agent : champs d'avant (agents 0.15.x), plus les octets signés."""
    out = {"id": a["id"], "kind": a["kind"], "params": a["params"], "expires_at": a["expires_at"]}
    if a.get("signature") and a.get("signed_payload"):
        out.update({"signed": a["signed_payload"], "signature": a["signature"], "key_id": a.get("signing_key_id")})
    return out
