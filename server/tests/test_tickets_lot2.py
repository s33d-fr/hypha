"""Outils de tickets, lot 2 (contrat § 58), sans réseau ni base : GLPI porté sur la file, iTop, Znuny, Redmine,
incidents déclarés et maintenances. Faux serveurs écrits d'après la doc des éditeurs (19/12/2026), à rapprocher des
vrais outils éprouvés en conteneur (voir la doc 41, « Éprouvé contre »)."""
import asyncio
import json
import re
from urllib.parse import parse_qs

import httpx
import pytest

import test_routes_nodb  # noqa: F401  (pose l'environnement)
from hypha.api.settings_routes import _redact, validate_channel
from hypha.auth.principal import Principal
from hypha.tickets import service as S
from hypha.tickets.base import TicketError, ref_of

GLPI_CFG = {"url": "https://glpi.exemple.fr", "app_token": "A" * 40, "user_token": "u1" * 20}
REDMINE_CFG = {"url": "https://redmine.exemple.fr", "api_key": "cle-redmine-1", "project": "ops"}
ITOP_CFG = {"url": "https://itop.exemple.fr", "username": "hypha", "password": "mdp-itop-1", "org_id": 3,
            "caller_id": 7, "team_id": 4, "agent_id": 5}
ZNUNY_CFG = {"url": "https://znuny.exemple.fr/otrs", "username": "hypha", "password": "mdp-znuny-1", "queue": "Raw",
             "customer_user": "client"}


def run(coro):
    return asyncio.run(coro)


def client_for(fake):
    return httpx.AsyncClient(transport=httpx.MockTransport(fake))


# ── faux serveurs ──────────────────────────────────────────────────────────────

class FakeGLPI:
    """GLPI 12 réduit (apirest.php) : session, moteur de recherche (1 titre, 2 id), Ticket et Change, suivis,
    solutions, acteurs ; erreurs au format ["ERROR_…", "texte"]."""

    def __init__(self):
        self.items = {"Ticket": {}, "Change": {}}
        self.followups, self.sessions, self.ignore_status = [], 0, False

    def __call__(self, req):
        path = req.url.path.split("/apirest.php", 1)[1]
        if req.headers.get("App-Token") != "A" * 40:
            return httpx.Response(400, json=["ERROR_WRONG_APP_TOKEN_PARAMETER", "parameter app_token seems wrong"])
        if path == "/initSession":
            if req.headers.get("Authorization") != "user_token " + "u1" * 20:
                return httpx.Response(401, json=["ERROR_GLPI_LOGIN_USER_TOKEN", "parameter user_token seems invalid"])
            self.sessions += 1
            return httpx.Response(200, json={"session_token": "sess"})
        if req.headers.get("Session-Token") != "sess":
            return httpx.Response(401, json=["ERROR_SESSION_TOKEN_INVALID", "session_token semble incorrect"])
        if path == "/killSession":
            self.sessions -= 1
            return httpx.Response(200, json=True)
        m = re.match(r"^/search/(Ticket|Change)$", path)
        if m:
            q = dict(req.url.params)
            ref = q["criteria[0][value]"]
            assert q["criteria[1][value]"] == "notold"
            rows = [{"2": i, "1": t["name"]} for i, t in self.items[m.group(1)].items()
                    if ref in t["name"] and (self.ignore_status or t["status"] not in (5, 6))]
            return httpx.Response(200, json={"totalcount": len(rows), "data": rows})
        m = re.match(r"^/(Ticket|Change)$", path)
        if m and req.method == "POST":
            body = json.loads(req.content)["input"]
            i = len(self.items[m.group(1)]) + 1
            self.items[m.group(1)][i] = {**body, "status": 1, "assigned": None}
            return httpx.Response(201, json={"id": i, "message": ""})
        m = re.match(r"^/(Ticket|Change)/(\d+)$", path)
        if m and req.method == "GET":
            t = self.items[m.group(1)].get(int(m.group(2)))
            if not t:
                return httpx.Response(404, json=["ERROR_ITEM_NOT_FOUND", "introuvable"])
            return httpx.Response(200, json={"id": int(m.group(2)), "name": t["name"], "status": t["status"]})
        m = re.match(r"^/(Ticket|Change)/(\d+)/(Ticket|Change)_User$", path)
        if m:
            t = self.items[m.group(1)][int(m.group(2))]
            rows = [{"type": 1, "users_id": "glpi"}] + ([{"type": 2, "users_id": t["assigned"]}] if t["assigned"] else [])
            return httpx.Response(200, json=rows)
        m = re.match(r"^/(Ticket|Change)/(\d+)/(ITILFollowup|ITILSolution)$", path)
        if m and req.method == "POST":
            body = json.loads(req.content)["input"]
            i = int(m.group(2))
            assert body["items_id"] == i and body["itemtype"] == m.group(1)
            if m.group(3) == "ITILFollowup":
                self.followups.append((m.group(1), i))
            else:
                self.items[m.group(1)][i]["status"] = 5
            return httpx.Response(201, json={"id": 1, "message": ""})
        return httpx.Response(404, json=["ERROR_RESOURCE_NOT_FOUND_NOR_COMMONDBTM", "ressource introuvable"])


