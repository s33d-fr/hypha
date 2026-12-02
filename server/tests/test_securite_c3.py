"""Revue de sécurité du 01/12/2026, C3 : limite de débit par clé d'ingestion non nulle par défaut (SaaS),
plafonds quotidiens par espace pour les signaux qui n'en avaient pas, plafond de séries actives.
Plafonds pour la formule Découverte seule (décision du 02/12/2026) : Pro, Entreprise, interne et
auto-hébergé n'en ont aucun."""
import pytest
from fausse_base import INGEST_KEY, NOW, mk  # noqa: F401  (mk : fixture)

from hypha import quotas
from hypha.config import CAPS, get_settings
from hypha.runtime import Runtime

AGENT = {"id": "6f1c2b8e-0000-4000-8000-000000000001", "version": "0.15.2", "hostname": "web-01", "os": "linux",
         "arch": "amd64"}
TS = int(NOW.timestamp() * 1000)
KEY = {"X-Hypha-Api-Key": INGEST_KEY}
# Relevé de production du 01/12/2026 (plus gros espace, jour le plus chargé) : chaque défaut au moins 10 fois au-dessus.
MEASURED = {"metric_points": 44_428_527, "checks": 2_801_240, "events": 170, "processes": 2_546_904,
            "connections": 4_932_816, "containers": 31_944, "inventory": 200_000, "dbm_queries": 38_379,
            "rum_events": 367, "active_series": 10_247}


@pytest.fixture(autouse=True)
def _fresh():
    quotas._usage_db.clear()
    quotas._series_count.clear()
    quotas._reported.clear()
    yield
    quotas._usage_db.clear()
    quotas._series_count.clear()
    quotas._reported.clear()


def plan_is(code, usage_row=None, active=0, extra=None):
    def respond(s, params):
        if "FROM orgs o LEFT JOIN org_billing b" in s:
            return [{"plan": code, "retention_days": None, "status": "none"}]
        if s.startswith("SELECT * FROM usage_daily"):
            return [usage_row] if usage_row else []
        if s.startswith("SELECT count(*) AS n FROM metric_series"):
            return [{"n": active}]
        return extra(s, params) if extra else None
    return respond


def test_defaults_are_measured_and_rate_limit_is_on(monkeypatch):
    for name, (_env, default) in CAPS.items():
        assert default >= 10 * MEASURED[name], name
    get_settings.cache_clear()
    s = get_settings()
    assert s.saas and s.ingest_rate_per_min == 6000 and Runtime(settings=s, db=None).ingest_limiter.per_min == 6000
    monkeypatch.setenv("HYPHA_MODE", "selfhosted")
    get_settings.cache_clear()
    assert get_settings().ingest_rate_per_min == 0, "auto-hébergé : pas de limite par défaut"
    monkeypatch.setenv("HYPHA_INGEST_RATE_PER_MIN", "50")
    monkeypatch.setenv("HYPHA_CAP_EVENTS_PER_DAY", "7")
    get_settings.cache_clear()
    assert get_settings().ingest_rate_per_min == 50 and get_settings().caps["events"] == 7
    get_settings.cache_clear()


