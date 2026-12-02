"""Revue de sécurité du 01/12/2026, D1 (serveur) : le masquage de l'espace s'applique aussi à la ligne
de commande des processus, aux spans, au texte DBM, au RUM, aux événements, à la sortie des actions
et au contexte envoyé au modèle."""
import json

import pytest
from fausse_base import INGEST_KEY, NOW, OWNER, mk  # noqa: F401  (mk : fixture)

from hypha.explain import context as C
from hypha.ingest import extras
from hypha.ingest import sensitive as S
from hypha.runtime import rt

TS = int(NOW.timestamp() * 1000)
KEY = {"X-Hypha-Api-Key": INGEST_KEY}
AGENT = {"id": "6f1c2b8e-0000-4000-8000-000000000001", "version": "0.15.2", "hostname": "web-01", "os": "linux",
         "arch": "amd64"}
SECRETS_ROW = {"id": 1, "name": "Secrets", "builtin": "secrets", "pattern": None, "replacement": "[masqué:secrets]",
               "scope_query": "service:billing", "targets": ["message", "attributes"]}
M = "[masqué:secrets]"


def with_rules(extra=None):
    def respond(s, params):
        if "settings ? 'sensitive_rules_seeded'" in s:
            return [{"done": True}]
        if s.startswith("SELECT id, name, builtin, pattern"):
            return [dict(SECRETS_ROW)]
        return extra(s, params) if extra else None
    return respond


SECRETS = S.compile_rule(SECRETS_ROW)


@pytest.mark.parametrize("cmd, kept", [
    ("mysqldump -uroot -pS3cretPw base", "mysqldump -uroot -p"),
    ("/usr/bin/mysql --host db -u app -pS3cretPw", "-p"),
    ("pg_dump postgresql://hypha_app:S3cretPw@192.0.2.10:5432/hypha", "postgresql://hypha_app:"),
    ("app --db-password=S3cretPw --port 80", "--db-password="),
    ("backup --password S3cretPw --target /srv", "--password "),
    ("sshpass -p S3cretPw ssh admin@host", "sshpass -p "),
    ("redis-cli -h cache -a S3cretPw ping", "-a "),
])
def test_command_line_secret_forms(cmd, kept):
    out, _ = S.mask_text(cmd, [SECRETS])
    assert "S3cretPw" not in out and M in out and kept in out, out


@pytest.mark.parametrize("cmd", ["ssh -p 2222 admin@host", "docker run -p 80:80 nginx", "mysql -P3306 -h db",
                                 "curl https://example.org/a?b=1", "nginx: worker process"])
def test_command_lines_without_secret_are_untouched(cmd):
    assert S.mask_text(cmd, [SECRETS])[0] == cmd


def test_processes_events_dbm_are_masked(mk):
    c = mk(with_rules())
    r = c.post("/api/v1/intake/processes", headers=KEY, json={"agent": AGENT, "ts": TS, "processes": [
        {"pid": 7, "name": "mysqldump", "cmdline": "mysqldump -uroot -pS3cretPw base"},
        {"pid": 8, "name": "nginx", "cmdline": "nginx: worker process"}]})
    assert r.status_code == 202, r.text
    rows = c.db.copies("process_snapshots")[0]
    assert rows[0][7] == f"mysqldump -uroot -p{M} base" and rows[1][7] == "nginx: worker process"
    r = c.post("/api/v1/intake/events", headers=KEY, json={"agent": AGENT, "events": [
        {"ts": TS, "title": "déploiement token=abcdef123456", "text": "Authorization: Bearer abcdefghijkl123"}]})
    assert r.status_code == 202, r.text
    ev = c.db.copies("events")[0][0]
    assert "abcdef123456" not in ev[5] and "abcdefghijkl123" not in ev[6]
    r = c.post("/api/v1/intake/dbm", headers=KEY, json={"agent": AGENT, "queries": [
        {"query_id": "1", "query": "UPDATE users SET password = 'S3cretPw' WHERE id = $1", "calls": 1, "total_ms": 1.0}]})
    assert r.status_code == 202, r.text
    assert "S3cretPw" not in c.db.copies("dbm_queries")[0][0][7]
    # Règle à portée (« service:billing ») : hors journaux, elle s'applique sans sa portée.
    counts = extras.state_of(rt()).sensitive_pending
    assert counts.get((1, 1), 0) >= 4, "remplacements comptés pour la règle"


