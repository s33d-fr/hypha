"""Outils de tickets (contrat § 57) sur un vrai PostgreSQL : file d'envoi, lien unique, envoi coupé, ordre, relecture.

Sauté sans `HYPHA_TEST_PG` (DSN d'une base JETABLE où `python -m hypha migrate` a joué tout le schéma). Jamais une
base du parc : la base est remplie puis vidée par chaque essai. Outil de tickets remplacé par un faux en mémoire.
"""
import asyncio
import json
import os
import socket
import uuid
from contextlib import asynccontextmanager
from types import SimpleNamespace

import httpx
import pytest

import test_routes_nodb  # noqa: F401  (pose l'environnement)

DSN = os.environ.get("HYPHA_TEST_PG")
pytestmark = pytest.mark.skipif(not DSN, reason="HYPHA_TEST_PG absent : base PostgreSQL jetable requise")

if DSN:
    import psycopg
    from psycopg.rows import dict_row

from hypha.monitors import notify as N
from hypha.tickets import service as S
from hypha.synthetics.netguard import TargetRefused
from hypha.tickets.base import Remote, TicketError


class DB:
    def __init__(self, dsn):
        self.dsn = dsn

    @asynccontextmanager
    async def writer(self, timeout: float = 5.0):
        conn = await psycopg.AsyncConnection.connect(self.dsn, row_factory=dict_row)
        try:
            await conn.execute("SET search_path TO hypha, public")
            yield conn
            await conn.commit()
        except BaseException:
            await conn.rollback()
            raise
        finally:
            await conn.close()

    reader = writer


class FakeTool:
    """Outil en mémoire : tickets par référence ; pannes réglables."""

    def __init__(self):
        self.tickets: dict[str, dict] = {}
        self.comments: list[tuple[str, str]] = []
        self.creates = 0
        self.cut_after_create = 0      # nombre de créations suivies d'une coupure réseau (ticket créé quand même)
        self.down = False
        self.dns_fail: set[str] = set()   # identifiants dont la lecture lève une erreur de nom brute (garde réseau)
        self.dns_down = False
        self.note_only = False            # ServiceNow et iTop : la fin d'un changement n'écrit qu'une note

    def _check(self):
        if self.down:
            raise httpx.ConnectError("outil injoignable")
        if self.dns_down:
            raise socket.gaierror(-2, "Name or service not known")

    def _remote(self, t):
        return Remote(id=t["id"], key=t["key"], url=f"https://outil/{t['key']}", status=t["status"],
                      category=t["category"], assignee=t.get("assignee"))

    async def find(self, ref):
        self._check()
        t = self.tickets.get(ref)
        return self._remote(t) if t and t["category"] != "done" else None

    async def create(self, ref, title, body, priority, state, window=None):
        self._check()
        self.creates += 1
        t = {"id": f"id{self.creates}", "key": f"T-{self.creates}", "status": "Nouveau", "category": "new", "ref": ref,
             "title": title, "window": window}
        self.tickets[ref] = t
        if self.cut_after_create:
            self.cut_after_create -= 1
            raise httpx.ReadTimeout("coupure après création")
        return self._remote(t)

    def _by_id(self, ext_id):
        return next(t for t in self.tickets.values() if t["id"] == ext_id)

    async def comment(self, ext_id, text):
        self._check()
        self.comments.append((ext_id, text))

    async def get(self, ext_id):
        self._check()
        if ext_id in self.dns_fail:
            raise socket.gaierror(-2, "Name or service not known")
        return self._remote(self._by_id(ext_id))

    async def resolve(self, ext_id, text):
        self._check()
        t = self._by_id(ext_id)
        if self.note_only:
            self.comments.append((ext_id, text))
            return self._remote(t)
        t.update(status="Résolu", category="done")
        return self._remote(t)


