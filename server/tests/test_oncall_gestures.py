"""Gestes sur accord permanent (contrat § 55) : cible, accord, départ, résultat, droits. Aucune base."""
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from fausse_base import MEMBER, OWNER, mk, run  # noqa: F401

from hypha.oncall import gestures as G

NOW = datetime(2026, 12, 16, 5, 0, tzinfo=timezone.utc)
CAPS = {"actions": {"enabled": True, "grants": True, "kinds": ["reset_failed", "restart_service"], "services": ["*"],
                    "deny_services": ["sshd*"]}}
GRANT = {"id": 4, "gesture": "reset_failed", "hosts": [], "excluded_hosts": [], "units": [], "from_hour": None,
         "to_hour": None, "tz": "Europe/Paris", "max_per_day": 2, "expires_at": NOW + timedelta(days=9),
         "revoked_at": None, "created_by": 1}
GROUP = "host:app-01,unit:diag.service"
VERDICT = {"geste": "effacer_etat_echec", "cible": "app-01, diag.service", "cause": "durée atteinte"}
RUN = {"id": 5, "org_id": 1, "monitor_id": 6, "group_key": GROUP, "host_id": 10}


@pytest.mark.parametrize("group,kind,unit", [
    ("host:a,unit:diag.service", "reset_failed", "diag.service"),
    ("host:a,timer:apt.timer", "reset_failed", "apt.timer"),
    ("host:a,timer:apt.timer", "restart_service", None),
    ("host:a,unit:x.socket", "restart_service", None),
    ("host:a,unit:poweroff.target", "reset_failed", None),
    ("host:a,unit:systemd-reboot.service", "restart_service", None),
    ("host:a,unit:-x.service", "restart_service", None),
    ("host:a", "reset_failed", None), ("*", "reset_failed", None), ("host:a,unit:N/A", "reset_failed", None)])
def test_the_target_comes_from_the_alert_group(group, kind, unit):
    assert G.target(group, kind) == unit


def test_the_model_can_veto_but_never_choose_the_target():
    assert G.named("host:a — unité systemd DIAG.service", "diag.service")
    assert not G.named("app-01, nginx.service", "diag.service") and not G.named("", "diag.service")


def test_a_grant_covers_its_machines_units_and_hours():
    ok = lambda h="app-01", u="diag.service", k="reset_failed", now=NOW, **over: G.covers({**GRANT, **over}, k, h, u, now)  # noqa: E731
    assert ok() and not ok(k="restart_service")
    assert ok(hosts=["APP-01"]) and not ok(hosts=["app-02"]) and not ok(excluded_hosts=["App-01"])
    assert ok(units=["diag*"]) and ok(units=["diag"]) and not ok(units=["nginx.service"]) and ok(u=None, units=["nginx"])
    assert not ok(revoked_at=NOW) and not ok(now=NOW + timedelta(days=10))
    night = {**GRANT, "from_hour": 22, "to_hour": 7}
    assert G.in_hours(night, NOW), "6 h à Paris"
    assert not G.in_hours(night, NOW.replace(hour=6)), "7 h à Paris : fini"
    assert G.in_hours({**GRANT, "from_hour": 6, "to_hour": 7}, NOW) and G.in_hours(GRANT, NOW)


def test_an_agent_without_its_own_guards_gets_nothing():
    host = {"os": "linux", "capabilities": CAPS}
    assert G.ready(host, "reset_failed") and G.ready(host, "reset_failed", "diag.service")
    assert not G.ready(host, "reset_failed", "sshd.service")
    old = {"actions": {**CAPS["actions"], "grants": False}}
    assert not G.ready({"os": "linux", "capabilities": old}, "reset_failed")
    assert not G.ready({"os": "windows", "capabilities": CAPS}, "restart_service") and not G.ready({}, "reset_failed")


@pytest.mark.parametrize("over,now,result", [
    ({"status": "sent"}, 1, None), ({"status": "expired"}, 1, None), ({"status": "failed"}, 1, "failed"),
    ({"status": "refused_by_agent"}, 1, "refused"), ({"status": "succeeded"}, 1, "cleared"),
    ({"status": "succeeded", "kind": "restart_service"}, 5, None),
    ({"status": "succeeded", "kind": "restart_service"}, 11, "solved"),
    ({"status": "succeeded", "kind": "restart_service", "state": "ALERT"}, 11, "unsolved"),
    ({"status": "succeeded", "kind": "restart_service", "again": True}, 11, "unsolved"),
    ({"status": "succeeded", "outcome": "cleared", "again": True}, 60, "back"),
    ({"status": "succeeded", "outcome": "solved", "again": True}, 60 * 30, "solved")])
def test_outcome(over, now, result):
    r = {"outcome": None, "kind": "reset_failed", "state": "OK", "again": False, "finished_at": NOW, **over}
    assert G.outcome(r, NOW + timedelta(minutes=now)) == result


