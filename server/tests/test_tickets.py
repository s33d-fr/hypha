"""Outils de tickets (contrat § 57), sans réseau ni base : validation des canaux ServiceNow et Jira, secrets masqués,
clients face à de faux serveurs écrits d'après la doc des éditeurs (19/12/2026), file d'envoi du worker."""
import asyncio
import base64
import json
import re
from urllib.parse import parse_qs, unquote

import httpx
import pytest

import test_routes_nodb  # noqa: F401  (pose l'environnement)
from hypha.api.settings_routes import SECRET_FIELDS, _redact, validate_channel
from hypha.audit import scrub
from hypha.auth.principal import Principal
from hypha.monitors import notify as N
from hypha.tickets import service as S
from hypha.tickets import servicenow as SN
from hypha.tickets.base import TicketError, ref_of
from hypha.tickets.jira import Jira, adf
from hypha.tickets.servicenow import ServiceNow

SN_BASIC = {"url": "https://exemple.service-now.com", "username": "hypha", "password": "mot-de-passe-1"}
JIRA_CLOUD = {"url": "https://exemple.atlassian.net", "email": "ops@exemple.fr", "api_token": "jeton-api-1",
              "project_key": "OPS", "issue_type": "[System] Incident"}
JIRA_DC = {"url": "https://jira.exemple.fr", "deployment": "datacenter", "pat": "pat-secret-1", "project_key": "OPS"}


def run(coro):
    return asyncio.run(coro)


def client_for(fake):
    return httpx.AsyncClient(transport=httpx.MockTransport(fake))


# ── validation ────────────────────────────────────────────────────────────────

def test_validation_servicenow():
    cfg = validate_channel("servicenow", {**SN_BASIC, "resolve_state": 6, "close_code": "Solution provided",
                                          "assignment_group": "abc", "lang": "en"})
    assert cfg["auth"] == "basic" and cfg["min_state"] == "ALERT" and cfg["resolve_state"] == "6" and cfg["lang"] == "en"
    oauth = validate_channel("servicenow", {"url": SN_BASIC["url"], "auth": "oauth", "client_id": "c", "client_secret": "s"})
    assert "password" not in oauth and oauth["client_secret"] == "s"
    for bad in ({**SN_BASIC, "url": "http://exemple.service-now.com"},       # https seulement
                {**SN_BASIC, "password": ""}, {**SN_BASIC, "auth": "kerberos"}, {**SN_BASIC, "resolve_state": "six"},
                {**SN_BASIC, "min_state": "OK"}):
        with pytest.raises(ValueError):
            validate_channel("servicenow", bad)


def test_validation_jira():
    cfg = validate_channel("jira", {**JIRA_CLOUD, "min_state": "WARN", "resolve_transition": "Résoudre"})
    assert cfg["deployment"] == "cloud" and cfg["min_state"] == "WARN" and cfg["issue_type"] == "[System] Incident"
    dc = validate_channel("jira", JIRA_DC)
    assert dc["pat"] == "pat-secret-1" and dc["issue_type"] == "Task" and "api_token" not in dc
    for bad in ({**JIRA_CLOUD, "project_key": "ops"}, {**JIRA_CLOUD, "email": "pas-une-adresse"},
                {**JIRA_CLOUD, "api_token": ""}, {**JIRA_DC, "pat": None}, {**JIRA_CLOUD, "deployment": "server"}):
        with pytest.raises(ValueError):
            validate_channel("jira", bad)


def test_secrets_masques_pour_un_lecteur_et_dans_l_audit():
    assert {"password", "client_secret", "api_token", "pat"} <= set(SECRET_FIELDS)
    viewer = Principal(2, None, None, 1, "viewer")
    for kind, cfg in (("servicenow", SN_BASIC), ("jira", JIRA_CLOUD), ("jira", JIRA_DC)):
        row = {"id": 1, "kind": kind, "config": validate_channel(kind, cfg)}
        red = _redact(row, viewer)["config"]
        seen = json.dumps(red)
        for secret in ("mot-de-passe-1", "jeton-api-1", "pat-secret-1"):
            assert secret not in seen
        assert red["url"].endswith("/…")
        audited = json.dumps(scrub(row["config"]))
        for secret in ("mot-de-passe-1", "jeton-api-1", "pat-secret-1"):
            assert secret not in audited