@pytest.fixture
def env(monkeypatch):
    db = DB(DSN)
    tool = FakeTool()
    monkeypatch.setattr(S, "provider", lambda kind, client, cfg, obj="alert": tool)

    async def setup():
        async with db.writer() as c:
            slug = "essai-tickets-" + uuid.uuid4().hex[:8]
            org = (await (await c.execute("INSERT INTO orgs (slug, name) VALUES (%s, %s) RETURNING id",
                                          (slug, slug))).fetchone())["id"]
            chan = (await (await c.execute(
                "INSERT INTO notification_channels (org_id, kind, name, config) VALUES (%s, 'servicenow', 'SN', "
                "'{\"url\": \"https://x.service-now.com\", \"min_state\": \"ALERT\"}'::jsonb) RETURNING id",
                (org,))).fetchone())["id"]
            mon = (await (await c.execute(
                "INSERT INTO monitors (org_id, name, type, query, priority) VALUES (%s, 'Disque', 'metric', '{}'::jsonb, 2) "
                "RETURNING id", (org,))).fetchone())["id"]
            return org, chan, mon
    org, chan, mon = asyncio.run(setup())
    yield db, tool, org, chan, mon

    async def teardown():
        async with db.writer() as c:
            await c.execute("DELETE FROM orgs WHERE id = %s", (org,))
    asyncio.run(teardown())


def notice(chan, mon, state, previous="OK", kind="alert", group="host:app1"):
    channel = {"id": chan, "kind": "servicenow", "name": "SN", "config": {"url": "https://x.service-now.com"}}
    return N.Notice(channel, {"id": mon, "name": "Disque", "type": "metric", "priority": 2}, group, state, previous,
                    97.0, "disque plein", f"https://hypha/#/monitors/{mon}", kind=kind)


async def enqueue(db, org, notices):
    async with db.writer() as c:
        return await S.enqueue(c, org, notices)


async def rows(db, sql, params=()):
    async with db.writer() as c:
        return await (await c.execute(sql, params)).fetchall()


async def set_state(db, mon, state, group="host:app1"):
    async with db.writer() as c:
        await c.execute("""INSERT INTO monitor_states (monitor_id, group_key, state) VALUES (%s, %s, %s)
                           ON CONFLICT (monitor_id, group_key) DO UPDATE SET state = EXCLUDED.state""", (mon, group, state))


def test_un_seul_ticket_puis_note_puis_resolution(env):
    db, tool, org, chan, mon = env

    async def go():
        await enqueue(db, org, [notice(chan, mon, "ALERT"), notice(chan, mon, "ALERT", None, "escalation")])
        await S.drain(db)
        assert tool.creates == 1 and len(tool.comments) == 1
        await enqueue(db, org, [notice(chan, mon, "OK", "ALERT")])
        await S.drain(db)
        links = await rows(db, "SELECT state, ext_key, ext_category FROM ticket_links WHERE channel_id = %s", (chan,))
        assert links == [{"state": "resolved", "ext_key": "T-1", "ext_category": "done"}]
        left = await rows(db, "SELECT count(*) AS n FROM ticket_outbox WHERE channel_id = %s AND done_at IS NULL", (chan,))
        assert left[0]["n"] == 0
        # Nouvelle panne après la reprise : nouveau ticket (l'ancien lien est résolu, l'index ne vise que les vivants).
        await enqueue(db, org, [notice(chan, mon, "ALERT")])
        await S.drain(db)
        assert tool.creates == 2
    asyncio.run(go())


