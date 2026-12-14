"""Sessions des utilisateurs (contrat § 54) : bloc de session des lignes HAProxy, cookie hypha_sid de
nginx et Apache, empreintes, robots, agrégation d'un lot, chronologie."""
import base64
import hashlib
import hmac

from hypha import sessions as S
from hypha.ingest import pipelines as P

SECRET = b"\x01" * 32
TS = 1_800_000_000_000

LINE = ('haproxy[2442257]: 198.51.100.23:55504 [11/Dec/2026:05:30:05.401] http_frontend bk_entreprises/web4 '
        '0/0/0/118/118 200 8685 - - ---- 177/44/20/0/0 0/0 '
        '{hypha h=shop.example.com x=198.51.100.7%2C%20203.0.113.50 s=- k=- '
        'u=Mozilla%2F5.0%20(Windows%20NT%2010.0%3B%20Win64%3B%20x64)%20Chrome%2F142.0} '
        '"GET /etablissement/centre-77568111700054?x=1 HTTP/1.1"')


def test_haproxy_session_block_parsed():
    a = P.parse_access(LINE)
    assert a["http.host"] == "shop.example.com"
    # Dernière adresse du X-Forwarded-For (écrite par le reverse), pas celle que le client a pu poser.
    assert a["network.client.ip"] == "203.0.113.50"
    assert a["network.peer.ip"] == "198.51.100.23"
    assert a["http.useragent"].startswith("Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    assert "session.rum_id" not in a and "session.cookie_fp" not in a
    assert a["haproxy.backend"] == "bk_entreprises" and a["haproxy.server"] == "web4"
    assert a["http.url_path"] == "/etablissement/centre-77568111700054"


def test_haproxy_block_with_sid_and_fingerprint():
    line = LINE.replace("s=- k=-", "s=0123456789abcdef0123456789abcdef-1 k=A1B2C3D4E5F60718")
    a = P.parse_access(line)
    assert a["session.rum_id"] == "0123456789abcdef0123456789abcdef-1"
    assert a["session.cookie_fp"] == "a1b2c3d4e5f60718"


def test_haproxy_line_without_block_unchanged():
    line = LINE.replace(LINE[LINE.index("{hypha"):LINE.index('} "') + 2], "")
    a = P.parse_access(line)
    assert a["network.client.ip"] == "198.51.100.23" and "http.host" not in a


def test_nginx_combined_with_hypha_sid():
    a = P.parse_access('203.0.113.7 - - [18/Nov/2026:14:03:12 +0100] "GET /x?a=1 HTTP/1.1" 200 5123 "https://r/" '
                       '"Mozilla/5.0" 0.012 hypha_sid=0123456789abcdef0123456789abcdef-1')
    assert a["session.rum_id"] == "0123456789abcdef0123456789abcdef-1" and a["duration"] == 12.0
    a = P.parse_access('203.0.113.7 - - [18/Nov/2026:14:03:12 +0100] "GET /x HTTP/1.1" 200 5 "-" "Mozilla/5.0" '
                       'hypha_sid=-')
    assert "session.rum_id" not in a
    # nginx écrit une valeur vide quand le cookie est absent : la ligne reste décodée.
    a = P.parse_access('203.0.113.7 - - [18/Nov/2026:14:03:12 +0100] "GET /x HTTP/1.1" 200 5 "-" "Mozilla/5.0" '
                       '0.003 hypha_sid=')
    assert a["http.status_code"] == 200 and "session.rum_id" not in a and a["http.useragent"] == "Mozilla/5.0"


def test_fingerprint_matches_haproxy_converter():
    # req.cook(sess),hmac(sha256,<secret base64>),bytes(0,8),hex : HAProxy écrit l'hexadécimal en
    # majuscules ; le serveur compare en minuscules.
    value = "s%3Aabc.def"
    expected = hmac.new(SECRET, value.encode(), hashlib.sha256).digest()[:8].hex()
    assert S.fingerprint(SECRET, value) == expected
    assert base64.b64decode(S.secret_b64(SECRET)) == SECRET


def test_bots_and_user_agents():
    assert S.is_bot(None) and S.is_bot("-") and S.is_bot("hypha-agent/0.20.4 (linux)")
    assert S.is_bot("Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)")
    assert S.is_bot("curl/8.5.0") and S.is_bot("Mozilla/5.0 (compatible; AhrefsBot/7.0)")
    assert not S.is_bot("okhttp/4.12.0") and not S.is_bot("HYPHA/1 CFNetwork/1568 Darwin/24.0.0")
    assert not S.is_bot("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605 Version/18.1 "
                        "Mobile/15E148 Safari/604.1")
    assert S.parse_user_agent("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605 "
                              "Version/18.1 Mobile/15E148 Safari/604.1") == ("Safari", "iOS", "mobile")
    assert S.parse_user_agent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/142.0 "
                              "Safari/537.36 Edg/142.0") == ("Edge", "Windows", "desktop")
    assert S.parse_user_agent("Mozilla/5.0 (Linux; Android 15; SM-X710) AppleWebKit/537.36 Chrome/142.0 "
                              "Safari/537.36") == ("Chrome", "Android", "tablet")


