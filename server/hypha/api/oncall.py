"""Agent d'astreinte (contrat § 55), côté interface : mode de l'espace, accords, bilan, enquêtes, relecture."""
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Body, Depends, Query, Request

from .. import audit
from ..auth.principal import Principal, admin_session, member, viewer
from ..db import fetch_all, fetch_one
from ..errors import ApiError, bad_request, not_found
from ..oncall import gestures as G
from ..oncall.loop import LANGS
from ..runtime import rt
from .common import ok

router = APIRouter()

MODES = ("off", "observe", "act")
REVIEWS = ("right", "wrong")
# `state` : état présent de l'alerte, lu au moniteur. Le verdict de l'agent ne le change jamais.
FIELDS = """r.id, r.monitor_id, m.name AS monitor, r.group_key, r.groups, r.host_id, r.hostname, r.alert_ts, r.mode, r.status,
            r.cause, r.evidence, r.gesture, r.target, r.detail, r.confidence, r.missing, r.error, r.model, r.tokens,
            r.started_at, r.finished_at, r.review, r.review_note, r.reviewed_at, u.email AS reviewed_by_email,
            s.state, r.action_id, r.grant_id, r.held, r.outcome, r.outcome_at,
            act.status AS action_status"""
FROM = """FROM oncall_runs r JOIN monitors m ON m.id = r.monitor_id AND m.org_id = r.org_id
          LEFT JOIN users u ON u.id = r.reviewed_by
          LEFT JOIN monitor_states s ON s.monitor_id = r.monitor_id AND s.group_key = r.group_key
          LEFT JOIN agent_actions act ON act.id = r.action_id AND act.org_id = r.org_id"""


async def _settings(conn, org_id: int) -> dict:
    row = await fetch_one(conn, "SELECT mode, lang, updated_at, breaker_at, hold_minutes FROM oncall_settings "
                               "WHERE org_id = %s", (org_id,))
    return row or {"mode": "off", "lang": "fr", "updated_at": None, "breaker_at": None, "hold_minutes": 20}


