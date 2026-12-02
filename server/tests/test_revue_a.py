"""Revue de sécurité du 01/12/2026, constats A2 (actions signées), A3 (approbation humaine), A4
(secret propre à chaque agent) et A5 (rattachement d'un agent à une organisation), exercés sans
base : fausse connexion à règles (test_s2_routes), aucun réseau."""
import base64
import hashlib
import json
from datetime import timedelta

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from test_s2_routes import AGENT, AGENT_ID, APP_KEY, DB, INGEST_KEY, NOW, post_gz

from fastapi.testclient import TestClient  # noqa: E402

from hypha.actions import signing  # noqa: E402
from hypha.app import create_app  # noqa: E402
from hypha.config import get_settings  # noqa: E402
from hypha.ingest import identity  # noqa: E402
from hypha.runtime import Runtime, set_runtime  # noqa: E402

APP = {"X-Hypha-App-Key": APP_KEY}
SID_ALICE = "a" * 43
SID_BOB = "b" * 43
SECRET_HEX = "5e" * 32
AGENT_SECRET = "secret-propre-de-l-agent-0123456789abcdefgh"


def _session(s, params):
    users = {SID_ALICE: (1, "alice@example.org"), SID_BOB: (2, "bob@example.org")}
    uid, email = users.get(params[0], (None, None))
    return [{"id": params[0], "user_id": uid, "org_id": 1, "email": email, "name": email, "role": "owner"}] if uid else []


def _make(monkeypatch, secret: str | None):
    if secret is None:
        monkeypatch.delenv("HYPHA_SECRET", raising=False)
    else:
        monkeypatch.setenv("HYPHA_SECRET", secret)
    get_settings.cache_clear()
    db = DB()
    set_runtime(Runtime(settings=get_settings(), db=db))
    db.on("FROM sessions s JOIN users u", fn=_session)
    client = TestClient(create_app(), raise_server_exceptions=True,
                   headers={"Origin": "https://hypha.s33d.fr"})   # écritures par cookie : origine de l'interface (revue B3)
    client.db = db
    return client


@pytest.fixture()
def c(monkeypatch):
    client = _make(monkeypatch, SECRET_HEX)
    yield client
    set_runtime(None)
    get_settings.cache_clear()


@pytest.fixture()
def c_nosecret(monkeypatch):
    client = _make(monkeypatch, None)
    yield client
    set_runtime(None)
    get_settings.cache_clear()


def as_user(client, sid):
    client.cookies.set("__Host-hypha_session", sid)   # nom du cookie en HTTPS (revue B3)
    return client


def audits(db, action=None, object_type=None):
    out = []
    for e in db.sql("INSERT INTO hypha.audit_log"):
        p = e[2]
        if (action is None or p[3] == action) and (object_type is None or p[4] == object_type):
            out.append(p)
    return out


# ── actions en attente, clé d'approbation en mémoire ───────────────────────────

def _actions(db, status="pending_approval", proposed_by=1, four_eyes=False):
    st = {"status": status}
    keys: dict = {}

    def load(s, params):
        return [{"id": 5, "host_id": 10, "hostname": "web-01", "agent_id": AGENT_ID, "kind": "restart_service",
                 "params": {"unit": "nginx.service"}, "reason": "", "origin": {}, "status": st["status"],
                 "proposed_by": proposed_by, "proposed_by_email": "alice@example.org", "proposed_by_ai": False,
                 "approved_by": None, "approved_by_email": None, "approved_at": None, "sent_at": None,
                 "finished_at": None, "exit_code": None, "output": "", "expires_at": NOW + timedelta(hours=1),
                 "created_at": NOW, "signing_key_id": None}]

    def approve(s, params):
        if st["status"] != "pending_approval":
            return []
        st["status"] = "approved"
        return [{"id": 5, "agent_id": AGENT_ID, "host_id": 10, "kind": "restart_service",
                 "params": {"unit": "nginx.service"}, "expires_at": NOW + timedelta(minutes=10), "approved_at": NOW,
                 "proposed_by": proposed_by}]

    def insert_key(s, params):
        keys.setdefault(params[0], {"key_id": params[1], "public_key": params[2], "private_key_enc": params[3]})
        return []

    db.on("FROM agent_actions a LEFT JOIN hosts h", fn=load)
    db.on("UPDATE agent_actions SET status = 'approved'", fn=approve)
    db.on("INSERT INTO org_signing_keys", fn=insert_key)
    db.on("FROM org_signing_keys WHERE org_id", fn=lambda s, p: [keys[p[0]]] if p[0] in keys else [])
    db.on("SELECT settings FROM orgs WHERE id = %s", rows=[{"settings": {"actions_four_eyes": four_eyes}}])
    return st, keys


