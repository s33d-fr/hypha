import pytest

from hypha.auth import passwords, signing
from hypha.auth.naming import org_name_from_email, slugify
from hypha.auth.oidc import pkce_pair, safe_next
from hypha.synthetics import netguard
from hypha.synthetics.probes import split_host_port
from hypha.synthetics.validate import normalize_test


def test_password_roundtrip():
    h = passwords.hash_password("correct horse")
    assert h.startswith("scrypt$32768$8$1$")
    assert passwords.verify_password("correct horse", h)
    assert not passwords.verify_password("wrong", h)
    assert not passwords.verify_password("x", None)
    assert not passwords.verify_password("x", "md5$abc")


def test_signed_state():
    secret = bytes(32)
    token = signing.sign({"s": "etat", "v": "verif"}, secret)
    assert signing.unsign(token, secret, 600)["s"] == "etat"
    assert signing.unsign(token, b"\x01" * 32, 600) is None
    assert signing.unsign(token[:-2] + "xx", secret, 600) is None
    assert signing.unsign(token, secret, -1) is None
    assert signing.unsign(None, secret, 600) is None


def test_pkce_and_next():
    import base64
    import hashlib
    verifier, challenge = pkce_pair()
    assert challenge == base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    assert safe_next("/dashboards/3") == "/dashboards/3"
    assert safe_next("https://evil.example/") == "/"
    assert safe_next("//evil.example") == "/"
    assert safe_next("/\\evil") == "/"


def test_org_names():
    assert org_name_from_email("alice@example.org") == "example"
    assert org_name_from_email("jean.dupont@gmail.com") == "jean.dupont"
    assert org_name_from_email(None) == "Mon organisation"
    assert slugify("Mairie d'Arras — Services") == "mairie-d-arras-services"
    assert slugify("!!!") == "org"


def test_netguard_public():
    assert netguard.is_public("8.8.8.8")
    for addr in ("172.16.1.245", "172.31.0.1", "127.0.0.1", "169.254.169.254", "::1", "fd00::1",
                 "::ffff:172.16.1.1", "100.64.0.1", "0.0.0.0"):
        assert not netguard.is_public(addr), addr


class _Inner:
    """Pile réseau factice : note les adresses jointes ; `down` : adresses injoignables."""

    def __init__(self, down=()):
        self.connected, self.down = [], set(down)

    async def connect_tcp(self, host, port, **kw):
        import httpcore
        if host in self.down:
            raise httpcore.ConnectError(f"{host} injoignable")
        self.connected.append((host, port))
        return "flux"


def test_guarded_backend_connects_to_the_vetted_address(monkeypatch):
    import asyncio
    answers = {"rebind.example": ["172.16.5.7"], "public.example": ["2001:db8::1", "93.184.216.34"]}

    async def fake_resolve(host, port, allow_private):
        addrs = answers[host]
        if not allow_private and any(a.startswith("172.16.") for a in addrs):
            raise netguard.TargetRefused(f"adresse non publique refusée : {addrs[0]}")
        return addrs, 0.1
    monkeypatch.setattr(netguard, "resolve", fake_resolve)

    # SaaS : le nom qui répond par une adresse privée au moment de la connexion est refusé, rien n'est joint.
    b = netguard.GuardedBackend(False)
    b._inner = _Inner()
    with pytest.raises(netguard.TargetRefused):
        asyncio.run(b.connect_tcp("rebind.example", 80))
    assert b._inner.connected == []
    # La connexion se fait à l'adresse vérifiée ; une adresse injoignable passe à la suivante.
    b._inner = _Inner(down={"2001:db8::1"})
    assert asyncio.run(b.connect_tcp("public.example", 443)) == "flux"
    assert b._inner.connected == [("93.184.216.34", 443)]
    # Auto-hébergé ou organisation autorisée : l'adresse privée passe.
    b2 = netguard.GuardedBackend(True)
    b2._inner = _Inner()
    asyncio.run(b2.connect_tcp("rebind.example", 8080))
    assert b2._inner.connected == [("172.16.5.7", 8080)]
    # Client partagé (notifications) : la garde du contexte, refus par défaut.
    b3 = netguard.GuardedBackend(None)
    b3._inner = _Inner()
    with pytest.raises(netguard.TargetRefused):
        asyncio.run(b3.connect_tcp("rebind.example", 80))

    async def allowed():
        token = netguard.ALLOW_PRIVATE.set(True)
        try:
            return await b3.connect_tcp("rebind.example", 81)
        finally:
            netguard.ALLOW_PRIVATE.reset(token)
    assert asyncio.run(allowed()) == "flux" and b3._inner.connected == [("172.16.5.7", 81)]


