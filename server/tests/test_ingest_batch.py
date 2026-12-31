"""Envoi groupé (contrat § 3.11) : une requête, un verdict par partie. Sans base (test_routes_nodb)."""
from dataclasses import replace

import test_revue_a as A
from test_revue_a import c  # noqa: F401
from test_routes_nodb import AGENT, NOW, client, post_gz  # noqa: F401  (pose psycopg s'il manque)

import psycopg  # noqa: E402

from hypha.ingest import batch  # noqa: E402
from hypha.runtime import rt  # noqa: E402

URL = "/api/v1/intake/batch"
TS = int(NOW.timestamp() * 1000)


def metrics(agent=AGENT):
    return {"route": "/api/v1/intake/metrics", "body": {"agent": agent, "series": [
        {"metric": "system.cpu.user", "type": "gauge", "unit": "percent", "tags": {"host": "web-01"},
         "points": [[TS, 12.5]]}]}}


def checks():
    return {"route": "/api/v1/intake/checks", "body": {"agent": AGENT, "checks": [
        {"ts": TS, "name": "systemd.unit", "status": 0, "message": "", "tags": {"unit": "nginx.service"}}]}}


def logs():
    return {"route": "/api/v1/intake/logs", "body": {"agent": AGENT, "logs": [
        {"ts": TS, "message": "bonjour", "status": "info", "service": "x", "source": "file"}]}}


def statuses(r):
    return [p["status"] for p in r.json()["parts"]]


def test_each_part_goes_through_its_route(client):  # noqa: F811
    r = post_gz(client, URL, {"parts": [metrics(), checks(), logs()]})
    assert r.status_code == 202, r.text
    assert statuses(r) == [202, 202, 202]
    assert [p["accepted"] for p in r.json()["parts"]] == [1, 1, 1]
    tables = [e[1].split()[1] for e in client.db.log if e[0] == "COPY"]
    assert tables == ["metric_points", "check_runs", "logs"]


def test_same_verdict_as_the_single_route(client):  # noqa: F811
    bad = {"agent": {"id": "pas-un-uuid", "hostname": "x"}, "series": []}
    alone = post_gz(client, "/api/v1/intake/metrics", bad)
    r = post_gz(client, URL, {"parts": [{"route": "/api/v1/intake/metrics", "body": bad}]})
    assert r.json()["parts"] == [{**alone.json(), "status": alone.status_code}]


def test_a_refused_part_does_not_stop_the_others(client):  # noqa: F811
    r = post_gz(client, URL, {"parts": [
        {"route": "/api/v1/intake/metrics", "body": {"agent": AGENT}}, {"route": "/api/v1/keys", "body": {}},
        {"route": URL, "body": {"parts": []}}, "x", {"route": "/api/v1/intake/logs", "body": []}, checks()]})
    assert statuses(r) == [400, 404, 404, 404, 400, 202]


def test_database_down_stops_the_batch(client, monkeypatch):  # noqa: F811
    calls = []

    async def down(request):
        calls.append(request.url.path)
        raise psycopg.OperationalError("base absente")
    monkeypatch.setitem(batch.HANDLERS, "/api/v1/intake/checks", down)
    r = post_gz(client, URL, {"parts": [metrics(), checks(), logs()]})
    assert r.status_code == 202
    assert statuses(r) == [202, 503, 503]
    assert calls == ["/api/v1/intake/checks"]


def test_time_limit(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(batch, "MAX_SECONDS", -1)
    r = post_gz(client, URL, {"parts": [metrics(), checks()]})
    assert statuses(r) == [503, 503]
    assert not [e for e in client.db.log if e[0] == "COPY"]


def test_envelope_errors(client):  # noqa: F811
    assert client.post(URL, json={"parts": []}).status_code == 401
    assert post_gz(client, URL, {}).status_code == 400
    assert post_gz(client, URL, {"parts": [{}] * (batch.MAX_PARTS + 1)}).status_code == 413


def test_one_rate_limit_token_per_batch(client, monkeypatch):  # noqa: F811
    seen = []
    monkeypatch.setattr(rt().ingest_limiter, "allow", lambda k: seen.append(k) or True)
    post_gz(client, URL, {"parts": [metrics(), checks(), logs()]})
    assert len(seen) == 1


def test_switch_off_answers_404(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(rt(), "settings", replace(rt().settings, intake_batch=False))
    assert post_gz(client, URL, {"parts": [metrics()]}).status_code == 404


def test_identity_is_checked_for_every_part(c):  # noqa: F811
    A._agent_row(c.db, secret=A.AGENT_SECRET, confirmed=True)
    A.identity.forget(A.AGENT_ID)
    host = {"route": "/api/v1/intake/host", "body": {"agent": A.AGENT, "host": {"hostname": "web-01"}}}
    device = {"route": "/api/v1/intake/metrics", "body": {"series": [], "agent": {
        **A.AGENT, "id": "6f1c2b8e-0000-4000-8000-0000000000aa", "hostname": "sw1", "via": A.AGENT_ID}}}
    r = A.post_gz(c, URL, {"parts": [host, device]})
    assert r.status_code == 202 and statuses(r) == [403, 403]
    assert {p["error"] for p in r.json()["parts"]} == {"agent_secret_missing"}
    r = A.post_gz(c, URL, {"parts": [host]}, headers={"X-Hypha-Agent-Secret": A.AGENT_SECRET})
    assert statuses(r) == [202], r.text