def go(mk, monkeypatch, verdict=None, run_=None, **over):
    """Appel de act() : `over` change ce que la base répond. Rend (résultat, paramètres d'insertion, octets signés)."""
    monkeypatch.setenv("HYPHA_SECRET", "ab" * 32)
    base = {"mode": "act", "breaker_at": None, "groups": [GROUP], "state": "ALERT", "suppressed": None, "acked_at": None,
            "caps": CAPS, "grants": [GRANT], "admin": True, "used": 0, "repeat": False, **over}
    key = {}

    def respond(s, p):
        if "FROM oncall_settings" in s:
            assert "FOR UPDATE" in s
            return [{"mode": base["mode"], "breaker_at": base["breaker_at"]}]
        if "SELECT groups FROM oncall_runs" in s:
            return [{"groups": base["groups"]}]
        if "FROM monitor_states" in s:
            return [{k: base[k] for k in ("state", "suppressed", "acked_at")}]
        if "FROM hosts h LEFT JOIN agents" in s:
            return [{"host_id": 10, "hostname": "app-01", "os": "linux", "kind": "agent", "agent_id": "a" * 8,
                     "capabilities": base["caps"]}]
        if "FROM oncall_grants" in s:
            return base["grants"]
        if "FROM memberships" in s:
            return [{"x": 1}] if base["admin"] else []
        if "count(*) AS n FROM agent_actions" in s:
            return [{"n": base["used"]}]
        if "SELECT id FROM agent_actions" in s:
            return [{"id": 1}] if base["repeat"] else []
        if "INSERT INTO org_signing_keys" in s:
            key.update(key_id=p[1], public_key=p[2], private_key_enc=p[3])
        if "FROM org_signing_keys" in s:
            return [key] if key else []
        if "INSERT INTO agent_actions" in s:
            return [{"id": 77, "agent_id": p[2], "host_id": p[1], "kind": p[3], "params": json.loads(p[4]),
                     "expires_at": NOW, "approved_at": NOW, "proposed_by": None}]
        return None
    c = mk(respond)
    from hypha.runtime import rt

    async def call():
        async with c.db.writer() as conn:
            return await G.act(conn, replace(rt().settings, secret=bytes.fromhex("ab" * 32)),
                               run_ or RUN, verdict or VERDICT)
    out = run(call())
    signed = c.db.params_of("UPDATE agent_actions SET signed_payload")
    return out, c.db.params_of("INSERT INTO agent_actions"), signed and json.loads(signed[0][0])


def test_a_covered_gesture_leaves_signed_in_the_name_of_the_grant(mk, monkeypatch):
    out, inserted, signed = go(mk, monkeypatch)
    assert out == (77, 4, None) and inserted[0][3] == "reset_failed" and json.loads(inserted[0][4]) == {"unit": "diag.service"}
    assert signed["v"] == 2 and signed["grant_id"] == 4 and signed["approved_by"] == 1
    assert signed["params"] == {"unit": "diag.service"} and signed["kind"] == "reset_failed"


@pytest.mark.parametrize("why,over", [
    ("mode", {"mode": "observe"}), ("several", {"groups": [GROUP, "host:app-02,unit:x.service"]}),
    ("closed", {"state": "OK"}), ("closed", {"suppressed": "downtime"}), ("closed", {"acked_at": NOW}),
    ("breaker", {"breaker_at": NOW}), ("agent", {"caps": {}}), ("no_grant", {"grants": []}),
    ("no_grant", {"admin": False}), ("no_grant", {"grants": [{**GRANT, "excluded_hosts": ["app-01"]}]}),
    ("hours", {"grants": [{**GRANT, "from_hour": 1, "to_hour": 1 + 1, "tz": "UTC"}]}),
    ("quota", {"used": 2}), ("repeat", {"repeat": True}),
    ("mismatch", {"verdict": {**VERDICT, "cible": "app-01, nginx.service"}}),
    ("target", {"run_": {**RUN, "group_key": "host:app-01"}}),
    (None, {"verdict": {**VERDICT, "geste": "transmettre"}}), (None, {"verdict": {**VERDICT, "geste": "redemarrer_machine"}})])
def test_nothing_leaves_otherwise(mk, monkeypatch, why, over):
    if why == "hours":
        monkeypatch.setattr(G, "in_hours", lambda g, now: False)
    out, inserted, _ = go(mk, monkeypatch, **over)
    assert out[0] is None and out[2] == why and not inserted


def test_grants_need_an_admin_in_session(mk):
    c = mk()
    body = {"gesture": "reset_failed", "max_per_day": 3, "days": 90}
    for headers in (OWNER, MEMBER):     # clé d'application, puis membre simple
        assert c.post("/api/v1/oncall/grants", json=body, headers=headers).status_code == 403
        assert c.delete("/api/v1/oncall/grants/4", headers=headers).status_code == 403
        assert c.post("/api/v1/oncall/rearm", json={}, headers=headers).status_code == 403
    assert not c.db.params_of("INSERT INTO oncall_grants")
