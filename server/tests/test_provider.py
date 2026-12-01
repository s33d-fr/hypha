"""Hébergement (§ 53) sans base : copie des ressources routées dans l'espace du client, API du
fournisseur, accès d'un fournisseur à un espace géré. Une fausse connexion répond et vérifie que
chaque requête reçoit autant de paramètres qu'elle a de `%s`."""
import gzip
import json
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import pytest

import test_routes_nodb  # noqa: F401  (remplace psycopg sur un poste qui ne l'a pas, pose l'environnement)
from conftest import placeholders
from fastapi.testclient import TestClient

from hypha.app import create_app
from hypha.config import get_settings
from hypha.ingest import tenants
from hypha.runtime import Runtime, set_runtime
from hypha.util import generate_api_key, key_hash

NOW = datetime.now(timezone.utc)
INGEST_KEY = generate_api_key()
PROVIDER_KEY = generate_api_key()
APP_KEY = generate_api_key()
TENANT = 7
RESOURCE_AGENT = {"id": "3d1b8f4e-0000-5000-8000-0000000000aa", "version": "0.15.0", "hostname": "s33d-vm-42",
                  "os": "cloud", "via": "6f1c2b8e-0000-4000-8000-000000000001"}


class Cur:
    def __init__(self, rows, log):
        self.rows, self.rowcount, self.log = rows, len(rows), log

    async def fetchall(self):
        return self.rows

    async def fetchone(self):
        return self.rows[0] if self.rows else None

    async def execute(self, sql, params=None):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    @asynccontextmanager
    async def copy(self, sql):
        rows = []

        class Copy:
            async def write_row(self, row):
                rows.append(row)
        yield Copy()
        cols = re.search(r"\((.*)\) FROM STDIN", sql).group(1).split(", ")
        assert all(len(r) == len(cols) for r in rows), sql
        self.log.append(("COPY", sql, rows))


def respond(sql, params):
    s = " ".join(sql.split())
    if "FROM api_keys WHERE key_hash" in s:
        kind = {key_hash(INGEST_KEY): "ingest", key_hash(PROVIDER_KEY): "provider", key_hash(APP_KEY): "app"}
        return [{"id": 1, "org_id": 1, "kind": kind.get(params[0], "ingest"), "revoked": False}]
    if "FROM provider_routes r JOIN orgs p" in s:
        if params[1] == "s33d-vm-42":
            return [{"tenant_org_id": TENANT, "hostname": "web-prod", "provider_name": "S33D"}]
        return []
    if s.startswith("SELECT managed_by FROM orgs WHERE id"):
        return [{"managed_by": 1 if params[0] == TENANT else None}]
    if s.startswith("INSERT INTO hosts"):
        return [{"id": 70 if params[0] == TENANT else 10}]
    if s.startswith("INSERT INTO metric_series"):
        return [{"id": (700 if params[0] == TENANT else 100) + i, "name": n, "tags_hash": h}
                for i, (n, h) in enumerate(zip(params[2], params[4]))]
    if s.startswith("SELECT id FROM users WHERE sub"):
        return []
    if s.startswith("INSERT INTO users"):
        return [{"id": 5}]
    if "JOIN memberships m ON m.org_id = o.id AND m.user_id" in s:
        return []
    if s.startswith("INSERT INTO orgs"):
        return [{"id": TENANT, "slug": "s33d-hosting", "name": "S33D Hosting"}]
    if "settings ? 'default_monitors'" in s:
        return [{"done": False}]
    if s.startswith("INSERT INTO notification_channels"):
        return [{"id": 3}]
    if s.startswith("INSERT INTO monitors"):
        return [{"id": 30}]
    if "SELECT DISTINCT ON (lower(hostname))" in s:
        return [{"name": "s33d-vm-42", "id": 10, "agent_id": RESOURCE_AGENT["id"]}]
    if s.startswith("SELECT tenant_org_id, hostname FROM provider_routes"):
        return []
    if "INSERT INTO api_keys" in s:
        return [{"id": 9, "name": params[1], "kind": params[2], "prefix": params[3], "created_at": NOW,
                 "last_used_at": None, "revoked_at": None, "created_by": None}]
    if s.startswith("DELETE FROM provider_routes"):
        return [{"tenant_org_id": TENANT, "hostname": "web-prod"}]
    return []


