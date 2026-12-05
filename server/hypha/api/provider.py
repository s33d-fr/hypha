"""API du fournisseur (§ 53) : espaces gérés, routes des ressources, contrôles poussés.

Clé « provider » d'un espace fournisseur (l'espace S33D), en-tête X-Hypha-Provider-Key. Le
fournisseur crée l'espace géré d'un client (identifié par son sujet OIDC : le même compte S33D),
y range les VM qu'il lui loue (routes), et y pousse les contrôles qu'il est seul à voir (le
système de la VM répond-il ?). Pour lire et régler cet espace (mesures, contrôles, moniteurs), il
appelle l'API de l'interface avec X-Hypha-Tenant : <id de l'espace>, au rôle member.
"""
import logging
import re

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from .. import audit
from ..auth import accounts
from ..auth.principal import Principal, ProviderKey, managed_org, provider_key
from ..db import fetch_all, fetch_one
from ..errors import ApiError
from ..ingest import body as B
from ..ingest import tenants
from ..ingest.store import Store
from ..runtime import rt
from ..util import clean_tags, jdump, now_ms
from .common import ok

log = logging.getLogger("hypha.provider")
router = APIRouter()

LANGS = "^(fr|en|es|de|it|pt|pl|el|ar|zh|nl|sv|nb|cs|hu|ro|sk|hr|sl|tr|ja|ko)$"
RESOURCE_RE = r"^[A-Za-z0-9][A-Za-z0-9._-]{0,254}$"
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _actor(k: ProviderKey) -> Principal:
    return Principal(None, None, "fournisseur", k.org_id, "admin", app_key_id=k.id)


# ── espaces gérés ──────────────────────────────────────────────────────────────

TAKE_INVITE = """
    UPDATE users u SET sub = %s
     WHERE u.sub = %s
       AND EXISTS (SELECT 1 FROM memberships m WHERE m.user_id = u.id)
       AND NOT EXISTS (SELECT 1 FROM memberships m JOIN orgs o ON o.id = m.org_id
                        WHERE m.user_id = u.id AND o.managed_by IS DISTINCT FROM %s)
    RETURNING u.id AS id
"""


class TenantBody(BaseModel):
    sub: str = Field(min_length=1, max_length=200)
    email: str | None = Field(None, max_length=320)
    name: str | None = Field(None, max_length=200)
    org_name: str = Field("S33D Hosting", min_length=1, max_length=200)
    lang: str = Field("fr", pattern=LANGS)
    # Adresse vérifiée par le fournisseur d'identité (claim email_verified relayé par le fournisseur) :
    # seule une adresse vérifiée reprend une invitation. Absente = non vérifiée.
    email_verified: bool = False


@router.post("/provider/tenants")
async def ensure_tenant(body: TenantBody, request: Request, k: ProviderKey = Depends(provider_key)):
    """Espace géré du client (créé au premier appel, rendu ensuite) ; le client en est propriétaire."""
    email = (body.email or "").strip().lower() or None
    if email and not _EMAIL_RE.match(email):
        email = None
    created = False
    channel_id = None
    async with rt().db.writer(timeout=5) as conn:
        async with conn.transaction():
            # Deux nœuds qui servent le même client en même temps ne créent pas deux espaces.
            await conn.execute("SELECT pg_advisory_xact_lock(7268053, hashtext(%s))", (f"{k.org_id}:{body.sub}",))
            user = await fetch_one(conn, "SELECT id FROM users WHERE sub = %s", (body.sub,))
            if user is None and email and body.email_verified is True:
                # Invité par e-mail avant sa première connexion : le compte réservé prend le vrai sujet,
                # seulement si l'adresse est vérifiée et si chaque espace qui l'a invité est géré par ce
                # fournisseur. Sinon un compte neuf : une clé « provider » ne s'approprie jamais
                # l'invitation d'un autre espace, et une adresse non vérifiée ne prend aucune invitation
                # (elle reste à prendre à la connexion OIDC, adresse vérifiée, par claim_invitations).
                user = await fetch_one(conn, TAKE_INVITE, (body.sub, "invite:" + email, k.org_id))
            if user is None:
                user = await fetch_one(conn, """
                    INSERT INTO users (sub, email, name) VALUES (%s, %s, %s)
                    ON CONFLICT (sub) DO UPDATE SET email = COALESCE(users.email, EXCLUDED.email) RETURNING id
                """, (body.sub, email, body.name or email))
            org = await fetch_one(conn, """
                SELECT o.id, o.slug, o.name FROM orgs o
                  JOIN memberships m ON m.org_id = o.id AND m.user_id = %s AND m.role = 'owner'
                 WHERE o.managed_by = %s ORDER BY o.id LIMIT 1
            """, (user["id"], k.org_id))
            if org is None:
                org = await accounts.create_org(conn, body.org_name)
                await conn.execute("UPDATE orgs SET managed_by = %s, settings = settings || %s::jsonb WHERE id = %s",
                                   (k.org_id, jdump({"lang": body.lang}), org["id"]))
                await accounts.add_membership(conn, org["id"], user["id"], "owner")
                from ..monitors.defaults import provision_org
                prov = await provision_org(conn, org["id"], user["id"], email)
                channel_id = prov["channel_id"]
                if channel_id and body.lang != "fr":
                    await conn.execute("UPDATE notification_channels SET config = config || %s::jsonb WHERE id = %s",
                                       (jdump({"lang": body.lang}), channel_id))
                await audit.record(conn, org_id=org["id"], principal=_actor(k), action="create", object_type="org",
                                   object_id=org["id"], summary="espace géré créé par le fournisseur", request=request)
                created = True
                rt().app_keys.pop(("managed", org["id"]))
            elif email:
                ch = await fetch_one(conn, "SELECT id FROM notification_channels WHERE org_id = %s AND kind = 'email' "
                                           "ORDER BY id LIMIT 1", (org["id"],))
                channel_id = ch["id"] if ch else None
    return ok({"org_id": org["id"], "slug": org["slug"], "name": org["name"], "created": created,
               "channel_id": channel_id})


