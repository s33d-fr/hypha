"""Applications iOS et Android : tickets du relais, envoi APNs et FCM (transport simulé), relais d'un
serveur auto-hébergé, routes du relais, connexion PKCE des applications et jeton Bearer.
Aucun réseau, aucune base."""
import asyncio
import base64
import hashlib
import json
import time

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa

import test_push
from test_push import NOW, RouteDB, SESSION, STATE, decrypt, device, notice, ua_keys  # pose aussi l'environnement

from fastapi.testclient import TestClient  # noqa: E402

from hypha.app import create_app  # noqa: E402
from hypha.auth import accounts, mobile  # noqa: E402
from hypha.config import get_settings  # noqa: E402
from hypha.push import native, service, webpush  # noqa: E402
from hypha.runtime import Runtime, set_runtime  # noqa: E402

SECRET = "ab" * 32
APNS_TOKEN = "a1" * 32
FCM_TOKEN = "dQw4w9WgXcQ:APA91bH" + "x" * 140


def _apns_key():
    key = ec.generate_private_key(ec.SECP256R1())
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()
    return key, pem


def _fcm_account():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()
    return key, {"type": "service_account", "project_id": "hypha-s33d", "private_key_id": "k1", "private_key": pem,
                 "client_email": "push@hypha-s33d.iam.gserviceaccount.com",
                 "token_uri": "https://oauth2.googleapis.com/token"}


@pytest.fixture()
def relay_settings(monkeypatch, tmp_path):
    """Serveur qui tient les clés de l'application (hypha.s33d.fr)."""
    apns_key, pem = _apns_key()
    fcm_key, acct = _fcm_account()
    (tmp_path / "apns.p8").write_text(pem)
    (tmp_path / "fcm.json").write_text(json.dumps(acct))
    monkeypatch.setenv("HYPHA_SECRET", SECRET)
    monkeypatch.setenv("HYPHA_APNS_KEY_FILE", str(tmp_path / "apns.p8"))
    monkeypatch.setenv("HYPHA_APNS_KEY_ID", "ABC123DEFG")
    monkeypatch.setenv("HYPHA_APNS_TEAM_ID", "SV2CZJXS9F")
    monkeypatch.setenv("HYPHA_FCM_ACCOUNT_FILE", str(tmp_path / "fcm.json"))
    monkeypatch.delenv("HYPHA_PUSH_RELAY", raising=False)
    monkeypatch.delenv("HYPHA_VAPID_PRIVATE_KEY", raising=False)
    get_settings.cache_clear()
    s = get_settings()
    yield s, apns_key.public_key(), fcm_key.public_key()
    get_settings.cache_clear()


@pytest.fixture()
def no_sleep(monkeypatch):
    async def instant(_):
        return None
    monkeypatch.setattr(native.asyncio, "sleep", instant)


# ── tickets ─────────────────────────────────────────────────────────────────────

def test_ticket_round_trip_deterministic_and_sealed(relay_settings):
    s, _, _ = relay_settings
    t1 = native.make_ticket(s, "apns", APNS_TOKEN)
    assert t1 == native.make_ticket(s, "apns", APNS_TOKEN)                # même appareil, même adresse
    assert t1 != native.make_ticket(s, "apns-dev", APNS_TOKEN)
    assert APNS_TOKEN not in t1 and native.TICKET_RE.match(t1)
    assert native.open_ticket(s, t1) == ("apns", APNS_TOKEN)
    assert native.open_ticket(s, native.make_ticket(s, "fcm", FCM_TOKEN)) == ("fcm", FCM_TOKEN)
    assert native.is_native(native.PREFIX + t1) and service.endpoint_ok(native.PREFIX + t1)
    assert not service.endpoint_ok("relay:v1.abc") and not native.is_native("https://fcm.googleapis.com/x")
    tampered = t1[:-2] + ("A" if t1[-2] != "A" else "B") + t1[-1]
    with pytest.raises(native.TicketError):
        native.open_ticket(s, tampered)
    other = type(s)(**{**s.__dict__, "secret": bytes.fromhex("cd" * 32)})
    with pytest.raises(native.TicketError):
        native.open_ticket(other, t1)                                      # un autre relais ne l'ouvre pas
    for transport, token in (("apns", "zz" * 32), ("fcm", "a b"), ("sms", APNS_TOKEN)):
        with pytest.raises(native.TicketError):
            native.make_ticket(s, transport, token)


