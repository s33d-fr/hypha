"""Vague 6 des intégrations (Jenkins, GitHub, Zot, Odoo, WSUS, canal GLPI) : chaque modèle de moniteur se
construit, passe la validation d'un moniteur ordinaire et vise un contrôle ou une métrique que l'agent
publie vraiment ; chaque intégration a son tableau prêt ; le canal GLPI se valide, masque ses jetons, et
parle à GLPI comme le vrai GLPI 12.0.2 l'a accepté (session, ticket, suivi, solution)."""
import asyncio
import re

import httpx
import pytest

from hypha.api import dashboard_catalogue as CAT
from hypha.api.settings_routes import SECRET_FIELDS, _redact, validate_channel
from hypha.auth.principal import Principal
from hypha.tickets import glpi as G
from hypha.monitors import notify as N
from hypha.monitors import templates
from hypha.monitors.templates_vague6 import vague6
from hypha.monitors.validate import normalize_monitor

from test_dashboard_catalogue import AGENT, _agent_names

V6 = [t["id"] for t in vague6(templates._v, templates._metric, templates._check, templates.two, templates.SCOPE)]


def test_templates_build_and_validate():
    assert len(V6) == len(set(V6)) >= 25
    ids = [t["id"] for t in templates.TEMPLATES]
    assert len(ids) == len(set(ids)), "identifiant de modèle en double"
    for tid in V6:
        m = normalize_monitor(templates.build(tid, {}))
        assert m["name"] and m["type"] in ("metric", "service_check"), tid
    assert templates.build("odoo_slow", {"scope": "env:prod"})["query"]["q"] == \
        "avg:odoo.response_time{env:prod,endpoint:health} by {host,instance}"
    assert templates.build("zot_down", {})["query"]["tags"] == {"instance_name": "zot"}
    assert templates.build("wsus_content_free", {"critical": 5, "warning": 8})["thresholds"] == \
        {"critical": 5 * 1024 ** 3, "warning": 8 * 1024 ** 3}


@pytest.mark.skipif(not AGENT.is_dir(), reason="arbre de l'agent absent")
def test_templates_target_real_names():
    known = _agent_names()
    for tid in V6:
        d = templates.build(tid, {})
        q = d["query"]
        name = q["check"] if d["type"] == "service_check" else re.match(r"^[a-z]+:([^{]+)\{", q["q"]).group(1)
        assert name in known, f"{tid} : {name} inconnu de l'agent"


def test_one_board_per_integration():
    covered = {i for c in CAT.CATALOGUE for i in c["integrations"]}
    assert {"jenkins", "github", "odoo", "wsus", "openmetrics:zot"} <= covered
    if AGENT.is_dir():
        reg = (AGENT / "integrations" / "vague6.go").read_text(encoding="utf-8")
        for p in ("jenkins", "github", "odoo"):
            assert f'named("{p}"' in reg, p
        assert 'Name: "zot"' in (AGENT / "omprofiles" / "vague6.go").read_text(encoding="utf-8")


# ── Canal GLPI ─────────────────────────────────────────────────────────────────

GOOD = {"url": "https://glpi.example.fr/apirest.php", "app_token": "A" * 40, "user_token": "u1" * 20,
        "entities_id": "3", "ticket_type": "2"}


def test_glpi_channel_validation_and_redaction():
    cfg = validate_channel("glpi", GOOD)
    assert cfg == {"url": GOOD["url"], "app_token": "A" * 40, "user_token": "u1" * 20, "entities_id": 3, "ticket_type": 2,
                   "min_state": "ALERT"}
    assert validate_channel("glpi", {**GOOD, "entities_id": "", "ticket_type": 1})["ticket_type"] == 1
    for bad in ({**GOOD, "app_token": "court"}, {**GOOD, "user_token": "x y" * 10}, {**GOOD, "url": "ftp://glpi"},
                {**GOOD, "entities_id": "-1"}, {**GOOD, "ticket_type": 3}, {k: v for k, v in GOOD.items() if k != "user_token"}):
        with pytest.raises(ValueError):
            validate_channel("glpi", bad)
    assert {"app_token", "user_token"} <= set(SECRET_FIELDS)
    row = {"id": 1, "kind": "glpi", "config": cfg}
    red = _redact(row, Principal(1, None, None, 1, "member"))["config"]
    assert "app_token" not in red and "user_token" not in red and red["url"] == "https://glpi.example.fr/…"
    assert G.base_url({"url": "https://glpi.example.fr"}) == "https://glpi.example.fr/apirest.php"
    assert G.base_url({"url": "https://glpi.example.fr/apirest.php/"}) == "https://glpi.example.fr/apirest.php"


def test_glpi_passe_par_la_file_des_tickets():
    """§ 58 : GLPI ne s'envoie plus à la volée ; ses essais de cycle sont dans test_tickets.py (FakeGLPI)."""
    chan = {"id": 9, "kind": "glpi", "name": "GLPI", "config": validate_channel("glpi", GOOD)}
    alert = N.Notice(chan, {"id": 12, "name": "x"}, "*", "ALERT", None, None, "m", "u")

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))) as client:
            return await N.send(None, client, alert)
    assert "file" in asyncio.run(go())
