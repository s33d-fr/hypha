"""Box opérateur et défense de l'hôte (agent 0.17.0) : chaque modèle de moniteur se construit, passe la
validation d'un moniteur ordinaire et vise un contrôle ou une métrique que l'agent publie vraiment ; les deux
tableaux prêts ne visent que des noms de l'agent."""
import re

import pytest

from hypha.api import dashboard_catalogue as CAT
from hypha.monitors import templates
from hypha.monitors.templates_defense import defense
from hypha.monitors.validate import normalize_monitor

from test_dashboard_catalogue import AGENT, _agent_names

IDS = [t["id"] for t in defense(templates._v, templates._metric, templates._check, templates.two, templates.SCOPE)]


def test_templates_build_and_validate():
    assert len(IDS) == len(set(IDS)) == 8
    ids = [t["id"] for t in templates.TEMPLATES]
    assert len(ids) == len(set(ids)), "identifiant de modèle en double"
    for tid in IDS:
        m = normalize_monitor(templates.build(tid, {}))
        assert m["name"] and m["type"] in ("metric", "service_check", "change"), tid
    d = normalize_monitor(templates.build("box_new_device", {"scope": "env:prod"}))
    assert d["type"] == "metric" and d["query"]["comparator"] == ">=" and d["query"]["aggregation"] == "max"
    assert d["query"]["q"] == "max:box.devices.new{env:prod} by {host,box}" and d["thresholds"] == {"critical": 1}
    assert templates.build("box_exposure", {})["query"]["by"] == ["host", "box"]
    d = templates.build("box_temperature", {"scope": "env:prod"})
    assert d["query"]["q"] == "max:box.temperature{env:prod} by {host,box,sensor}"
    assert d["thresholds"] == {"critical": 95, "warning": 90}
    assert templates.build("box_wan_down", {})["priority"] == 1


@pytest.mark.skipif(not AGENT.is_dir(), reason="arbre de l'agent absent")
def test_templates_target_real_names():
    known = _agent_names()
    for tid in IDS:
        d = templates.build(tid, {})
        q = d["query"]
        name = q["check"] if d["type"] == "service_check" else re.match(r"^[a-z]+:([^{]+)\{", q["q"]).group(1)
        assert name in known, f"{tid} : {name} inconnu de l'agent"


@pytest.mark.skipif(not AGENT.is_dir(), reason="arbre de l'agent absent")
def test_boards_target_real_names():
    known = _agent_names()
    for cid in ("box", "defense"):
        board = CAT.get(cid)
        assert board is not None, cid
        for w in board["widgets"]:
            if w["type"] == "check_status":
                assert w["options"]["check"] in known, (cid, w["id"])
            for q in w.get("queries", []):
                assert re.match(r"^[a-z]+:([^{]+)\{", q["q"]).group(1) in known, (cid, q["q"])
    # Noms d'intégration de l'agent (état des collecteurs) visés par les tableaux.
    src = "".join((AGENT / "integrations" / f).read_text(encoding="utf-8")
                  for f in ("box.go", "defense_listeners.go", "defense_auth.go", "defense_web.go"))
    for name in ('"box:"', '"defense_listeners"', '"defense_auth"', '"defense_web"'):
        assert name in src, name
