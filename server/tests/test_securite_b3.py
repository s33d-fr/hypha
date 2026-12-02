"""Revue de sécurité du 01/12/2026, B3 : anti-CSRF. Une écriture authentifiée par le cookie de session
doit venir de HYPHA_PUBLIC_URL (Sec-Fetch-Site, sinon Origin, sinon Referer) ; les routes qui ne
s'authentifient pas par le cookie en sont exemptées. Cookie de session préfixé __Host- en HTTPS."""
from types import SimpleNamespace

import pytest
from fausse_base import OWNER, mk  # noqa: F401  (mk : fixture)
from fastapi.responses import JSONResponse

from hypha.auth import accounts
from hypha.auth import routes as auth_routes
from hypha.auth.csrf import origin_of, same_origin
from hypha.runtime import Runtime, set_runtime

PUBLIC = "https://hypha.s33d.fr"
SID = "s" * 43


def test_origin_rules():
    assert origin_of("https://HYPHA.s33d.fr:443/x?y") == PUBLIC
    assert origin_of("http://hypha.local:8080/") == "http://hypha.local:8080"
    assert origin_of("null") is None and origin_of("javascript:alert(1)") is None
    ok = origin_of(PUBLIC)
    assert same_origin({"sec-fetch-site": "same-origin"}, ok)
    assert same_origin({"origin": PUBLIC}, ok)
    assert same_origin({"referer": PUBLIC + "/#/settings/actions"}, ok)
    assert not same_origin({}, ok), "ni Sec-Fetch-Site, ni Origin, ni Referer : refus"
    assert not same_origin({"origin": "null"}, ok)
    assert not same_origin({"origin": "https://www.s33d.fr"}, ok), "sous-domaine frère"
    assert not same_origin({"sec-fetch-site": "same-site", "origin": "https://www.s33d.fr"}, ok)
    assert not same_origin({"origin": "https://hypha.s33d.fr.evil.example"}, ok)
    assert not same_origin({"origin": "http://hypha.s33d.fr"}, ok), "autre schéma"
    assert not same_origin({"referer": "https://www.s33d.fr/hypha.s33d.fr"}, ok)


def _session(s, params):
    if "FROM sessions s JOIN users u" in s:
        return [{"id": params[0], "user_id": 1, "org_id": 1, "email": "alice@example.org", "name": "Alice",
                 "role": "admin"}]
    return None


def test_cookie_writes_need_the_public_origin(mk):
    c = mk(_session)
    c.cookies.set(accounts.SECURE_COOKIE_NAME, SID)
    approve = "/api/v1/actions/5/approve"
    for headers in ({}, {"Origin": "https://www.s33d.fr"}, {"Origin": "null"},
                    {"Sec-Fetch-Site": "same-site", "Origin": "https://www.s33d.fr"},
                    {"Referer": "https://www.s33d.fr/page"}):
        r = c.post(approve, headers=headers)
        assert r.status_code == 403 and r.json()["error"] == "csrf_origin", (headers, r.text)
    assert not any("UPDATE agent_actions" in s for s in c.db.sqls()), "rien d'approuvé"
    for headers in ({"Origin": PUBLIC}, {"Sec-Fetch-Site": "same-origin"}, {"Referer": PUBLIC + "/#/settings"}):
        r = c.post(approve, headers=headers)
        assert r.status_code != 403, (headers, r.text)          # la route répond (404 : action absente)
    assert c.get("/api/v1/actions").status_code == 200, "lecture : aucun contrôle"
    r = c.put("/api/v1/monitors/3", json={}, headers={"Origin": "https://www.s33d.fr"})
    assert r.status_code == 403 and r.json()["error"] == "csrf_origin"
    r = c.delete("/api/v1/monitors/3", headers={"Origin": "https://www.s33d.fr"})
    assert r.status_code == 403


def test_exempt_routes_and_keys(mk):
    c = mk(_session)
    c.cookies.set(accounts.SECURE_COOKIE_NAME, SID)
    evil = {"Origin": "https://www.s33d.fr"}
    # RUM d'un site frère (sendBeacon porte le cookie Lax) : pas de contrôle d'origine.
    assert c.post("/api/v1/intake/rum?token=pubx", json={}, headers=evil).status_code != 403
    assert c.post("/api/v1/intake/metrics", json={}, headers=evil).status_code == 401, "clé d'ingestion exigée"
    assert c.post("/v1/metrics", content=b"", headers=evil).status_code != 403
    assert c.post("/api/stripe/webhook", content=b"{}", headers=evil).status_code != 403
    assert c.post("/api/public/dashboards/" + "x" * 20 + "/query", json={}, headers=evil).status_code != 403
    # Clé d'application : authentifiée par la clé, jamais par le cookie. Le contrôle d'origine ne
    # s'applique pas ; l'approbation reste refusée à une clé par la règle de session (revue A3).
    r = c.post("/api/v1/actions/5/approve", headers={**OWNER, **evil})
    assert r.json().get("error") != "csrf_origin", r.text
    assert r.status_code == 403 and r.json()["error"] == "session_required", r.text
    # Sans cookie : pas de session à détourner, le contrôle ne s'applique pas (401 plus loin).
    c.cookies.clear()
    assert c.post("/api/v1/actions/5/approve", headers=evil).status_code == 401


def test_session_cookie_is_host_prefixed_over_https(mk):
    assert accounts.session_cookie_name(SimpleNamespace(cookie_secure=True)) == "__Host-hypha_session"
    assert accounts.session_cookie_name(SimpleNamespace(cookie_secure=False)) == "hypha_session"
    c = mk(_session)
    resp = JSONResponse({})
    auth_routes._set_session_cookie(resp, SID)
    cookies = resp.headers.getlist("set-cookie")
    main = [x for x in cookies if x.startswith("__Host-hypha_session=")][0].lower()
    assert "secure" in main and "path=/" in main and "domain" not in main and "httponly" in main
    assert any(x.startswith("hypha_session=") and "max-age=0" in x.lower() for x in cookies), "ancien cookie effacé"
    # L'ancien nom n'authentifie plus en HTTPS (déconnexion unique au passage).
    c.cookies.set("hypha_session", SID)
    assert c.get("/api/v1/me").status_code == 401
    c.cookies.clear()
    c.cookies.set(accounts.SECURE_COOKIE_NAME, SID)
    assert c.get("/api/v1/me").status_code == 200


def test_plain_http_selfhosted_keeps_the_name(monkeypatch):
    from hypha.config import get_settings
    monkeypatch.setenv("HYPHA_PUBLIC_URL", "http://hypha.local:8080")
    get_settings.cache_clear()
    try:
        settings = get_settings()
        assert not settings.cookie_secure and accounts.session_cookie_name(settings) == "hypha_session"
        set_runtime(Runtime(settings=settings, db=None))
        resp = JSONResponse({})
        auth_routes._set_session_cookie(resp, SID)
        assert [x.split("=")[0] for x in resp.headers.getlist("set-cookie")] == ["hypha_session"]
    finally:
        set_runtime(None)
        get_settings.cache_clear()


@pytest.mark.parametrize("path", ["/api/auth/deconnexion", "/api/v1/push/ack", "/api/v1/orgs/switch"])
def test_session_routes_outside_v1_prefix_are_checked(mk, path):
    c = mk(_session)
    c.cookies.set(accounts.SECURE_COOKIE_NAME, SID)
    r = c.post(path, json={}, headers={"Origin": "https://www.s33d.fr"})
    assert r.status_code == 403 and r.json()["error"] == "csrf_origin"