# ── A3 : approbation par une session seulement, quatre yeux en option ──────────

def test_approve_reject_upgrade_need_a_session(c):
    _actions(c.db)
    r = c.post("/api/v1/actions/5/approve", headers=APP)
    assert r.status_code == 403 and r.json()["error"] == "session_required", r.text
    assert c.post("/api/v1/actions/5/reject", headers=APP).status_code == 403
    r = c.post("/api/v1/fleet/upgrade", headers=APP, json={"all": True, "version": "0.4.0"})
    assert r.status_code == 403 and r.json()["error"] == "session_required"
    assert c.put("/api/v1/actions/settings", headers=APP, json={"four_eyes": False}).status_code == 403
    assert c.post("/api/v1/fleet/reset-identity", headers=APP, json={"agent_id": AGENT_ID}).status_code == 403
    assert not c.db.sql("UPDATE agent_actions SET status = 'approved'")
    # Session d'un administrateur : le parcours « proposer puis approuver » d'un admin seul reste permis.
    c.db.on("UPDATE agents SET target_version = %s", rows=[{"id": AGENT_ID}])
    r = as_user(c, SID_ALICE).post("/api/v1/fleet/upgrade", json={"all": True, "version": "0.4.0"})
    assert r.status_code == 200 and r.json()["updated"] == 1
    r = c.post("/api/v1/actions/5/approve")
    assert r.status_code == 200, r.text
    assert audits(c.db, "approve", "action")


def test_four_eyes(c):
    _actions(c.db, proposed_by=1, four_eyes=True)
    r = as_user(c, SID_ALICE).post("/api/v1/actions/5/approve")
    assert r.status_code == 403 and r.json()["error"] == "four_eyes_required", r.text
    assert not c.db.sql("UPDATE agent_actions SET status = 'approved'")
    assert as_user(c, SID_BOB).post("/api/v1/actions/5/approve").status_code == 200


def test_action_settings(c):
    _actions(c.db)
    body = c.get("/api/v1/actions/settings", headers=APP).json()
    assert body["four_eyes"] is False and body["signing"]["enabled"] is True
    key = body["signing"]["key"]
    assert key["key_id"].startswith("ed25519:") and len(base64.b64decode(key["public_key"])) == 32
    r = as_user(c, SID_ALICE).put("/api/v1/actions/settings", json={"four_eyes": True})
    assert r.status_code == 200 and r.json() == {"four_eyes": True}
    upd = c.db.sql("UPDATE orgs SET settings = settings || %s::jsonb")[-1]
    assert json.loads(upd[2][0]) == {"actions_four_eyes": True}
    assert audits(c.db, "update", "org_settings")
    assert c.put("/api/v1/actions/settings", json={"four_eyes": "oui"}).status_code == 400


# ── A2 : signature à l'approbation, livraison avec la clé annoncée ─────────────

def test_approval_is_signed_and_delivered(c):
    st, keys = _actions(c.db)
    r = as_user(c, SID_ALICE).post("/api/v1/actions/5/approve")
    assert r.status_code == 200, r.text
    upd = c.db.sql("UPDATE agent_actions SET signed_payload = %s")[0][2]
    payload, signature, key_id = upd[0], upd[1], upd[2]
    key = keys[1]
    assert key_id == key["key_id"]
    # Clé privée jamais en clair : chiffrée, et indéchiffrable avec un autre secret ou une autre organisation.
    raw_pub = base64.b64decode(key["public_key"])
    assert raw_pub not in bytes(key["private_key_enc"])
    with pytest.raises(Exception):
        signing.decrypt_private(bytes.fromhex("11" * 32), 1, key["private_key_enc"])
    with pytest.raises(Exception):
        signing.decrypt_private(bytes.fromhex(SECRET_HEX), 2, key["private_key_enc"])
    Ed25519PublicKey.from_public_bytes(raw_pub).verify(base64.b64decode(signature), payload.encode())
    p = json.loads(payload)
    assert p["id"] == 5 and p["agent_id"] == AGENT_ID and p["org_id"] == 1 and p["kind"] == "restart_service"
    assert p["params"] == {"unit": "nginx.service"} and p["approved_by"] == 1 and p["key_id"] == key_id
    assert isinstance(p["expires_at"], int) and p["v"] == 1
    assert payload == signing.canonical(p)

    # Livraison : octets signés tels quels, et clé publique annoncée (agent qui accepte des actions).
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"host_id": 10, "target_version": None, "hostname": "web-01",
                                                       "capabilities": {"actions": {"enabled": True}}}])
    c.db.on("UPDATE agent_actions SET status = 'sent'", rows=[{
        "id": 5, "kind": "restart_service", "params": {"unit": "nginx.service"}, "expires_at": NOW,
        "signed_payload": payload, "signature": signature, "signing_key_id": key_id}])
    hdr = {"X-Hypha-Api-Key": INGEST_KEY, "X-Hypha-Agent-Id": AGENT_ID}
    body = c.get("/api/v1/agent/control", headers=hdr).json()
    a = body["actions"][0]
    assert a["signed"] == payload and a["signature"] == signature and a["key_id"] == key_id
    assert body["signing_key"] == {"key_id": key_id, "public_key": key["public_key"], "algorithm": "ed25519"}