class FakeRedmine:
    """Redmine 5.1 réduit : statuts (« Résolu » ouvert, « Fermé » fermé comme la configuration par défaut),
    filtres génériques f[]/op[]/v[], création, notes, statut, `is_closed`."""

    STATUSES = [{"id": 1, "name": "Nouveau", "is_closed": False}, {"id": 3, "name": "Résolu", "is_closed": False},
                {"id": 5, "name": "Fermé", "is_closed": True}]

    def __init__(self):
        self.issues, self.notes, self.old_redmine, self.ignore_filter = {}, [], False, False

    def _shape(self, i, t):
        st = next(s for s in self.STATUSES if s["id"] == t["status_id"])
        status = {"id": st["id"], "name": st["name"]} if self.old_redmine else dict(st)
        out = {"id": i, "subject": t["subject"], "status": status, "tracker": {"id": t.get("tracker_id") or 1}}
        if t.get("assigned"):
            out["assigned_to"] = {"id": 9, "name": t["assigned"]}
        return out

    def __call__(self, req):
        if req.headers.get("X-Redmine-API-Key") != "cle-redmine-1":
            return httpx.Response(401)
        path = req.url.path
        if path == "/issue_statuses.json":
            return httpx.Response(200, json={"issue_statuses": self.STATUSES})
        if path == "/issues.json" and req.method == "GET":
            q = parse_qs(req.url.query.decode())
            assert q["status_id"] == ["o"] and q["f[]"] == ["subject"] and q["op[subject]"] == ["~"]
            ref = q["v[subject][]"][0]
            rows = [self._shape(i, t) for i, t in self.issues.items()
                    if self.ignore_filter or (ref in t["subject"] and t["status_id"] != 5)]
            return httpx.Response(200, json={"issues": rows, "total_count": len(rows)})
        if path == "/issues.json" and req.method == "POST":
            body = json.loads(req.content)["issue"]
            if not body.get("subject"):
                return httpx.Response(422, json={"errors": ["Sujet doit être rempli"]})
            i = len(self.issues) + 1
            self.issues[i] = {**body, "status_id": 1}
            return httpx.Response(201, json={"issue": self._shape(i, self.issues[i])})
        m = re.match(r"^/issues/(\d+)\.json$", path)
        if m:
            i = int(m.group(1))
            if req.method == "GET":
                return httpx.Response(200, json={"issue": self._shape(i, self.issues[i])})
            body = json.loads(req.content)["issue"]
            if "notes" in body:
                self.notes.append((i, body["notes"]))
            if "status_id" in body:
                self.issues[i]["status_id"] = body["status_id"]
            return httpx.Response(204)
        return httpx.Response(404)