# ── ServiceNow ────────────────────────────────────────────────────────────────

class FakeServiceNow:
    """Instance réduite : Table API sur `incident`, valeurs rendues avec sysparm_display_value=all, en-têtes Accept et
    Content-Type exigés (400 sinon, comme la doc le dit), état « résolu » = 6 et code de résolution obligatoire."""

    CLOSE_CODES = {"Solution provided", "Resolved by caller"}

    def __init__(self, auth="basic"):
        self.rows, self.notes, self.auth = {}, [], auth
        self.token_requests = 0
        self.ignore_query = False          # comme une instance qui ne comprend pas une partie de la requête
        self.ignore_active = False         # idem pour la seule partie active=true
        self.refuse_resolve = False        # 200 sans rien changer
        self.calls = []
        self.choices_readable = True       # le compte d'intégration peut lire sys_choice

    def _shape(self, row):
        out = {k: {"value": v, "display_value": v} for k, v in row.items()}
        out["state"]["display_value"] = {"1": "New", "2": "In Progress", "6": "Resolved"}.get(row["state"], row["state"])
        out["assigned_to"] = {"value": "u1" if row["assigned_to"] else "", "display_value": row["assigned_to"]}
        return out

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.calls.append((req.method, req.url.path))
        if req.url.path == "/oauth_token.do":
            form = parse_qs(req.content.decode())
            assert form["grant_type"] == ["client_credentials"]
            self.token_requests += 1
            return httpx.Response(200, json={"access_token": "jeton-oauth", "expires_in": 1800})
        if self.auth == "basic":
            expected = "Basic " + base64.b64encode(b"hypha:mot-de-passe-1").decode()
            if req.headers.get("Authorization") != expected:
                return httpx.Response(401, json={"error": {"message": "User Not Authenticated"}, "status": "failure"})
        elif req.headers.get("Authorization") != "Bearer jeton-oauth":
            return httpx.Response(401, json={"error": {"message": "User Not Authenticated"}, "status": "failure"})
        if req.headers.get("Accept") != "application/json" or (
                req.method in ("POST", "PATCH") and req.headers.get("Content-Type") != "application/json"):
            return httpx.Response(400, json={"error": {"message": "Accept et Content-Type exigés"}})
        if req.url.path == "/api/now/table/sys_choice":
            if not self.choices_readable:
                return httpx.Response(403, json={"error": {"message": "Operation Failed", "detail": "ACL"}, "status": "failure"})
            assert "element=close_code" in req.url.params["sysparm_query"]
            return httpx.Response(200, json={"result": [{"value": v} for v in sorted(self.CLOSE_CODES)]})
        m = re.match(r"^/api/now/table/incident(?:/(\w+))?$", req.url.path)
        assert m, req.url.path
        sys_id = m.group(1)
        if req.method == "GET" and not sys_id:
            q = req.url.params["sysparm_query"]
            ref = re.search(r"correlation_id=([\w-]+)", q).group(1)
            rows = [r for r in self.rows.values() if (self.ignore_active or r["active"] == "true")
                    and (self.ignore_query or r["correlation_id"] == ref)]
            return httpx.Response(200, json={"result": [self._shape(r) for r in rows]})
        if req.method == "POST":
            body = json.loads(req.content)
            sid = f"s{len(self.rows) + 1:031d}"
            self.rows[sid] = {"sys_id": sid, "number": f"INC00{len(self.rows) + 10001}", "state": "1", "active": "true",
                              "assigned_to": "", "correlation_id": body.get("correlation_id", ""), "body": body}
            return httpx.Response(201, json={"result": self._shape({k: v for k, v in self.rows[sid].items() if k != "body"})})
        row = self.rows.get(sys_id)
        if not row:
            return httpx.Response(404, json={"error": {"message": "No Record found"}})
        if req.method == "PATCH":
            body = json.loads(req.content)
            if "work_notes" in body:
                self.notes.append((sys_id, body["work_notes"]))
            if body.get("state") and not self.refuse_resolve:
                if body.get("close_code") not in self.CLOSE_CODES:
                    return httpx.Response(403, json={"error": {"message": "Operation Failed", "detail": "Data Policy Exception: "
                                                               "\n\tThe following fields are mandatory: Resolution code"},
                                                     "status": "failure"})
                row["state"], row["active"] = body["state"], "true"
            return httpx.Response(200, json={"result": {"sys_id": {"value": sys_id}}})
        return httpx.Response(200, json={"result": self._shape({k: v for k, v in row.items() if k != "body"})})