def test_last_forwarded_and_sid():
    assert S.last_forwarded("1.2.3.4, 5.6.7.8") == "5.6.7.8"
    assert S.last_forwarded("evil, not-an-ip") is None and S.last_forwarded("-") is None
    assert S.clean_sid("0123456789ABCDEF0123456789abcdef-0") == "0123456789abcdef0123456789abcdef"
    assert S.clean_sid("abc") is None and S.clean_sid("-") is None


def test_batch_keys_in_order_of_preference():
    b = S.Batch()
    base = P.parse_access(LINE)
    nested = {}
    for k, v in base.items():
        P.merge(nested, {k: v})
    # visiteur : adresse + agent utilisateur
    k1 = S.add_access(b, nested, TS, "lb01", SECRET)
    assert k1.startswith("v:") and len(k1) == 18
    assert k1 == S.add_access(b, nested, TS + 1000, "lb01", SECRET)
    s = b.by_key[k1]
    assert s.requests == 2 and s.kind == "visitor" and not s.bot and s.app == "shop.example.com"
    assert s.targets[("shop.example.com", "lb01", "bk_entreprises", "web4")][2] == 2
    # empreinte de cookie
    with_fp = {**nested, "session": {"cookie_fp": "a1b2c3d4e5f60718"}}
    assert S.add_access(b, with_fp, TS, "lb01", SECRET) == "k:a1b2c3d4e5f60718"
    # identifiant RUM : la même session que le navigateur
    with_sid = {**nested, "session": {"rum_id": "0123456789abcdef0123456789abcdef-1",
                                      "cookie_fp": "a1b2c3d4e5f60718"}}
    assert S.add_access(b, with_sid, TS, "lb01", SECRET) == "0123456789abcdef0123456789abcdef"
    assert b.by_key["0123456789abcdef0123456789abcdef"].cookie_fp == "a1b2c3d4e5f60718"
    # machine : agent HYPHA
    agent = {**nested, "http": {**nested["http"], "useragent": "hypha-agent/0.20.4"}}
    k4 = S.add_access(b, agent, TS, "lb01", SECRET)
    assert b.by_key[k4].bot
    # ligne sans agent utilisateur ni cookie : non rattachée
    bare = {"http": {"status_code": 200}, "network": {"client": {"ip": "198.51.100.23"}}}
    assert S.add_access(b, bare, TS, "lb01", SECRET) is None


def test_errors_counted_per_target():
    b = S.Batch()
    a = {"http": {"status_code": 502, "useragent": "Mozilla/5.0", "host": "x.fr", "url_path": "/a"},
         "network": {"client": {"ip": "203.0.113.9"}}, "haproxy": {"backend": "bk_x", "server": "web3"}}
    k = S.add_access(b, a, TS, "lb01", SECRET)
    s = b.by_key[k]
    assert s.http_errors == 1 and s.targets[("x.fr", "lb01", "bk_x", "web3")][3] == 1
    a404 = {**a, "http": {**a["http"], "status_code": 404}}
    S.add_access(b, a404, TS + 5, "lb01", SECRET)
    assert s.http_errors == 2 and s.targets[("x.fr", "lb01", "bk_x", "web3")][3] == 1


def test_rum_batch():
    b = S.Batch()
    events = [{"ts": TS, "type": "view", "url": "https://a.fr/", "attributes": {}},
              {"ts": TS + 10, "type": "action", "url": "https://a.fr/", "attributes": {}},
              {"ts": TS + 20, "type": "resource", "url": "https://a.fr/",
               "attributes": {"kind": "fetch", "status": 500}},
              {"ts": TS + 30, "type": "error", "url": "https://a.fr/", "attributes": {}}]
    s = S.add_rum(b, "0123456789abcdef0123456789abcdef", 7, "Site A", "android", "client-42", "okhttp/4.12.0",
                  "FR", "203.0.113.4", events, TS + 40)
    assert (s.views, s.actions, s.errors, s.http_errors, s.requests) == (1, 1, 2, 0, 0)
    assert s.user_id == "client-42" and not s.bot and s.first == TS and s.last == TS + 30


