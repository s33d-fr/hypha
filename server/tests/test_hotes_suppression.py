"""Suppression d'un hôte muet (DELETE /api/v1/hosts/{id}) : rôle, silence exigé, ressources rattachées,
alertes « Hôte sans nouvelles » refermées, audit. Fausse base, aucun réseau."""
from datetime import datetime, timedelta, timezone

from fausse_base import OWNER as APP_OWNER, mk  # noqa: F401

OLD = datetime.now(timezone.utc) - timedelta(days=12)
SID_OWNER, SID_MEMBER = "o" * 43, "m" * 43
ORIGIN = {"Origin": "https://hypha.s33d.fr"}
OWNER, MEMBER = {**ORIGIN, "Cookie": f"__Host-hypha_session={SID_OWNER}"}, {**ORIGIN, "Cookie": f"__Host-hypha_session={SID_MEMBER}"}


def _host(id_, name, recent=False, kind="agent", agent_id="0b6c1f1e-0000-4000-8000-000000000001"):
    return {"id": id_, "hostname": name, "kind": kind, "agent_id": agent_id, "tags": {"env": "essai"},
            "last_seen": OLD, "recent": recent}


def _respond(rows, series=False, kept=(), actions=()):
    def extra(s, params):
        if "FROM sessions s JOIN users u" in s:
            role = {SID_OWNER: "owner", SID_MEMBER: "member"}.get(params[0])
            return [{"id": params[0], "user_id": 1 if role == "owner" else 2, "org_id": 1, "email": "x@example.org",
                     "name": "X", "role": role}] if role else []
        if s.startswith("SELECT id, host_id, kind, params"):
            return list(actions)
        if s.startswith("SELECT id, hostname, kind, agent_id, tags, last_seen"):
            return rows
        if s.startswith("SELECT 1 FROM metric_series"):
            return [{"?column?": 1}] if series else []
        if s.startswith("SELECT DISTINCT hostname FROM hosts"):
            return [{"hostname": n} for n in kept]
        return None
    return extra


def _deletes(c, table):
    return [p for s, p in zip(c.db.sqls(), [e[2] for e in c.db.log if e[0] == "SQL"]) if s.startswith(f"DELETE FROM {table}")]


def test_member_refused(mk):
    c = mk(_respond([_host(5, "essai")]))
    r = c.delete("/api/v1/hosts/5", headers=MEMBER)
    assert r.status_code == 403
    assert not _deletes(c, "hosts")


def test_app_key_refused(mk):
    # Une clé d'application, même d'un owner, ne supprime pas : session interactive exigée.
    c = mk(_respond([_host(5, "essai")]))
    r = c.delete("/api/v1/hosts/5", headers=APP_OWNER)
    assert r.status_code == 403
    assert not _deletes(c, "hosts")


def test_unknown_host(mk):
    c = mk(_respond([]))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 404


def test_child_id_is_not_a_parent(mk):
    # L'identifiant demandé ne figure qu'en enfant (via_host_id) : ce n'est pas l'hôte demandé.
    c = mk(_respond([_host(9, "autre")]))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 404
    assert not _deletes(c, "hosts")


def test_recent_host_refused(mk):
    c = mk(_respond([_host(5, "vivant", recent=True)]))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 409
    assert r.json()["error"] == "host_active" and r.json()["active"] == ["vivant"]
    assert not _deletes(c, "hosts")


def test_recent_child_refused(mk):
    c = mk(_respond([_host(5, "parent"), _host(7, "vm-1", recent=True, kind="cloud_resource")]))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 409 and r.json()["active"] == ["vm-1"]
    assert not _deletes(c, "hosts")


def test_recent_series_refused(mk):
    c = mk(_respond([_host(5, "muet")], series=True))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 409
    assert not _deletes(c, "hosts")


def test_remove_with_children(mk):
    rows = [_host(5, "bac"), _host(7, "vm-1", kind="cloud_resource", agent_id=None),
            _host(8, "web-essai", kind="cloud_resource", agent_id=None)]
    # « web-essai » est encore porté par un autre hôte (agent réinstallé) : son alerte reste.
    acts = [{"id": 41, "host_id": 5, "kind": "restart_service", "params": {"unit": "nginx.service"}, "status": "succeeded"}]
    c = mk(_respond(rows, kept=("web-essai",), actions=acts))
    r = c.delete("/api/v1/hosts/5", headers=OWNER)
    assert r.status_code == 200, r.text
    assert [h["id"] for h in r.json()["removed"]] == [5, 7, 8]
    assert _deletes(c, "hosts") == [(1, [5, 7, 8])]
    assert _deletes(c, "monitor_states") == [(1, ["host:bac", "host:vm-1"])]
    audit = [e[2] for e in c.db.log if e[0] == "SQL" and "INSERT INTO hypha.audit_log" in e[1]]
    assert len(audit) == 1
    assert audit[0][3:6] == ("delete", "host", "5")
    assert "bac supprimé" in audit[0][6] and "2 ressource(s)" in audit[0][6] and "1 action(s)" in audit[0][6]
    import json
    diff = json.loads(audit[0][7])
    assert [h["id"] for h in diff["avant"]["hotes"]] == [5, 7, 8]
    assert diff["avant"]["actions"][0]["id"] == 41