def test_servicenow_cycle_complet():
    fake = FakeServiceNow()

    async def go():
        async with client_for(fake) as c:
            sn = ServiceNow(c, validate_channel("servicenow", SN_BASIC))
            ref = ref_of("12:host:app1")
            assert await sn.find(ref) is None
            t = await sn.create(ref, "[HYPHA] [ALERT] [P1] Disque plein", "corps", 1, "ALERT")
            assert t.key.startswith("INC") and t.category == "new" and "sys_id%3D" in t.url
            row = fake.rows[t.id]["body"]
            assert row["correlation_id"] == ref and row["urgency"] == "1" and row["impact"] == "1"
            assert ref in row["short_description"] and len(row["short_description"]) <= 160
            again = await sn.find(ref)
            assert again and again.id == t.id
            await sn.comment(t.id, "toujours en alerte")
            done = await sn.resolve(t.id, "rétabli")
            assert done.category == "done" and done.status == "Resolved"
            assert await sn.find(ref) is None
            fake.ignore_active = True               # l'instance ne comprend pas active=true : rend l'incident résolu
            assert await sn.find(ref) is None, "une seconde alerte du même groupe ne reprend pas l'incident résolu"
            second = await sn.create(ref, "[HYPHA] [ALERT] [P1] Disque plein", "corps", 1, "ALERT")
            assert second.id != t.id and (await sn.find(ref)).id == second.id
            fake.ignore_active = False
            return t
    run(go())
    assert fake.notes == [(next(iter(fake.rows)), "toujours en alerte")]


def test_servicenow_code_de_resolution_lu_sur_l_instance():
    """Instance de développeur du 19/12/2026 : « Solution provided » n'existe plus, la politique de données exige
    le code. Sans code réglé, HYPHA prend un code actif de l'instance ; la raison du refus est rendue entière."""
    from hypha.tickets import servicenow as SNmod
    SNmod._close_codes.clear()
    fake = FakeServiceNow()
    fake.CLOSE_CODES = {"Known error", "Workaround provided", "Resolved by caller", "Resolved – Fixed Without Action",
                        "Resolved – Permanent Fix Applied", "Duplicate", "Resolved by problem"}

    async def go():
        async with client_for(fake) as c:
            sn = ServiceNow(c, validate_channel("servicenow", SN_BASIC))
            t = await sn.create(ref_of("1:*"), "x", "x", 1, "ALERT")
            assert (await sn.resolve(t.id, "rétabli")).category == "done"
            assert SNmod._close_codes[sn.base] == "Resolved – Permanent Fix Applied"
            bad = ServiceNow(c, validate_channel("servicenow", {**SN_BASIC, "close_code": "Solution provided"}))
            t2 = await bad.create(ref_of("2:*"), "x", "x", 1, "ALERT")
            with pytest.raises(TicketError, match="Operation Failed : Data Policy Exception: The following fields are mandatory"):
                await bad.resolve(t2.id, "x")
            SNmod._close_codes.clear()
            fake.choices_readable = False          # compte au seul rôle itil : liste illisible, codes connus essayés
            t3 = await sn.create(ref_of("3:*"), "x", "x", 1, "ALERT")
            assert (await sn.resolve(t3.id, "x")).category == "done"
            assert SNmod._close_codes[sn.base] == "Resolved – Permanent Fix Applied"
            fake.CLOSE_CODES = {"Workaround provided"}   # code gardé devenu refusé : la liste entière, une fois
            t4 = await sn.create(ref_of("4:*"), "x", "x", 1, "ALERT")
            assert (await sn.resolve(t4.id, "x")).category == "done"
            assert SNmod._close_codes[sn.base] == "Workaround provided"
            fake.CLOSE_CODES = {"Code maison"}           # aucun code connu : le refus est dit, rien n'est gardé
            t5 = await sn.create(ref_of("5:*"), "x", "x", 1, "ALERT")
            with pytest.raises(TicketError, match="Resolution code"):
                await sn.resolve(t5.id, "x")
    run(go())
    SNmod._close_codes.clear()


