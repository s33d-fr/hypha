"""Service `hypha-oncall` (contrat § 55), à part du worker des alertes : une enquête longue ou un modèle muet
ne retarde aucune alerte. Un seul actif sur les nœuds, par verrou consultatif PostgreSQL.

Mode « observe » : le verdict est écrit au bilan, sans geste. Mode « act » : un geste conclu part s'il est
couvert par un accord donné d'avance (gestures.py). Le verdict ne referme jamais une alerte ; les notifications
sont retenues et relâchées par le worker des alertes (hold.py)."""
import asyncio
import json
import logging
import signal
from datetime import datetime, timedelta, timezone

import psycopg

from .. import __version__
from ..config import Settings, get_settings
from ..db import DB_ERRORS, Database, fetch_all, fetch_one
from ..explain.context import host_from_group
from ..ingest.extras import mask_for_llm
from ..logsetup import setup_logging
from ..runtime import Runtime, rt, set_runtime
from ..util import jdump
from . import gestures, loop
from .hold import LOCK_ID
from .llm import Model, ModelError
from .tools import MAX_RESULT, Reader, stamp

log = logging.getLogger("hypha.oncall")

RETRY_S = 30
TICK_S = 20
WINDOW = timedelta(minutes=30)      # une enquête par moniteur et par fenêtre
MAX_ATTEMPTS = 2
MAX_RUN_S = 1800
KEEP_DAYS = 90
MAX_OPEN = 20                       # enquêtes en file ou en cours par espace ; au-delà, une tempête attend son tour
STALE = timedelta(hours=2)          # une enquête restée en file plus longtemps ne sert plus

# Alertes ouvertes depuis moins de 30 minutes, encore en ALERT, ni en maintenance, ni acquittées, ni muettes, et
# qu'aucune enquête ne porte déjà.
NEW_ALERTS = """
    SELECT a.org_id, a.monitor_id, a.group_key, a.ts
      FROM alert_events a
      JOIN oncall_settings o ON o.org_id = a.org_id AND o.mode <> 'off'
      JOIN monitors m ON m.id = a.monitor_id AND m.enabled AND (m.muted_until IS NULL OR m.muted_until < now())
      JOIN monitor_states s ON s.monitor_id = a.monitor_id AND s.group_key = a.group_key
                           AND s.state = 'ALERT' AND s.suppressed IS NULL AND s.acked_at IS NULL
     WHERE a.to_state = 'ALERT' AND a.suppressed IS NULL AND a.ts > now() - interval '30 minutes'
       AND (%s::bigint[] IS NULL OR a.org_id = ANY(%s::bigint[]))
       AND NOT EXISTS (SELECT 1 FROM oncall_runs r WHERE r.org_id = a.org_id AND r.monitor_id = a.monitor_id
                          AND a.group_key = ANY(r.groups) AND r.alert_ts > a.ts - interval '30 minutes')
     ORDER BY a.ts LIMIT 200
"""
TAKE = """
    UPDATE oncall_runs SET status = 'running', started_at = now(), attempts = attempts + 1
     WHERE id = (SELECT id FROM oncall_runs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
    RETURNING *
"""


