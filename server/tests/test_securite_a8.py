"""Revue de sécurité du 01/12/2026, A8 : un arrêt de service n'est jamais proposé depuis une réponse
de l'IA (nourrie de journaux qu'un tiers peut écrire), ni accepté avec l'origine `explain`."""
from fausse_base import DB, OWNER, base_respond, mk, run  # noqa: F401  (mk : fixture)

from hypha.actions import propose as P
from hypha.actions import service as actions_service

EXPLANATION = """## Cause
nginx ne répond plus.

## Correctif
```
sudo systemctl stop nginx
sudo systemctl restart nginx
```
"""


def test_ai_never_proposes_stop_service():
    caps = {"actions": {"enabled": True, "kinds": ["restart_service", "start_service", "stop_service"]}}

    def extra(s, params):
        if "FROM hosts h LEFT JOIN agents a" in s:
            return [{"host_id": 10, "hostname": "web-01", "os": "linux", "kind": "agent",
                     "agent_id": "6f1c2b8e-0000-4000-8000-000000000001", "capabilities": caps}]
        if "FROM check_runs" in s:
            return [{"check_name": "systemd.unit", "unit": "nginx.service", "service": None}]
        return None
    db = DB(base_respond(extra))
    assert [g["kind"] for g in P.find_gestures(P.fix_section(EXPLANATION))] == ["stop_service", "restart_service"]

    async def go():
        async with db.writer() as conn:
            return await actions_service.proposals(conn, 1, EXPLANATION, "fr", "web-01")
    out = run(go())
    assert [g["kind"] for g in out] == ["restart_service"], "l'arrêt n'est jamais proposé depuis l'IA"


def test_ai_origin_refuses_stop_service(mk):
    c = mk()
    r = c.post("/api/v1/actions", headers=OWNER, json={"host_id": 10, "kind": "stop_service",
                                                         "params": {"unit": "nginx.service"}, "origin": {"explain": True}})
    assert r.status_code == 400 and r.json()["error"] == "ai_refused"
    assert not any(s.startswith("INSERT INTO agent_actions") for s in c.db.sqls())