class FakeITop:
    """iTop 3.2 réduit (rest.php 1.3) : codes de retour dans le corps, OQL LIKE sur le titre, cycle de UserRequest
    (new → assigned par ev_assign, → resolved par ev_resolve, refusé depuis new), journal privé, NormalChange."""

    def __init__(self):
        self.objs, self.logs, self.next_id = {}, [], 1

    def _out(self, cls, i):
        o = self.objs[(cls, i)]
        return {f"{cls}::{i}": {"code": 0, "message": "", "class": cls, "key": str(i),
                                "fields": {"id": str(i), "ref": f"R-{i:06d}", "friendlyname": f"R-{i:06d}",
                                           "status": o["status"], "title": o["title"],
                                           "agent_id_friendlyname": o.get("agent", "")}}}

    def __call__(self, req):
        form = parse_qs(req.content.decode())
        if form.get("auth_user") != ["hypha"] or form.get("auth_pwd") != ["mdp-itop-1"]:
            return httpx.Response(200, json={"code": 1, "message": "Error: Invalid login"})
        op = json.loads(form["json_data"][0])
        cls = op["class"]
        if op["operation"] == "core/create":
            f = op["fields"]
            if not f.get("org_id"):
                return httpx.Response(200, json={"code": 100, "message": "Error: org_id: Null not allowed"})
            i = self.next_id
            self.next_id += 1
            self.objs[(cls, i)] = {"title": f["title"], "status": "new", "fields": f}
            return httpx.Response(200, json={"code": 0, "objects": self._out(cls, i)})
        key = op["key"]
        if op["operation"] == "core/get":
            if str(key).isdigit():
                if (cls, int(key)) not in self.objs:
                    return httpx.Response(200, json={"code": 0, "objects": None, "message": "Found: 0"})
                return httpx.Response(200, json={"code": 0, "objects": self._out(cls, int(key))})
            m = re.match(r"^SELECT (\w+) WHERE title LIKE '%(.+)%'$", key)
            assert m and m.group(1) == cls, key
            objs = {}
            for (c, i), o in self.objs.items():
                if c == cls and m.group(2) in o["title"]:
                    objs.update(self._out(cls, i))
            return httpx.Response(200, json={"code": 0, "objects": objs or None})
        i = int(key)
        o = self.objs[(cls, i)]
        if op["operation"] == "core/update":
            self.logs.append((cls, i, op["fields"]["private_log"]["add_item"]["message"]))
            return httpx.Response(200, json={"code": 0, "objects": self._out(cls, i)})
        if op["operation"] == "core/apply_stimulus":
            st = op["stimulus"]
            if st == "ev_assign" and o["status"] == "new":
                o["status"], o["agent"] = "assigned", "Agent HYPHA"
            elif st == "ev_resolve" and o["status"] == "assigned" and op["fields"].get("solution"):
                o["status"] = "resolved"
            else:
                return httpx.Response(200, json={"code": 100, "message": f"Invalid stimulus: '{st}' on '{o['status']}'"})
            return httpx.Response(200, json={"code": 0, "objects": self._out(cls, i)})
        return httpx.Response(200, json={"code": 3, "message": "Unknown operation"})