def test_daily_cap_refuses_with_402_and_counts(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_CAP_EVENTS_PER_DAY", "5")
    c = mk(plan_is("decouverte", {"events": 5}))
    r = c.post("/api/v1/intake/events", headers=KEY, json={"agent": AGENT, "events": [{"ts": TS, "title": "x"}]})
    assert r.status_code == 402, r.text
    assert r.json()["error"] == "plan_limit" and r.json()["quota"] == "daily_events" and r.json()["limit"] == 5
    assert not c.db.copies("events"), "rien d'écrit"
    from hypha.ingest.extras import state_of
    from hypha.runtime import rt
    assert state_of(rt()).usage.pending_count(1, NOW.date(), "refused_rows") == 1
    ev = c.db.params_of("INSERT INTO events")
    assert ev and ev[0][1] == "quota_reached", "un événement de l'espace"


@pytest.mark.parametrize("route, body, signal", [
    ("/api/v1/intake/checks", {"checks": [{"ts": TS, "name": "x", "status": 0}]}, "checks"),
    ("/api/v1/intake/processes", {"ts": TS, "processes": [{"pid": 1, "name": "nginx"}]}, "processes"),
    ("/api/v1/intake/connections", {"ts": TS, "connections": [{"proto": "tcp"}]}, "connections"),
    ("/api/v1/intake/containers", {"ts": TS, "containers": [{"id": "abc"}]}, "containers"),
    ("/api/v1/intake/dbm", {"queries": [{"query_id": "1", "query": "SELECT 1", "calls": 1, "total_ms": 1.0}]},
     "dbm_queries"),
    ("/api/v1/intake/inventory", {"packages": [{"name": "nginx", "version": "1.28"}]}, "inventory"),
    ("/api/v1/intake/metrics", {"series": [{"metric": "m", "points": [[TS, 1.0]]}]}, "metric_points"),
])
def test_every_signal_has_its_cap(mk, monkeypatch, route, body, signal):
    monkeypatch.setenv(CAPS[signal][0], "1")
    c = mk(plan_is("decouverte", {signal: 1}))
    r = c.post(route, headers=KEY, json={"agent": AGENT, **body})
    assert r.status_code == 402 and r.json()["quota"] == f"daily_{signal}", r.text


@pytest.mark.parametrize("code", ["pro", "entreprise", "interne", None])
def test_paid_internal_and_self_hosted_have_no_cap(mk, monkeypatch, code):
    monkeypatch.setenv("HYPHA_CAP_EVENTS_PER_DAY", "1")
    if code is None:
        monkeypatch.setenv("HYPHA_MODE", "selfhosted")
    c = mk(plan_is(code or "interne", {"events": 10_000}))
    r = c.post("/api/v1/intake/events", headers=KEY, json={"agent": AGENT, "events": [{"ts": TS, "title": "x"}]})
    assert r.status_code == 202, r.text
    assert c.db.copies("events")


def test_active_series_cap_refuses_only_new_series(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_CAP_ACTIVE_SERIES", "3")
    c = mk(plan_is("decouverte", active=2))
    series = [{"metric": f"app.m{i}", "tags": {"host": "web-01", "id": str(i)}, "points": [[TS, 1.0], [TS - 1000, 2.0]]}
              for i in range(3)]
    r = c.post("/api/v1/intake/metrics", headers=KEY, json={"agent": AGENT, "series": series})
    assert r.status_code == 202, r.text
    assert r.json() == {"status": "ok", "accepted": 2, "dropped": 4}, "une série créée (place restante), deux refusées"
    inserted = c.db.params_of("INSERT INTO metric_series")
    assert inserted and inserted[0][2] == ["app.m0"]
    from hypha.ingest.extras import state_of
    from hypha.runtime import rt
    usage = state_of(rt()).usage
    assert usage.pending_count(1, NOW.date(), "refused_series") == 2
    assert usage.pending_count(1, NOW.date(), "refused_rows") == 4
    # Série connue (en cache) : passe toujours, même au plafond.
    r = c.post("/api/v1/intake/metrics", headers=KEY, json={"agent": AGENT, "series": series[:1]})
    assert r.json()["accepted"] == 2 and r.json()["dropped"] == 0


def test_series_already_in_base_are_not_creations(mk, monkeypatch):
    """Cache vide après un redémarrage : au plafond, les séries déjà en base passent."""
    monkeypatch.setenv("HYPHA_CAP_ACTIVE_SERIES", "2")
    from hypha.util import tags_hash
    tags = {"host": "web-01"}

    def existing(s, params):
        if s.startswith("SELECT name, tags_hash FROM metric_series"):
            return [{"name": "system.cpu.user", "tags_hash": tags_hash(tags)}]
        return None
    c = mk(plan_is("decouverte", active=2, extra=existing))
    r = c.post("/api/v1/intake/metrics", headers=KEY, json={"agent": AGENT, "series": [
        {"metric": "system.cpu.user", "tags": tags, "points": [[TS, 1.0]]},
        {"metric": "nouvelle", "tags": tags, "points": [[TS, 1.0]]}]})
    assert r.json() == {"status": "ok", "accepted": 1, "dropped": 1}, r.text
