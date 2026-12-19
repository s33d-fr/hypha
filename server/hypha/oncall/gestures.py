"""Gestes de l'agent d'astreinte (contrat § 55) : ils ne partent que sur un accord donné d'avance par un
administrateur. Le modèle choisit une famille de gestes ; il ne désigne jamais la cible (tirée du groupe de
l'alerte), et sa confiance n'ouvre aucun droit. L'agent de la machine revérifie l'état de l'unité."""
import fnmatch
import logging
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from .. import audit
from ..actions import propose as P
from ..actions import signing
from ..actions.service import host_agent
from ..db import fetch_all, fetch_one
from ..util import jdump, parse_group_key

log = logging.getLogger("hypha.oncall")

KIND = {"effacer_etat_echec": "reset_failed", "relancer_service": "restart_service"}
REPEAT = timedelta(hours=24)        # un même geste sur une même unité : une fois par jour
SETTLE = timedelta(minutes=10)      # délai avant de juger une relance
BACK = timedelta(hours=24)          # la même alerte revenue dans ce délai : le geste n'a rien réglé
BREAK_AFTER = 2                     # gestes ratés en 24 h avant l'arrêt des gestes
BAD = ("unsolved", "refused", "failed", "back")


def target(group_key: str, kind: str) -> str | None:
    """Unité visée, lue dans le groupe de l'alerte ; une minuterie en échec se vise elle-même."""
    g = parse_group_key(group_key or "")
    unit = g.get("unit") or (g.get("timer") if kind == "reset_failed" else None)
    if not unit or unit == "N/A" or unit != P.unit_name(unit):
        return None
    if unit.endswith(".service") or (kind == "reset_failed" and unit.endswith(".timer")):
        return unit
    return None


def named(text: str | None, unit: str) -> bool:
    """La cible écrite par le modèle nomme-t-elle cette unité ? Son texte peut empêcher, jamais désigner."""
    return unit.rsplit(".", 1)[0].lower() in (text or "").lower()


def in_hours(grant: dict, now: datetime) -> bool:
    a, b = grant["from_hour"], grant["to_hour"]
    if a is None or a == b:
        return True
    hour = now.astimezone(ZoneInfo(grant["tz"])).hour
    return a <= hour < b if a < b else hour >= a or hour < b


def covers(grant: dict, kind: str, hostname: str, unit: str | None, now: datetime) -> bool:
    """Accord valable pour ce geste, cette machine et cette unité (None : unité quelconque)."""
    if grant["gesture"] != kind or grant["revoked_at"] is not None or grant["expires_at"] <= now:
        return False
    host = hostname.lower()
    if host in (h.lower() for h in grant["excluded_hosts"]):
        return False
    if grant["hosts"] and host not in (h.lower() for h in grant["hosts"]):
        return False
    if unit is not None and grant["units"]:
        short = unit.rsplit(".", 1)[0]
        return any(fnmatch.fnmatchcase(unit, p) or fnmatch.fnmatchcase(short, p) for p in grant["units"])
    return True


def ready(host: dict, kind: str, unit: str | None = None) -> bool:
    """L'agent de la machine sait-il faire ce geste, avec ses propres vérifications (`actions.grants`) ?"""
    act_caps = (host.get("capabilities") or {}).get("actions") or {}
    if not act_caps.get("grants") or (host.get("os") or "").lower() != "linux":
        return False
    if unit is None:
        return bool(act_caps.get("enabled")) and kind in (act_caps.get("kinds") or [])
    return P.capable(host["capabilities"], kind, {"unit": unit})[0]


ADMIN = "SELECT 1 AS x FROM memberships WHERE org_id = %s AND user_id = %s AND role IN ('owner', 'admin')"


async def permit(conn, org: int, kind: str, host: dict, unit: str, now: datetime) -> tuple[dict | None, str | None]:
    """Accord qui laisse partir ce geste maintenant, ou le motif de son absence."""
    held, grant = "no_grant", None
    for g in await fetch_all(conn, "SELECT * FROM oncall_grants WHERE org_id = %s AND gesture = %s AND revoked_at IS NULL "
                                   "AND expires_at > now() ORDER BY id", (org, kind)):
        if not covers(g, kind, host["hostname"], unit, now):
            continue
        # L'accord vaut tant que son auteur est administrateur de l'espace.
        if g["created_by"] is None or await fetch_one(conn, ADMIN, (org, g["created_by"])) is None:
            continue
        if not in_hours(g, now):
            held = "hours"
            continue
        used = await fetch_one(conn, "SELECT count(*) AS n FROM agent_actions WHERE org_id = %s AND grant_id = %s "
                                     "AND created_at > now() - interval '24 hours'", (org, g["id"]))
        if used["n"] >= g["max_per_day"]:
            held = "quota"
            continue
        grant = g
        break
    if grant is None:
        return None, held
    if await fetch_one(conn, "SELECT id FROM agent_actions WHERE org_id = %s AND host_id = %s AND grant_id IS NOT NULL "
                             "AND kind = %s AND params ->> 'unit' = %s AND created_at > %s LIMIT 1",
                       (org, host["host_id"], kind, unit, now - REPEAT)):
        return grant, "repeat"
    return grant, None