def test_spans_are_masked_before_error_tracking(mk):
    c = mk(with_rules())
    attrs = [{"key": "http.request.header.authorization", "value": {"stringValue": "Bearer abcdefghijkl123"}},
             {"key": "db.statement", "value": {"stringValue": "SELECT 1 FROM t WHERE password='S3cretPw'"}}]
    doc = {"resourceSpans": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "api"}},
                                                          {"key": "host.name", "value": {"stringValue": "web-01"}}]},
                              "scopeSpans": [{"spans": [{
                                  "traceId": "0af7651916cd43dd8448eb211c80319c", "spanId": "b7ad6b7169203331",
                                  "name": "GET /", "kind": 2, "startTimeUnixNano": str(TS * 1_000_000),
                                  "endTimeUnixNano": str(TS * 1_000_000 + 5_000_000), "attributes": attrs,
                                  "events": [{"name": "exception", "timeUnixNano": str(TS * 1_000_000), "attributes": [
                                      {"key": "exception.type", "value": {"stringValue": "ValueError"}},
                                      {"key": "exception.message", "value": {"stringValue": "password=S3cretPw invalide"}},
                                      {"key": "exception.stacktrace",
                                       "value": {"stringValue": "Traceback\n  connect(postgresql://a:S3cretPw@db/x)"}}]}],
                                  "status": {"code": 2, "message": "échec : password=S3cretPw refusé"}}]}]}]}
    r = c.post("/v1/traces", headers={**KEY, "Content-Type": "application/json"}, content=json.dumps(doc))
    assert r.status_code == 200, r.text
    row = c.db.copies("spans")[0][0]
    stored = json.dumps(row, ensure_ascii=False, default=str)
    assert "S3cretPw" not in stored and "abcdefghijkl123" not in stored
    issues = [p for p in c.db.params_of("INSERT INTO error_issues")]
    assert issues and "S3cretPw" not in json.dumps(issues, ensure_ascii=False, default=str), "problème sans secret"


def test_rum_fields_are_masked(mk):
    def rum(s, params):
        if "FROM rum_apps WHERE client_token" in s:
            return [{"id": 5, "org_id": 1, "name": "site", "settings": {}}]
        return None
    c = mk(with_rules(rum))
    body = {"session_id": "s1", "events": [
        {"type": "view", "ts": TS, "url": "https://www.client.fr/compte?token=abcdef123456"},
        {"type": "error", "ts": TS, "url": "https://www.client.fr/", "name": "Erreur api_key=abcdef123456",
         "attributes": {"authorization": "Bearer abcdefghijkl123", "stack": "at f (app.js:1)"}}]}
    r = c.post("/api/v1/intake/rum?token=pub" + "a" * 32, json=body)
    assert r.status_code == 202, r.text
    rows = c.db.copies("rum_events")[0]
    stored = json.dumps(rows, ensure_ascii=False, default=str)
    assert "abcdef123456" not in stored and "abcdefghijkl123" not in stored
    assert json.loads(rows[1][8])["authorization"] == M


def test_action_output_is_masked_in_base_and_audit(mk):
    def action(s, params):
        if s.startswith("UPDATE agent_actions SET status = %s"):
            return [{"id": 4, "host_id": 10, "kind": "run_script", "params": {}, "status": "succeeded", "exit_code": 0}]
        if s.startswith("SELECT hostname FROM hosts"):
            return [{"hostname": "web-01"}]
        return None
    c = mk(with_rules(action))
    r = c.post("/api/v1/agent/actions/4/result", headers={**KEY, "X-Hypha-Agent-Id": AGENT["id"]},
               json={"status": "succeeded", "exit_code": 0, "output": "connexion postgresql://app:S3cretPw@db/x ok"})
    assert r.status_code == 200, r.text
    upd = c.db.params_of("UPDATE agent_actions SET status = %s")[0]
    assert "S3cretPw" not in upd[2] and M in upd[2]
    audit = c.db.params_of("INSERT INTO hypha.audit_log")[0]
    assert "S3cretPw" not in audit[7]


def test_llm_context_is_masked(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_LLM_URL", "http://127.0.0.1:9")
    sent = {}
    c = mk(with_rules())

    async def fake_collect(conn, org_id, req):
        ctx = C.Context("fr", summary={"host": None})
        ctx.add("subject", "- message: connexion refusée password=S3cretPw pour postgresql://app:Autre1@db/x")
        return ctx

    async def fake_chat(url, model, messages, timeout):
        sent["messages"] = messages
        return "## Cause\nx", 5
    import hypha.api.explain as E
    monkeypatch.setattr(E, "collect", fake_collect)
    monkeypatch.setattr(E, "chat", fake_chat)
    r = c.post("/api/v1/explain", headers=OWNER, json={"kind": "host", "host_id": 10, "lang": "fr"})
    assert r.status_code == 200, r.text
    text = json.dumps(sent["messages"], ensure_ascii=False)
    assert "S3cretPw" not in text and "Autre1" not in text and M in text
    assert not any(s.startswith(("INSERT INTO sensitive_rules", "INSERT INTO events", "UPDATE orgs SET settings"))
                   for s in c.db.sqls()), "chemin en lecture : ni ensemencement ni événement"