class FakeZnuny:
    """Znuny 7 réduit (GenericTicketConnectorREST) : erreurs en 200 {"Error": …}, recherche par titre à jokers et
    type d'état, articles internes, état « closed successful »."""

    BASE = "/otrs/nph-genericinterface.pl/Webservice/GenericTicketConnectorREST"
    TYPES = {"new": "new", "open": "open", "closed successful": "closed", "pending reminder": "pending reminder"}

    def __init__(self, legacy: bool = False):
        self.tickets, self.articles, self.legacy = {}, [], legacy
        self.sessions, self.get_urls, self.session_creates = set(), [], 0

    def __call__(self, req):
        assert req.url.path.startswith(self.BASE), req.url.path
        path = req.url.path[len(self.BASE):]
        data = dict(parse_qs(req.url.query.decode())) if req.method == "GET" else json.loads(req.content)
        if req.method == "GET":
            self.get_urls.append(str(req.url))
            sid = (data.get("SessionID") or [""])[0]
            if sid not in self.sessions:
                return httpx.Response(200, json={"Error": {"ErrorCode": "TicketGet.AuthFail",
                                                           "ErrorMessage": "TicketGet: Authorization failing!"}})
        else:
            login, pwd = data.get("UserLogin"), data.get("Password")
            if (login, pwd) != ("hypha", "mdp-znuny-1"):
                code = "SessionCreate.AuthFail" if path == "/Session" else "TicketCreate.AuthFail"
                return httpx.Response(200, json={"Error": {"ErrorCode": code, "ErrorMessage": "Authorization failing!"}})
            if path == "/Session" and req.method == "POST":
                self.session_creates += 1
                sid = f"sess-{self.session_creates}"
                self.sessions.add(sid)
                return httpx.Response(200, json={"SessionID": sid})
        if path == "/Ticket" and req.method == "POST":
            t = data["Ticket"]
            i = len(self.tickets) + 1
            self.tickets[i] = {"TicketID": i, "TicketNumber": f"20261219{i:06d}", "Title": t["Title"],
                               "State": t["State"], "StateType": self.TYPES[t["State"]], "Owner": "hypha",
                               "Queue": t["Queue"], "Type": t.get("Type")}
            self.articles.append((i, data["Article"]["Body"]))
            return httpx.Response(200, json={"TicketID": str(i), "TicketNumber": self.tickets[i]["TicketNumber"],
                                             "ArticleID": "1"})
        search = (path == "/Ticket" and req.method == "GET") if self.legacy else \
            (path == "/Ticket/Search" and req.method == "POST")
        if search:
            title = data["Title"]
            pattern = (title[0] if isinstance(title, list) else title).strip("*")
            types = data["StateType"]
            ids = [str(i) for i, t in self.tickets.items() if pattern in t["Title"] and t["StateType"] in types]
            return httpx.Response(200, json={"TicketID": ids} if ids else {})
        if path in ("/Ticket", "/Ticket/Search"):
            # vrai Znuny 7.3.8 (19/12) : route absente du service web → 500 en texte
            return httpx.Response(500, text=f"HTTP::REST Error while determine Operation for request URI '{path}'.")
        m = re.match(r"^/Ticket/(\d+)$", path)
        if m and req.method == "GET":
            return httpx.Response(200, json={"Ticket": [self.tickets[int(m.group(1))]]})
        if m and req.method == "PATCH":
            t = self.tickets[int(m.group(1))]
            if data.get("Ticket", {}).get("State"):
                st = data["Ticket"]["State"]
                if st not in self.TYPES:
                    return httpx.Response(200, json={"Error": {"ErrorCode": "TicketUpdate.InvalidParameter",
                                                               "ErrorMessage": "Ticket->State invalid!"}})
                t["State"], t["StateType"] = st, self.TYPES[st]
            if data.get("Article"):
                self.articles.append((int(m.group(1)), data["Article"]["Body"]))
            return httpx.Response(200, json={"TicketID": m.group(1), "TicketNumber": t["TicketNumber"]})
        return httpx.Response(404)


# ── cycle commun ───────────────────────────────────────────────────────────────

async def cycle(tool, assign) -> tuple:
    """Création, recherche, note, personne affectée relue, résolution, puis une seconde ouverture du même objet."""
    ref = ref_of("12:host:app1")
    assert await tool.find(ref) is None
    t = await tool.create(ref, "[HYPHA] [ALERT] [P1] Disque plein", "corps\nseconde ligne", 1, "ALERT")
    assert t.category == "new" and t.key and t.url
    again = await tool.find(ref)
    assert again and again.id == t.id
    await tool.comment(t.id, "toujours en alerte")
    assign(t.id)
    seen = await tool.get(t.id)
    assert seen.assignee, "personne affectée relue"
    done = await tool.resolve(t.id, "rétabli")
    assert done.category == "done"
    assert await tool.find(ref) is None, "un ticket résolu n'est jamais repris"
    second = await tool.create(ref, "[HYPHA] [ALERT] [P1] Disque plein", "corps", 1, "ALERT")
    assert second.id != t.id and (await tool.find(ref)).id == second.id
    return t, second


