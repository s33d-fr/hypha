"""Hébergement (§ 53) : copie des ressources routées dans l'espace géré du client.

Une ressource de connecteur (hôte sans agent, `agent.via` posé) publiée dans un espace fournisseur
et désignée par une route (`provider_routes`) s'écrit aussi dans l'espace du client qui la loue :
même identifiant d'hôte (l'UUID de la ressource), nom choisi par le client, étiquettes réduites à
celles qui décrivent la VM (les autres disent l'infrastructure du fournisseur : hyperviseur,
environnement, parc), fiche sans lien vers l'hyperviseur. Le quota de l'espace du client ne compte
pas ces ressources (elles font partie de la location) : marque `meta.hosted_by`.
"""
import json
import logging
import time
from dataclasses import dataclass

from .. import agent_i18n
from ..db import fetch_one
from ..runtime import Runtime
from ..util import jdump
from . import body as B

log = logging.getLogger("hypha.ingest")

# Étiquettes gardées dans la copie du client : celles qui décrivent la VM elle-même.
TENANT_TAG_KEYS = frozenset({"host", "device", "interface", "disk", "nic", "mount"})
# Champs de la fiche « ressource » gardés pour le client.
TENANT_DEVICE_KEYS = ("type", "power_state", "ip")
HOST_TOUCH_S = 10


@dataclass(frozen=True)
class Route:
    tenant_org_id: int
    hostname: str
    provider_name: str


async def route_for(conn, rt: Runtime, provider_org_id: int, resource: str | None) -> Route | None:
    """Route d'une ressource du fournisseur (cache d'une minute par nœud)."""
    if not resource:
        return None
    key = (provider_org_id, resource.lower())
    cached = rt.provider_routes.get(key, False)
    if cached is not False:
        return cached
    row = await fetch_one(conn, """
        SELECT r.tenant_org_id, r.hostname, p.name AS provider_name
          FROM provider_routes r JOIN orgs p ON p.id = r.provider_org_id
          JOIN orgs t ON t.id = r.tenant_org_id AND t.managed_by = r.provider_org_id
         WHERE r.provider_org_id = %s AND r.resource = %s
    """, (provider_org_id, resource.lower()))
    route = Route(row["tenant_org_id"], row["hostname"], row["provider_name"]) if row else None
    rt.provider_routes.set(key, route)
    return route


def forget_route(rt: Runtime, provider_org_id: int, resource: str) -> None:
    rt.provider_routes.pop((provider_org_id, resource.lower()))


def tenant_tags(tags: dict, hostname: str) -> dict:
    out = {k: v for k, v in tags.items() if k in TENANT_TAG_KEYS}
    out["host"] = hostname
    return out


UPSERT_TENANT_HOST = """
    INSERT INTO hosts (org_id, agent_id, hostname, kind, meta)
    VALUES (%s, %s, %s, 'cloud_resource', %s::jsonb)
    ON CONFLICT (org_id, agent_id) DO UPDATE
       SET hostname = EXCLUDED.hostname, kind = 'cloud_resource', via_host_id = NULL,
           meta = hosts.meta || EXCLUDED.meta, last_seen = now()
    RETURNING id
"""


async def ensure_tenant_host(conn, rt: Runtime, provider_org_id: int, route: Route, agent_id: str) -> int:
    """Hôte de la ressource dans l'espace du client, sans contrôle de quota (§ 53)."""
    cache_key = ("tenant", route.tenant_org_id, agent_id)
    entry = rt.hosts.get(cache_key)
    now = time.monotonic()
    if entry and entry[1] == route.hostname and now - entry[2] < HOST_TOUCH_S:
        return entry[0]
    row = await fetch_one(conn, UPSERT_TENANT_HOST, (route.tenant_org_id, agent_id, route.hostname,
                                                    jdump({"hosted_by": provider_org_id})))
    rt.hosts.set(cache_key, (row["id"], route.hostname, now))
    if entry is None or entry[1] != route.hostname:
        rt.hosts_by_name.pop((route.tenant_org_id, route.hostname.lower()))
    return row["id"]


async def copy_host(conn, rt: Runtime, provider_org_id: int, route: Route, agent: B.AgentInfo, h: dict) -> None:
    """Fiche de la ressource chez le client : système, taille, état ; ni hyperviseur, ni étiquettes."""
    host_id = await ensure_tenant_host(conn, rt, provider_org_id, route, agent.id)
    device = json.loads(h["device"]) if h.get("device") else {}
    dev = {k: device[k] for k in TENANT_DEVICE_KEYS if device.get(k)}
    dev.update({"provider": "hosting", "service": route.provider_name, "display_name": route.hostname})
    meta = {"hosted_by": provider_org_id, "provider": route.provider_name}
    await conn.execute("""
        UPDATE hosts SET hostname = %s, os = 'cloud', platform = %s, platform_version = %s, cpu_cores = %s,
               mem_total = %s, ip_addresses = %s::jsonb, tags = '{}'::jsonb, boot_time = %s,
               meta = %s::jsonb, device = %s::jsonb, via_host_id = NULL, last_seen = now()
         WHERE id = %s AND org_id = %s
    """, (route.hostname, h["platform"], h["platform_version"], h["cpu_cores"], h["mem_total"],
          h["ip_addresses"], h["boot_time"], jdump(meta), jdump(dev), host_id, route.tenant_org_id))
    # VM réinstallée (nouvel identifiant chez l'hyperviseur, même nom) : l'ancienne fiche s'efface.
    await conn.execute("""
        DELETE FROM hosts WHERE org_id = %s AND id <> %s AND kind = 'cloud_resource'
           AND lower(hostname) = lower(%s) AND (meta->>'hosted_by')::bigint = %s
           AND last_seen < now() - interval '15 minutes'
    """, (route.tenant_org_id, host_id, route.hostname, provider_org_id))


async def copy_series(conn, rt: Runtime, st, provider_org_id: int, route: Route, agent: B.AgentInfo,
                      batches: list) -> int:
    host_id = await ensure_tenant_host(conn, rt, provider_org_id, route, agent.id)
    specs = [(b.name, b.type, b.unit, tenant_tags(b.tags, route.hostname)) for b in batches]
    ids = await st.resolve_series(conn, route.tenant_org_id, host_id, specs)
    rows = [(sid, ts, v) for sid, b in zip(ids, batches) for ts, v in b.points]
    written, _ = await st.copy(conn, "metric_points", ("series_id", "ts", "value"), rows, 1)
    return written


def tenant_check_items(items: list, hostname: str) -> list:
    out = []
    for it in items:
        if not isinstance(it, dict):
            continue
        tags = it.get("tags") if isinstance(it.get("tags"), dict) else {}
        out.append({**it, "tags": tenant_tags({k: v for k, v in tags.items() if isinstance(v, str)}, hostname)})
    return out


async def copy_checks(conn, rt: Runtime, st, provider_org_id: int, route: Route, agent: B.AgentInfo,
                      items: list, window) -> int:
    host_id = await ensure_tenant_host(conn, rt, provider_org_id, route, agent.id)
    rows, _ = B.parse_checks(tenant_check_items(items, route.hostname), window, route.tenant_org_id, host_id)
    written, _ = await st.copy(conn, "check_runs", B.CHECK_COLUMNS, rows, 2)
    await agent_i18n.remember(conn, route.tenant_org_id, agent_i18n.forms_of(
        items, rows, B.CHECK_COLUMNS, {"message": "message_i18n"}, agent_i18n.GARDE_CONTROLE))
    return written