def test_guarded_transport_refuses_private_through_httpx():
    import asyncio

    import httpx
    transport = netguard.guarded_transport(False)
    assert isinstance(transport._pool._network_backend, netguard.GuardedBackend)

    async def go():
        async with httpx.AsyncClient(transport=transport) as client:
            await client.get("http://127.0.0.1:9/")
    with pytest.raises(netguard.TargetRefused):
        asyncio.run(go())


def test_notify_client_is_guarded_without_keepalive():
    from hypha.monitors import notify
    client = notify.make_client()
    pool = client._transport._pool
    assert isinstance(pool._network_backend, netguard.GuardedBackend) and pool._network_backend.allow_private is None
    assert pool._max_keepalive_connections == 0


def test_split_host_port():
    assert split_host_port("192.0.2.1:5432") == ("192.0.2.1", 5432)
    assert split_host_port("[::1]:443") == ("::1", 443)
    assert split_host_port("https://hypha.s33d.fr/x", 443) == ("hypha.s33d.fr", 443)
    assert split_host_port("example.org") == ("example.org", None)
    with pytest.raises(ValueError):
        split_host_port("h:99999")


def test_normalize_synthetics():
    t = normalize_test({"name": "Site", "kind": "http", "target": "https://hypha.s33d.fr/"}, icmp_ok=False)
    assert t["config"]["method"] == "GET" and t["config"]["expect_status"] == 200
    assert t["config"]["follow_redirects"] is True and t["interval_s"] == 60
    assert "ssl_days_warn" not in t["config"]
    t = normalize_test({"name": "Cert", "kind": "ssl", "target": "hypha.s33d.fr"}, icmp_ok=False)
    assert t["config"]["ssl_days_warn"] == 21
    t = normalize_test({"name": "DNS", "kind": "dns", "target": "s33d.fr", "config": {"record_type": "mx"}},
                       icmp_ok=False)
    assert t["config"]["record_type"] == "MX"
    t = normalize_test({"name": "Ping", "kind": "icmp", "target": "1.1.1.1"}, icmp_ok=True)
    assert t["config"]["count"] == 3
    with pytest.raises(ValueError, match="icmp"):
        normalize_test({"name": "Ping", "kind": "icmp", "target": "1.1.1.1"}, icmp_ok=False)


@pytest.mark.parametrize("data", [
    {"name": "x", "kind": "http", "target": "ftp://x"},
    {"name": "x", "kind": "http", "target": "https://x", "config": {"method": "TRACE"}},
    {"name": "x", "kind": "http", "target": "https://x", "config": {"expect_status": 999}},
    {"name": "x", "kind": "http", "target": "https://x", "config": {"timeout_s": 600}},
    {"name": "x", "kind": "tcp", "target": "noport"},
    {"name": "x", "kind": "dns", "target": "a b"},
    {"name": "x", "kind": "dns", "target": "s33d.fr", "config": {"nameserver": "pas-une-ip"}},
    {"name": "x", "kind": "http", "target": "https://x", "interval_s": 10},
    {"name": "", "kind": "tcp", "target": "a:1"},
    {"name": "x", "kind": "ftp", "target": "a:21"},
])
def test_normalize_synthetics_errors(data):
    with pytest.raises(ValueError):
        normalize_test(data, icmp_ok=True)