def able(host: dict | None, kind: str, unit: str) -> bool:
    return (host is not None and host["agent_id"] is not None and host.get("kind") == "agent" and ready(host, kind, unit))


async def possible(conn, settings, org: int, group_key: str, now: datetime) -> bool:
    """Un geste pourrait-il régler cette alerte ? Mêmes règles que `act`, sans conclusion de l'agent. Une unité
    déjà traitée dans les 24 h est une rechute : aucun geste, même d'une autre famille, ne fait attendre."""
    name = parse_group_key(group_key or "").get("host")
    units = {k: target(group_key, k) for k in KIND.values()}
    if not name or not any(units.values()) or not signing.enabled(settings):
        return False
    host = await host_agent(conn, org, hostname=name)
    if host is None or await fetch_one(conn, "SELECT id FROM agent_actions WHERE org_id = %s AND host_id = %s AND grant_id "
                                             "IS NOT NULL AND params ->> 'unit' = ANY(%s::text[]) AND created_at > %s LIMIT 1",
                                       (org, host["host_id"], [u for u in units.values() if u], now - REPEAT)):
        return False
    for kind, unit in units.items():
        if unit and able(host, kind, unit) and (await permit(conn, org, kind, host, unit, now))[1] is None:
            return True
    return False


async def act(conn, settings, run: dict, verdict: dict) -> tuple[int | None, int | None, str | None]:
    """Fait partir le geste conclu, ou dit pourquoi il ne part pas. Même transaction que le verdict.
    Rend (action, accord, motif)."""
    kind = KIND.get(verdict["geste"])
    if kind is None:
        return None, None, None
    org = run["org_id"]
    # Ligne de réglage verrouillée : deux enquêtes finies ensemble ne dépassent pas un quota à deux.
    cfg = await fetch_one(conn, "SELECT mode, breaker_at FROM oncall_settings WHERE org_id = %s FOR UPDATE", (org,))
    if cfg is None or cfg["mode"] != "act":
        return None, None, "mode"
    groups = (await fetch_one(conn, "SELECT groups FROM oncall_runs WHERE id = %s", (run["id"],)))["groups"]
    if len(groups) != 1:
        return None, None, "several"
    unit = target(run["group_key"], kind)
    if unit is None:
        return None, None, "target"
    if not named(verdict["cible"], unit):
        return None, None, "mismatch"
    state = await fetch_one(conn, "SELECT state, suppressed, acked_at FROM monitor_states WHERE monitor_id = %s "
                                  "AND group_key = %s", (run["monitor_id"], run["group_key"]))
    if state is None or state["state"] != "ALERT" or state["suppressed"] is not None or state["acked_at"] is not None:
        return None, None, "closed"
    if cfg["breaker_at"] is not None:
        return None, None, "breaker"
    host = await host_agent(conn, org, host_id=run["host_id"]) if run["host_id"] else None
    if not able(host, kind, unit):
        return None, None, "agent"
    grant, held = await permit(conn, org, kind, host, unit, datetime.now(timezone.utc))
    if held is not None:
        return None, grant and grant["id"], held
    return await _send(conn, settings, run, verdict, host, kind, unit, grant)


