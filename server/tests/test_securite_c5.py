"""Revue de sécurité du 01/12/2026, C5 : RUM. Plafond quotidien par application, et liste facultative
des origines admises, déclarée par le client (colonne rum_apps.settings, migration 016)."""
import pytest
from fausse_base import MEMBER, NOW, mk  # noqa: F401  (mk : fixture)

from hypha import quotas
from hypha.api.rum import clean_origins
from hypha.errors import ApiError

TS = int(NOW.timestamp() * 1000)
BODY = {"session_id": "s1", "events": [{"type": "view", "ts": TS, "url": "https://www.client.fr/", "duration_ms": 120}]}
TOKEN = "pub" + "a" * 32


@pytest.fixture(autouse=True)
def _fresh():
    quotas._usage_db.clear()
    quotas._rum_app_db.clear()
    quotas._reported.clear()
    yield
    quotas._rum_app_db.clear()


def rum_app(origins=None, plan="decouverte", today=0):
    def respond(s, params):
        if "FROM rum_apps WHERE client_token" in s:
            return [{"id": 5, "org_id": 1, "name": "site", "settings": {"allowed_origins": origins or []}}]
        if "FROM orgs o LEFT JOIN org_billing b" in s:
            return [{"plan": plan, "retention_days": None, "status": "none"}]
        if s.startswith("SELECT events FROM rum_app_daily"):
            return [{"events": today}]
        return None
    return respond


def test_allowed_origins_are_enforced(mk):
    c = mk(rum_app(["https://www.client.fr"]))
    url = f"/api/v1/intake/rum?token={TOKEN}"
    r = c.post(url, json=BODY, headers={"Origin": "https://attaquant.example"})
    assert r.status_code == 403 and r.json()["error"] == "origin_not_allowed"
    assert r.headers.get("access-control-allow-origin") == "*", "le navigateur lit le refus"
    assert c.post(url, json=BODY).status_code == 403, "sans Origin : refusé quand la liste est posée"
    r = c.post(url, json=BODY, headers={"Origin": "https://WWW.client.fr"})
    assert r.status_code == 202, r.text
    assert c.db.copies("rum_events")


def test_without_list_any_origin_passes(mk):
    c = mk(rum_app([]))
    r = c.post(f"/api/v1/intake/rum?token={TOKEN}", json=BODY, headers={"Origin": "https://autre.example"})
    assert r.status_code == 202, r.text


def test_daily_cap_per_application(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_RUM_APP_EVENTS_PER_DAY", "10")
    c = mk(rum_app(plan="decouverte", today=10))
    r = c.post(f"/api/v1/intake/rum?token={TOKEN}", json=BODY)
    assert r.status_code == 402 and r.json()["quota"] == "rum_app_events_per_day", r.text
    assert not c.db.copies("rum_events")
    assert r.headers.get("access-control-allow-origin") == "*"


def test_daily_cap_spares_the_internal_plan(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_RUM_APP_EVENTS_PER_DAY", "10")
    c = mk(rum_app(plan="interne", today=10_000))
    assert c.post(f"/api/v1/intake/rum?token={TOKEN}", json=BODY).status_code == 202


def test_counts_are_flushed_per_application(mk):
    c = mk(rum_app(plan="decouverte"))
    assert c.post(f"/api/v1/intake/rum?token={TOKEN}", json=BODY).status_code == 202
    from hypha.ingest import extras
    from hypha.runtime import rt
    state = extras.state_of(rt())
    assert sum(v[0] for v in state.rum_apps_pending.values()) == 1
    state.rum_flushed_at = 0.0
    c.post(f"/api/v1/intake/rum?token={TOKEN}", json=BODY)
    upsert = c.db.params_of("INSERT INTO rum_app_daily")
    assert upsert and upsert[0][0] == [5] and upsert[0][3] == [2]


def test_origins_are_validated_and_normalized(mk):
    assert clean_origins(["https://WWW.Client.fr/page", "https://www.client.fr:443", "http://localhost:8080"]) == \
        ["https://www.client.fr", "http://localhost:8080"]
    for bad in (["javascript:alert(1)"], ["www.client.fr"], "https://x.fr", ["https://x.fr"] * 21):
        with pytest.raises(ApiError):
            clean_origins(bad)

    def respond(s, params):
        if "FROM rum_apps WHERE org_id = %s AND id = %s" in s:
            return [{"id": 5, "name": "site", "client_token": TOKEN, "created_at": NOW, "allowed_origins": []}]
        if s.startswith("UPDATE rum_apps SET name"):
            return [{"id": 5, "name": params[0], "client_token": TOKEN, "created_at": NOW,
                     "allowed_origins": ["https://www.client.fr"]}]
        return None
    c = mk(respond)
    assert c.put("/api/v1/rum/apps/5", headers=MEMBER, json={"allowed_origins": ["ftp://x"]}).status_code == 400
    r = c.put("/api/v1/rum/apps/5", headers=MEMBER, json={"allowed_origins": ["https://WWW.client.fr/"]})
    assert r.status_code == 200 and r.json()["allowed_origins"] == ["https://www.client.fr"]
    params = c.db.params_of("UPDATE rum_apps SET name")[0]
    assert '"https://www.client.fr"' in params[1]