def test_envoi_coupe_apres_creation_sans_doublon(env):
    db, tool, org, chan, mon = env
    tool.cut_after_create = 1

    async def go():
        await enqueue(db, org, [notice(chan, mon, "ALERT"), notice(chan, mon, "OK", "ALERT")])
        await S.drain(db)
        out = await rows(db, "SELECT attempts, done_at, outcome FROM ticket_outbox WHERE channel_id = %s ORDER BY id", (chan,))
        assert out[0]["attempts"] == 1 and out[0]["done_at"] is None
        assert out[1]["attempts"] == 0, "la reprise ne passe jamais avant l'ouverture en échec"
        link = (await rows(db, "SELECT state, last_error FROM ticket_links WHERE channel_id = %s", (chan,)))[0]
        assert link["state"] == "pending" and "coupure" in link["last_error"]
        async with db.writer() as c:
            await c.execute("UPDATE ticket_outbox SET next_at = now() WHERE channel_id = %s", (chan,))
        await S.drain(db)
        assert tool.creates == 1, "le ticket créé avant la coupure est retrouvé, pas recréé"
        link = (await rows(db, "SELECT state, ext_key FROM ticket_links WHERE channel_id = %s", (chan,)))[0]
        assert link == {"state": "resolved", "ext_key": "T-1"}
    asyncio.run(go())


def test_seuil_canal_desactive_et_abandon(env):
    db, tool, org, chan, mon = env

    async def go():
        await enqueue(db, org, [notice(chan, mon, "WARN")])
        await S.drain(db)
        out = await rows(db, "SELECT outcome FROM ticket_outbox WHERE channel_id = %s", (chan,))
        assert "seuil" in out[0]["outcome"] and tool.creates == 0
        tool.down = True
        await enqueue(db, org, [notice(chan, mon, "ALERT")])
        async with db.writer() as c:
            await c.execute("UPDATE ticket_outbox SET created_at = now() - interval '25 hours' "
                            "WHERE channel_id = %s AND done_at IS NULL", (chan,))
        await S.drain(db)
        out = await rows(db, "SELECT outcome FROM ticket_outbox WHERE channel_id = %s ORDER BY id DESC LIMIT 1", (chan,))
        assert out[0]["outcome"].startswith("abandonné")
        link = (await rows(db, "SELECT state FROM ticket_links WHERE channel_id = %s", (chan,)))[0]
        assert link["state"] == "abandoned"
        await enqueue(db, org, [notice(chan, mon, "ALERT")])
        async with db.writer() as c:
            await c.execute("UPDATE notification_channels SET enabled = false WHERE id = %s", (chan,))
        await S.drain(db)
        out = await rows(db, "SELECT outcome FROM ticket_outbox WHERE channel_id = %s ORDER BY id DESC LIMIT 1", (chan,))
        assert out[0]["outcome"] == "canal désactivé"
    asyncio.run(go())


def test_relecture_rattrape_et_ne_ferme_jamais_l_alerte(env):
    db, tool, org, chan, mon = env

    async def go():
        await set_state(db, mon, "ALERT")
        await set_state(db, mon, "ALERT", "host:app2")
        await enqueue(db, org, [notice(chan, mon, "ALERT"), notice(chan, mon, "ALERT", group="host:app2")])
        await S.drain(db)
        assert tool.creates == 2
        # app1 rétabli sans que la reprise ait été transmise (maintenance, worker tombé) : rattrapée.
        await set_state(db, mon, "OK")
        # app2 : ticket fermé à la main dans l'outil alors que la panne dure.
        t4 = next(t for t in tool.tickets.values() if t["key"] == "T-2")
        t4.update(category="done", status="Fermé", assignee="Alice")
        tool.tickets[next(r for r, t in tool.tickets.items() if t["key"] == "T-1")]["assignee"] = "Bob"
        detail = await S.sync(db)
        assert "1 rattrapés" in detail and "1 fermés" in detail
        links = {r["group_key"]: r for r in await rows(
            db, "SELECT group_key, state, ext_assignee FROM ticket_links WHERE channel_id = %s", (chan,))}
        assert links["host:app1"]["state"] == "resolved"
        assert links["host:app2"]["state"] == "closed" and links["host:app2"]["ext_assignee"] == "Alice"
        states = {r["group_key"]: r["state"] for r in await rows(
            db, "SELECT group_key, state FROM monitor_states WHERE monitor_id = %s", (mon,))}
        assert states["host:app2"] == "ALERT", "un ticket fermé dans l'outil ne ferme jamais l'alerte"
    asyncio.run(go())


