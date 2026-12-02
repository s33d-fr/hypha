"""Identité propre à chaque agent (revue de sécurité A4) et rattachement à une organisation (A5).

Un agent qui le demande (en-tête `X-Hypha-Agent-Features: agent-secret`) reçoit, à une relève du
canal de contrôle, un secret aléatoire livré une seule fois ; seule son empreinte SHA-256 est
gardée en base. L'agent le range dans son dossier d'état et le présente ensuite dans
`X-Hypha-Agent-Secret` sur toutes ses requêtes.

Le secret n'est exigé qu'après sa première présentation valide (`secret_confirmed_at`) : un agent
qui a perdu la réponse d'émission en reçoit un autre, et un agent 0.15.2 (qui ne le demande
jamais) n'est pas touché. Dès lors, le serveur refuse (403, ligne d'audit) toute requête de cet
agent sans le bon secret sur `/intake/*`, `/agent/control` et `/agent/actions/*/result`.

Fenêtre de premier usage : entre l'émission et la première présentation, quiconque détient la clé
d'ingestion de l'organisation et l'identifiant de l'agent peut aussi demander un secret ; le premier
qui le présente fixe l'identité. Le bouton « Réinitialiser l'identité » (Flotte) rouvre cette fenêtre.
"""
import hashlib
import hmac
import logging
import secrets
import time
from types import SimpleNamespace

from .. import audit
from ..db import fetch_one
from ..errors import ApiError
from ..runtime import rt
from ..util import TTLCache

log = logging.getLogger("hypha.ingest")

SECRET_HEADER = "x-hypha-agent-secret"
FEATURES_HEADER = "x-hypha-agent-features"
FEATURE = "agent-secret"
ROW_CACHE_S = 30          # empreinte gardée par nœud ; relue en base avant tout refus
AUDIT_EVERY_S = 600       # une ligne d'audit par agent et par motif toutes les 10 min par nœud
MOVE_SILENCE_S = 900      # A5 : agent sans secret rattaché ailleurs seulement après 15 min de silence

ROW_SQL = ("SELECT org_id, secret_hash, secret_confirmed_at IS NOT NULL AS confirmed "
           "FROM agents WHERE id = %s")
CONFIRM_SQL = """
    UPDATE agents SET secret_confirmed_at = now()
     WHERE id = %s AND secret_hash = %s AND secret_confirmed_at IS NULL
    RETURNING org_id
"""
# Émission atomique (trois nœuds répondent) : seulement sans secret, ou tant que le secret émis n'a
# pas été présenté et que l'agent n'en présente pas l'empreinte (réponse d'émission perdue).
ISSUE_SQL = """
    UPDATE agents SET secret_hash = %s, secret_issued_at = now(), secret_confirmed_at = NULL
     WHERE id = %s AND org_id = %s
       AND (secret_hash IS NULL OR (secret_confirmed_at IS NULL AND secret_hash IS DISTINCT FROM %s))
    RETURNING id
"""
RESET_SQL = """
    UPDATE agents SET secret_hash = NULL, secret_issued_at = NULL, secret_confirmed_at = NULL
     WHERE org_id = %s AND id = %s
    RETURNING id, host_id
"""


class _State:
    def __init__(self):
        self.rows = TTLCache(ROW_CACHE_S, max_items=200_000)
        self.audited: dict = {}


def state_of(runtime) -> _State:
    st = getattr(runtime, "agent_identity", None)
    if st is None:
        st = runtime.agent_identity = _State()
    return st


def digest(secret: str) -> bytes:
    return hashlib.sha256(secret.encode("utf-8")).digest()


def new_secret() -> str:
    return secrets.token_urlsafe(32)


def presented(request) -> str | None:
    value = (request.headers.get(SECRET_HEADER) or "").strip()
    return value[:200] or None


def wants_secret(request) -> bool:
    features = request.headers.get(FEATURES_HEADER) or ""
    return FEATURE in {f.strip().lower() for f in features.split(",")}


def agent_principal(agent_id: str):
    return SimpleNamespace(user_id=None, email=f"agent:{agent_id}", app_key_id=None, session_id=None)


def forget(agent_id: str) -> None:
    state_of(rt()).rows.pop(agent_id)


def should_audit(key) -> bool:
    st = state_of(rt())
    now = time.monotonic()
    if now - st.audited.get(key, -AUDIT_EVERY_S) < AUDIT_EVERY_S:
        return False
    if len(st.audited) > 10_000:
        st.audited.clear()
    st.audited[key] = now
    return True