def test_glpi_cycle_complet_et_changement():
    fake = FakeGLPI()

    def assign(i):
        fake.items["Ticket"][int(i)]["assigned"] = "Chloé Martin"

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("glpi", {**GLPI_CFG, "ticket_type": 1})
            t, _ = await cycle(S.provider("glpi", c, cfg), assign)
            assert fake.items["Ticket"][1]["urgency"] == 5 and fake.items["Ticket"][1]["content"].startswith("<p>")
            assert t.url == "https://glpi.exemple.fr/front/ticket.form.php?id=1"
            ch = S.provider("glpi", c, cfg, "downtime")
            change = await ch.create(ref_of("downtime:4"), "[HYPHA] Maintenance planifiée · Noyau", "fenêtre", 4, "ALERT",
                                     window={"start": 1797660000000, "end": 1797663600000})
            assert change.key == "Change 1" and fake.items["Change"][1]["time_to_resolve"] == "2026-12-19 07:00:00"
            assert (await ch.resolve(change.id, "maintenance terminée")).category == "done"
    run(go())
    assert fake.sessions == 0, "chaque session refermée"


def test_glpi_titre_revérifié_et_jeton_refusé():
    fake = FakeGLPI()

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("glpi", GLPI_CFG)
            tool = S.provider("glpi", c, cfg)
            await tool.create(ref_of("autre"), "autre", "x", 3, "ALERT")
            fake.ignore_status = True
            assert await tool.find(ref_of("12:*")) is None
            bad = S.provider("glpi", c, {**cfg, "user_token": "X" * 40})
            with pytest.raises(TicketError, match="ERROR_GLPI_LOGIN_USER_TOKEN") as e:
                await bad.find("HYPHA-0")
            assert e.value.permanent and "X" * 40 not in str(e.value)
    run(go())


@pytest.mark.parametrize("old", [False, True])
def test_redmine_cycle_complet(old):
    fake = FakeRedmine()
    fake.old_redmine = old                       # Redmine avant 5.1 : `is_closed` lu dans /issue_statuses.json

    def assign(i):
        fake.issues[int(i)]["assigned"] = "Chloé Martin"

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("redmine", {**REDMINE_CFG, "change_tracker_id": 4})
            t, _ = await cycle(S.provider("redmine", c, cfg), assign)
            assert t.key == "#1" and t.url == "https://redmine.exemple.fr/issues/1"
            assert fake.issues[1]["status_id"] == 5, "premier statut FERMÉ, pas « Résolu »"
            assert fake.notes[0] == (1, "toujours en alerte")
            ch = S.provider("redmine", c, cfg, "downtime")
            change = await ch.create(ref_of("downtime:4"), "Maintenance", "fenêtre", 4, "ALERT",
                                     window={"start": 1797660000000, "end": 1797663600000})
            row = fake.issues[int(change.id)]
            assert row["tracker_id"] == 4 and row["start_date"] == "2026-12-19" and row["due_date"] == "2026-12-19"
    run(go())


def test_redmine_filtre_ignoré_et_statut_refusé():
    fake = FakeRedmine()

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("redmine", REDMINE_CFG)
            tool = S.provider("redmine", c, cfg)
            await tool.create(ref_of("autre"), "autre", "x", 3, "ALERT")
            fake.ignore_filter = True
            assert await tool.find(ref_of("12:*")) is None
            fake.ignore_filter = False
            stuck = S.provider("redmine", c, {**cfg, "resolve_status_id": 3})      # « Résolu » : pas fermé
            with pytest.raises(TicketError, match="non prise"):
                await stuck.resolve("1", "rétabli")
    run(go())


