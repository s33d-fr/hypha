"""Revue de sécurité du 01/12/2026, B4 : un tableau partagé n'admet que la forme substituée de ses
requêtes (variables à leur valeur par défaut), jamais la forme brute ni une forme élargie."""
from fausse_base import mk  # noqa: F401  (fixture)

from hypha.api import public_dashboards as PD
from hypha.query import formulas as FX

DASH = {"org_id": 1, "title": "T", "description": "", "folder": "", "refresh_s": 60,
        "template_vars": [{"name": "host", "tag": "host", "default": "web-01"}],
        "widgets": [{"type": "timeseries", "queries": [{"id": "a", "q": "avg:system.cpu.usage{$host}"}]}]}


def test_only_substituted_form_is_allowed(mk):
    queries, _ = PD.allowed(DASH)
    assert queries == {FX.canonical(FX.parse_query("avg:system.cpu.usage{host:web-01}"))}
    assert FX.canonical(FX.parse_query("avg:system.cpu.usage{*}")) not in queries

    c = mk(lambda s, p: [DASH] if "FROM dashboards WHERE share_token" in s else None)
    token = "b4" * 12
    body = {"from": 0, "to": 3_600_000, "queries": [{"id": "a", "q": "avg:system.cpu.usage{$host}"}]}
    r = c.post(f"/api/public/dashboards/{token}/query", json=body)
    assert r.status_code in (400, 403), r.text
    body["queries"][0]["q"] = "avg:system.cpu.usage{*}"
    r = c.post(f"/api/public/dashboards/{token}/query", json=body)
    assert r.status_code == 403 and r.json()["error"] == "query_not_allowed"