async def enqueue(conn, orgs: tuple[int, ...] = ()) -> int:
    """Alertes nouvelles mises en file ; un autre groupe du même moniteur rejoint l'enquête de la fenêtre."""
    n, only = 0, list(orgs) or None
    await conn.execute("UPDATE oncall_runs SET status = 'failed', finished_at = now(), error = 'restée en file trop "
                       "longtemps' WHERE status = 'queued' AND alert_ts < %s", (datetime.now(timezone.utc) - STALE,))
    for a in await fetch_all(conn, NEW_ALERTS, (only, only)):
        joined = await fetch_one(conn, """
            UPDATE oncall_runs SET groups = array_append(groups, %s::text)
             WHERE id = (SELECT id FROM oncall_runs WHERE org_id = %s AND monitor_id = %s AND alert_ts > %s
                          ORDER BY id DESC LIMIT 1)
            RETURNING id
        """, (a["group_key"], a["org_id"], a["monitor_id"], a["ts"] - WINDOW))
        if joined:
            continue
        busy = await fetch_one(conn, "SELECT count(*) AS n FROM oncall_runs WHERE org_id = %s "
                                     "AND status IN ('queued', 'running')", (a["org_id"],))
        if busy and busy["n"] >= MAX_OPEN:
            continue
        name = host_from_group(a["group_key"])
        host = await fetch_one(conn, "SELECT id FROM hosts WHERE org_id = %s AND hostname = %s "
                                     "ORDER BY last_seen DESC LIMIT 1", (a["org_id"], name)) if name else None
        await conn.execute("""
            INSERT INTO oncall_runs (org_id, monitor_id, group_key, groups, host_id, hostname, alert_ts, mode)
            SELECT %s, %s, %s, ARRAY[%s::text], %s, %s, %s, mode FROM oncall_settings WHERE org_id = %s
        """, (a["org_id"], a["monitor_id"], a["group_key"], a["group_key"], host and host["id"], name, a["ts"],
              a["org_id"]))
        n += 1
    return n


async def opening(conn, run: dict, host: dict | None, end: datetime) -> str:
    org, mid = run["org_id"], run["monitor_id"]
    m = await fetch_one(conn, "SELECT name, query, thresholds FROM monitors WHERE org_id = %s AND id = %s", (org, mid))
    history = await fetch_all(conn, """
        SELECT ts, to_state, value, left(message, 600) AS message FROM alert_events
         WHERE org_id = %s AND monitor_id = %s AND group_key = %s AND ts <= %s AND ts > %s
         ORDER BY ts DESC LIMIT 13
    """, (org, mid, run["group_key"], end, end - timedelta(days=7)))
    last = history[0] if history else {}
    facts = {k: v for k, v in (host or {}).items() if k != "id" and v is not None}
    before = " ; ".join(f"{stamp(h['ts'])} {h['to_state']}" for h in history[1:])
    others = [g for g in run["groups"] if g != run["group_key"]]
    return "\n".join([
        f"ALERTE à {stamp(run['alert_ts'])} UTC : {m['name'] if m else mid}",
        f"Message : {last.get('message') or ''}",
        f"Groupe : {run['group_key']} ; valeur : {last.get('value')}",
        f"Règle : {json.dumps(m['query'], ensure_ascii=False)[:400] if m else ''} ; seuils "
        f"{json.dumps(m['thresholds'])[:200] if m else ''}",
        f"Changements précédents sur 7 jours : {before or 'aucun'}",
        f"Autres machines touchées par la même alerte : {', '.join(others[:10]) or 'aucune'}",
        f"Machine : {json.dumps(facts, ensure_ascii=False, default=str)[:900] if facts else 'aucune'}",
        f"Il est {stamp(end)} UTC. Commence l'enquête."])


