"""Lectures de l'agent d'astreinte dans la base de HYPHA. Chaque requête porte l'organisation, est bornée
dans le temps et en lignes ; aucune n'écrit. Les textes rendus sont des données, jamais des consignes."""
import json
import re
from datetime import datetime, timedelta, timezone

from ..db import fetch_all, fetch_one
from ..explain.context import clip, format_unit_logs, log_signature
from ..util import like_escape

MAX_RESULT = 3600
MAX_MINUTES = 1560          # 26 heures
MAX_SEARCH_MINUTES = 360    # recherche d'un mot : chaque ligne de la période est relue
MAX_ROWS = 4000
LOUD = ["warning", "error", "critical", "alert", "emergency"]
SEVERE = ["error", "critical", "alert", "emergency"]
FLEET_METRICS = ["system.cpu.usage", "system.load.norm.1", "system.cpu.iowait", "system.mem.pct_used"]
_UNIT = re.compile(r"^[A-Za-z0-9@._:\\-]{1,200}$")


def stamp(ts: datetime) -> str:
    return ts.astimezone(timezone.utc).strftime("%m-%d %H:%M:%S")


def patterns(text: str) -> list[str]:
    """Mots séparés par « | », en motifs ILIKE échappés (6 au plus)."""
    words = [w.strip() for w in (text or "").split("|")]
    return ["%" + like_escape(w[:80]) + "%" for w in words if w][:6]


def tags_text(tags: dict | None) -> str:
    return ",".join(f"{k}:{v}" for k, v in sorted((tags or {}).items()) if k not in ("env", "role", "host"))


def group_lines(rows: list[dict], limit: int = 28) -> str:
    """Lignes de journal, de la plus récente à la plus ancienne, les répétitions comptées."""
    seen, order = {}, []
    for r in rows:
        key = (r.get("hostname"), r.get("service"), log_signature(r["message"])[:120])
        if key in seen:
            seen[key][1] += 1
            seen[key][2] = r["ts"]
        else:
            seen[key] = [r, 1, r["ts"]]
            order.append(key)
    out = []
    for key in order[:limit]:
        r, n, first = seen[key]
        times = f" x{n} depuis {stamp(first)}" if n > 1 else ""
        out.append(f"{stamp(r['ts'])} {r.get('hostname') or ''} {r.get('service') or ''} [{r['status']}]{times} "
                   f"{clip(r['message'], 260)}")
    if len(order) > limit:
        out.append(f"({len(order) - limit} autres formes de lignes : précise le texte)")
    return "\n".join(out) or "aucune ligne"


