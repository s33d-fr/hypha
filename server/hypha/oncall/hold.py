"""Retenue des notifications (contrat § 55) : une alerte qu'un accord permet à l'agent de traiter ne prévient
personne tant qu'il y travaille. Elle prévient dès que l'agent rend la main, échoue, ou au bout du délai réglé.

Le worker des alertes décide seul de retenir et de relâcher : l'agent arrêté ou le modèle muet ne font perdre
aucune notification. Tout doute, toute erreur ici = la notification part."""
import logging
from datetime import datetime, timedelta

from ..db import fetch_all, fetch_one
from ..monitors import evaluate as ev
from . import gestures

log = logging.getLogger("hypha.oncall")

LOCK_ID = 7268006                   # verrou tenu par l'agent actif (service.py)

READY = """
    SELECT org_id, hold_minutes FROM oncall_settings
     WHERE mode = 'act' AND breaker_at IS NULL AND hold_minutes > 0
       AND EXISTS (SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND classid = 0 AND objid = %s AND granted)
"""
RUN = """
    SELECT r.status, r.group_key, r.action_id, r.outcome, cardinality(r.groups) AS n, a.status AS action_status
      FROM oncall_runs r LEFT JOIN agent_actions a ON a.id = r.action_id
     WHERE r.org_id = %s AND r.monitor_id = %s AND %s = ANY(r.groups) AND r.alert_ts > %s
     ORDER BY r.id DESC LIMIT 1
"""
# L'agent n'agit pas quand plusieurs groupes d'un moniteur tombent ensemble (gestures.act, « several »).
CROWD = """
    SELECT 1 AS x WHERE EXISTS (SELECT 1 FROM oncall_runs WHERE org_id = %s AND monitor_id = %s AND alert_ts > %s)
        OR EXISTS (SELECT 1 FROM alert_events WHERE org_id = %s AND monitor_id = %s AND ts > %s AND to_state = 'ALERT'
                      AND suppressed IS NULL AND group_key <> %s)
"""
JOIN = timedelta(minutes=31)        # une alerte rejoint l'enquête de son moniteur pendant 30 min (service.py)


def _alive(conn) -> None:
    """Dans un `except` : base perdue, l'évaluation entière est à refaire ; sinon l'erreur reste ici."""
    if getattr(conn, "closed", False) or getattr(conn, "broken", False):
        raise


async def orgs(conn) -> dict[int, int]:
    """Espaces où une alerte peut attendre l'agent : espace → délai en minutes. Un seul relevé par tour."""
    try:
        async with conn.transaction():
            return {r["org_id"]: r["hold_minutes"] for r in await fetch_all(conn, READY, (LOCK_ID,))}
    except Exception:
        _alive(conn)
        log.exception("retenue des notifications indisponible : tout est notifié")
        return {}


async def _can_wait(conn, settings, m: dict, group: str, now: datetime) -> bool:
    """Un accord laisse-t-il l'agent agir sur cette alerte, seule de son moniteur depuis 30 min ?"""
    try:
        async with conn.transaction():
            who, since = (m["org_id"], m["id"]), now - JOIN
            if await fetch_one(conn, CROWD, (*who, since, *who, since, group)) is not None:
                return False
            return await gestures.possible(conn, settings, m["org_id"], group, now)
    except Exception:
        _alive(conn)
        log.exception("moniteur %s, %s : accord illisible, notification envoyée", m["id"], group)
        return False


async def _given_up(conn, m: dict, group: str, since: datetime) -> bool:
    """L'agent a fini ou finira sans geste, son geste a raté, ou l'enquête portait sur une autre machine."""
    try:
        async with conn.transaction():
            r = await fetch_one(conn, RUN, (m["org_id"], m["id"], group, since - JOIN))
    except Exception:
        _alive(conn)
        log.exception("moniteur %s, %s : enquête illisible, notification envoyée", m["id"], group)
        return True
    if r is None:
        return False
    if r["status"] in ("queued", "running"):
        return r["n"] > 1
    return (r["status"] == "failed" or r["action_id"] is None or r["group_key"] != group
            or r["outcome"] in gestures.BAD or r["action_status"] in ("refused_by_agent", "failed", "expired"))