def test_mask_applies_rules():
    class R:
        id = 1

        def apply(self, text):
            return text.replace("203.0.113.4", "[ip]"), text.count("203.0.113.4")
    b = S.Batch()
    S.add_rum(b, "0123456789abcdef0123456789abcdef", 7, "Site", "web", "a@b.fr", "Mozilla/5.0", None,
              "203.0.113.4", [], TS)
    S.mask(b, [R()])
    assert b.by_key["0123456789abcdef0123456789abcdef"].client_ip == "[ip]"


def test_real_haproxy_32_line():
    # Ligne produite par HAProxy 3.2.25 (banc, 11/12/2026) avec le log-format du § 54 et le secret b"\x01" * 32.
    line = ('127.0.0.1:54072 [11/Dec/2026:05:54:17.404] fe_essai fe_essai/<NOSRV> 0/-1/-1/-1/0 200 73 - - LR-- '
            '1/1/0/0/0 0/0 {hypha h=app.example.com x=203.0.113.50 s=0123456789abcdef0123456789abcdef-1 '
            'k=46F4D0689D81ED8E u=Mozilla%2F5.0%20%28X11%3B%20Linux%29%20Firefox%2F140%20%7C%7B%7D%22x} '
            '"GET /compte?x=1 HTTP/1.1"')
    a = P.parse_access(line)
    assert a["http.host"] == "app.example.com" and a["network.client.ip"] == "203.0.113.50"
    assert a["session.cookie_fp"] == S.fingerprint(SECRET, "s%3Aabc.def") == "46f4d0689d81ed8e"
    assert a["http.useragent"] == 'Mozilla/5.0 (X11; Linux) Firefox/140 |{}"x'
    assert a["http.url_path"] == "/compte" and a["http.status_code"] == 200


class _NoRows:
    """Connexion factice : aucune session RUM en base."""
    def cursor(self):
        conn = self

        class Cur:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                return False

            async def execute(self, *a):
                conn.queried = True

            async def fetchall(self):
                return []
        return Cur()


def test_visitor_rekeyed_to_rum_session_of_same_browser():
    import asyncio
    ua = "Mozilla/5.0 (X11; Linux x86_64) " + "x" * 300
    b = S.Batch()
    first = {"http": {"status_code": 200, "useragent": ua[:200], "host": "hypha.s33d.fr", "url_path": "/"},
             "network": {"client": {"ip": "203.0.113.20"}}, "haproxy": {"backend": "bk_hypha_site", "server": "web3"}}
    later = {**first, "http": {**first["http"], "useragent": ua, "url_path": "/app.js"},
             "session": {"rum_id": "0123456789abcdef0123456789abcdef-1"}}
    kv = S.add_access(b, first, TS, "lb01", SECRET)
    kr = S.add_access(b, later, TS + 50, "lb01", SECRET)
    assert kv.startswith("v:") and kr == "0123456789abcdef0123456789abcdef"
    remap = asyncio.run(S._visitors_of_rum(_NoRows(), 1, b))   # trouvé dans le lot, rien en base
    assert remap == {kv: kr}
    b.rekey(kv, kr, "rum")
    s = b.by_key[kr]
    assert kv not in b.by_key and s.requests == 2 and s.first == TS and s.last == TS + 50
    assert s.targets[("hypha.s33d.fr", "lb01", "bk_hypha_site", "web3")][2] == 2


def test_rekey_moves_alone_and_keeps_bots_apart():
    b = S.Batch()
    a = {"http": {"status_code": 200, "useragent": "Mozilla/5.0", "host": "x.fr"},
         "network": {"client": {"ip": "203.0.113.9"}}}
    k = S.add_access(b, a, TS, "lb01", SECRET)
    b.rekey(k, "f" * 32, "rum")
    assert list(b.by_key) == ["f" * 32] and b.by_key["f" * 32].kind == "rum" and b.by_key["f" * 32].key == "f" * 32
    assert not S.same_browser("Mozilla/5.0", None) and S.same_browser("a" * 250, "a" * 200)


def test_cookie_session_attached_to_rum_session_with_same_fingerprint():
    import asyncio
    b = S.Batch()
    base = {"http": {"status_code": 200, "useragent": "Mozilla/5.0", "host": "app.example.com"},
            "network": {"client": {"ip": "203.0.113.30"}}}
    kc = S.add_access(b, {**base, "session": {"cookie_fp": "0011223344556677"}}, TS, "lb01", SECRET)
    kr = S.add_access(b, {**base, "session": {"cookie_fp": "0011223344556677",
                                               "rum_id": "abcdefabcdefabcdefabcdefabcdefab-1"}}, TS + 9, "lb01", SECRET)
    assert kc == "k:0011223344556677" and asyncio.run(S._visitors_of_rum(None, 1, b)) == {kc: kr}
    plan = S.merge_plan(b, SECRET)
    assert plan[0][0] == kr and "k:0011223344556677" in plan[0][2] and len(plan[0][2]) == 2