def test_servicenow_requete_ignoree_et_resolution_non_prise():
    fake = FakeServiceNow()

    async def go():
        async with client_for(fake) as c:
            sn = ServiceNow(c, validate_channel("servicenow", SN_BASIC))
            other = await sn.create(ref_of("autre"), "autre", "x", 3, "ALERT")
            fake.ignore_query = True                  # l'instance rend tous les incidents actifs
            assert await sn.find(ref_of("12:*")) is None, "un incident d'un autre objet ne doit jamais être repris"
            fake.refuse_resolve = True
            with pytest.raises(TicketError) as e:
                await sn.resolve(other.id, "rétabli")
            assert e.value.permanent and "non prise" in str(e.value)
            fake.refuse_resolve = False
            bad = ServiceNow(c, validate_channel("servicenow", {**SN_BASIC, "close_code": "Fixed by magic"}))
            with pytest.raises(TicketError) as e:
                await bad.resolve(other.id, "rétabli")
            assert "Resolution code" in str(e.value) and "mot-de-passe" not in str(e.value)
    run(go())


def test_servicenow_oauth_jeton_reutilise():
    fake = FakeServiceNow(auth="oauth")
    SN._tokens.clear()

    async def go():
        async with client_for(fake) as c:
            cfg = validate_channel("servicenow", {"url": SN_BASIC["url"], "auth": "oauth", "client_id": "c",
                                                  "client_secret": "s"})
            sn = ServiceNow(c, cfg)
            t = await sn.create(ref_of("x"), "titre", "corps", None, "WARN")
            await sn.get(t.id)
            await sn.comment(t.id, "note")
    run(go())
    assert fake.token_requests == 1


def test_429_rend_le_delai_demande():
    async def go():
        def fake(req):
            return httpx.Response(429, headers={"Retry-After": "42"}, json={"error": {"message": "Too Many Requests"}})
        async with client_for(fake) as c:
            with pytest.raises(TicketError) as e:
                await ServiceNow(c, validate_channel("servicenow", SN_BASIC)).find("HYPHA-0000000000")
            return e.value
    err = run(go())
    assert err.retry_after == 42 and not err.permanent
    assert S._delay(1, err) == 60 and S._delay(1, TicketError("x", retry_after=300)) == 300


# ── Jira ──────────────────────────────────────────────────────────────────────