class Conn:
    def __init__(self, log):
        self.log = log

    async def execute(self, sql, params=None):
        n = placeholders(sql)
        assert n == len(params or ()), f"{n} %s pour {len(params or ())} paramètres :\n{sql}\n{params}"
        self.log.append(("SQL", sql, params))
        return Cur(respond(sql, params), self.log)

    def cursor(self):
        return Cur([], self.log)

    @asynccontextmanager
    async def transaction(self):
        yield self


class DB:
    def __init__(self):
        self.log, self.state = [], "ok"

    def mark(self, ok):
        self.state = "ok" if ok else "erreur"

    @asynccontextmanager
    async def writer(self, timeout=5.0):
        yield Conn(self.log)

    reader = writer


@pytest.fixture()
def client():
    get_settings.cache_clear()
    db = DB()
    set_runtime(Runtime(settings=get_settings(), db=db))
    c = TestClient(create_app(), raise_server_exceptions=True)
    c.db = db
    yield c
    set_runtime(None)


def post_gz(client, path, body):
    return client.post(path, content=gzip.compress(json.dumps(body).encode()),
                       headers={"Content-Encoding": "gzip", "X-Hypha-Api-Key": INGEST_KEY,
                                "Content-Type": "application/json"})


PROV = {"X-Hypha-Provider-Key": PROVIDER_KEY}


def test_tenant_tags_keep_only_the_vm():
    assert tenants.tenant_tags({"host": "s33d-vm-42", "env": "prod", "virtualbox_host": "hyfra01", "provider": "virtualbox",
                                "device": "sda"}, "web-prod") == {"host": "web-prod", "device": "sda"}
    items = tenants.tenant_check_items([{"name": "vm.state", "status": 2, "tags": {"host": "s33d-vm-42", "parc": "s33d"}},
                                        "rejeté"], "web-prod")
    assert items == [{"name": "vm.state", "status": 2, "tags": {"host": "web-prod"}}]


def test_routed_resource_is_copied_to_the_tenant(client):
    ts = int(NOW.timestamp() * 1000)
    r = post_gz(client, "/api/v1/intake/metrics", {"agent": RESOURCE_AGENT, "series": [
        {"metric": "vm.cpu.usage", "type": "gauge", "unit": "percent",
         "tags": {"host": "s33d-vm-42", "env": "prod", "virtualbox_host": "hyfra01"}, "points": [[ts, 25.0]]}]})
    assert r.status_code == 202, r.text
    series = [e for e in client.db.log if e[0] == "SQL" and e[1].lstrip().startswith("INSERT INTO metric_series")]
    assert [e[2][0] for e in series] == [1, TENANT]
    assert json.loads(series[1][2][3][0]) == {"host": "web-prod"}, "étiquettes du fournisseur retirées"
    tenant_host = [e for e in client.db.log if e[0] == "SQL" and e[1].lstrip().startswith("INSERT INTO hosts")
                   and e[2][0] == TENANT]
    assert tenant_host and tenant_host[0][2][2] == "web-prod" and json.loads(tenant_host[0][2][3]) == {"hosted_by": 1}
    copies = [e for e in client.db.log if e[0] == "COPY"]
    assert [c[2][0][0] for c in copies] == [100, 700]

    r = post_gz(client, "/api/v1/intake/checks", {"agent": RESOURCE_AGENT, "checks": [
        {"ts": ts, "name": "vm.state", "status": 2, "message": "arrêtée brutalement",
         "tags": {"host": "s33d-vm-42", "virtualbox_host": "hyfra01"}}]})
    assert r.status_code == 202, r.text
    checks = [e for e in client.db.log if e[0] == "COPY" and "check_runs" in e[1]]
    assert [c[2][0][0] for c in checks] == [1, TENANT]
    assert json.loads(checks[1][2][0][6]) == {"host": "web-prod"}

    r = post_gz(client, "/api/v1/intake/host", {"agent": RESOURCE_AGENT, "host": {
        "hostname": "s33d-vm-42", "kind": "cloud_resource", "os": "cloud", "cpu_cores": 2,
        "device": {"type": "virtual_machine", "provider": "virtualbox", "parent": "hyfra01", "power_state": "running"}}})
    assert r.status_code == 202, r.text
    upd = [e for e in client.db.log if e[0] == "SQL" and "UPDATE hosts SET hostname = %s, os = 'cloud'" in e[1]]
    assert upd, "fiche du client"
    dev = json.loads(upd[0][2][-3])
    assert dev == {"type": "virtual_machine", "power_state": "running", "provider": "hosting", "service": "S33D",
                   "display_name": "web-prod"}, "ni hyperviseur ni connecteur chez le client"