def test_access_lines_never_set_platform_of_rum_session():
    b = S.Batch()
    a = {"http": {"status_code": 200, "useragent": "HYPHA/2 CFNetwork/3896 Darwin/27.2.0", "host": "hypha.s33d.fr"},
         "network": {"client": {"ip": "203.0.113.40"}}, "session": {"rum_id": "bee3c694ce6b40af7be67a17b2cf2d80-1"}}
    k = S.add_access(b, a, TS, "lb01", SECRET)
    assert b.by_key[k].platform is None and "excluded.rum_app_id IS NOT NULL THEN excluded.platform" in S.UPSERT_SESSION


FIREFOX = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:151.0) Gecko/20100101 Firefox/151.0"


def _visit(b, path, ua=FIREFOX, ip="47.82.48.42", extra=None):
    a = {"http": {"status_code": 200, "useragent": ua, "host": "entreprises.example.fr", "url_path": path},
         "network": {"client": {"ip": ip}}, **(extra or {})}
    return S.add_access(b, a, TS, "lb01", SECRET)


def test_traceless_visitor_is_a_bot_until_an_asset_arrives():
    b = S.Batch()
    k = _visit(b, "/entreprise/a-123456789")
    s = b.by_key[k]
    assert S.traceless_candidate(s) and not S.batch_is_bot(s)       # une requête : visiteur d'un coup, pas jugé
    _visit(b, "/api/entreprise/123456789")
    assert s.requests == 2 and s.assets == 0 and S.batch_is_bot(s) and not s.bot
    _visit(b, "/static/site.css?v=3")
    assert s.assets == 1 and not S.batch_is_bot(s)


def test_assets_and_browser_agents():
    assert S.is_asset("/_next/static/chunks/a.js") and S.is_asset("/img/logo.webp?x=1") and S.is_asset("/assets/x")
    assert not S.is_asset("/entreprise/js") and not S.is_asset("/api/entreprise/1") and not S.is_asset(None)
    assert S.browser_agent(FIREFOX)
    assert not S.browser_agent("Mozilla/5.0 (Linux; Android 17; SM-S942B Build/X; wv) AppleWebKit/537.36 Chrome/157")
    assert not S.browser_agent("Mozilla/5.0 (iPhone; CPU iPhone OS 27_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148")
    assert S.browser_agent("Mozilla/5.0 (iPhone; CPU iPhone OS 27_2 like Mac OS X) AppleWebKit/605.1.15 Version/27.2 Mobile/15E148 Safari/604.1")
    assert not S.browser_agent("okhttp/5.1.0") and not S.browser_agent(None)


def test_rule_spares_cookies_rum_apps_and_declared_bots():
    b = S.Batch()
    kc = _visit(b, "/a", extra={"session": {"cookie_fp": "a1b2c3d4e5f60718"}})
    _visit(b, "/b", extra={"session": {"cookie_fp": "a1b2c3d4e5f60718"}})
    assert not S.traceless_candidate(b.by_key[kc]) and not S.batch_is_bot(b.by_key[kc])
    kw = _visit(b, "/api/x", ua="Mozilla/5.0 (Linux; Android 17; wv) Chrome/157")
    _visit(b, "/api/y", ua="Mozilla/5.0 (Linux; Android 17; wv) Chrome/157")
    assert not S.batch_is_bot(b.by_key[kw])
    kb = _visit(b, "/a", ua="Mozilla/5.0 (compatible; ClaudeBot/1.0)")
    s = b.by_key[kb]
    assert s.bot and not S.traceless_candidate(s) and S.batch_is_bot(s)


def test_write_passes_candidate_and_assets_in_order():
    import asyncio

    class Cur:
        def __init__(self):
            self.calls = []

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def executemany(self, q, rows):
            self.calls.append((q, list(rows)))

        async def execute(self, q, params):
            self.calls.append((q, params))

    class Conn:
        def __init__(self):
            self.c = Cur()

        def cursor(self):
            return self.c

    b = S.Batch()
    k = _visit(b, "/a")
    _visit(b, "/b")
    conn = Conn()
    assert asyncio.run(S.write(conn, 7, b)) == 1
    q, rows = conn.c.calls[0]
    assert q == S.UPSERT_SESSION and q.count("%s") == len(rows[0]) == 26
    assert "assets_connus)" in q and "%s, true)" in q and "- u.requests_avant >= 2" in q   # passé d'une ligne ancienne écarté
    r = rows[0]
    assert r[15] is True and r[23] is False and r[24] == 0 and r[25] is True   # is_bot, agent_bot, assets, candidat
    assert conn.c.calls[1][1][0][-1] is True                                     # cibles au même is_bot
    assert conn.c.calls[2] == (S.SYNC_TARGETS, (7, [k]))