async def retain(conn, settings, m: dict, prev: dict, p: ev.Plan, now: datetime, minutes: int,
                 suppress: dict[str, str] | None = None) -> dict[str, datetime | None]:
    """Corrige le plan d'un moniteur : retient une alerte qui s'ouvre, relâche celles qui ont assez attendu.
    Rend les retenues à écrire (groupe → échéance, ou None : plus rien de retenu)."""
    if not minutes and all(old.held_until is None for old in prev.values()):
        return {}
    try:
        return await _retain(conn, settings, m, prev, p, now, minutes, suppress or {})
    except Exception:
        _alive(conn)
        log.exception("moniteur %s : retenue en erreur, tout est relâché", m["id"])
        return await _retain(None, settings, m, prev, p, now, 0, suppress or {})


async def _retain(conn, settings, m, prev, p, now, minutes, suppress) -> dict[str, datetime | None]:
    """Une retenue finit toujours par une notification ou par un retour à OK. Le plan n'est touché qu'à la fin."""
    out: dict[str, datetime | None] = {}
    quiet: set[str] = set()             # groupes dont last_notified ne doit pas avancer
    notified: set[str] = set()
    held = {g: old.held_until for g, old in prev.items() if old.held_until is not None}
    upserts = {u[0]: u for u in p.upserts}
    noticed = {n[0] for n in p.notices}
    transitions, notices, extra = list(p.transitions), list(p.notices), []
    alone = not held and sum(t[2] == ev.ALERT for t in transitions) == 1

    for i, (group, from_state, to_state, value, notify) in enumerate(transitions):
        if group in held:
            out[group] = None
            if to_state == ev.OK and notify:
                # Réglé avant que quelqu'un soit prévenu : pas de « rétabli » d'une alerte jamais annoncée.
                transitions[i] = (group, from_state, to_state, value, False)
                quiet.add(group)
        elif (minutes > 0 and alone and notify and to_state == ev.ALERT and from_state == ev.OK
              and m.get("priority") != 1 and group not in noticed and await _can_wait(conn, settings, m, group, now)):
            transitions[i] = (group, from_state, to_state, value, False)
            out[group] = now + timedelta(minutes=minutes)
            quiet.add(group)

    muted = bool(m["muted_until"] and m["muted_until"] > now)
    for group, until in held.items():
        if group in out:
            continue
        old, u = prev[group], upserts.get(group)
        # Sans mesure à ce tour, `plan` ne dit rien du groupe (machine muette, ou groupe oublié) : il part tel quel.
        state, value = (u[1], u[2]) if u else (old.state, old.value)
        reason = p.flags[group][2] if u else suppress.get(group)
        if state == ev.OK or reason or old.acked or group in noticed:
            out[group] = None               # réglé, en maintenance, pris en charge ou déjà notifié
        elif u is None or minutes <= 0 or now >= until or await _given_up(conn, m, group, u[3]):
            out[group] = None
            if not muted:
                notices.append((group, state, value, "released"))
                notified.add(group)
                if u is None and group not in p.deletes:
                    extra.append((group, old.state, old.value, old.since, old.last_eval, now))

    # Pendant l'attente (et au tour où elle finit), ni relance ni escalade : elles reprennent au tour suivant.
    waiting = {g for g, until in out.items() if until} | {g for g in held if g not in out} | notified
    flags = dict(p.flags)
    for e in p.escalations:
        if e[0] in waiting:
            f = flags[e[0]]
            flags[e[0]] = (f[0], prev[e[0]].escalation_step if e[0] in prev else 0, f[2], f[3])
    for u in extra:
        flags[u[0]] = (prev[u[0]].flapping, prev[u[0]].escalation_step, prev[u[0]].suppressed, False)
    before = {g: old.last_notified for g, old in prev.items()}
    p.upserts = [(*u[:5], now if u[0] in notified else before.get(u[0]) if u[0] in quiet | waiting else u[5])
                 for u in p.upserts] + extra
    p.transitions, p.notices, p.flags = transitions, notices, flags
    p.renotify = [r for r in p.renotify if r[0] not in waiting]
    p.escalations = [e for e in p.escalations if e[0] not in waiting]
    return out


async def write(conn, monitor_id: int, changes: dict[str, datetime | None]) -> None:
    for group, until in changes.items():
        await conn.execute("UPDATE monitor_states SET held_until = %s WHERE monitor_id = %s AND group_key = %s",
                           (until, monitor_id, group))