def test_availability(relay_settings):
    s, _, _ = relay_settings
    assert native.direct(s) and native.available(s) and service.any_ready(s) and not service.web_ready(s)
    bare = type(s)(**{**s.__dict__, "apns_key": "", "fcm_account": {}})
    assert not native.direct(bare) and not native.available(bare)
    relayed = type(s)(**{**bare.__dict__, "push_relay": "https://hypha.s33d.fr"})
    assert native.available(relayed) and not native.direct(relayed)


def test_seal_shrinks_long_bodies():
    key, pub, auth = ua_keys()
    body = {"v": 1, "title": "Alerte · P1 · Disque", "body": "日本語" * 400, "url": "/#/problems", "lang": "ja"}
    sealed = native.seal(body, pub, auth)
    plain = json.loads(decrypt(webpush.unb64u(sealed), key, webpush.unb64u(auth)))
    assert len(json.dumps(plain, ensure_ascii=False).encode()) <= native.MAX_PLAINTEXT
    assert plain["title"] == body["title"] and plain["body"].endswith("…")
    assert len(sealed) <= 4000


# ── APNs et FCM ─────────────────────────────────────────────────────────────────

def test_apns_send_headers_payload_and_statuses(relay_settings, no_sleep):
    s, apns_public, _ = relay_settings
    key, pub, auth = ua_keys()
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        token = request.url.path.rsplit("/", 1)[1]
        if token.startswith("dead"):
            return httpx.Response(410, json={"reason": "Unregistered"})
        if token.startswith("beef") and len([c for c in calls if c.url.path.endswith(token)]) == 1:
            return httpx.Response(503, json={"reason": "ServiceUnavailable"})
        if token.startswith("bad0"):
            return httpx.Response(403, json={"reason": "InvalidProviderToken"})
        return httpx.Response(200)

    native.set_client("apns", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    body = service.payload(notice(), 4, "de", True, s.public_url)

    def run(token, transport="apns"):
        sub = device(1, native.PREFIX + native.make_ticket(s, transport, token), pub, auth, lang="de")
        return asyncio.run(native.deliver(s, None, sub, body, "high", "4:3:x", 86400))

    assert run(APNS_TOKEN) == ("ok", "")
    r = calls[-1]
    assert r.url.host == "api.push.apple.com" and r.url.path == f"/3/device/{APNS_TOKEN}"
    assert r.headers["apns-topic"] == "fr.s33d.hypha" and r.headers["apns-push-type"] == "alert"
    assert r.headers["apns-priority"] == "10" and len(r.headers["apns-collapse-id"]) <= 64
    tok = r.headers["authorization"].removeprefix("bearer ")
    assert jwt.get_unverified_header(tok)["kid"] == "ABC123DEFG"
    assert jwt.decode(tok, apns_public, algorithms=["ES256"])["iss"] == "SV2CZJXS9F"
    sent = json.loads(r.content)
    assert sent["aps"]["mutable-content"] == 1 and sent["aps"]["category"] == native.CATEGORY
    assert sent["aps"]["alert"]["body"] == native.FALLBACK["de"]                 # repli sans contenu
    assert "Disque" not in r.content.decode()                                      # rien en clair
    clear = json.loads(decrypt(webpush.unb64u(sent["e"]), key, webpush.unb64u(auth)))
    assert clear["title"].startswith("Alarm · P1") and clear["can_ack"] is True and clear["org_id"] == 4
    assert run(APNS_TOKEN, "apns-dev") == ("ok", "") and calls[-1].url.host == "api.sandbox.push.apple.com"
    assert run("dead" + "0" * 60)[0] == "gone"
    assert run("beef" + "0" * 60) == ("ok", "")
    status, detail = run("bad0" + "0" * 60)
    assert status == "fail" and "InvalidProviderToken" in detail


def test_fcm_token_cache_payload_and_statuses(relay_settings, no_sleep):
    s, _, fcm_public = relay_settings
    key, pub, auth = ua_keys()
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if request.url.host == "oauth2.googleapis.com":
            form = dict(x.split("=", 1) for x in request.content.decode().split("&"))
            claims = jwt.decode(form["assertion"], fcm_public, algorithms=["RS256"],
                                audience="https://oauth2.googleapis.com/token")
            assert claims["scope"] == native.FCM_SCOPE
            return httpx.Response(200, json={"access_token": "ya29.essai", "expires_in": 3600})
        msg = json.loads(request.content)["message"]
        assert request.headers["authorization"] == "Bearer ya29.essai"
        if msg["token"].startswith("gone"):
            return httpx.Response(404, json={"error": {"status": "NOT_FOUND",
                                                       "details": [{"errorCode": "UNREGISTERED"}]}})
        if msg["token"].startswith("argh"):
            return httpx.Response(400, json={"error": {"status": "INVALID_ARGUMENT"}})
        return httpx.Response(200, json={"name": "projects/hypha-s33d/messages/1"})

    native.set_client("fcm", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    body = service.payload(notice(state="OK"), 4, "fr", True, s.public_url)

    def run(token):
        sub = device(1, native.PREFIX + native.make_ticket(s, "fcm", token), pub, auth)
        return asyncio.run(native.deliver(s, None, sub, body, "normal", "4:3:x", 3600))

    assert run(FCM_TOKEN) == ("ok", "")
    assert run(FCM_TOKEN) == ("ok", "")
    assert sum(1 for c in calls if c.url.host == "oauth2.googleapis.com") == 1          # jeton gardé
    send = [c for c in calls if c.url.host == "fcm.googleapis.com"][-1]
    assert send.url.path == "/v1/projects/hypha-s33d/messages:send"
    msg = json.loads(send.content)["message"]
    assert set(msg) == {"token", "data", "android"} and "notification" not in msg            # « data » seul
    assert msg["android"]["priority"] == "NORMAL" and msg["android"]["ttl"] == "3600s"
    clear = json.loads(decrypt(webpush.unb64u(msg["data"]["e"]), key, webpush.unb64u(auth)))
    assert clear["state"] == "OK" and clear["can_ack"] is False
    assert run("gone" + "x" * 60)[0] == "gone"
    assert run("argh" + "x" * 60)[0] == "fail"                         # INVALID_ARGUMENT : abonnement gardé


def test_selfhosted_goes_through_relay(relay_settings, no_sleep):
    s, _, _ = relay_settings
    ticket = native.make_ticket(s, "apns", APNS_TOKEN)
    selfhosted = type(s)(**{**s.__dict__, "mode": "selfhosted", "secret": bytes.fromhex("ef" * 32),
                            "apns_key": "", "fcm_account": {}, "push_relay": "https://hypha.s33d.fr"})
    key, pub, auth = ua_keys()
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(410 if len(seen) > 1 else 200, json={"status": "ok"})

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            sub = device(1, native.PREFIX + ticket, pub, auth, lang="it")
            body = service.payload(notice(), 9, "it", True, selfhosted.public_url)
            return [await native.deliver(selfhosted, client, sub, body, "high", "9:3:x", 86400) for _ in range(2)]

    first, second = asyncio.run(run())
    assert first == ("ok", "") and second[0] == "gone"
    req = seen[0]
    assert set(req) == {"ticket", "data", "collapse", "urgency", "ttl", "lang"} and req["ticket"] == ticket
    assert req["lang"] == "it" and "Disque" not in json.dumps(req)          # le relais ne lit rien
    assert json.loads(decrypt(webpush.unb64u(req["data"]), key, webpush.unb64u(auth)))["org_id"] == 9
    off = type(selfhosted)(**{**selfhosted.__dict__, "push_relay": ""})
    status, detail = asyncio.run(native.deliver(off, None, device(1, native.PREFIX + ticket, pub, auth), {}, "high",
                                                "x", 60))
    assert status == "fail" and "HYPHA_PUSH_RELAY" in detail


def test_send_notice_mixes_web_and_native(relay_settings, monkeypatch, no_sleep):
    """Sans VAPID, un appareil de navigateur est écarté, l'application reçoit."""
    s, _, _ = relay_settings
    key, pub, auth = ua_keys()
    native.set_client("apns", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200))))
    from test_push import LogDB
    endpoint = native.PREFIX + native.make_ticket(s, "apns", APNS_TOKEN)
    db = LogDB({"SELECT org_id, config FROM notification_channels": [{"org_id": 2, "config": {"all": True}}],
                "SELECT s.id, s.user_id": [device(1, "https://fcm.googleapis.com/a", pub, auth),
                                           device(2, endpoint, pub, auth, "en", "admin")]})
    assert asyncio.run(service.send_notice(s, None, notice(), db)) == "envoyé sur 1 appareil(s) sur 1"