class FakeJira:
    """Jira réduit : Cloud (v3, ADF, Basic, /search/jql) ou Data Center (v2, chaînes, Bearer, /search) ;
    workflow À faire → En cours → Terminé, la transition vers « done » exige une résolution."""

    def __init__(self, cloud=True):
        self.cloud, self.issues, self.comments, self.transitions_done = cloud, {}, [], []
        self.api = "/rest/api/3" if cloud else "/rest/api/2"

    def _status(self, cat):
        return {"name": {"new": "À faire", "indeterminate": "En cours", "done": "Terminé"}[cat],
                "statusCategory": {"key": cat}}

    def __call__(self, req: httpx.Request) -> httpx.Response:
        auth = req.headers.get("Authorization", "")
        if self.cloud:
            ok = auth == "Basic " + base64.b64encode(b"ops@exemple.fr:jeton-api-1").decode()
        else:
            ok = auth == "Bearer pat-secret-1"
        if not ok:
            return httpx.Response(401, json={"errorMessages": ["Client must be authenticated"]})
        path = req.url.path
        assert path.startswith(self.api), path
        path = path[len(self.api):]
        if path == "/issue" and req.method == "POST":
            f = json.loads(req.content)["fields"]
            assert isinstance(f["description"], dict if self.cloud else str)
            if self.cloud:
                assert f["description"]["type"] == "doc" and f["description"]["version"] == 1
            key = f"{f['project']['key']}-{len(self.issues) + 1}"
            self.issues[key] = {"id": str(10000 + len(self.issues)), "key": key,
                                "fields": {"status": self._status("new"), "assignee": None, "labels": f["labels"],
                                           "summary": f["summary"], "issuetype": f["issuetype"]}}
            return httpx.Response(201, json={"id": self.issues[key]["id"], "key": key, "self": "x"})
        if (path == "/search/jql" and self.cloud and req.method == "POST") or (path == "/search" and not self.cloud):
            jql = json.loads(req.content)["jql"] if self.cloud else req.url.params["jql"]
            label = re.search(r'labels = "([^"]+)"', jql).group(1)
            hits = [i for i in self.issues.values() if label in i["fields"]["labels"]
                    and i["fields"]["status"]["statusCategory"]["key"] != "done"]
            return httpx.Response(200, json={"issues": hits})
        m = re.match(r"^/issue/([\w-]+)(?:/(comment|transitions))?$", path)
        assert m, path
        issue = self.issues.get(unquote(m.group(1)))
        if not issue:
            return httpx.Response(404, json={"errorMessages": ["Issue does not exist"]})
        if m.group(2) == "comment":
            body = json.loads(req.content)["body"]
            assert isinstance(body, dict if self.cloud else str)
            self.comments.append((issue["key"], body))
            return httpx.Response(201, json={"id": "1"})
        if m.group(2) == "transitions" and req.method == "GET":
            assert req.url.params.get("expand") == "transitions.fields"
            return httpx.Response(200, json={"transitions": [
                {"id": "11", "name": "Commencer", "to": {"statusCategory": {"key": "indeterminate"}}, "fields": {}},
                {"id": "31", "name": "Terminer", "to": {"statusCategory": {"key": "done"}},
                 "fields": {"resolution": {"required": True, "allowedValues": [{"name": "Terminé"}, {"name": "Corrigé"}]}}}]})
        if m.group(2) == "transitions":
            body = json.loads(req.content)
            if body["transition"]["id"] == "31":
                if "resolution" not in (body.get("fields") or {}):
                    return httpx.Response(400, json={"errorMessages": [], "errors": {"resolution": "obligatoire"}})
                issue["fields"]["status"] = self._status("done")
            self.transitions_done.append((issue["key"], body))
            return httpx.Response(204)
        return httpx.Response(200, json=issue)