def test_relecture_sautee_quand_une_reprise_attend(env):
    db, tool, org, chan, mon = env

    async def go():
        await enqueue(db, org, [notice(chan, mon, "ALERT")])
        await S.drain(db)
        await set_state(db, mon, "OK")
        tool.down = True
        await enqueue(db, org, [notice(chan, mon, "OK", "ALERT")])
        await S.drain(db)                                        # la reprise échoue et reste en file
        tool.down = False
        await S.sync(db)
        assert tool.tickets[next(iter(tool.tickets))]["category"] == "new", \
            "la relecture laisse la file résoudre : pas deux résolutions"
    asyncio.run(go())


def test_panne_reseau_brute_ne_bloque_ni_la_file_ni_les_autres(env):
    """Une adresse introuvable lève socket.gaierror (la garde réseau résout le nom elle-même) : vu sur une instance d'essai
    le 19/12, le tour entier de relecture s'arrêtait au premier ticket concerné."""
    db, tool, org, chan, mon = env

    async def go():
        await set_state(db, mon, "ALERT")
        await set_state(db, mon, "ALERT", "host:app2")
        tool.dns_down = True
        await enqueue(db, org, [notice(chan, mon, "ALERT")])
        await S.drain(db)
        out = (await rows(db, "SELECT attempts, done_at, outcome FROM ticket_outbox WHERE channel_id = %s", (chan,)))[0]
        assert out["attempts"] == 1 and out["done_at"] is None and "injoignable" in out["outcome"]
        tool.dns_down = False
        async with db.writer() as c:
            await c.execute("UPDATE ticket_outbox SET next_at = now() WHERE channel_id = %s", (chan,))
        await enqueue(db, org, [notice(chan, mon, "ALERT", group="host:app2")])
        await S.drain(db)
        assert tool.creates == 2
        first = next(t for t in tool.tickets.values() if t["key"] == "T-1")
        second = next(t for t in tool.tickets.values() if t["key"] == "T-2")
        tool.dns_fail.add(first["id"])
        second["assignee"] = "Chloé"
        detail = await S.sync(db)
        assert "1 en échec" in detail
        links = {r["ext_key"]: r for r in await rows(
            db, "SELECT ext_key, ext_assignee, last_error FROM ticket_links WHERE channel_id = %s", (chan,))}
        assert "injoignable" in links["T-1"]["last_error"]
        assert links["T-2"]["ext_assignee"] == "Chloé" and links["T-2"]["last_error"] is None
    asyncio.run(go())