def test_unsigned_approval_never_delivered(c):
    """Une ligne passée à « approved » en base, sans signature valable, n'atteint aucun agent (même un
    agent 0.15.x ou pas encore épinglé) : échec et audit."""
    st, keys = _actions(c.db)
    key = c.get("/api/v1/actions/settings", headers=APP).json()["signing"]["key"]
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"host_id": 10, "target_version": None, "hostname": "web-01",
                                                       "capabilities": {"actions": {"enabled": True}}}])
    forged = signing.canonical({"v": 1, "id": 8, "org_id": 1, "agent_id": AGENT_ID, "kind": "stop_service",
                                "params": {"unit": "sshd.service"}, "key_id": key["key_id"]})
    c.db.on("UPDATE agent_actions SET status = 'sent'", rows=[
        {"id": 7, "kind": "stop_service", "params": {"unit": "sshd.service"}, "expires_at": NOW,
         "signed_payload": None, "signature": None, "signing_key_id": None},
        {"id": 8, "kind": "stop_service", "params": {"unit": "sshd.service"}, "expires_at": NOW,
         "signed_payload": forged, "signature": base64.b64encode(b"\0" * 64).decode(), "signing_key_id": key["key_id"]}])
    body = c.get("/api/v1/agent/control", headers=CTRL).json()
    assert body["actions"] == [] and body["signing_key"]["key_id"] == key["key_id"]
    failed = c.db.sql("UPDATE agent_actions SET status = 'failed'")
    assert [f[2][1] for f in failed] == [7, 8] and "sans signature" in failed[0][2][0] and "fausse" in failed[1][2][0]
    assert len(audits(c.db, "refuse_delivery", "action")) == 2


def test_forged_key_row_not_announced(c):
    """Une ligne org_signing_keys dont le serveur ne détient pas la partie privée n'est jamais annoncée."""
    st, keys = _actions(c.db)
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    mine, theirs = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    raw = mine.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    pub_theirs = theirs.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    keys[1] = {"key_id": signing.key_id_of(pub_theirs), "public_key": base64.b64encode(pub_theirs).decode(),
               "private_key_enc": signing.encrypt_private(bytes.fromhex(SECRET_HEX), 1, raw)}
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"host_id": 10, "target_version": None, "hostname": "web-01",
                                                       "capabilities": {"actions": {"enabled": True}}}])
    assert "signing_key" not in c.get("/api/v1/agent/control", headers=CTRL).json()
    assert c.get("/api/v1/actions/settings", headers=APP).json()["signing"]["key"] is None


def test_undecipherable_key_refuses_approval(c, monkeypatch):
    st, keys = _actions(c.db)
    keys[1] = {"key_id": "ed25519:0000", "public_key": base64.b64encode(b"\0" * 32).decode(),
               "private_key_enc": signing.encrypt_private(bytes.fromhex("11" * 32), 1, b"\1" * 32)}
    r = as_user(c, SID_ALICE).post("/api/v1/actions/5/approve")
    assert r.status_code == 503 and r.json()["error"] == "signing_unavailable", r.text
    assert not c.db.sql("UPDATE agent_actions SET signed_payload")