# ── routes du relais ────────────────────────────────────────────────────────────

@pytest.fixture()
def app_client(relay_settings):
    s, _, _ = relay_settings
    STATE.clear()
    db = RouteDB()
    set_runtime(Runtime(settings=s, db=db))
    c = TestClient(create_app(), raise_server_exceptions=True, base_url="https://testserver")
    c.db = db
    yield c
    set_runtime(None)


def test_relay_routes(app_client, monkeypatch):
    r = app_client.post("/api/relay/inscription", json={"transport": "apns", "token": APNS_TOKEN})
    assert r.status_code == 200, r.text
    ticket = r.json()["ticket"]
    assert r.json()["endpoint"] == "relay:" + ticket
    assert app_client.post("/api/relay/inscription", json={"transport": "apns", "token": "nope" * 10}
                           ).status_code == 400
    got = []

    async def fake_send(settings, transport, token, data, collapse, urgency, ttl, lang):
        got.append((transport, token, collapse, urgency, ttl, lang))
        return ("gone", "APNs 410 Unregistered") if token.startswith("b") else ("ok", "")

    monkeypatch.setattr(native, "send_direct", fake_send)
    _, pub, auth = ua_keys()
    data = native.seal({"v": 1, "title": "x"}, pub, auth)
    r = app_client.post("/api/relay/envoi", json={"ticket": ticket, "data": data, "collapse": "abc_DEF-1",
                                                  "urgency": "normal", "ttl": 600, "lang": "pl"})
    assert r.status_code == 200 and got[-1] == ("apns", APNS_TOKEN, "abc_DEF-1", "normal", 600, "pl")
    r = app_client.post("/api/relay/envoi", json={"ticket": "v1." + "A" * 80, "data": data, "collapse": "a"})
    assert r.status_code == 410
    bticket = native.make_ticket(get_settings(), "apns", "b" * 64)
    assert app_client.post("/api/relay/envoi", json={"ticket": bticket, "data": data, "collapse": "a"}).status_code == 410
    assert app_client.post("/api/relay/envoi", json={"ticket": ticket, "data": "A" * 60, "collapse": "a"}
                           ).status_code == 400
    assert app_client.post("/api/relay/envoi", json={"ticket": ticket, "data": data, "collapse": "a/b"}
                           ).status_code == 400