def test_itop_cycle_affecte_avant_de_resoudre():
    fake = FakeITop()

    def assign(i):
        fake.objs[("UserRequest", int(i))]["agent"] = "Chloé Martin"

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("itop", ITOP_CFG)
            t, _ = await cycle(S.provider("itop", c, cfg), assign)
            assert t.key == "R-000001" and "class=UserRequest&id=1" in t.url
            assert fake.objs[("UserRequest", 1)]["fields"]["urgency"] == "1"
            assert fake.logs[0][2] == "toujours en alerte"
            # Une demande « nouvelle » ne se résout pas sans affectation : équipe et agent sont exigés au réglage.
            for key in ("team_id", "agent_id", "caller_id"):
                with pytest.raises(ValueError, match=key):
                    validate_channel("itop", {k: v for k, v in ITOP_CFG.items() if k != key})
            ch = S.provider("itop", c, cfg, "downtime")
            change = await ch.create(ref_of("downtime:4"), "Maintenance", "fenêtre", 4, "ALERT",
                                     window={"start": 1797660000000, "end": 1797663600000})
            assert ("NormalChange", int(change.id)) in fake.objs
            f = fake.objs[("NormalChange", int(change.id))]["fields"]
            assert f["start_date"] == "2026-12-19 06:00:00" and "team_id" not in f
            after = await ch.resolve(change.id, "maintenance terminée")       # note seule : le cycle reste à l'équipe
            assert after.category == "new" and fake.logs[-1][2] == "maintenance terminée"
    run(go())


def test_itop_identifiants_refusés():
    async def go():
        async with client_for(FakeITop()) as c:
            tool = S.provider("itop", c, validate_channel("itop", {**ITOP_CFG, "password": "faux"}))
            with pytest.raises(TicketError, match="iTop code 1") as e:
                await tool.find("HYPHA-0")
            assert e.value.permanent and "faux" not in str(e.value)
    run(go())


def test_znuny_cycle_complet():
    fake = FakeZnuny()

    def assign(i):
        fake.tickets[int(i)]["Owner"] = "chloe.martin"

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("znuny", {**ZNUNY_CFG, "change_type": "Change"})
            t, _ = await cycle(S.provider("znuny", c, cfg), assign)
            assert t.key == "#20261219000001" and t.url.endswith("/otrs/index.pl?Action=AgentTicketZoom;TicketID=1")
            assert fake.tickets[1]["State"] == "closed successful"
            ch = S.provider("znuny", c, cfg, "downtime")
            change = await ch.create(ref_of("downtime:4"), "Maintenance", "fenêtre", 4, "ALERT")
            assert fake.tickets[int(change.id)]["Type"] == "Change"
            bad = S.provider("znuny", c, {**cfg, "resolve_state": "inconnu"})
            with pytest.raises(TicketError, match="InvalidParameter"):
                await bad.resolve(change.id, "x")
            wrong = S.provider("znuny", c, {**cfg, "password": "faux"})
            with pytest.raises(TicketError, match="AuthFail") as e:
                await wrong.find("HYPHA-0")
            assert e.value.permanent
    run(go())


def test_znuny_mot_de_passe_jamais_dans_une_adresse_et_session_renouvelee():
    """Les GET de Znuny n'ont pas de corps : ils passent par une session, le mot de passe ne figure dans aucune adresse
    (le journal d'accès du serveur la garderait). Session expirée chez Znuny : une nouvelle, une seule fois."""
    from hypha.tickets import znuny as Z
    Z._SESSIONS.clear()
    fake = FakeZnuny()

    async def go():
        async with client_for(fake) as c:
            tool = S.provider("znuny", c, validate_channel("znuny", ZNUNY_CFG))
            t = await tool.create("HYPHA-abc", "Disque plein", "x", 1, "ALERT")
            await tool.get(t.id)
            await tool.get(t.id)
            assert fake.session_creates == 1, "une session réutilisée"
            fake.sessions.clear()                                    # Znuny a oublié la session
            assert (await tool.get(t.id)).id == t.id
            assert fake.session_creates == 2
            assert fake.get_urls and not any("mdp-znuny-1" in u or "Password" in u for u in fake.get_urls)
            other = S.provider("znuny", c, validate_channel("znuny", {**ZNUNY_CFG, "password": "faux"}))
            with pytest.raises(TicketError, match="AuthFail") as e:
                await other.get(t.id)
            assert e.value.permanent and "faux" not in str(e.value)
    run(go())
    Z._SESSIONS.clear()