@pytest.mark.parametrize("cloud", [True, False])
def test_jira_cycle_complet(cloud):
    fake = FakeJira(cloud)

    async def go():
        async with client_for(fake) as c:
            j = Jira(c, validate_channel("jira", JIRA_CLOUD if cloud else JIRA_DC))
            ref = ref_of("7:*")
            assert await j.find(ref) is None
            t = await j.create(ref, "[HYPHA] [ALERT] Base injoignable", "ligne 1\n\nligne 2", 2, "ALERT")
            assert t.key == "OPS-1" and t.url.endswith("/browse/OPS-1") and t.category == "new"
            assert fake.issues["OPS-1"]["fields"]["labels"] == ["hypha", ref]
            assert (await j.find(ref)).key == "OPS-1"
            await j.comment(t.key, "toujours là")
            done = await j.resolve(t.key, "rétabli")
            assert done.category == "done"
            assert await j.find(ref) is None
    run(go())
    key, body = fake.transitions_done[-1]
    assert body["fields"]["resolution"] == {"name": "Terminé"} and len(fake.comments) == 2


def test_jira_transition_nommee_absente():
    fake = FakeJira()

    async def go():
        async with client_for(fake) as c:
            j = Jira(c, validate_channel("jira", {**JIRA_CLOUD, "resolve_transition": "Fermer"}))
            t = await j.create(ref_of("a"), "titre", "corps", None, "ALERT")
            with pytest.raises(TicketError) as e:
                await j.resolve(t.key, "rétabli")
            assert "Commencer" in str(e.value) and "Terminer" in str(e.value)
    run(go())


def test_adf_paragraphes():
    doc = adf("un\n\n deux \n")
    assert [p["content"][0]["text"] for p in doc["content"]] == ["un", " deux "]
    assert adf("")["content"] == [{"type": "paragraph", "content": []}]


# ── bouton « Tester » et file d'envoi ─────────────────────────────────────────

def test_essai_du_canal_ouvre_puis_resout():
    fake = FakeServiceNow()
    chan = {"id": 4, "kind": "servicenow", "name": "SN", "config": validate_channel("servicenow", SN_BASIC)}
    n = N.Notice(chan, {"id": 0, "name": "Essai"}, "*", "WARN", None, None, "essai", "https://hypha", kind="test")

    async def go():
        async with client_for(fake) as c:
            return await N.send(None, c, n)
    detail = run(go())
    assert "ouvert puis résolu" in detail and len(fake.rows) == 1
    assert next(iter(fake.rows.values()))["state"] == "6"


class FakeConn:
    def __init__(self):
        self.sql = []

    async def execute(self, q, params=None):
        assert q.count("%s") == len(params or ())
        self.sql.append((q, params))


def test_enqueue_dans_la_transaction():
    sn = {"id": 4, "kind": "servicenow", "name": "SN", "config": {}}
    mail = {"id": 5, "kind": "email", "name": "Courriel", "config": {"to": ["a@b.fr"]}}
    mon = {"id": 12, "name": "Disque", "type": "metric", "priority": 2}
    notices = [N.Notice(sn, mon, "host:app1", "ALERT", "OK", 97.0, "plein", "https://h/#/monitors/12"),
               N.Notice(mail, mon, "host:app1", "ALERT", "OK", 97.0, "plein", "https://h/#/monitors/12"),
               N.Notice(sn, mon, "host:app1", "ALERT", None, 97.0, "instable", "u", kind="flapping")]
    conn = FakeConn()
    rest = run(S.enqueue(conn, 1, notices))
    assert [n.channel["kind"] for n in rest] == ["email"]
    assert len(conn.sql) == 2
    params = conn.sql[0][1]
    assert params[:4] == (1, 4, "alert", "12:host:app1")
    stored = json.loads(params[4])
    assert stored["state"] == "ALERT" and stored["monitor"]["priority"] == 2 and "config" not in json.dumps(stored)
    back = S.notice_of(sn, stored)
    assert back.key == "12:host:app1" and back.subject.startswith("[HYPHA] [ALERT] [P2] Disque")


def test_seuil_d_ouverture():
    assert S.opens({}, "ALERT") and not S.opens({}, "WARN") and not S.opens({}, "NODATA")
    assert S.opens({"min_state": "WARN"}, "WARN") and S.opens({"min_state": "WARN"}, "NODATA")
    assert not S.opens({"min_state": "WARN"}, "OK")
