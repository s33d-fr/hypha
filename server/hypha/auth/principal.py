"""Qui appelle l'API de l'interface : session (cookie `hypha_session`) ou clé `app` (`X-Hypha-App-Key`).

Rôles : `viewer` lit ; `member` écrit tableaux, moniteurs, synthétiques, événements ; `admin`
gère clés, membres et canaux ; `owner` a tout, et lui seul nomme un autre owner.
"""
import time
from dataclasses import dataclass

from fastapi import Request

from ..db import fetch_one
from ..errors import ApiError, forbidden, unauthenticated
from ..runtime import rt
from ..util import KEY_RE, key_hash
from .accounts import first_membership, session_cookie_name

ROLE_RANK = {"viewer": 1, "member": 2, "admin": 3, "owner": 4}
APP_KEY_DEFAULT_ROLE = "member"     # clé `app` créée en ligne de commande, sans auteur


@dataclass
class Principal:
    user_id: int | None
    email: str | None
    name: str | None
    org_id: int | None
    role: str | None
    session_id: str | None = None
    app_key_id: int | None = None

    def at_least(self, role: str) -> bool:
        return ROLE_RANK.get(self.role or "", 0) >= ROLE_RANK[role]


async def _from_app_key(key: str) -> Principal:
    runtime = rt()
    if not KEY_RE.match(key):
        raise unauthenticated("clé d'application inconnue")
    digest = key_hash(key)
    row = runtime.app_keys.get(digest, False)
    if row is False:
        async with runtime.db.writer() as conn:
            row = await fetch_one(conn, """
                SELECT k.id, k.org_id, k.kind, k.revoked_at IS NOT NULL AS revoked, k.created_by,
                       m.role, u.email, u.name
                  FROM api_keys k
                  LEFT JOIN memberships m ON m.org_id = k.org_id AND m.user_id = k.created_by
                  LEFT JOIN users u ON u.id = k.created_by
                 WHERE k.key_hash = %s
            """, (digest,))
            if row and row["kind"] == "app" and not row["revoked"]:
                last = runtime.key_touched.get(row["id"], 0.0)
                if time.monotonic() - last >= 60:
                    runtime.key_touched[row["id"]] = time.monotonic()
                    await conn.execute("UPDATE api_keys SET last_used_at = now() WHERE id = %s", (row["id"],))
        runtime.app_keys.set(digest, row)
    if not row:
        raise unauthenticated("clé d'application inconnue")
    if row["revoked"]:
        raise forbidden("clé d'application révoquée", "revoked_api_key")
    if row["kind"] != "app":
        raise forbidden("une clé d'ingestion n'ouvre pas l'API de l'interface", "wrong_key_kind")
    if row["created_by"] is not None and row["role"] is None:
        # Auteur retiré de l'espace : sa clé part avec lui (avant le 11/12/2026, elle gardait la lecture).
        raise forbidden("clé d'application d'un ancien membre de l'espace", "revoked_api_key")
    role = row["role"] or APP_KEY_DEFAULT_ROLE
    return Principal(row["created_by"], row["email"], row["name"], row["org_id"], role, app_key_id=row["id"])


async def _from_session(sid: str) -> Principal | None:
    runtime = rt()
    cached = runtime.sessions.get(sid)
    if cached is not None:
        return cached or None
    # Les sessions se lisent sur le primaire : une réplique en retard ignorerait une connexion fraîche.
    async with runtime.db.writer() as conn:
        row = await fetch_one(conn, """
            SELECT s.id, s.user_id, s.org_id, u.email, u.name, m.role
              FROM sessions s JOIN users u ON u.id = s.user_id
              LEFT JOIN memberships m ON m.org_id = s.org_id AND m.user_id = s.user_id
             WHERE s.id = %s AND s.expires_at > now()
        """, (sid,))
        if row and row["role"] is None:
            # Organisation courante quittée ou supprimée : on bascule sur une autre adhésion.
            member = await first_membership(conn, row["user_id"])
            row["org_id"] = member["org_id"] if member else None
            row["role"] = member["role"] if member else None
            await conn.execute("UPDATE sessions SET org_id = %s WHERE id = %s", (row["org_id"], sid))
    principal = (Principal(row["user_id"], row["email"], row["name"], row["org_id"], row["role"], session_id=sid)
                 if row else None)
    runtime.sessions.set(sid, principal or False)
    return principal


@dataclass(frozen=True)
class ProviderKey:
    """Clé « provider » (§ 53) : l'espace fournisseur qui la détient."""
    id: int
    org_id: int


PROVIDER_ROLE = "member"     # ce que peut un fournisseur dans un espace qu'il gère