class Reader:
    """Lectures d'une enquête, bornées à l'heure `end` : rien de ce qui suit l'alerte n'est lu au-delà."""

    def __init__(self, org_id: int, host: dict | None, end: datetime):
        self.org, self.host, self.end = org_id, host, end

    def is_host(self, name: str) -> bool:
        return bool(self.host) and (not name or name.lower().split(".")[0] == self.host["hostname"].lower().split(".")[0])

    async def _host(self, conn, name: str) -> dict | None:
        if self.is_host(name):
            return self.host
        return await fetch_one(conn, "SELECT id, hostname FROM hosts WHERE org_id = %s AND lower(hostname) = lower(%s) "
                                     "ORDER BY last_seen DESC LIMIT 1", (self.org, (name or "")[:200]))

    async def read(self, conn, tool: str, host: str, text: str, minutes: int) -> str:
        fn = getattr(self, "t_" + tool, None)
        if fn is None:
            return "lecture inconnue"
        minutes = max(1, min(int(minutes or 60), MAX_MINUTES))
        return (await fn(conn, (host or "").strip(), (text or "").strip(), minutes))[:MAX_RESULT]

    async def t_journaux(self, conn, host, text, minutes):
        fleet = host.lower() in ("parc", "fleet")
        target = None if fleet else await self._host(conn, host)
        if not fleet and target is None:
            return "machine inconnue ; « parc » lit toutes les machines"
        words = patterns(text)
        depth = min(minutes, 60 if fleet else MAX_SEARCH_MINUTES if words else MAX_MINUTES)
        where, params = ["org_id = %s", "ts > %s", "ts <= %s"], [
            self.org, self.end - timedelta(minutes=depth), self.end]
        if target is not None:
            where.append("host_id = %s")
            params.append(target["id"])
        if words:
            where.append("(message ILIKE ANY(%s::text[]) OR service ILIKE ANY(%s::text[]))")
            params += [words, words]
        if not words or fleet:
            where.append("status = ANY(%s::text[])")
            params.append(SEVERE if fleet else LOUD)
        rows = await fetch_all(conn, f"""
            SELECT ts, hostname, service, status, left(message, 500) AS message FROM logs
             WHERE {' AND '.join(where)} ORDER BY ts DESC LIMIT {MAX_ROWS}
        """, params)
        note = "(parc : erreurs seules, une heure au plus)\n" if fleet else \
            f"(recherche bornée aux {depth // 60} dernières heures)\n" if depth < minutes else ""
        return note + group_lines(rows)

    async def t_unite(self, conn, host, text, minutes):
        target = await self._host(conn, host)
        if target is None:
            return "machine inconnue"
        if not _UNIT.match(text):
            return "nom d'unité ou de service attendu dans « texte »"
        base = re.sub(r"\.(service|timer|socket)$", "", text)
        unit = base + ".service"
        start = self.end - timedelta(minutes=max(minutes, 1440))
        state = await fetch_all(conn, """
            SELECT DISTINCT ON (check_name, tags) ts, check_name, status, left(message, 300) AS message, tags
              FROM check_runs
             WHERE org_id = %s AND host_id = %s AND ts > %s AND ts <= %s
               AND check_name IN ('systemd.unit', 'systemd.timer', 'windows.service')
               AND tags::text ILIKE %s
             ORDER BY check_name, tags, ts DESC LIMIT 6
        """, (self.org, target["id"], self.end - timedelta(minutes=30), self.end, "%" + like_escape(base) + "%"))
        own = await fetch_all(conn, """
            SELECT ts, left(message, 500) AS message FROM logs
             WHERE org_id = %s AND host_id = %s AND ts > %s AND ts <= %s AND attributes @> %s::jsonb
             ORDER BY ts DESC LIMIT 40
        """, (self.org, target["id"], start, self.end, json.dumps({"journald": {"unit": unit}})))
        boss = await fetch_all(conn, """
            SELECT ts, left(message, 300) AS message FROM logs
             WHERE org_id = %s AND host_id = %s AND ts > %s AND ts <= %s AND service = 'systemd' AND message ILIKE %s
             ORDER BY ts DESC LIMIT 15
        """, (self.org, target["id"], start, self.end, "%" + like_escape(base) + "%"))
        rows = sorted(own + boss, key=lambda r: r["ts"], reverse=True)[:30]
        head = "\n".join(f"{c['check_name']} {tags_text(c['tags'])} statut {c['status']} : {c['message']}" for c in state)
        return f"État :\n{head or 'aucun contrôle de cette unité'}\nJournal :\n" + (format_unit_logs(rows) or "aucune ligne")

    async def t_controles(self, conn, host, text, minutes):
        target = await self._host(conn, host)
        if target is None:
            return "machine inconnue"
        rows = await fetch_all(conn, """
            SELECT DISTINCT ON (check_name, tags) ts, check_name, status, left(message, 300) AS message, tags
              FROM check_runs
             WHERE org_id = %s AND host_id = %s AND ts > %s AND ts <= %s
             ORDER BY check_name, tags, ts DESC LIMIT 2000
        """, (self.org, target["id"], self.end - timedelta(minutes=20), self.end))
        words = [w.strip().lower() for w in text.split("|") if w.strip()]
        kept = [r for r in rows if (any(w in f"{r['check_name']} {r['message']} {tags_text(r['tags'])}".lower()
                                        for w in words) if words else r["status"] != 0)]
        return "\n".join(f"{stamp(r['ts'])} {r['check_name']} {tags_text(r['tags'])[:120]} statut {r['status']} : "
                         f"{clip(r['message'], 300)}" for r in kept[:22]) or "aucun contrôle en défaut"

    async def t_mesures(self, conn, host, text, minutes):
        target = await self._host(conn, host)
        if target is None:
            return "machine inconnue"
        if not text:
            rows = await fetch_all(conn, "SELECT DISTINCT name FROM metric_series WHERE org_id = %s AND host_id = %s "
                                         "ORDER BY name LIMIT 300", (self.org, target["id"]))
            return "Noms : " + ", ".join(r["name"] for r in rows)
        rows = await fetch_all(conn, """
            SELECT s.id, s.name, s.tags, array_agg(x.v ORDER BY x.t) AS values
              FROM metric_series s JOIN LATERAL (
                   SELECT date_bin('10 minutes', r.ts, 'epoch'::timestamptz) AS t, sum(r.sum) / nullif(sum(r.cnt), 0) AS v
                     FROM metric_rollup_5m r WHERE r.series_id = s.id AND r.ts > %s AND r.ts <= %s GROUP BY 1) x ON true
             WHERE s.org_id = %s AND s.host_id = %s AND s.name ILIKE ANY(%s::text[])
             GROUP BY s.id, s.name, s.tags LIMIT 60
        """, (self.end - timedelta(hours=12), self.end, self.org, target["id"], patterns(text)))
        out = []
        for r in rows:
            v = [float(x) for x in r["values"] if x is not None]
            if v:
                out.append((max(v), f"{r['name']} {tags_text(r['tags'])} moyenne 12 h {sum(v) / len(v):.4g}, maximum "
                                    f"{max(v):.4g}, dernières 2 h par 10 min {[float(f'{x:.3g}') for x in v[-12:]]}"))
        return "\n".join(t for _, t in sorted(out, key=lambda x: -x[0])[:16]) or \
            "aucune mesure de ce nom ; texte vide = liste des noms"

    async def t_processus(self, conn, host, text, minutes):
        target = await self._host(conn, host)
        if target is None:
            return "machine inconnue"
        snap = await fetch_one(conn, "SELECT max(ts) AS ts FROM process_snapshots WHERE org_id = %s AND host_id = %s "
                                     "AND ts <= %s AND ts > %s",
                               (self.org, target["id"], self.end, self.end - timedelta(minutes=30)))
        if not snap or not snap["ts"]:
            return "aucun relevé de processus dans les 30 minutes"
        where, params = "", []
        if patterns(text):
            where, params = " AND (name ILIKE ANY(%s::text[]) OR cmdline ILIKE ANY(%s::text[]))", [patterns(text)] * 2
        rows = await fetch_all(conn, f"""
            SELECT name, username, left(cmdline, 180) AS cmdline, state, cpu_pct, mem_pct, started_at, io_read_bps
              FROM process_snapshots WHERE org_id = %s AND host_id = %s AND ts = %s{where}
             ORDER BY cpu_pct DESC NULLS LAST LIMIT 22
        """, [self.org, target["id"], snap["ts"], *params])
        return f"Relevé de {stamp(snap['ts'])}\n" + ("\n".join(
            f"{r['name']} ({r['username']}) état {r['state']} cpu {r['cpu_pct']} mém {r['mem_pct']} lecture "
            f"{r['io_read_bps']} o/s depuis {stamp(r['started_at']) if r['started_at'] else '?'} : {r['cmdline'] or ''}"
            for r in rows) or "aucun processus")

    async def t_evenements(self, conn, host, text, minutes):
        words = patterns(text)
        cond = " AND (e.title ILIKE ANY(%s::text[]) OR e.text ILIKE ANY(%s::text[]) OR h.hostname ILIKE ANY(%s::text[]))"
        rows = await fetch_all(conn, f"""
            SELECT e.ts, h.hostname, e.title, left(e.text, 200) AS text
              FROM events e LEFT JOIN hosts h ON h.id = e.host_id AND h.org_id = e.org_id
             WHERE e.org_id = %s AND e.ts > %s AND e.ts <= %s{cond if words else ''} ORDER BY e.ts DESC LIMIT 24
        """, [self.org, self.end - timedelta(minutes=max(minutes, 120)), self.end, *([words] * 3 if words else [])])
        return "\n".join(f"{stamp(r['ts'])} {r['hostname'] or ''} {r['title']} · {clip(r['text'], 180)}" for r in rows) \
            or "aucun événement"

    async def t_alertes(self, conn, host, text, minutes):
        words = patterns(text)
        rows = await fetch_all(conn, f"""
            SELECT a.ts, m.name, a.group_key, a.to_state, left(a.message, 140) AS message
              FROM alert_events a JOIN monitors m ON m.id = a.monitor_id
             WHERE a.org_id = %s AND a.ts > %s AND a.ts <= %s
                   {'AND (m.name ILIKE ANY(%s::text[]) OR a.group_key ILIKE ANY(%s::text[]))' if words else ''}
             ORDER BY a.ts DESC LIMIT 28
        """, [self.org, self.end - timedelta(minutes=max(minutes, 1440)), self.end, *([words] * 2 if words else [])])
        return "\n".join(f"{stamp(r['ts'])} {r['to_state']} {r['name']} {r['group_key']} {clip(r['message'], 120)}"
                         for r in rows) or "aucune alerte"

    async def t_taches(self, conn, host, text, minutes):
        words = patterns(text)
        rows = await fetch_all(conn, f"""
            SELECT ts, hostname, service, status, left(message, 300) AS message FROM logs
             WHERE org_id = %s AND service IN ('CRON', 'crontab') AND ts > %s AND ts <= %s
                   {'AND (message ILIKE ANY(%s::text[]) OR hostname ILIKE ANY(%s::text[]))' if words else ''}
             ORDER BY ts DESC LIMIT 2000
        """, [self.org, self.end - timedelta(minutes=min(minutes, 120)), self.end, *([words] * 2 if words else [])])
        return group_lines(rows, 24)

    async def t_parc(self, conn, host, text, minutes):
        rows = await fetch_all(conn, """
            SELECT h.hostname, s.name, avg(p.value) AS v
              FROM metric_series s JOIN hosts h ON h.id = s.host_id AND h.org_id = s.org_id
              JOIN metric_points p ON p.series_id = s.id
             WHERE s.org_id = %s AND s.name = ANY(%s::text[]) AND p.ts > %s AND p.ts <= %s GROUP BY 1, 2
        """, (self.org, FLEET_METRICS, self.end - timedelta(minutes=10), self.end))
        hosts: dict[str, dict] = {}
        for r in rows:
            if r["v"] is not None:
                hosts.setdefault(r["hostname"], {})[r["name"].removeprefix("system.")] = round(float(r["v"]), 2)
        order = sorted(hosts.items(), key=lambda x: -x[1].get("load.norm.1", 0))
        return "\n".join(f"{h} " + " ".join(f"{k}={v}" for k, v in sorted(m.items())) for h, m in order[:24]) \
            or "aucune mesure du parc"