def test_unrouted_resource_stays_with_the_provider(client):
    ts = int(NOW.timestamp() * 1000)
    agent = {**RESOURCE_AGENT, "hostname": "parc-01"}
    r = post_gz(client, "/api/v1/intake/metrics", {"agent": agent, "series": [
        {"metric": "vm.cpu.usage", "tags": {"host": "parc-01"}, "points": [[ts, 1.0]]}]})
    assert r.status_code == 202
    assert len([e for e in client.db.log if e[0] == "COPY"]) == 1


def test_provider_auth(client):
    assert client.post("/api/v1/provider/routes", json={}).status_code == 401
    r = client.get("/api/v1/provider/routes", headers={"X-Hypha-Provider-Key": APP_KEY})
    assert r.status_code == 403 and r.json()["error"] == "wrong_key_kind"
    r = client.get("/api/v1/monitors", headers={**PROV, "X-Hypha-Tenant": "8"})
    assert r.status_code == 403 and r.json()["error"] == "not_managed"
    r = client.get("/api/v1/monitors", headers={**PROV, "X-Hypha-Tenant": str(TENANT)})
    assert r.status_code == 200, r.text
    r = client.post("/api/v1/provider/routes", headers=PROV,
                    json={"resource": "s33d-vm-42", "tenant_org_id": 8, "hostname": "web-prod"})
    assert r.status_code == 403


def test_provider_tenant_route_checks(client):
    r = client.post("/api/v1/provider/tenants", headers=PROV,
                    json={"sub": "alice", "email": "Alice@Example.org", "name": "Alice", "lang": "en"})
    assert r.status_code == 200, r.text
    assert r.json()["org_id"] == TENANT and r.json()["created"] is True and r.json()["channel_id"] == 3
    sqls = [" ".join(e[1].split()) for e in client.db.log if e[0] == "SQL"]
    assert any(s.startswith("UPDATE orgs SET managed_by = %s") for s in sqls)
    assert any(s.startswith("INSERT INTO memberships") for s in sqls)
    assert any("UPDATE notification_channels SET config = config ||" in s for s in sqls), "canal dans la langue du client"

    r = client.post("/api/v1/provider/routes", headers=PROV,
                    json={"resource": "S33D-VM-42", "tenant_org_id": TENANT, "hostname": "  web-prod "})
    assert r.status_code == 200 and r.json() == {"resource": "s33d-vm-42", "tenant_org_id": TENANT,
                                                 "hostname": "web-prod", "changed": True}
    r = client.post("/api/v1/provider/routes", headers=PROV,
                    json={"resource": "s33d vm", "tenant_org_id": TENANT, "hostname": "x"})
    assert r.status_code in (400, 422)

    r = client.post("/api/v1/provider/checks", headers=PROV, json={"items": [
        {"resource": "s33d-vm-42", "checks": [{"name": "vm.guest", "status": 2, "message": "sans réponse"}]},
        {"resource": "s33d-vm-99", "checks": [{"name": "vm.guest", "status": 0}]}]})
    assert r.status_code == 202 and r.json() == {"written": 1, "unknown": 1}
    copies = [e for e in client.db.log if e[0] == "COPY" and "check_runs" in e[1]]
    assert [c[2][0][0] for c in copies] == [1, TENANT]
    r = client.post("/api/v1/provider/checks", headers=PROV, json={"items": [
        {"resource": "s33d-vm-42", "checks": [{"name": "system.cpu", "status": 0}]}]})
    assert r.status_code in (400, 422), "le fournisseur ne pousse que des contrôles vm.*"

    r = client.post("/api/v1/provider/routes/remove", headers=PROV, json={"resource": "s33d-vm-42"})
    assert r.status_code == 200 and r.json()["removed"] is True
    sqls = [" ".join(e[1].split()) for e in client.db.log if e[0] == "SQL"]
    assert any(s.startswith("DELETE FROM hosts WHERE org_id = %s AND kind = 'cloud_resource'") for s in sqls)

    r = client.post(f"/api/v1/provider/tenants/{TENANT}/ingest-keys", headers=PROV, json={"name": "agent web-prod"})
    assert r.status_code == 201 and r.json()["key"].startswith("hph_")
    r = client.post("/api/v1/provider/tenants/8/ingest-keys", headers=PROV, json={"name": "x"})
    assert r.status_code == 403
