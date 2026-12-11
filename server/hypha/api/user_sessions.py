"""Sessions des utilisateurs (contrat § 54) : utilisateurs actifs à un instant, liste des sessions,
chronologie d'une session (pages, actions, appels, erreurs, requêtes HTTP et leurs cibles, traces),
recherche par la valeur d'un cookie de session (jamais gardée), réglage des proxies."""
import json
import re

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field

from .. import audit
from .. import sessions as S
from ..auth.principal import Principal, admin, viewer
from ..db import fetch_all, fetch_one
from ..errors import bad_request, not_found
from ..runtime import rt
from ..util import ms_to_dt, now_ms
from .common import ok, time_range

router = APIRouter()

MAX_TIMELINE = 2000
_IP = re.compile(r"^[0-9a-fA-F.:]{3,45}$")

SESSION_FIELDS = """session_key, kind, first_seen, last_seen, rum_app_id, app, platform, user_id, client_ip,
  country, user_agent, browser, os, device, is_bot, views, actions, errors, requests, http_errors, last_url,
  (cookie_fp IS NOT NULL OR kind = 'cookie') AS has_cookie,
  extract(epoch FROM last_seen - first_seen) * 1000 AS duration_ms,
  (SELECT r.name FROM hypha.rum_apps r WHERE r.id = u.rum_app_id) AS rum_app"""


def _window(window: int) -> int:
    if not 60 <= window <= 3600:
        raise bad_request("`window` : de 60 à 3 600 secondes")
    return window


# Un visiteur anonyme (ni cookie RUM ni cookie de session, clé IP + agent) qui n'a fait qu'une requête
# n'est pas compté comme utilisateur : un vrai navigateur charge la page puis ses ressources, alors que
# les robots qui changent d'IP à chaque page avec un agent de navigateur ne font qu'une requête chacun.
# Il reste visible à part (`one_hit`).
_ONE_HIT = "(u.kind = 'visitor' AND u.requests <= 1)"
_ACTIVE_HTTP = """
    SELECT {sel}, count(DISTINCT t.session_key) FILTER (WHERE NOT t.is_bot AND NOT """ + _ONE_HIT + """) AS users,
           count(DISTINCT t.session_key) FILTER (WHERE NOT t.is_bot AND """ + _ONE_HIT + """) AS one_hit,
           count(DISTINCT t.session_key) FILTER (WHERE t.is_bot) AS bots
      FROM hypha.user_session_targets t
      JOIN hypha.user_sessions u ON u.org_id = t.org_id AND u.session_key = t.session_key
     WHERE t.org_id = %(org)s AND t.last_seen >= %(lo)s AND t.first_seen <= %(hi)s
     GROUP BY {cols} ORDER BY users DESC, one_hit DESC, bots DESC LIMIT 200
"""
_ACTIVE_RUM = """
    SELECT {cols}, count(*) FILTER (WHERE NOT is_bot) AS users, 0 AS one_hit,
           count(*) FILTER (WHERE is_bot) AS bots
      FROM hypha.user_sessions
     WHERE org_id = %(org)s AND rum_app_id IS NOT NULL AND last_seen >= %(lo)s AND first_seen <= %(hi)s
     GROUP BY {cols} ORDER BY users DESC, bots DESC LIMIT 200
"""
_BY = (("by_app", "t.app", "t.app AS app"), ("by_proxy", "t.proxy", "t.proxy AS proxy"),
       ("by_server", "t.server", "t.server AS server, string_agg(DISTINCT nullif(t.backend, ''), ', ') AS backend"))