def test_adresse_privee_refusee_sur_les_trois_chemins():
    """Sans le droit aux cibles privées (SaaS), ni la file, ni la relecture, ni l'essai du canal ne joignent une adresse
    du réseau interne : le vrai transport gardé est employé (aucun faux outil), y compris pour le jeton OAuth."""
    db = DB(DSN)

    async def go():
        async with db.writer() as c:
            slug = "essai-prive-" + uuid.uuid4().hex[:8]
            org = (await (await c.execute("INSERT INTO orgs (slug, name) VALUES (%s, %s) RETURNING id",
                                          (slug, slug))).fetchone())["id"]
        try:
            cfgs = {"servicenow": {"url": "https://127.0.0.1:9", "min_state": "ALERT", "auth": "oauth",
                                   "client_id": "c", "client_secret": "s"},
                    "jira": {"url": "https://172.20.0.7:9", "deployment": "cloud", "email": "a@b.fr",
                             "api_token": "t", "project_key": "OPS", "min_state": "ALERT"},
                    "glpi": {"url": "http://172.18.0.5", "app_token": "a", "user_token": "u", "min_state": "ALERT"},
                    "redmine": {"url": "http://172.16.0.9", "api_key": "k", "project": "ops", "min_state": "ALERT"},
                    "itop": {"url": "http://[::1]:8080", "username": "u", "password": "p", "org_id": 1,
                             "team_id": 2, "agent_id": 3, "caller_id": 4, "min_state": "ALERT"},
                    "znuny": {"url": "http://172.31.4.2/otrs", "username": "u", "password": "p",
                              "customer_user": "client", "min_state": "ALERT"}}
            for kind, cfg in cfgs.items():
                async with db.writer() as c:
                    chan = (await (await c.execute(
                        "INSERT INTO notification_channels (org_id, kind, name, config) VALUES (%s, %s, %s, %s::jsonb) "
                        "RETURNING id", (org, kind, kind, json.dumps(cfg)))).fetchone())["id"]
                    mon = (await (await c.execute(
                        "INSERT INTO monitors (org_id, name, type, query, priority) VALUES (%s, 'm', 'metric', '{}'::jsonb, 2)"
                        " RETURNING id", (org,))).fetchone())["id"]
                    await c.execute("INSERT INTO monitor_states (monitor_id, group_key, state) VALUES (%s, 'host:a', 'ALERT')",
                                    (mon,))
                channel = {"id": chan, "kind": kind, "name": kind, "config": cfg}
                n = N.Notice(channel, {"id": mon, "name": "m", "type": "metric", "priority": 2}, "host:a", "ALERT", "OK",
                             97.0, "x", "https://hypha/#/m", kind="alert")
                await enqueue(db, org, [n])
                await S.drain(db)
                out = (await rows(db, "SELECT done_at, outcome FROM ticket_outbox WHERE channel_id = %s", (chan,)))[0]
                assert out["done_at"] is None and "refus" in out["outcome"], (kind, out)
                async with db.writer() as c:          # lien ouvert à la main : la relecture doit être refusée aussi
                    await c.execute("""INSERT INTO ticket_links (org_id, channel_id, object_type, object_key, monitor_id,
                                           group_key, ref, state, ext_id, ext_key)
                                       VALUES (%s, %s, 'alert', 'x', %s, 'host:a', 'HYPHA-0000000000', 'open', 'e1', 'K-1')""",
                                    (org, chan, mon))
                await S.sync(db)
                link = (await rows(db, "SELECT last_error FROM ticket_links WHERE channel_id = %s AND ext_key = 'K-1'",
                                   (chan,)))[0]
                assert link["last_error"] and "refus" in link["last_error"], (kind, link)
                client = N.make_client()
                try:
                    with pytest.raises(Exception) as e:
                        await N.send(SimpleNamespace(public_url="https://hypha", saas=True, allow_private_targets=False), client, N.Notice(
                            channel, {"id": mon, "name": "m"}, "", "OK", "OK", None, "essai", "", allow_private=False,
                            kind="test"))
                    assert "refus" in str(e.value).lower() or isinstance(e.value, TargetRefused), (kind, repr(e.value))
                finally:
                    await client.aclose()
        finally:
            async with db.writer() as c:
                await c.execute("DELETE FROM orgs WHERE id = %s", (org,))
    asyncio.run(go())


def _incident_notice(chan, inc_id, status, previous=None):
    channel = {"id": chan, "kind": "servicenow", "name": "SN", "config": {"url": "https://x.service-now.com"}}
    state = {"active": "ALERT", "stable": "WARN", "resolved": "OK"}[status]
    prev = {"active": "ALERT", "stable": "WARN", "resolved": "OK"}.get(previous)
    return N.Notice(channel, {"id": inc_id, "name": "INC-1 Panne", "type": "incident", "priority": 2}, "*", state, prev,
                    None, "déclaré", "https://hypha/#/incidents/1", kind="incident", subject_override="[HYPHA] INC-1",
                    dedup_key=f"incident:{inc_id}")