class Agent:
    def __init__(self, db: Database, settings: Settings, transport=None):
        self.db, self.settings, self.transport = db, settings, transport
        self.tasks: set[asyncio.Task] = set()

    async def tick(self) -> None:
        async with self.db.writer() as conn:
            await enqueue(conn, self.settings.oncall_orgs)
            await gestures.follow(conn)
        while len(self.tasks) < self.settings.oncall_parallel:
            async with self.db.writer() as conn:
                run = await fetch_one(conn, TAKE)
            if run is None:
                return
            task = asyncio.create_task(self.run(run), name=f"enquête {run['id']}")
            self.tasks.add(task)
            task.add_done_callback(self.tasks.discard)

    async def _save(self, sql: str, params) -> None:
        async with self.db.writer() as conn:
            await conn.execute(sql, params)

    async def run(self, run: dict) -> None:
        s = self.settings
        model = Model(s.oncall_llm_url, s.oncall_llm_model, s.oncall_llm_key, transport=self.transport)
        try:
            async with asyncio.timeout(MAX_RUN_S):
                verdict = await self._investigate(run, model)
        except asyncio.CancelledError:
            raise                           # arrêt du service : l'enquête est reprise par le prochain actif
        except DB_ERRORS as e:
            log.warning("enquête %s interrompue : base indisponible (%s)", run["id"], type(e).__name__)
            return                          # laissée « running », reprise par recover()
        except (ModelError, TimeoutError) as e:
            await self._fail(run, model, str(e) or f"enquête arrêtée après {MAX_RUN_S // 60} min")
            return
        except Exception as e:
            log.exception("enquête %s en erreur", run["id"])
            await self._fail(run, model, f"erreur interne ({type(e).__name__})")
            return
        try:
            action, held = await self._conclude(run, model, verdict)
        except DB_ERRORS as e:
            log.warning("enquête %s : conclusion non écrite (%s)", run["id"], type(e).__name__)
            return                          # laissée « running », reprise par recover()
        log.info("enquête %s (org %s, moniteur %s) : %s, %s", run["id"], run["org_id"], run["monitor_id"],
                 verdict["geste"], f"action {action}" if action else f"aucun geste parti ({held or 'conclusion'})")

    async def _conclude(self, run: dict, model: Model, verdict: dict) -> tuple[int | None, str | None]:
        """Verdict et geste dans la même transaction : un arrêt entre les deux ne perd ni l'un ni l'autre."""
        async with self.db.writer() as conn:
            try:
                async with conn.transaction():
                    action, grant, held = await gestures.act(conn, self.settings, run, verdict)
            except DB_ERRORS:
                raise
            except Exception:               # geste impossible (clé indéchiffrable…) : le verdict reste, rien ne part
                log.exception("enquête %s : geste non parti", run["id"])
                action, grant, held = None, None, "error"
            await conn.execute("""
                UPDATE oncall_runs SET status = 'done', finished_at = now(), cause = %s, evidence = %s::jsonb, gesture = %s,
                       target = %s, detail = %s, confidence = %s, missing = %s, model = %s, tokens = tokens + %s,
                       error = NULL, action_id = %s, grant_id = %s, held = %s
                 WHERE id = %s
            """, (verdict["cause"], jdump(verdict["preuves"]), verdict["geste"], verdict["cible"], verdict["detail"],
                  verdict["confiance"], verdict["preuve_manquante"], model.model, model.tokens, action, grant, held,
                  run["id"]))
        return action, held

    async def _fail(self, run: dict, model: Model, why: str) -> None:
        again = run["attempts"] < MAX_ATTEMPTS
        try:
            await self._save("UPDATE oncall_runs SET status = %s, error = %s, model = %s, tokens = tokens + %s, "
                             "finished_at = CASE WHEN %s THEN NULL ELSE now() END WHERE id = %s",
                             ("queued" if again else "failed", why, model.model, model.tokens, again, run["id"]))
        except DB_ERRORS:
            pass
        log.warning("enquête %s : %s%s", run["id"], why, ", nouvel essai" if again else "")

    async def _investigate(self, run: dict, model: Model) -> dict:
        org = run["org_id"]
        end = min(datetime.now(timezone.utc), run["alert_ts"] + WINDOW)
        async with self.db.reader() as conn:
            cfg = await fetch_one(conn, "SELECT lang FROM oncall_settings WHERE org_id = %s", (org,))
            host = await fetch_one(conn, "SELECT id, hostname, os, platform, platform_version, cpu_cores, mem_total, "
                                         "ip_addresses, tags, boot_time, kind FROM hosts WHERE org_id = %s AND id = %s",
                                   (org, run["host_id"])) if run["host_id"] else None
            first = await mask_for_llm(conn, rt(), org, await opening(conn, run, host, end))
        reader = Reader(org, host, end)
        # Deuxième essai : les lectures du premier sont remplacées.
        await self._save("DELETE FROM oncall_steps WHERE run_id = %s", (run["id"],))

        async def read(step: dict) -> str:
            try:
                async with self.db.reader() as conn:
                    text = await reader.read(conn, step["lecture"], step["hote"], step["texte"], step["minutes"])
                    return (await mask_for_llm(conn, rt(), org, text))[:MAX_RESULT]
            except psycopg.errors.QueryCanceled:
                return "lecture trop longue, abandonnée : réduis la profondeur ou précise le texte"

        async def on_step(n: int, step: dict, text: str) -> None:
            await self._save("""
                INSERT INTO oncall_steps (run_id, n, note, tool, args, result) VALUES (%s, %s, %s, %s, %s::jsonb, %s)
            """, (run["id"], n, step["constat"], step["lecture"],
                  jdump({k: step[k] for k in ("hote", "texte", "minutes")}), text))

        return await loop.investigate(model, first, (cfg or {}).get("lang") or "fr", read, on_step)

    async def recover(self) -> None:
        """À la prise du verrou : une enquête restée « running » est celle d'un nœud tombé."""
        await self._save("UPDATE oncall_runs SET status = CASE WHEN attempts < %s THEN 'queued' ELSE 'failed' END, "
                         "error = 'service interrompu', finished_at = CASE WHEN attempts < %s THEN NULL ELSE now() END "
                         "WHERE status = 'running'", (MAX_ATTEMPTS, MAX_ATTEMPTS))

    async def purge(self) -> None:
        await self._save("DELETE FROM oncall_runs WHERE alert_ts < now() - make_interval(days => %s)", (KEEP_DAYS,))

    async def close(self) -> None:
        for t in list(self.tasks):
            t.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)