class KeyBody(BaseModel):
    name: str = Field(min_length=1, max_length=200)


@router.post("/provider/tenants/{org_id}/ingest-keys")
async def tenant_ingest_key(org_id: int, body: KeyBody, request: Request, k: ProviderKey = Depends(provider_key)):
    """Clé d'ingestion de l'espace géré (agent posé dans la VM du client) : rendue une seule fois."""
    org_id = await managed_org(k.org_id, org_id)
    async with rt().db.writer(timeout=5) as conn:
        row, key = await accounts.create_api_key(conn, org_id, body.name, "ingest", None)
        await audit.record(conn, org_id=org_id, principal=_actor(k), action="create", object_type="api_key",
                           object_id=row["id"], summary=f"clé d'ingestion « {body.name} » créée par le fournisseur",
                           request=request)
    return ok({"id": row["id"], "name": row["name"], "prefix": row["prefix"], "key": key}, status=201)


# ── routes des ressources ──────────────────────────────────────────────────────

class RouteBody(BaseModel):
    resource: str = Field(pattern=RESOURCE_RE)
    tenant_org_id: int
    hostname: str = Field(min_length=1, max_length=200)


class RemoveBody(BaseModel):
    resource: str = Field(pattern=RESOURCE_RE)


def _clean_hostname(name: str) -> str:
    name = re.sub(r"\s+", " ", name).strip()
    if not name or not clean_tags({"host": name}).get("host"):
        raise ApiError(400, "invalid_hostname", "nom d'hôte invalide")
    return name


@router.get("/provider/routes")
async def list_routes(k: ProviderKey = Depends(provider_key)):
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, "SELECT resource, tenant_org_id, hostname, updated_at FROM provider_routes "
                                     "WHERE provider_org_id = %s ORDER BY resource", (k.org_id,))
    return ok(rows)


@router.post("/provider/routes")
async def set_route(body: RouteBody, request: Request, k: ProviderKey = Depends(provider_key)):
    """Range la ressource dans l'espace du client (idempotent : même route, rien ne change)."""
    tenant = await managed_org(k.org_id, body.tenant_org_id)
    hostname = _clean_hostname(body.hostname)
    resource = body.resource.lower()
    async with rt().db.writer(timeout=5) as conn:
        before = await fetch_one(conn, "SELECT tenant_org_id, hostname FROM provider_routes "
                                       "WHERE provider_org_id = %s AND resource = %s", (k.org_id, resource))
        if before and before["tenant_org_id"] == tenant and before["hostname"] == hostname:
            return ok({"resource": resource, "tenant_org_id": tenant, "hostname": hostname, "changed": False})
        await conn.execute("""
            INSERT INTO provider_routes (provider_org_id, resource, tenant_org_id, hostname)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (provider_org_id, resource) DO UPDATE
               SET tenant_org_id = EXCLUDED.tenant_org_id, hostname = EXCLUDED.hostname, updated_at = now()
        """, (k.org_id, resource, tenant, hostname))
        if before and before["tenant_org_id"] != tenant:
            await _drop_copy(conn, k.org_id, before["tenant_org_id"], before["hostname"])
        await audit.record(conn, org_id=k.org_id, principal=_actor(k), action="update" if before else "create",
                           object_type="provider_route", object_id=resource, before=before,
                           after={"tenant_org_id": tenant, "hostname": hostname}, request=request)
    tenants.forget_route(rt(), k.org_id, resource)
    return ok({"resource": resource, "tenant_org_id": tenant, "hostname": hostname, "changed": True})