@router.get("/user-sessions/active")
async def active(at: int | None = None, window: int = S.ACTIVE_WINDOW_S, p: Principal = Depends(viewer)):
    """Utilisateurs actifs à l'instant `at` (maintenant par défaut) : sessions vues dans les `window`
    secondes qui précèdent, par application, proxy, backend, serveur et plateforme. Robots à part."""
    window = _window(window)
    t = at if at is not None else now_ms()
    params = {"org": p.org_id, "lo": ms_to_dt(t - window * 1000), "hi": ms_to_dt(t)}
    out = {"at": t, "window_s": window}
    async with rt().db.reader() as conn:
        for name, cols, sel in _BY:
            rows = await fetch_all(conn, _ACTIVE_HTTP.format(cols=cols, sel=sel), params)
            col = cols.split(".")[1]
            out[name] = [r for r in rows if r[col] or (name == "by_server" and r.get("backend"))]
        out["by_rum_app"] = await fetch_all(conn, """
            SELECT u.rum_app_id, a.name AS app, count(*) FILTER (WHERE NOT u.is_bot) AS users, 0 AS one_hit,
                   count(*) FILTER (WHERE u.is_bot) AS bots
              FROM hypha.user_sessions u JOIN hypha.rum_apps a ON a.id = u.rum_app_id AND a.org_id = u.org_id
             WHERE u.org_id = %(org)s AND u.last_seen >= %(lo)s AND u.first_seen <= %(hi)s
             GROUP BY u.rum_app_id, a.name ORDER BY users DESC, bots DESC LIMIT 200
        """, params)
        out["by_platform"] = await fetch_all(conn, _ACTIVE_RUM.format(cols="platform"), params)
        total = await fetch_one(conn, """
            SELECT count(*) FILTER (WHERE NOT y.is_bot AND NOT """ + _ONE_HIT + """) AS users,
                   count(*) FILTER (WHERE NOT y.is_bot AND """ + _ONE_HIT + """) AS one_hit,
                   count(*) FILTER (WHERE y.is_bot) AS bots
              FROM (SELECT session_key, bool_and(is_bot) AS is_bot FROM (
                      SELECT session_key, is_bot FROM hypha.user_session_targets
                       WHERE org_id = %(org)s AND last_seen >= %(lo)s AND first_seen <= %(hi)s
                      UNION ALL
                      SELECT session_key, is_bot FROM hypha.user_sessions
                       WHERE org_id = %(org)s AND rum_app_id IS NOT NULL AND last_seen >= %(lo)s
                         AND first_seen <= %(hi)s) x GROUP BY session_key) y
              JOIN hypha.user_sessions u ON u.org_id = %(org)s AND u.session_key = y.session_key
        """, params)
    for name in ("users", "one_hit", "bots"):
        out[name] = total[name] if total else 0
    return ok(out)


@router.get("/user-sessions/active/series")
async def active_series(from_: int | None = Query(None, alias="from"), to: int | None = None,
                        points: int = 60, window: int = S.ACTIVE_WINDOW_S, p: Principal = Depends(viewer)):
    """Utilisateurs actifs au fil du temps (`points` instants régulièrement espacés)."""
    start, end = time_range(from_, to)
    window = _window(window)
    points = max(2, min(points, 240))
    step = (end - start) // (points - 1)
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, """
            WITH g AS (SELECT to_timestamp((%(start)s + i * %(step)s) / 1000.0) AS t
                         FROM generate_series(0, %(n)s - 1) i),
                 s AS (SELECT t.session_key, t.first_seen, t.last_seen, t.is_bot, """ + _ONE_HIT + """ AS one
                         FROM hypha.user_session_targets t
                         JOIN hypha.user_sessions u ON u.org_id = t.org_id AND u.session_key = t.session_key
                        WHERE t.org_id = %(org)s AND t.last_seen >= %(lo)s AND t.first_seen <= %(hi)s
                       UNION ALL
                       SELECT session_key, first_seen, last_seen, is_bot, false FROM hypha.user_sessions
                        WHERE org_id = %(org)s AND rum_app_id IS NOT NULL AND last_seen >= %(lo)s
                          AND first_seen <= %(hi)s)
            SELECT (extract(epoch FROM g.t) * 1000)::bigint AS ts,
                   count(DISTINCT s.session_key) FILTER (WHERE NOT s.is_bot AND NOT s.one) AS users,
                   count(DISTINCT s.session_key) FILTER (WHERE NOT s.is_bot AND s.one) AS one_hit,
                   count(DISTINCT s.session_key) FILTER (WHERE s.is_bot) AS bots
              FROM g LEFT JOIN s ON s.last_seen >= g.t - make_interval(secs => %(w)s) AND s.first_seen <= g.t
             GROUP BY g.t ORDER BY g.t
        """, {"start": start, "step": step, "n": points, "org": p.org_id, "w": window,
              "lo": ms_to_dt(start - window * 1000), "hi": ms_to_dt(end)})
    return ok({"window_s": window, "points": rows})


