"""Revue de sécurité du 01/12/2026, C2 (serveur) : créer ou modifier un test synthétique lancé par
l'agent d'un client (`agent:<hôte>`) demande le rôle admin, emplacement actuel comme nouveau."""
from fausse_base import MEMBER, NOW, OWNER, mk  # noqa: F401  (mk : fixture)

AGENT_TEST = {"id": 5, "name": "métadonnées", "kind": "http", "target": "http://169.254.169.254/latest/meta-data/",
              "config": {}, "interval_s": 60, "enabled": True, "created_at": NOW, "last_run": None,
              "locations": ["agent:10"], "steps": []}


def test_agent_location_needs_admin(mk):
    def extra(s, params):
        if "FROM synthetic_tests t" in s and "t.id = %s" in s:
            return [dict(AGENT_TEST)]
        if s.startswith("SELECT id FROM hosts WHERE org_id = %s AND id = ANY"):
            return [{"id": 10}]
        if s.startswith("INSERT INTO synthetic_tests"):
            return [{"id": 5}]
        return None
    c = mk(extra)
    new = {"name": "x", "kind": "http", "target": "http://169.254.169.254/", "interval_s": 60, "locations": ["agent:10"]}
    r = c.post("/api/v1/synthetics", headers=MEMBER, json=new)
    assert r.status_code == 403 and r.json()["error"] == "admin_required"
    # Retirer l'agent d'un test existant pour le modifier, ou le modifier tel quel : refusé aussi.
    r = c.put("/api/v1/synthetics/5", headers=MEMBER, json={"locations": ["server"], "name": "y"})
    assert r.status_code == 403 and r.json()["error"] == "admin_required"
    r = c.put("/api/v1/synthetics/5", headers=MEMBER, json={"name": "y"})
    assert r.status_code == 403
    r = c.put("/api/v1/synthetics/5", headers=MEMBER, json={"locations": ["agent:x"]})
    assert r.status_code == 403, "emplacement illisible : refus, pas d'erreur interne"
    assert not any(s.startswith("INSERT INTO synthetic_tests") or s.startswith("UPDATE synthetic_tests SET name")
                   for s in c.db.sqls())
    r = c.post("/api/v1/synthetics", headers=OWNER, json=new)
    assert r.status_code == 201, r.text