async def _drop_copy(conn, provider_org_id: int, tenant_org_id: int, hostname: str) -> int:
    """Efface la fiche de la ressource chez le client (VM supprimée ou cédée) ; ses mesures passées
    restent, sans hôte, jusqu'à la fin de leur conservation."""
    cur = await conn.execute("""
        DELETE FROM hosts WHERE org_id = %s AND kind = 'cloud_resource' AND lower(hostname) = lower(%s)
           AND (meta->>'hosted_by')::bigint = %s
    """, (tenant_org_id, hostname, provider_org_id))
    rt().hosts_by_name.pop((tenant_org_id, hostname.lower()))
    return cur.rowcount or 0


@router.post("/provider/routes/remove")
async def remove_route(body: RemoveBody, request: Request, k: ProviderKey = Depends(provider_key)):
    resource = body.resource.lower()
    async with rt().db.writer(timeout=5) as conn:
        row = await fetch_one(conn, "DELETE FROM provider_routes WHERE provider_org_id = %s AND resource = %s "
                                    "RETURNING tenant_org_id, hostname", (k.org_id, resource))
        dropped = 0
        if row:
            dropped = await _drop_copy(conn, k.org_id, row["tenant_org_id"], row["hostname"])
            await audit.record(conn, org_id=k.org_id, principal=_actor(k), action="delete",
                               object_type="provider_route", object_id=resource, before=row, request=request)
    tenants.forget_route(rt(), k.org_id, resource)
    return ok({"resource": resource, "removed": bool(row), "hosts_removed": dropped})


# ── contrôles poussés par le fournisseur ───────────────────────────────────────

class PushedCheck(BaseModel):
    name: str = Field(pattern=r"^vm\.[a-z0-9_.]{1,60}$")
    status: int = Field(ge=0, le=3)
    message: str | None = Field(None, max_length=1000)


class PushedItem(BaseModel):
    resource: str = Field(pattern=RESOURCE_RE)
    checks: list[PushedCheck] = Field(min_length=1, max_length=20)


class PushBody(BaseModel):
    items: list[PushedItem] = Field(min_length=1, max_length=1000)


@router.post("/provider/checks")
async def push_checks(body: PushBody, k: ProviderKey = Depends(provider_key)):
    """Contrôles que le fournisseur est seul à voir (agent de console de la VM), écrits sur la
    ressource de son espace et, par sa route, dans celui du client. Une ressource encore jamais
    publiée par un connecteur est comptée dans `unknown` et laissée."""
    runtime = rt()
    st = Store(runtime)
    window = B.Window.around()
    now = now_ms()
    written = unknown = 0
    async with runtime.db.writer(timeout=5) as conn:
        names = sorted({it.resource.lower() for it in body.items})
        found = await fetch_all(conn, """
            SELECT DISTINCT ON (lower(hostname)) lower(hostname) AS name, id, agent_id::text AS agent_id
              FROM hosts WHERE org_id = %s AND kind = 'cloud_resource' AND lower(hostname) = ANY(%s::text[])
             ORDER BY lower(hostname), last_seen DESC
        """, (k.org_id, names))
        hosts = {r["name"]: r for r in found}
        for it in body.items:
            h = hosts.get(it.resource.lower())
            if h is None:
                unknown += 1
                continue
            items = [{"name": c.name, "status": c.status, "message": c.message, "ts": now,
                      "tags": {"host": it.resource}} for c in it.checks]
            rows, _ = B.parse_checks(items, window, k.org_id, h["id"])
            n, _ = await st.copy(conn, "check_runs", B.CHECK_COLUMNS, rows, 2)
            written += n
            route = await tenants.route_for(conn, runtime, k.org_id, it.resource)
            if route:
                agent = B.AgentInfo(id=h["agent_id"], hostname=it.resource, os="cloud", via="fournisseur")
                await tenants.copy_checks(conn, runtime, st, k.org_id, route, agent, items, window)
    return ok({"written": written, "unknown": unknown}, status=202)