@router.get("/oncall")
async def overview(days: int = Query(7, ge=1, le=90), p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        cfg = await _settings(conn, p.org_id)
        counts = await fetch_one(conn, """
            SELECT count(*) AS runs, count(*) FILTER (WHERE status IN ('queued', 'running')) AS open,
                   count(*) FILTER (WHERE status = 'failed') AS failed,
                   count(*) FILTER (WHERE status = 'done' AND gesture = 'aucun') AS nothing,
                   count(*) FILTER (WHERE status = 'done' AND gesture = 'transmettre') AS handed,
                   count(*) FILTER (WHERE status = 'done' AND gesture NOT IN ('aucun', 'transmettre')) AS gestures,
                   count(*) FILTER (WHERE action_id IS NOT NULL) AS acted,
                   count(*) FILTER (WHERE outcome IN ('unsolved', 'refused', 'failed', 'back')) AS bad,
                   count(*) FILTER (WHERE review = 'right') AS right, count(*) FILTER (WHERE review = 'wrong') AS wrong
              FROM oncall_runs WHERE org_id = %s AND alert_ts > now() - make_interval(days => %s)
        """, (p.org_id, days))
    s = rt().settings
    available = s.oncall_open(p.org_id)
    return ok({**cfg, "available": available, "model": s.oncall_llm_model if available else None,
               "days": days, "counts": counts or {}})


@router.put("/oncall")
async def set_mode(request: Request, data: dict = Body(...), p: Principal = Depends(admin_session)):
    mode, lang = data.get("mode"), data.get("lang")
    if mode not in MODES:
        raise bad_request(f"mode attendu : {'|'.join(MODES)}")
    if lang is not None and lang not in LANGS:
        raise bad_request("langue inconnue")
    hold = data.get("hold_minutes")
    if hold is not None and (isinstance(hold, bool) or not isinstance(hold, int) or not 0 <= hold <= 60):
        raise bad_request("hold_minutes : 0 à 60")
    if mode != "off" and not rt().settings.oncall_open(p.org_id):
        raise ApiError(503, "llm_unavailable", "agent d'astreinte sans modèle, ou espace non admis, sur ce serveur "
                                               "(HYPHA_ONCALL_LLM_URL, HYPHA_ONCALL_ORGS)")
    async with rt().db.writer() as conn:
        before = await _settings(conn, p.org_id)
        lang, hold = lang or before["lang"], before["hold_minutes"] if hold is None else hold
        await conn.execute("""
            INSERT INTO oncall_settings (org_id, mode, lang, hold_minutes, updated_by) VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (org_id) DO UPDATE SET mode = EXCLUDED.mode, lang = EXCLUDED.lang, hold_minutes = EXCLUDED.hold_minutes,
                   updated_by = EXCLUDED.updated_by, updated_at = now()
        """, (p.org_id, mode, lang, hold, p.user_id))
        if mode != "act":
            await G.withdraw(conn, p.org_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="oncall_settings",
                           object_id=p.org_id, summary=f"agent d'astreinte : {before['mode']} → {mode}",
                           before={k: before[k] for k in ("mode", "lang", "hold_minutes")},
                           after={"mode": mode, "lang": lang, "hold_minutes": hold},
                           request=request)
        return ok(await _settings(conn, p.org_id))


# ── Accords permanents ─────────────────────────────────────────────────────────

GRANTS = """
    SELECT g.id, g.gesture, g.hosts, g.excluded_hosts, g.units, g.from_hour, g.to_hour, g.tz, g.max_per_day, g.expires_at,
           g.created_at, g.revoked_at, cu.email AS created_by_email, ru.email AS revoked_by_email,
           (SELECT count(*) FROM agent_actions a WHERE a.org_id = g.org_id AND a.grant_id = g.id) AS used,
           (SELECT count(*) FROM agent_actions a WHERE a.org_id = g.org_id AND a.grant_id = g.id
                AND a.created_at > now() - interval '24 hours') AS used_today,
           EXISTS (SELECT 1 FROM memberships m WHERE m.org_id = g.org_id AND m.user_id = g.created_by
                      AND m.role IN ('owner', 'admin')) AS author_ok
      FROM oncall_grants g LEFT JOIN users cu ON cu.id = g.created_by LEFT JOIN users ru ON ru.id = g.revoked_by
     WHERE g.org_id = %s ORDER BY (g.revoked_at IS NULL AND g.expires_at > now()) DESC, g.id DESC LIMIT 100
"""
AGENT_HOSTS = """
    SELECT h.hostname, h.os, a.capabilities FROM hosts h JOIN agents a ON a.id = h.agent_id AND a.org_id = h.org_id
     WHERE h.org_id = %s AND h.kind = 'agent' ORDER BY h.hostname
"""
UNIT_PATTERN = re.compile(r"^[A-Za-z0-9@._:*?\\-]{1,200}$")


async def _grants(conn, org_id: int) -> dict:
    now = datetime.now(timezone.utc)
    hosts = await fetch_all(conn, AGENT_HOSTS, (org_id,))
    able = {k: sorted({h["hostname"] for h in hosts if G.ready(h, k)}) for k in G.KIND.values()}
    grants = await fetch_all(conn, GRANTS, (org_id,))
    for g in grants:
        # Auteur sorti des administrateurs : l'accord ne vaut plus (même règle que gestures.act).
        g["active"] = g["revoked_at"] is None and g["expires_at"] > now and g["author_ok"]
        g["covered"] = sum(G.covers(g, g["gesture"], h, None, now) for h in able[g["gesture"]])
    return {"grants": grants, "ready": able, "machines": len({h["hostname"] for h in hosts})}


@router.get("/oncall/grants")
async def list_grants(p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        return ok(await _grants(conn, p.org_id))


def _names(data: dict, key: str, limit: int = 200) -> list[str]:
    v = data.get(key) or []
    if not isinstance(v, list) or len(v) > limit or not all(isinstance(x, str) and 0 < len(x.strip()) <= 255 for x in v):
        raise bad_request(f"{key} : liste de noms ({limit} au plus)")
    return sorted({x.strip() for x in v})


def _int(data: dict, key: str, low: int, high: int) -> int:
    v = data.get(key)
    if isinstance(v, bool) or not isinstance(v, int) or not low <= v <= high:
        raise bad_request(f"{key} : entier de {low} à {high}")
    return v


@router.post("/oncall/grants")
async def create_grant(request: Request, data: dict = Body(...), p: Principal = Depends(admin_session)):
    """Accord donné d'avance. Il vaut tant qu'il n'est ni échu ni révoqué, et que son auteur reste administrateur."""
    gesture = data.get("gesture")
    if gesture not in G.KIND.values():
        raise bad_request(f"gesture attendu : {'|'.join(G.KIND.values())}")
    hosts, excluded, units = _names(data, "hosts"), _names(data, "excluded_hosts"), _names(data, "units", 50)
    if not all(UNIT_PATTERN.match(u) for u in units):
        raise bad_request("units : noms ou motifs d'unités (nginx.service, php*)")
    max_per_day, days = _int(data, "max_per_day", 1, 50), _int(data, "days", 1, 365)
    from_hour = to_hour = None
    if data.get("from_hour") is not None or data.get("to_hour") is not None:
        from_hour, to_hour = _int(data, "from_hour", 0, 23), _int(data, "to_hour", 0, 23)
    tz = data.get("tz") or "UTC"
    try:
        ZoneInfo(tz)
    except Exception:
        raise bad_request("tz : fuseau horaire inconnu")
    async with rt().db.writer() as conn:
        known = {r["hostname"].lower() for r in
                 await fetch_all(conn, "SELECT hostname FROM hosts WHERE org_id = %s", (p.org_id,))}
        unknown = [h for h in hosts + excluded if h.lower() not in known]
        if unknown:
            raise bad_request(f"machines inconnues : {', '.join(unknown[:10])}", "unknown_hosts")
        row = await fetch_one(conn, """
            INSERT INTO oncall_grants (org_id, gesture, hosts, excluded_hosts, units, from_hour, to_hour, tz, max_per_day,
                                       expires_at, created_by)
            VALUES (%s, %s, %s::text[], %s::text[], %s::text[], %s, %s, %s, %s, %s, %s) RETURNING id
        """, (p.org_id, gesture, hosts, excluded, units, from_hour, to_hour, tz, max_per_day,
              datetime.now(timezone.utc) + timedelta(days=days), p.user_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="create", object_type="oncall_grant",
                           object_id=row["id"], summary=f"accord permanent {row['id']} : {gesture}",
                           after={"gesture": gesture, "hosts": hosts, "excluded_hosts": excluded, "units": units,
                                  "from_hour": from_hour, "to_hour": to_hour, "tz": tz, "max_per_day": max_per_day,
                                  "days": days}, request=request)
        return ok(await _grants(conn, p.org_id), 201)


@router.delete("/oncall/grants/{grant_id}")
async def revoke_grant(grant_id: int, request: Request, p: Principal = Depends(admin_session)):
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, "UPDATE oncall_grants SET revoked_at = now(), revoked_by = %s WHERE org_id = %s "
                                    "AND id = %s AND revoked_at IS NULL RETURNING id, gesture",
                              (p.user_id, p.org_id, grant_id))
        if row is None:
            raise not_found("accord introuvable ou déjà révoqué")
        n = await G.withdraw(conn, p.org_id, grant_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="revoke", object_type="oncall_grant",
                           object_id=grant_id, summary=f"accord permanent {grant_id} révoqué",
                           after={"gestes_annules": n}, request=request)
        return ok(await _grants(conn, p.org_id))


@router.post("/oncall/rearm")
async def rearm(request: Request, p: Principal = Depends(admin_session)):
    """Remet les gestes en route après le coupe-circuit."""
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, "UPDATE oncall_settings SET breaker_at = NULL, armed_at = now(), updated_by = %s, "
                                    "updated_at = now() WHERE org_id = %s AND breaker_at IS NOT NULL RETURNING org_id",
                              (p.user_id, p.org_id))
        if row:
            await audit.record(conn, org_id=p.org_id, principal=p, action="start", object_type="oncall_settings",
                               object_id=p.org_id, summary="agent d'astreinte : gestes remis en route", request=request)
        return ok(await _settings(conn, p.org_id))


@router.get("/oncall/runs")
async def list_runs(monitor_id: int | None = None, days: int = Query(30, ge=1, le=90),
                    limit: int = Query(100, ge=1, le=500), p: Principal = Depends(viewer)):
    where, params = "r.org_id = %s AND r.alert_ts > now() - make_interval(days => %s)", [p.org_id, days]
    if monitor_id is not None:
        where += " AND r.monitor_id = %s"
        params.append(monitor_id)
    async with rt().db.reader() as conn:
        return ok(await fetch_all(conn, f"SELECT {FIELDS} {FROM} WHERE {where} ORDER BY r.alert_ts DESC, r.id DESC "
                                        "LIMIT %s", params + [limit]))


async def _load(conn, org_id: int, run_id: int) -> dict:
    row = await fetch_one(conn, f"SELECT {FIELDS} {FROM} WHERE r.org_id = %s AND r.id = %s", (org_id, run_id))
    if row is None:
        raise not_found("enquête introuvable")
    return row


@router.get("/oncall/runs/{run_id}")
async def get_run(run_id: int, p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        run = await _load(conn, p.org_id, run_id)
        steps = await fetch_all(conn, "SELECT n, ts, note, tool, args, result FROM oncall_steps WHERE run_id = %s "
                                      "ORDER BY n", (run_id,))
        action = await fetch_one(conn, "SELECT a.id, a.kind, a.params, a.status, a.exit_code, a.output, a.sent_at, "
                                       "a.finished_at, u.email AS granted_by_email FROM agent_actions a "
                                       "LEFT JOIN users u ON u.id = a.approved_by WHERE a.org_id = %s AND a.id = %s",
                                 (p.org_id, run["action_id"])) if run["action_id"] else None
    return ok({**run, "steps": steps, "action": action})


@router.post("/oncall/runs/{run_id}/review")
async def review(run_id: int, request: Request, data: dict = Body(...), p: Principal = Depends(member)):
    verdict, note = data.get("review"), data.get("note") or ""
    if verdict not in REVIEWS:
        raise bad_request(f"review attendu : {'|'.join(REVIEWS)}")
    if not isinstance(note, str) or len(note) > 2000:
        raise bad_request("note : chaîne de 2 000 caractères au plus")
    async with rt().db.writer() as conn:
        run = await _load(conn, p.org_id, run_id)
        if run["status"] != "done":
            raise ApiError(409, "not_done", "enquête pas terminée : rien à relire")
        await conn.execute("UPDATE oncall_runs SET review = %s, review_note = %s, reviewed_by = %s, reviewed_at = now() "
                           "WHERE org_id = %s AND id = %s", (verdict, note, p.user_id, p.org_id, run_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="review", object_type="oncall_run",
                           object_id=run_id, summary=f"enquête {run_id} jugée {'juste' if verdict == 'right' else 'fausse'}",
                           before={"review": run["review"]}, after={"review": verdict, "note": note}, request=request)
        return ok(await _load(conn, p.org_id, run_id))