def test_incident_declare_ouvre_note_et_resout_et_la_relecture_ne_le_ferme_pas(env):
    """§ 58 : un incident « stable » ouvre un ticket même sur un canal réglé sur ALERT ; la relecture du § 57 aurait
    résolu tout lien sans moniteur (essai qui échoue sur cet ancien code)."""
    db, tool, org, chan, mon = env

    async def go():
        async with db.writer() as c:
            inc = (await (await c.execute(
                "INSERT INTO incidents (org_id, number, title, severity, status) VALUES (%s, 1, 'Panne', 2, 'stable') "
                "RETURNING id", (org,))).fetchone())["id"]
        await enqueue(db, org, [_incident_notice(chan, inc, "stable")])
        await S.drain(db)
        link = (await rows(db, "SELECT * FROM ticket_links WHERE channel_id = %s", (chan,)))[0]
        assert link["object_type"] == "incident" and link["object_id"] == inc and link["state"] == "open"
        assert link["monitor_id"] is None and tool.creates == 1
        await S.sync(db)
        link = (await rows(db, "SELECT state FROM ticket_links WHERE id = %s", (link["id"],)))[0]
        assert link["state"] == "open", "incident encore ouvert : la relecture ne résout rien"
        await enqueue(db, org, [_incident_notice(chan, inc, "active", "stable")])
        await S.drain(db)
        assert len(tool.comments) == 1
        async with db.writer() as c:
            await c.execute("UPDATE incidents SET status = 'resolved' WHERE id = %s", (inc,))
        await S.sync(db)                    # fin perdue : rattrapée par la relecture
        state = (await rows(db, "SELECT state FROM ticket_links WHERE channel_id = %s", (chan,)))[0]["state"]
        assert state == "resolved"
    asyncio.run(go())


def test_maintenance_planifiee_puis_finie(env):
    db, tool, org, chan, mon = env
    from datetime import datetime, timedelta, timezone

    async def go():
        now = datetime.now(timezone.utc)
        async with db.writer() as c:
            await c.execute("UPDATE notification_channels SET config = config || '{\"maintenances\": true}' WHERE id = %s",
                            (chan,))
            row = (await (await c.execute(
                "INSERT INTO downtimes (org_id, name, message, scope, start_ts, end_ts) VALUES "
                "(%s, 'Noyau', 'mise à jour', '{\"monitor_ids\": []}', %s, %s) RETURNING *",
                (org, now + timedelta(hours=1), now + timedelta(hours=2)))).fetchone())
            n = await S.downtime_event(c, SimpleNamespace(public_url="https://hypha", allow_private_targets=False), org,
                                       row, "created")
            assert n == 1
            past = (await (await c.execute(
                "INSERT INTO downtimes (org_id, name, start_ts, end_ts) VALUES (%s, 'Passée', %s, %s) RETURNING *",
                (org, now - timedelta(hours=2), now - timedelta(hours=1)))).fetchone())
            assert await S.downtime_event(c, SimpleNamespace(public_url="", allow_private_targets=False), org, past,
                                          "created") == 0, "une maintenance déjà finie n'ouvre rien"
        await S.drain(db)
        link = (await rows(db, "SELECT * FROM ticket_links WHERE channel_id = %s", (chan,)))[0]
        assert link["object_type"] == "downtime" and link["state"] == "open"
        t = next(iter(tool.tickets.values()))
        assert t["window"]["end"] - t["window"]["start"] == 3600_000 and "Maintenance planifiée" in t["title"]
        await S.sync(db)
        assert (await rows(db, "SELECT state FROM ticket_links WHERE id = %s", (link["id"],)))[0]["state"] == "open"
        async with db.writer() as c:
            await c.execute("UPDATE downtimes SET start_ts = %s, end_ts = %s WHERE id = %s",
                            (now - timedelta(hours=2), now - timedelta(minutes=1), row["id"]))
        await S.sync(db)                    # fin de la fenêtre : le changement est clos par la relecture
        assert (await rows(db, "SELECT state FROM ticket_links WHERE id = %s", (link["id"],)))[0]["state"] == "resolved"
    asyncio.run(go())