def test_relay_routes_closed_without_keys(monkeypatch):
    monkeypatch.setenv("HYPHA_SECRET", SECRET)
    for k in ("HYPHA_APNS_KEY_FILE", "HYPHA_FCM_ACCOUNT_FILE"):
        monkeypatch.delenv(k, raising=False)
    get_settings.cache_clear()
    set_runtime(Runtime(settings=get_settings(), db=RouteDB()))
    try:
        c = TestClient(create_app())
        r = c.post("/api/relay/inscription", json={"transport": "fcm", "token": FCM_TOKEN})
        assert r.status_code == 404 and r.json()["error"] == "relay_unavailable"
    finally:
        set_runtime(None)
        get_settings.cache_clear()


# ── connexion des applications ──────────────────────────────────────────────────

def pkce():
    verifier = base64.urlsafe_b64encode(b"v" * 48).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


def test_code_bound_to_verifier_and_short_lived(app_client):
    verifier, challenge = pkce()
    code = mobile.make_code(SESSION, challenge)
    assert SESSION not in code
    assert mobile.open_code(code, verifier) == SESSION
    assert mobile.open_code(code, "w" * 64) is None
    assert mobile.open_code(code, verifier, now=time.time() + mobile.CODE_TTL_S + 5) is None
    assert mobile.open_code(code[:-3] + "AAA", verifier) is None