def test_without_hypha_secret_actions_stay_unsigned(c_nosecret):
    c = c_nosecret
    _actions(c.db)
    assert as_user(c, SID_ALICE).post("/api/v1/actions/5/approve").status_code == 200
    assert not c.db.sql("UPDATE agent_actions SET signed_payload") and not c.db.sql("INSERT INTO org_signing_keys")
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"host_id": 10, "target_version": None, "hostname": "web-01",
                                                       "capabilities": {"actions": {"enabled": True}}}])
    body = c.get("/api/v1/agent/control", headers={"X-Hypha-Api-Key": INGEST_KEY, "X-Hypha-Agent-Id": AGENT_ID}).json()
    assert "signing_key" not in body


# ── A4 : secret propre, émis au contrôle, exigé une fois confirmé ──────────────

def _agent_row(db, org_id=1, secret=None, confirmed=False):
    h = hashlib.sha256(secret.encode()).digest() if secret else None
    db.on("SELECT org_id, secret_hash", rows=[{"org_id": org_id, "secret_hash": h, "confirmed": confirmed}])


CTRL = {"X-Hypha-Api-Key": INGEST_KEY, "X-Hypha-Agent-Id": AGENT_ID}


def test_secret_issued_only_on_request(c):
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"host_id": 10, "target_version": None, "hostname": "web-01",
                                                       "capabilities": {}}])
    c.db.on("UPDATE agents SET secret_hash = %s", rows=[{"id": AGENT_ID}])
    # Agent 0.15.2 : ne demande rien, ne reçoit rien.
    assert "agent_secret" not in c.get("/api/v1/agent/control", headers=CTRL).json()
    assert not c.db.sql("UPDATE agents SET secret_hash = %s")
    body = c.get("/api/v1/agent/control", headers={**CTRL, "X-Hypha-Agent-Features": "agent-secret"}).json()
    secret = body["agent_secret"]
    issue = c.db.sql("UPDATE agents SET secret_hash = %s")[0]
    assert issue[2][0] == hashlib.sha256(secret.encode()).digest() and issue[2][1:3] == (AGENT_ID, 1)
    assert "secret_confirmed_at IS NULL AND secret_hash IS DISTINCT FROM %s" in " ".join(issue[1].split())
    assert len(secret) >= 40


def test_secret_confirmed_then_required(c):
    _agent_row(c.db, secret=AGENT_SECRET, confirmed=False)
    c.db.on("UPDATE agents SET secret_confirmed_at = now()", rows=[{"org_id": 1}])
    # Non confirmé : sans secret, rien n'est exigé ; avec le bon, l'identité est établie (audit).
    assert c.get("/api/v1/agent/control", headers=CTRL).status_code == 200
    assert c.get("/api/v1/agent/control", headers={**CTRL, "X-Hypha-Agent-Secret": AGENT_SECRET}).status_code == 200
    assert c.db.sql("UPDATE agents SET secret_confirmed_at = now()") and audits(c.db, "confirm_identity", "agent")
    # Confirmé : absent ou faux, 403 et audit, sur chaque route de l'agent.
    c.db.rules.clear()
    _agent_row(c.db, secret=AGENT_SECRET, confirmed=True)
    identity.forget(AGENT_ID)
    r = c.get("/api/v1/agent/control", headers=CTRL)
    assert r.status_code == 403 and r.json()["error"] == "agent_secret_missing"
    r = c.get("/api/v1/agent/control", headers={**CTRL, "X-Hypha-Agent-Secret": "faux"})
    assert r.status_code == 403 and r.json()["error"] == "agent_secret_mismatch"
    assert len(audits(c.db, "refuse_identity", "agent")) == 2
    host = {"agent": AGENT, "host": {"hostname": "web-01"}}
    assert post_gz(c, "/api/v1/intake/host", host).status_code == 403
    assert post_gz(c, "/api/v1/intake/synthetics", {"agent": AGENT, "results": []}).status_code == 403
    assert post_gz(c, "/api/v1/agent/actions/7/result", {"status": "succeeded"},
                   headers={"X-Hypha-Agent-Id": AGENT_ID}).status_code == 403
    # Équipement SNMP interrogé par cet agent : c'est le secret de l'agent (via) qui compte.
    device = {**AGENT, "id": "6f1c2b8e-0000-4000-8000-0000000000aa", "hostname": "sw1", "via": AGENT_ID}
    assert post_gz(c, "/api/v1/intake/host", {"agent": device, "host": {"hostname": "sw1", "kind": "network_device"}}).status_code == 403
    # Contournement par via : l'identité de l'agent visé (corps) est contrôlée aussi, pas seulement via.
    spoof = {**AGENT, "via": "6f1c2b8e-0000-4000-8000-0000000000bb"}
    assert post_gz(c, "/api/v1/intake/host", {"agent": spoof, "host": {"hostname": "web-01", "kind": "network_device"}}).status_code == 403
    assert post_gz(c, "/api/v1/intake/metrics", {"agent": spoof, "series": []}).status_code == 403
    ok = post_gz(c, "/api/v1/intake/host", host, headers={"X-Hypha-Agent-Secret": AGENT_SECRET})
    assert ok.status_code == 202, ok.text
    # Une ligne d'audit par agent et par motif toutes les 10 min, pas une par requête refusée.
    n = len(audits(c.db, "refuse_identity", "agent"))
    assert c.get("/api/v1/agent/control", headers=CTRL).status_code == 403
    assert len(audits(c.db, "refuse_identity", "agent")) == n