def _filters(q: str | None, app: str | None, user: str | None, errors: bool, bots: bool, platform: str | None,
             server: str | None) -> tuple[list[str], dict]:
    where, params = [], {}
    if not bots:
        where.append("NOT u.is_bot")
    if errors:
        where.append("(u.errors > 0 OR u.http_errors > 0)")
    if app:
        where.append("u.app = %(app)s")
        params["app"] = app
    if user:
        where.append("u.user_id = %(user)s")
        params["user"] = user
    if platform:
        where.append("u.platform = %(platform)s")
        params["platform"] = platform
    if server:
        where.append("EXISTS (SELECT 1 FROM hypha.user_session_targets t WHERE t.org_id = u.org_id "
                     "AND t.session_key = u.session_key AND (t.server = %(server)s OR t.proxy = %(server)s "
                     "OR t.backend = %(server)s))")
        params["server"] = server
    if q:
        q = q.strip()[:200]
        params["q"] = q
        if _IP.match(q) and (q.count(".") == 3 or ":" in q):
            where.append("u.client_ip = %(q)s")
        else:
            params["qlike"] = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            where.append("(u.session_key = %(q)s OR u.user_id ILIKE %(qlike)s OR u.app ILIKE %(qlike)s "
                         "OR u.last_url ILIKE %(qlike)s)")
    return where, params


@router.get("/user-sessions")
async def list_sessions(from_: int | None = Query(None, alias="from"), to: int | None = None,
                        q: str | None = None, app: str | None = None, user: str | None = None,
                        platform: str | None = None, server: str | None = None, errors: bool = False,
                        bots: bool = False, limit: int = 100, p: Principal = Depends(viewer)):
    start, end = time_range(from_, to)
    limit = max(1, min(limit, 500))
    where, params = _filters(q, app, user, errors, bots, platform, server)
    params.update({"org": p.org_id, "lo": ms_to_dt(start), "hi": ms_to_dt(end), "limit": limit})
    sql = (f"SELECT {SESSION_FIELDS} FROM hypha.user_sessions u WHERE u.org_id = %(org)s "
           f"AND u.last_seen >= %(lo)s AND u.first_seen <= %(hi)s"
           + "".join(" AND " + w for w in where) + " ORDER BY u.last_seen DESC LIMIT %(limit)s")
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, sql, params)
    return ok(rows)


class CookieLookup(BaseModel):
    cookie: str = Field(min_length=1, max_length=8192)


@router.post("/user-sessions/lookup")
async def lookup(body: CookieLookup, p: Principal = Depends(viewer)):
    """Sessions d'une valeur de cookie collée par l'utilisateur. La valeur arrive dans le corps (jamais
    dans l'adresse, qui finit dans les journaux d'accès), sert à calculer l'empreinte, et n'est ni
    gardée ni journalisée. Un identifiant RUM (`hypha_sid`) est cherché tel quel."""
    raw = body.cookie.strip().split(";", 1)[0].strip()
    # « nom=valeur » collé tel qu'affiché par le navigateur, ou valeur seule qui peut contenir « = »
    # (remplissage base64) : les deux lectures sont cherchées.
    values = [raw]
    if "=" in raw[:80] and not raw.startswith("="):
        values.append(raw.split("=", 1)[1].strip())
    async with rt().db.writer() as conn:
        secret = await S.org_secret(conn, rt(), p.org_id)
    fps = [S.fingerprint(secret, v) for v in values if v]
    sids = [x for x in (S.clean_sid(v) for v in values) if x] or ["-"]
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, f"""
            SELECT {SESSION_FIELDS} FROM hypha.user_sessions u
             WHERE u.org_id = %(org)s AND (u.cookie_fp = ANY(%(fp)s) OR u.session_key = ANY(%(k)s)
                                           OR u.session_key = ANY(%(sid)s))
             ORDER BY u.last_seen DESC LIMIT 100
        """, {"org": p.org_id, "fp": fps, "k": ["k:" + f for f in fps], "sid": sids})
    fp = fps[-1]
    return ok({"fingerprint": fp, "sessions": rows})


def _ms(dt) -> int:
    return int(dt.timestamp() * 1000)


async def _merged_keys(conn, org_id: int, key: str) -> list[str]:
    """Clés des sessions rattachées à une session RUM (cookie d'application, visiteur du même navigateur) :
    leurs lignes de journal gardent l'ancienne clé dans `session.id` (un journal ne se réécrit pas). Une
    clé qui est encore une session à part n'a pas été rattachée et reste hors de la chronologie."""
    row = await fetch_one(conn, "SELECT u.cookie_fp, u.client_ip, u.user_agent, s.secret FROM hypha.user_sessions u "
                                "LEFT JOIN hypha.session_secrets s ON s.org_id = u.org_id "
                                "WHERE u.org_id = %s AND u.session_key = %s", (org_id, key))
    if row is None:
        return []
    cands = {"k:" + row["cookie_fp"]} if row["cookie_fp"] else set()
    if row["secret"] and row["client_ip"] and row["user_agent"]:
        secret = bytes(row["secret"])
        cands |= {S.visitor_key(secret, row["client_ip"], row["user_agent"][:S.UA_CUT]),
                  S.visitor_key(secret, row["client_ip"], row["user_agent"])}
    if not cands:
        return []
    alive = await fetch_all(conn, "SELECT session_key FROM hypha.user_sessions WHERE org_id = %s "
                                  "AND session_key = ANY(%s)", (org_id, sorted(cands)))
    return sorted(cands - {r["session_key"] for r in alive})