async def provider_key(request: Request) -> ProviderKey:
    """Dépendance des routes /provider/* : clé « provider » valide dans X-Hypha-Provider-Key."""
    key = (request.headers.get("x-hypha-provider-key") or "").strip()
    if not key or not KEY_RE.match(key):
        raise unauthenticated("clé de fournisseur absente ou inconnue")
    runtime = rt()
    digest = key_hash(key)
    row = runtime.app_keys.get(("provider", digest), False)
    if row is False:
        async with runtime.db.writer() as conn:
            row = await fetch_one(conn, "SELECT id, org_id, kind, revoked_at IS NOT NULL AS revoked "
                                        "FROM api_keys WHERE key_hash = %s", (digest,))
            if row and row["kind"] == "provider" and not row["revoked"]:
                last = runtime.key_touched.get(row["id"], 0.0)
                if time.monotonic() - last >= 60:
                    runtime.key_touched[row["id"]] = time.monotonic()
                    await conn.execute("UPDATE api_keys SET last_used_at = now() WHERE id = %s", (row["id"],))
        runtime.app_keys.set(("provider", digest), row)
    if not row:
        raise unauthenticated("clé de fournisseur inconnue")
    if row["revoked"]:
        raise forbidden("clé de fournisseur révoquée", "revoked_api_key")
    if row["kind"] != "provider":
        raise forbidden("une clé « provider » est attendue", "wrong_key_kind")
    return ProviderKey(row["id"], row["org_id"])


async def managed_org(provider_org_id: int, tenant) -> int:
    """Id d'un espace géré par ce fournisseur ; 403 pour tout autre espace (§ 53)."""
    try:
        org_id = int(str(tenant).strip())
    except ValueError:
        raise forbidden("X-Hypha-Tenant : identifiant d'espace attendu", "not_managed")
    runtime = rt()
    managed_by = runtime.app_keys.get(("managed", org_id), False)
    if managed_by is False:
        async with runtime.db.writer() as conn:
            row = await fetch_one(conn, "SELECT managed_by FROM orgs WHERE id = %s", (org_id,))
        managed_by = row["managed_by"] if row else None
        runtime.app_keys.set(("managed", org_id), managed_by)
    if managed_by is None or managed_by != provider_org_id:
        raise forbidden("espace non géré par ce fournisseur", "not_managed")
    return org_id


def bearer_token(request: Request) -> str | None:
    raw = request.headers.get("authorization") or ""
    scheme, _, value = raw.partition(" ")
    return value.strip() if scheme.lower() == "bearer" and value.strip() else None


async def authenticate(request: Request) -> Principal:
    if request.headers.get("x-hypha-provider-key"):
        # § 53 : le fournisseur agit dans un espace qu'il gère (lecture, moniteurs), rôle member.
        pk = await provider_key(request)
        org_id = await managed_org(pk.org_id, request.headers.get("x-hypha-tenant", ""))
        return Principal(None, None, "fournisseur", org_id, PROVIDER_ROLE, app_key_id=pk.id)
    key = request.headers.get("x-hypha-app-key")
    if key:
        return await _from_app_key(key.strip())
    bearer = bearer_token(request)
    if bearer is not None:
        # Application iOS ou Android (auth/mobile.py) : une ligne de sessions, jamais le cookie.
        principal = await _from_session(bearer) if 0 < len(bearer) <= 100 else None
        if principal:
            return principal
        raise unauthenticated(mode=rt().settings.mode)
    sid = request.cookies.get(session_cookie_name(rt().settings))
    if sid and len(sid) <= 100:
        principal = await _from_session(sid)
        if principal:
            return principal
    raise unauthenticated(mode=rt().settings.mode)


async def _need(request: Request, role: str) -> Principal:
    p = await authenticate(request)
    if p.org_id is None:
        raise ApiError(403, "no_org", "aucune organisation pour ce compte")
    if not p.at_least(role):
        raise forbidden(f"rôle « {role} » requis")
    return p


async def any_user(request: Request) -> Principal:
    return await authenticate(request)


async def viewer(request: Request) -> Principal:
    return await _need(request, "viewer")


async def member(request: Request) -> Principal:
    return await _need(request, "member")


async def admin(request: Request) -> Principal:
    return await _need(request, "admin")


async def owner(request: Request) -> Principal:
    return await _need(request, "owner")


async def admin_session(request: Request) -> Principal:
    """Administrateur en session interactive (revue A3) : approuver ou rejeter une action, poser la
    version cible de la flotte, régler l'approbation, réinitialiser l'identité d'un agent. Aucune clé
    d'application ni de fournisseur, même créée par un administrateur."""
    p = await _need(request, "admin")
    if p.app_key_id is not None or p.session_id is None:
        raise forbidden("session interactive requise : une clé d'application ne peut pas faire ce geste",
                        "session_required")
    return p