def test_changement_clos_par_une_note_seule_n_est_ecrit_qu_une_fois(env):
    """ServiceNow et iTop ne closent pas un changement : la fin y écrit une note, le changement reste « nouveau » chez
    l'outil. Le lien doit quitter « ouvert » à la première fin, sans une note de plus à chaque relecture."""
    db, tool, org, chan, mon = env
    from datetime import datetime, timedelta, timezone
    tool.note_only = True
    st = SimpleNamespace(public_url="https://hypha", allow_private_targets=False)

    async def go():
        now = datetime.now(timezone.utc)
        async with db.writer() as c:
            await c.execute("UPDATE notification_channels SET config = config || '{\"maintenances\": true}' WHERE id = %s",
                            (chan,))
            ended = (await (await c.execute(
                "INSERT INTO downtimes (org_id, name, scope, start_ts, end_ts) VALUES "
                "(%s, 'Fenêtre', '{\"monitor_ids\": []}', %s, %s) RETURNING *",
                (org, now + timedelta(hours=1), now + timedelta(hours=2)))).fetchone())
            gone = (await (await c.execute(
                "INSERT INTO downtimes (org_id, name, scope, start_ts, end_ts) VALUES "
                "(%s, 'Retirée', '{\"monitor_ids\": []}', %s, %s) RETURNING *",
                (org, now + timedelta(hours=1), now + timedelta(hours=2)))).fetchone())
            assert await S.downtime_event(c, st, org, ended, "created") == 1
            assert await S.downtime_event(c, st, org, gone, "created") == 1
        await S.drain(db)
        links = {r["object_id"]: r for r in await rows(db, "SELECT * FROM ticket_links WHERE channel_id = %s", (chan,))}
        assert {links[ended["id"]]["state"], links[gone["id"]]["state"]} == {"open"}
        async with db.writer() as c:
            await c.execute("UPDATE downtimes SET start_ts = %s, end_ts = %s WHERE id = %s",
                            (now - timedelta(hours=2), now - timedelta(minutes=1), ended["id"]))
            await c.execute("DELETE FROM downtimes WHERE id = %s", (gone["id"],))
            assert await S.downtime_event(c, st, org, gone, "deleted") == 1
        await S.drain(db)
        for _ in range(3):                                   # trois relectures : la fin n'est écrite qu'une fois
            await S.sync(db)
        after = {r["object_id"]: r for r in await rows(db, "SELECT * FROM ticket_links WHERE channel_id = %s", (chan,))}
        assert after[ended["id"]]["state"] == "resolved" and after[gone["id"]]["state"] == "resolved"
        assert after[ended["id"]]["ext_category"] == "new", "l'outil garde son changement ouvert, HYPHA ne le relit plus"
        for oid in (ended["id"], gone["id"]):
            notes = [x for x in tool.comments if x[0] == after[oid]["ext_id"]]
            assert len(notes) == 1, (oid, notes)
    asyncio.run(go())


def test_reprise_sans_lien_reprend_le_ticket_de_l_ancien_glpi(env):
    """Un ticket ouvert avant le suivi (ancien canal GLPI) n'a pas de lien : la reprise le retrouve et le résout."""
    db, tool, org, chan, mon = env

    async def go():
        await set_state(db, mon, "OK")
        ref = S.ref_of(f"{mon}:host:app1")
        tool.tickets[ref] = {"id": "ancien", "key": "#7", "status": "Nouveau", "category": "new", "ref": ref, "title": "x"}
        await enqueue(db, org, [notice(chan, mon, "OK", previous="ALERT")])
        await S.drain(db)
        out = (await rows(db, "SELECT outcome FROM ticket_outbox WHERE channel_id = %s", (chan,)))[0]["outcome"]
        assert "retrouvé" in out and tool.tickets[ref]["category"] == "done"
    asyncio.run(go())