async def _send(conn, settings, run: dict, verdict: dict, host: dict, kind: str, unit: str, grant: dict):
    org, params, who = run["org_id"], {"unit": unit}, grant["created_by"]
    if not signing.enabled(settings):
        return None, grant["id"], "unsigned"    # un geste sur accord ne part jamais sans signature
    row = await fetch_one(conn, """
        INSERT INTO agent_actions (org_id, host_id, agent_id, kind, params, reason, origin, proposed_by_ai, status,
                                   approved_by, approved_at, expires_at, grant_id)
        VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s::jsonb, true, 'approved', %s, now(), now() + interval '10 minutes', %s)
        RETURNING id, agent_id, host_id, kind, params, expires_at, approved_at, proposed_by
    """, (org, host["host_id"], host["agent_id"], kind, jdump(params), (verdict["cause"] or "")[:2000],
          jdump({"monitor_id": run["monitor_id"], "group": run["group_key"], "oncall_run": run["id"]}), who, grant["id"]))
    signed = await signing.sign_action(conn, org, settings, {**row, "approved_by": who, "grant_id": grant["id"]})
    await conn.execute("UPDATE agent_actions SET signed_payload = %s, signature = %s, signing_key_id = %s "
                       "WHERE org_id = %s AND id = %s", (*signed, org, row["id"]))
    await audit.record(conn, org_id=org, principal=None, action="approve", object_type="action", object_id=row["id"],
                       summary=f"{P.label(kind, params, host['hostname'], 'fr')} : parti sur l'accord {grant['id']}",
                       after={"kind": kind, "params": params, "accord": grant["id"], "accord_donne_par": who,
                              "enquete": run["id"], "cle_d_approbation": signed[2]})
    log.info("enquête %s : geste %s sur %s, unité %s, accord %s", run["id"], kind, host["hostname"], unit, grant["id"])
    return row["id"], grant["id"], None


async def withdraw(conn, org_id: int, grant_id: int | None = None) -> int:
    """Gestes sur accord pas encore pris par un agent : annulés (accord révoqué, mode quitté, coupe-circuit)."""
    rows = await fetch_all(conn, "UPDATE agent_actions SET status = 'expired', finished_at = now() WHERE org_id = %s "
                                 "AND status = 'approved' AND grant_id IS NOT NULL AND (%s::bigint IS NULL OR grant_id = %s) "
                                 "RETURNING id", (org_id, grant_id, grant_id))
    return len(rows)


FOLLOW = """
    SELECT r.id, r.org_id, r.monitor_id, r.group_key, r.outcome, a.kind, a.status, a.sent_at, a.finished_at, s.state,
           EXISTS (SELECT 1 FROM alert_events e WHERE e.org_id = r.org_id AND e.monitor_id = r.monitor_id
                      AND e.group_key = r.group_key AND e.to_state = 'ALERT' AND e.ts > a.finished_at) AS again
      FROM oncall_runs r JOIN agent_actions a ON a.id = r.action_id
      LEFT JOIN monitor_states s ON s.monitor_id = r.monitor_id AND s.group_key = r.group_key
     WHERE (r.outcome IS NULL OR r.outcome IN ('cleared', 'solved')) AND a.created_at > now() - interval '26 hours'
"""


def outcome(r: dict, now: datetime) -> str | None:
    """Résultat d'un geste. « cleared » dit seulement que l'échec est oublié : l'alerte se referme par effet
    du geste, ce n'est pas une preuve de réparation. Un geste retiré avant son départ n'a pas raté : None."""
    if r["outcome"] in ("cleared", "solved"):
        return "back" if r["again"] and now - r["finished_at"] < BACK else r["outcome"]
    if r["status"] == "refused_by_agent":
        return "refused"
    if r["status"] == "failed":
        return "failed"
    if r["status"] != "succeeded":
        return None
    if r["kind"] == "reset_failed":
        return "cleared"
    if now - r["finished_at"] < SETTLE:
        return None
    return "solved" if r["state"] == "OK" and not r["again"] else "unsolved"


async def follow(conn) -> None:
    """Suit les gestes partis, puis coupe ceux d'un espace où deux ont raté en 24 h."""
    now, touched = datetime.now(timezone.utc), set()
    for r in await fetch_all(conn, FOLLOW):
        result = outcome(r, now)
        if result is None or result == r["outcome"]:
            continue
        await conn.execute("UPDATE oncall_runs SET outcome = %s, outcome_at = now() WHERE id = %s", (result, r["id"]))
        log.info("enquête %s : geste %s, résultat %s", r["id"], r["kind"], result)
        if result in BAD:
            touched.add(r["org_id"])
    for org in touched:
        cut = await fetch_one(conn, """
            UPDATE oncall_settings o SET breaker_at = now()
             WHERE o.org_id = %s AND o.breaker_at IS NULL AND %s <= (
                   SELECT count(*) FROM oncall_runs r WHERE r.org_id = o.org_id AND r.outcome = ANY(%s::text[])
                      AND r.outcome_at > GREATEST(now() - interval '24 hours', COALESCE(o.armed_at, '-infinity')))
            RETURNING org_id
        """, (org, BREAK_AFTER, list(BAD)))
        if cut:
            await withdraw(conn, org)
            await audit.record(conn, org_id=org, principal=None, action="stop", object_type="oncall_settings", object_id=org,
                               summary=f"agent d'astreinte : gestes arrêtés, {BREAK_AFTER} ratés en 24 h")
            log.warning("espace %s : gestes arrêtés, %s ratés en 24 h", org, BREAK_AFTER)