async def _lock(settings: Settings) -> psycopg.AsyncConnection:
    told = False
    while True:
        try:
            conn = await psycopg.AsyncConnection.connect(settings.db_write, autocommit=True,
                                                          application_name="hypha-oncall-lock")
            cur = await conn.execute("SELECT pg_try_advisory_lock(%s)", (LOCK_ID,))
            if (await cur.fetchone())[0]:
                return conn
            await conn.close()
            if not told:
                log.info("un autre agent d'astreinte est actif ; nouvel essai toutes les %s s", RETRY_S)
                told = True
        except psycopg.OperationalError as e:
            log.warning("base indisponible, agent en attente : %s", type(e).__name__)
        await asyncio.sleep(RETRY_S)


async def _active(settings: Settings, lock: psycopg.AsyncConnection) -> None:
    db = Database(settings, "hypha-oncall", statement_timeout="30s")
    set_runtime(Runtime(settings=settings, db=db))
    await db.open()
    agent = Agent(db, settings)
    purged = None
    try:
        await agent.recover()
        while True:
            await asyncio.wait_for(lock.execute("SELECT 1"), 10)    # verrou perdu : on sort, un autre prend la main
            try:
                await agent.tick()
                today = datetime.now(timezone.utc).date()
                if purged != today:
                    await agent.purge()
                    purged = today
            except DB_ERRORS as e:
                log.warning("base indisponible (%s)", type(e).__name__)
            await asyncio.sleep(TICK_S)
    finally:
        await agent.close()
        await db.close()
        set_runtime(None)


async def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)
    if not settings.oncall_enabled:
        log.info("HYPHA_ONCALL_LLM_URL absent : agent d'astreinte sans modèle, rien à faire")
        await asyncio.Event().wait()
    log.info("hypha-oncall %s démarré, modèle %s", __version__, settings.oncall_llm_model)
    while True:
        lock = await _lock(settings)
        log.info("verrou %s obtenu : cet agent d'astreinte est l'actif", LOCK_ID)
        try:
            await _active(settings, lock)
        except (psycopg.OperationalError, TimeoutError) as e:
            log.warning("verrou perdu (%s), reprise de l'attente", type(e).__name__)
        finally:
            try:
                await lock.close()
            except Exception:
                pass
        await asyncio.sleep(5)


def run() -> None:
    async def runner():
        task, loop_ = asyncio.current_task(), asyncio.get_running_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                loop_.add_signal_handler(sig, task.cancel)
            except (NotImplementedError, RuntimeError):
                pass
        try:
            await main()
        except asyncio.CancelledError:
            log.info("hypha-oncall arrêté")
    asyncio.run(runner())
