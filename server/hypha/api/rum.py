"""RUM (contrat § 7) : applications et synthèse.

Les signaux web (LCP, INP, CLS) arrivent en événements `vital` dont `name` porte le nom du
signal et `duration_ms` sa valeur (sans unité pour CLS). Le temps de chargement d'une page est le
`duration_ms` de son événement `view`.
"""
import secrets

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field

from .. import audit
from ..auth.csrf import origin_of
from ..auth.principal import Principal, member, viewer
from ..db import fetch_all, fetch_one
from ..errors import bad_request, not_found
from ..runtime import rt
from ..util import jdump, ms_to_dt
from .common import ok, time_range

router = APIRouter()

FIELDS = ("id, name, client_token, created_at, coalesce(settings -> 'allowed_origins', '[]'::jsonb) AS allowed_origins, "
          "coalesce((settings ->> 'allow_native')::boolean, false) AS allow_native")
MAX_ORIGINS = 20


def clean_origins(values) -> list[str]:
    """Origines admises d'une application RUM (`https://www.example.fr[:port]`), normalisées ; une
    entrée illisible est refusée (400), jamais ignorée en silence."""
    if values is None:
        return []
    if not isinstance(values, list) or len(values) > MAX_ORIGINS:
        raise bad_request(f"allowed_origins : liste de {MAX_ORIGINS} origines au plus", "invalid_origin")
    out: list[str] = []
    for v in values:
        o = origin_of(v) if isinstance(v, str) and len(v) <= 300 else None
        if o is None:
            raise bad_request(f"allowed_origins : origine illisible {str(v)[:100]!r} (https://hôte[:port])",
                              "invalid_origin")
        if o not in out:
            out.append(o)
    return out


@router.get("/rum/apps")
async def list_apps(p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        return ok(await fetch_all(conn, f"SELECT {FIELDS} FROM rum_apps WHERE org_id = %s ORDER BY name, id",
                                  (p.org_id,)))


class RumAppIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    allowed_origins: list[str] | None = None
    allow_native: bool = False      # § 54 : applications mobiles (envois sans Origin) admises


class RumAppUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    allowed_origins: list[str] | None = None
    allow_native: bool | None = None


@router.post("/rum/apps")
async def create_app(body: RumAppIn, request: Request, p: Principal = Depends(member)):
    token = "pub" + secrets.token_hex(16)   # public par nature : il est lu dans la page du client
    origins = clean_origins(body.allowed_origins)
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, f"INSERT INTO rum_apps (org_id, name, client_token, settings) "
                                    f"VALUES (%s, %s, %s, %s::jsonb) RETURNING {FIELDS}",
                              (p.org_id, body.name.strip(), token,
                               jdump({"allowed_origins": origins, "allow_native": body.allow_native})))
        await audit.record(conn, org_id=p.org_id, principal=p, action="create", object_type="rum_app",
                           object_id=row["id"], summary=f"application RUM « {body.name.strip()} » créée",
                           after={"allowed_origins": origins, "allow_native": body.allow_native}, request=request)
    return ok(row, 201)


@router.put("/rum/apps/{app_id}")
async def update_app(app_id: int, body: RumAppUpdate, request: Request, p: Principal = Depends(member)):
    """Nom et origines admises (liste vide : toute origine). Les autres nœuds relisent l'application
    en moins d'une minute."""
    runtime = rt()
    async with runtime.db.writer() as conn:
        current = await fetch_one(conn, f"SELECT {FIELDS} FROM rum_apps WHERE org_id = %s AND id = %s",
                                  (p.org_id, app_id))
        if current is None:
            raise not_found("application RUM introuvable")
        name = body.name.strip() if body.name is not None else current["name"]
        origins = clean_origins(body.allowed_origins) if body.allowed_origins is not None \
            else list(current["allowed_origins"] or [])
        native = body.allow_native if body.allow_native is not None else bool(current.get("allow_native"))
        row = await fetch_one(conn, f"""
            UPDATE rum_apps SET name = %s, settings = settings || %s::jsonb
             WHERE org_id = %s AND id = %s RETURNING {FIELDS}
        """, (name, jdump({"allowed_origins": origins, "allow_native": native}), p.org_id, app_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="rum_app",
                           object_id=app_id, summary=f"application RUM « {name} » modifiée",
                           before={"name": current["name"], "allowed_origins": current["allowed_origins"],
                                   "allow_native": current.get("allow_native")},
                           after={"name": name, "allowed_origins": origins, "allow_native": native}, request=request)
    runtime.rum_apps.pop(row["client_token"])
    return ok(row)


@router.get("/rum/apps/{app_id}/summary")
async def app_summary(app_id: int, from_: int | None = Query(None, alias="from"), to: int | None = None,
                      p: Principal = Depends(viewer)):
    start, end = time_range(from_, to)
    params = (p.org_id, app_id, ms_to_dt(start), ms_to_dt(end))
    where = "org_id = %s AND app_id = %s AND ts >= %s AND ts < %s"
    async with rt().db.reader() as conn:
        app = await fetch_one(conn, "SELECT id FROM rum_apps WHERE org_id = %s AND id = %s", (p.org_id, app_id))
        if app is None:
            raise not_found("application RUM introuvable")
        s = await fetch_one(conn, f"""
            SELECT count(*) FILTER (WHERE event_type = 'view') AS views,
                   count(DISTINCT session_id) AS sessions,
                   count(*) FILTER (WHERE event_type = 'error') AS errors,
                   percentile_cont(0.75) WITHIN GROUP (ORDER BY duration_ms)
                       FILTER (WHERE event_type = 'vital' AND upper(name) = 'LCP') AS lcp_p75_ms,
                   percentile_cont(0.75) WITHIN GROUP (ORDER BY duration_ms)
                       FILTER (WHERE event_type = 'vital' AND upper(name) = 'INP') AS inp_p75_ms,
                   percentile_cont(0.75) WITHIN GROUP (ORDER BY duration_ms)
                       FILTER (WHERE event_type = 'vital' AND upper(name) = 'CLS') AS cls_p75,
                   percentile_cont(0.75) WITHIN GROUP (ORDER BY duration_ms)
                       FILTER (WHERE event_type = 'view') AS load_p75_ms
              FROM rum_events WHERE {where}
        """, params)
        slowest = await fetch_all(conn, f"""
            SELECT view_url AS url, count(*) AS views,
                   percentile_cont(0.75) WITHIN GROUP (ORDER BY duration_ms) AS p75_ms
              FROM rum_events WHERE {where} AND event_type = 'view' AND duration_ms IS NOT NULL
             GROUP BY view_url ORDER BY p75_ms DESC NULLS LAST LIMIT 10
        """, params)
        top_errors = await fetch_all(conn, f"""
            SELECT name AS message, count(*) AS count FROM rum_events
             WHERE {where} AND event_type = 'error' GROUP BY name ORDER BY count DESC LIMIT 10
        """, params)
    return ok({**s, "slowest_pages": slowest, "top_errors": top_errors})