@router.get("/user-sessions/{key}")
async def session_detail(key: str, p: Principal = Depends(viewer)):
    """Une session : résumé, cibles, et chronologie fusionnée (événements RUM et requêtes HTTP), avec
    les traces APM rattachées aux appels du navigateur."""
    if len(key) > 120:
        raise not_found("session introuvable")
    async with rt().db.reader() as conn:
        s = await fetch_one(conn, f"SELECT {SESSION_FIELDS} FROM hypha.user_sessions u "
                                  f"WHERE u.org_id = %s AND u.session_key = %s", (p.org_id, key))
        if s is None:
            raise not_found("session introuvable")
        lo, hi = ms_to_dt(_ms(s["first_seen"]) - 60_000), ms_to_dt(_ms(s["last_seen"]) + 60_000)
        targets = await fetch_all(conn, """
            SELECT app, proxy, backend, server, first_seen, last_seen, requests, errors
              FROM hypha.user_session_targets WHERE org_id = %s AND session_key = %s
             ORDER BY requests DESC LIMIT 200
        """, (p.org_id, key))
        rum = []
        if s["rum_app_id"] is not None or s["kind"] == "rum":
            rum = await fetch_all(conn, """
                SELECT ts, event_type AS type, view_url AS url, name, duration_ms, attributes, app_id
                  FROM hypha.rum_events
                 WHERE org_id = %s AND session_id = %s AND ts >= %s AND ts <= %s
                 ORDER BY ts LIMIT %s
            """, (p.org_id, key, lo, hi, MAX_TIMELINE))
        keys = [key] + (await _merged_keys(conn, p.org_id, key) if s["kind"] == "rum" else [])
        http = await fetch_all(conn, """
            SELECT ts, hostname, status, message, attributes, trace_id
              FROM hypha.logs
             WHERE org_id = %s AND ts >= %s AND ts <= %s AND (""" + " OR ".join(["attributes @> %s::jsonb"] * len(keys)) + """)
             ORDER BY ts LIMIT %s
        """, (p.org_id, lo, hi, *[json.dumps({"session": {"id": k}}) for k in keys], MAX_TIMELINE))
    timeline = []
    traces = []
    for e in rum:
        a = e["attributes"] or {}
        tid = a.get("trace_id") if isinstance(a, dict) else None
        if tid and tid not in traces:
            traces.append(tid)
        timeline.append({"ts": _ms(e["ts"]), "source": "rum", "type": e["type"], "url": e["url"], "name": e["name"],
                         "duration_ms": e["duration_ms"], "status": a.get("status") if isinstance(a, dict) else None,
                         "trace_id": tid, "attributes": a})
    for r in http:
        a = r["attributes"] or {}
        h = a.get("http") or {}
        hp = a.get("haproxy") or {}
        timeline.append({"ts": _ms(r["ts"]), "source": "http", "type": "request",
                         "url": (h.get("host") or "") + (h.get("url_path") or ""), "name": h.get("method"),
                         "status": h.get("status_code"), "duration_ms": a.get("duration"),
                         "proxy": r["hostname"], "backend": hp.get("backend"), "server": hp.get("server"),
                         "level": r["status"], "trace_id": r["trace_id"]})
        if r["trace_id"] and r["trace_id"] not in traces:
            traces.append(r["trace_id"])
    timeline.sort(key=lambda e: e["ts"])
    return ok({"session": s, "targets": targets, "timeline": timeline, "traces": traces[:200],
               "truncated": len(rum) >= MAX_TIMELINE or len(http) >= MAX_TIMELINE})


@router.get("/user-sessions-config")
async def proxy_config(request: Request, p: Principal = Depends(admin)):
    """Secret de l'espace (base64) et extraits de configuration des proxies : HAProxy calcule
    l'empreinte du cookie de session ; nginx et Apache journalisent le cookie `hypha_sid` du RUM."""
    async with rt().db.writer() as conn:
        secret = await S.org_secret(conn, rt(), p.org_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="read", object_type="session_secret",
                           object_id=p.org_id, summary="secret des empreintes de session lu (réglage des proxies)",
                           request=request)
    return ok({"secret_b64": S.secret_b64(secret), "cookie": "hypha_sid"})