async def _row(agent_id: str, fresh: bool = False) -> dict | None:
    st = state_of(rt())
    if not fresh:
        cached = st.rows.get(agent_id, False)
        if cached is not False:
            return cached
    async with rt().db.writer(timeout=3) as conn:
        row = await fetch_one(conn, ROW_SQL, (agent_id,))
    if row is not None:
        h = row["secret_hash"]
        row = {"org_id": row["org_id"], "hash": bytes(h) if h is not None else None, "confirmed": bool(row["confirmed"])}
    st.rows.set(agent_id, row)
    return row


async def _confirm(request, agent_id: str, h: bytes) -> None:
    async with rt().db.writer(timeout=3) as conn:
        done = await fetch_one(conn, CONFIRM_SQL, (agent_id, h))
        if done is not None:
            await audit.record(conn, org_id=done["org_id"], principal=agent_principal(agent_id),
                               action="confirm_identity", object_type="agent", object_id=agent_id,
                               summary="identité propre de l'agent établie (secret présenté)", request=request)
            log.info("identité de l'agent %s établie", agent_id)
    forget(agent_id)


async def check(request, org_id: int, agent_id: str, where: str) -> bool:
    """Contrôle le secret de l'agent `agent_id` (l'agent lui-même, ou `via` pour un équipement).

    Rend vrai si la requête prouve la possession de l'agent (secret présenté et juste), faux s'il
    n'y a rien à exiger (agent sans secret, ou secret pas encore confirmé). Lève 403, après une
    ligne d'audit validée à part, si l'agent a un secret confirmé et que la requête ne le porte pas.
    """
    given = presented(request)
    row = await _row(agent_id)
    if row is not None and row["hash"] is not None and given and hmac.compare_digest(digest(given), row["hash"]):
        if not row["confirmed"]:
            await _confirm(request, agent_id, row["hash"])
        return True
    if row is None or (row["hash"] is None and not given):
        return False
    # Écart avec le cache, ou secret absent : relu en base (secret réémis, identité réinitialisée sur
    # un autre nœud) avant toute décision.
    row = await _row(agent_id, fresh=True)
    if row is None or row["hash"] is None:
        return False
    if given and hmac.compare_digest(digest(given), row["hash"]):
        if not row["confirmed"]:
            await _confirm(request, agent_id, row["hash"])
        return True
    if not row["confirmed"]:
        return False
    reason = "missing" if not given else "mismatch"
    log.warning("requête refusée : secret de l'agent %s %s (%s, organisation de la clé %s)", agent_id,
                "absent" if reason == "missing" else "faux", where, org_id)
    if should_audit((agent_id, reason, org_id)):
        async with rt().db.writer(timeout=3) as conn:
            await audit.record(conn, org_id=row["org_id"], principal=agent_principal(agent_id),
                               action="refuse_identity", object_type="agent", object_id=agent_id,
                               summary=f"requête de l'agent refusée sur {where} : secret "
                                       + ("absent" if reason == "missing" else "faux"),
                               after={"route": where, "motif": reason, "organisation_de_la_cle": org_id},
                               request=request)
    raise ApiError(403, "agent_secret_" + reason,
                   "secret de l'agent " + ("absent" if reason == "missing" else "faux")
                   + " : cet agent a une identité propre (Réglages › Agents › Réinitialiser l'identité "
                     "s'il a été réinstallé)")


async def issue(conn, request, org_id: int, agent_id: str) -> str | None:
    """Secret à livrer dans la réponse du canal de contrôle, ou None. Dans la transaction de la route."""
    if not wants_secret(request):
        return None
    given = presented(request)
    secret = new_secret()
    row = await fetch_one(conn, ISSUE_SQL, (digest(secret), agent_id, org_id, digest(given) if given else None))
    if row is None:
        return None
    forget(agent_id)
    log.info("secret propre émis pour l'agent %s", agent_id)
    return secret


async def reset(conn, org_id: int, agent_id: str) -> dict | None:
    row = await fetch_one(conn, RESET_SQL, (org_id, agent_id))
    forget(agent_id)
    return row


class _Origin:
    """Ce qu'audit.record lit d'une requête, pour une écriture faite hors d'une route."""

    def __init__(self, ip: str | None):
        self.headers = {"x-forwarded-for": ip or ""}
        self.client = None


async def audit_move(org_ids, agent_id: str, summary: str, after: dict, ip: str | None, conn=None) -> None:
    """Ligne d'audit d'un rattachement (accepté : dans la transaction ; refusé : validée à part)."""
    async def write(c):
        for oid in dict.fromkeys(org_ids):
            await audit.record(c, org_id=oid, principal=agent_principal(agent_id), action="move",
                               object_type="agent", object_id=agent_id, summary=summary, after=after,
                               request=_Origin(ip))
    if conn is not None:
        await write(conn)
        return
    async with rt().db.writer(timeout=3) as c:
        await write(c)