def test_znuny_exige_un_client():
    with pytest.raises(ValueError, match="customer_user"):
        validate_channel("znuny", {k: v for k, v in ZNUNY_CFG.items() if k != "customer_user"})


def test_znuny_recherche_du_modele_otrs6_en_repli():
    """Le modèle de l'OTRS 6 communautaire cherche en GET /Ticket ; Znuny 6.5 et 7 en POST /Ticket/Search."""
    fake = FakeZnuny(legacy=True)

    async def go():
        async with client_for(fake) as c:
            tool = S.provider("znuny", c, validate_channel("znuny", ZNUNY_CFG))
            t = await tool.create("HYPHA-abc", "Disque plein", "x", 1, "ALERT")
            assert (await tool.find("HYPHA-abc")).id == t.id
            assert await tool.find("HYPHA-zzz") is None
    run(go())


def test_validation_et_secrets_des_nouveaux_outils():
    assert validate_channel("redmine", REDMINE_CFG)["min_state"] == "ALERT"
    assert validate_channel("redmine", {**REDMINE_CFG, "url": "http://redmine.lan"})["url"] == "http://redmine.lan"
    with pytest.raises(ValueError):
        validate_channel("jira", {"url": "http://x.atlassian.net", "email": "a@b.fr", "api_token": "t",
                                  "project_key": "OPS"})
    for kind, cfg, bad in (("redmine", REDMINE_CFG, {"project": "a b"}), ("itop", ITOP_CFG, {"org_id": "x"}),
                           ("itop", ITOP_CFG, {"resolve_stimulus": "rm -rf"}), ("znuny", ZNUNY_CFG, {"webservice": "a/b"}),
                           ("glpi", GLPI_CFG, {"maintenances": "oui"})):
        with pytest.raises(ValueError):
            validate_channel(kind, {**cfg, **bad})
    assert validate_channel("glpi", {**GLPI_CFG, "maintenances": True})["maintenances"] is True
    viewer = Principal(2, None, None, 1, "viewer")
    for kind, cfg, secret in (("redmine", REDMINE_CFG, "api_key"), ("itop", ITOP_CFG, "password"),
                              ("znuny", ZNUNY_CFG, "password")):
        red = _redact({"id": 1, "kind": kind, "config": validate_channel(kind, cfg)}, viewer)["config"]
        assert secret not in red, kind


def test_seuil_des_incidents_et_maintenances():
    assert S.opens({}, "WARN", "incident") and S.opens({}, "ALERT", "downtime")
    assert not S.opens({}, "OK", "incident") and not S.opens({}, "WARN")
    assert S.object_id_of("incident:12") == 12 and S.object_id_of("downtime:4") == 4 and S.object_id_of("12:host:a") is None


def test_ended_par_type_d_objet():
    from datetime import datetime, timedelta, timezone
    now = datetime(2026, 12, 19, 6, tzinfo=timezone.utc)
    base = {"monitor_alive": False, "state_known": False, "monitor_state": None, "incident_status": None,
            "dt_id": None, "dt_enabled": None, "dt_start": None, "dt_end": None, "dt_rec": None}
    # Le code du § 57 jugeait « rétabli » tout lien sans moniteur : un incident ouvert aurait été résolu aussitôt.
    assert not S._ended({**base, "object_type": "incident", "incident_status": "active"}, now)
    assert S._ended({**base, "object_type": "incident", "incident_status": "resolved"}, now)
    assert S._ended({**base, "object_type": "incident"}, now), "incident supprimé"
    future = {**base, "object_type": "downtime", "dt_id": 4, "dt_enabled": True, "dt_start": now + timedelta(hours=1),
              "dt_end": now + timedelta(hours=2)}
    assert not S._ended(future, now)
    assert S._ended({**future, "dt_end": now - timedelta(minutes=1), "dt_start": now - timedelta(hours=1)}, now)
    assert S._ended({**future, "dt_enabled": False}, now) and S._ended({**base, "object_type": "downtime"}, now)
    assert S._ended({**base, "object_type": "alert"}, now), "moniteur supprimé"