def test_reset_identity(c):
    c.db.on("UPDATE agents SET secret_hash = NULL", rows=[{"id": AGENT_ID, "host_id": 10}])
    r = as_user(c, SID_ALICE).post("/api/v1/fleet/reset-identity", json={"agent_id": AGENT_ID})
    assert r.status_code == 200 and r.json()["reset"] is True
    upd = c.db.sql("UPDATE agents SET secret_hash = NULL")[0]
    assert upd[2] == (1, AGENT_ID) and audits(c.db, "reset_identity", "agent")
    assert c.post("/api/v1/fleet/reset-identity", json={"agent_id": "x"}).status_code == 400
    c.db.rules.clear()
    c.db.on("FROM sessions s JOIN users u", fn=_session)
    assert c.post("/api/v1/fleet/reset-identity", json={"agent_id": AGENT_ID}).status_code == 404
    c.db.on("FROM agents a LEFT JOIN hosts h", rows=[{"agent_id": AGENT_ID, "collectors": None, "capabilities": None,
                                                       "update_status": None, "identity": "confirmed"}])
    assert c.get("/api/v1/fleet", headers=APP).json()[0]["identity"] == "confirmed"
    assert "AS identity" in " ".join(c.db.sql("FROM agents a LEFT JOIN hosts h")[-1][1].split())


# ── A5 : rattachement d'un agent existant à une autre organisation ─────────────

HOST = {"agent": AGENT, "host": {"hostname": "web-01"}}


def _owner(db, org_id=2, confirmed=False, silent=False):
    db.on("AS silent", rows=[{"org_id": org_id, "confirmed": confirmed, "silent": silent}])


def test_move_with_secret_needs_proof(c):
    _agent_row(c.db, org_id=2, secret=AGENT_SECRET, confirmed=True)
    _owner(c.db, confirmed=True)
    assert post_gz(c, "/api/v1/intake/host", HOST).status_code == 403          # sans secret : A4 d'abord
    assert not c.db.sql("INSERT INTO hosts")
    r = post_gz(c, "/api/v1/intake/host", HOST, headers={"X-Hypha-Agent-Secret": AGENT_SECRET})
    assert r.status_code == 202, r.text
    moved = audits(c.db, "move", "agent")
    assert {m[0] for m in moved} == {1, 2} and "secret propre présenté" in moved[0][6]


def test_move_without_secret_needs_silence(c):
    _owner(c.db, confirmed=False, silent=False)
    r = post_gz(c, "/api/v1/intake/host", HOST)
    assert r.status_code == 409 and r.json()["error"] == "agent_other_org", r.text
    assert not c.db.sql("INSERT INTO hosts") and not c.db.sql("INSERT INTO agents")
    refused = audits(c.db, "move", "agent")
    assert {m[0] for m in refused} == {1, 2} and "refusé" in refused[0][6]
    # Les autres routes d'ingestion passent par le même contrôle.
    assert post_gz(c, "/api/v1/intake/metrics", {"agent": AGENT, "series": []}).status_code == 409
    c.db.rules.clear()
    _owner(c.db, confirmed=False, silent=True)
    assert post_gz(c, "/api/v1/intake/host", HOST).status_code == 202
    assert c.db.sql("INSERT INTO agents")


def test_same_org_untouched(c):
    _owner(c.db, org_id=1)
    assert post_gz(c, "/api/v1/intake/host", HOST).status_code == 202
    assert not audits(c.db, "move", "agent")