def test_mobile_flow_confirmation_and_token(app_client, monkeypatch):
    c = app_client
    verifier, challenge = pkce()
    # Serveur à comptes locaux : la page de connexion du site, qui renvoie ensuite à l'accord.
    r = c.get(f"/api/auth/mobile?defi={challenge}&lang=de", follow_redirects=False)
    assert r.status_code == 302 and r.headers["location"] == "/?suite=%2Fapi%2Fauth%2Fmobile%2Ffin"
    # SSO : la connexion OIDC du site, avec retour sur l'accord.
    from hypha.runtime import rt
    rt().oidc = object()
    r = c.get(f"/api/auth/mobile?defi={challenge}&lang=de", follow_redirects=False)
    assert r.headers["location"] == "/api/auth/connexion?next=%2Fapi%2Fauth%2Fmobile%2Ffin"
    cookie_name = "__Host-hypha_mobile"
    assert cookie_name in r.cookies
    assert c.get("/api/auth/mobile?defi=court", follow_redirects=False).status_code == 400
    # Retour du SSO : session du site posée, page d'accord qui nomme le compte.
    c.cookies.set(accounts.session_cookie_name(get_settings()), SESSION)
    page = c.get("/api/auth/mobile/fin")
    assert page.status_code == 200 and "alice@example.org" in page.text and "Erlauben" in page.text
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    # Accord sans l'origine de HYPHA : refusé (anti-CSRF du cookie de session).
    assert c.post("/api/auth/mobile/fin", content="choix=oui",
                  headers={"Content-Type": "application/x-www-form-urlencoded"}).status_code == 403
    r = c.post("/api/auth/mobile/fin", content="choix=oui", follow_redirects=False,
               headers={"Content-Type": "application/x-www-form-urlencoded", "Origin": get_settings().public_url})
    assert r.status_code == 303 and r.headers["location"].startswith("fr.s33d.hypha://connexion?code=")
    ins = [p for q, p in c.db.log if q.startswith("INSERT INTO sessions")][-1]
    new_sid = ins[0]
    assert ins[3] == mobile.MOBILE_DAYS and ins[5].startswith(mobile.APP_UA) and new_sid != SESSION
    code = r.headers["location"].split("code=", 1)[1]
    r = c.post("/api/auth/mobile/jeton", json={"code": code, "verifieur": "x" * 43})
    assert r.status_code == 400 and r.json()["error"] == "invalid_grant"
    orig = test_push.respond

    def respond(sql, params):
        if " ".join(sql.split()).startswith("SELECT expires_at FROM sessions WHERE id = %s AND expires_at > now()"):
            return [{"expires_at": NOW}] if params[0] == new_sid else []
        return orig(sql, params)

    monkeypatch.setattr(test_push, "respond", respond)
    r = c.post("/api/auth/mobile/jeton", json={"code": code, "verifieur": verifier})
    assert r.status_code == 200, r.text
    assert r.json()["token"] == new_sid and r.json()["token_type"] == "Bearer"
    assert r.headers["cache-control"] == "no-store"


def test_mobile_cancel_and_expired(app_client):
    c = app_client
    assert c.get("/api/auth/mobile/fin").status_code == 400                       # ni cookie ni session
    _, challenge = pkce()
    c.get(f"/api/auth/mobile?defi={challenge}", follow_redirects=False)
    c.cookies.set(accounts.session_cookie_name(get_settings()), SESSION)
    r = c.post("/api/auth/mobile/fin", content="choix=non", follow_redirects=False,
               headers={"Content-Type": "application/x-www-form-urlencoded", "Origin": get_settings().public_url})
    assert r.status_code == 303 and r.headers["location"] == "fr.s33d.hypha://connexion?erreur=annulee"
    assert not any(q.startswith("INSERT INTO sessions") for q, _ in c.db.log)


def test_bearer_opens_the_api_and_logout(app_client):
    c = app_client
    c.cookies.clear()
    r = c.get("/api/v1/push/config", headers={"Authorization": f"Bearer {SESSION}"})
    assert r.status_code == 200 and r.json()["native"] is True
    # Écriture par jeton, sans Origin : pas de cookie, donc hors du contrôle anti-CSRF.
    _, pub, auth = ua_keys()
    ticket = native.make_ticket(get_settings(), "fcm", FCM_TOKEN)
    r = c.post("/api/v1/push/subscriptions", headers={"Authorization": f"Bearer {SESSION}"},
               json={"endpoint": "relay:" + ticket, "keys": {"p256dh": pub, "auth": auth}, "label": "Pixel 9",
                     "lang": "fr"})
    assert r.status_code == 201, r.text
    r = c.post("/api/auth/deconnexion", headers={"Authorization": f"Bearer {SESSION}"})
    assert r.status_code == 200 and r.json()["logout_url"] is None
    assert any(q.startswith("DELETE FROM sessions") and p == (SESSION,) for q, p in c.db.log)
