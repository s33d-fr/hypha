"""Audience des sites (contrat § 56) : pages, robots, lot de journaux, assemblage des sites, jours entiers."""
import ipaddress
import re
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from hypha import audience as A
from hypha import sessions as S
from hypha.api import audience as R

PARIS = ZoneInfo("Europe/Paris")
CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36"
PHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 Version/18.1 Mobile/15E148 Safari/604.1"
T0 = int(datetime(2026, 12, 16, 22, 30, tzinfo=timezone.utc).timestamp() * 1000)     # 23 h 30 à Paris


def line(path="/", host="shop.example.com", ua=CHROME, ip="203.0.113.5", method="GET", status=200):
    return {"http": {"host": host, "method": method, "url_path": path, "status_code": status, "useragent": ua},
            "network": {"client": {"ip": ip}}}


@pytest.mark.parametrize("ua", [
    CHROME + " (compatible; meta-webindexer/1.1 (+https://developers.example.com/docs",
    CHROME + " (compatible; GoogleOther)", "GoogleOther-Image/1.0", "Google-adstxt",
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Some-User/1.0; +someone@example.com)",
    CHROME + " Engine/1.0 (+https://engine.example.net/#opt-out)"])
def test_robots_that_name_themselves_in_a_browser_agent(ua):
    assert S.is_bot(ua)


def test_browsers_stay_human():
    assert not S.is_bot(CHROME) and not S.is_bot(PHONE)
    assert not S.is_bot("Mozilla/5.0 (compatible; MSIE 10.0; Windows NT 6.1; WOW64; Trident/6.0)")


def test_bot_pattern_for_postgresql():
    assert r"\b" not in A.BOT_SQL and r"bot\y" in A.BOT_SQL
    re.compile(A.BOT_SQL.replace(r"\y", r"\b"))


@pytest.mark.parametrize("path,ok", [("/", True), ("/commune/59310", True), ("/en/", True), ("/app.js", False), ("/_next/x", False),
                                     ("/api/v1/x", False), ("/v1/banner", False), ("/12/5/3.pbf", False), ("/robots.txt", False),
                                     ("/sitemap.xml", False), ("/health", False), ("/healthy-food", True), ("/apical", True), (None, False)])
def test_pages(path, ok):
    assert A.is_page("GET", 200, path) is ok


def test_pages_need_a_successful_get():
    assert A.is_page("GET", 304, "/") and not A.is_page("POST", 200, "/") and not A.is_page("GET", 302, "/")
    assert not A.is_page("GET", 404, "/x") and not A.is_page("GET", None, "/")


def test_hits_count_pages_assets_and_visits_by_local_day():
    h = A.Hits(b"\x01" * 32, PARIS, [])
    h.add(line("/"), T0)
    h.add(line("/app.js"), T0 + 1000)
    h.add(line("/b"), T0 + 60_000)
    h.add(line("/c"), T0 + 3_600_000)                 # 0 h 30 le lendemain à Paris
    h.add(line("/d"), T0 + 2 * 3_600_000)             # une heure plus tard : nouvelle visite
    rows = {d: r for (d, host, v), r in h.rows.items()}
    assert len(h.rows) == 2 and {host for _, host, _ in h.rows} == {"shop.example.com"}
    assert rows[date(2026, 12, 16)][2:] == [1, 2, 1, False, False, ""]
    assert rows[date(2026, 12, 17)][2:] == [2, 2, 0, False, False, ""]
    assert not any("203.0.113.5" in str(k) for k in h.rows)


def test_hits_leave_out_apis_scripts_and_excluded_networks():
    h = A.Hits(b"\x01" * 32, PARIS, [ipaddress.ip_network("192.0.2.0/24")])
    h.add(line("/api/x"), T0)
    h.add(line("/", ua="okhttp/4.12.0"), T0)
    h.add(line("/", ip="192.0.2.8"), T0)
    h.add(line("/", ip="192.0.2.8", ua="Googlebot/2.1"), T0)
    h.add(line("/app.js", ua="Googlebot/2.1"), T0)
    assert not h.rows
    h.add(line("/", ua="Googlebot/2.1"), T0)
    h.add(line("/", ua=PHONE, host="Shop.example.com:443"), T0)
    assert sorted((host, r[5], r[6]) for (_, host, _), r in h.rows.items()) == [("shop.example.com", False, True), ("shop.example.com", True, False)]


def test_bounds_follow_daylight_saving():
    lo, hi = A.bounds(date(2026, 10, 25), PARIS)
    assert hi - lo == timedelta(hours=25)


def test_buckets():
    assert R.buckets(date(2026, 12, 10), date(2026, 12, 16), "week") == [date(2026, 12, 7), date(2026, 12, 14)]
    assert R.buckets(date(2026, 11, 20), date(2026, 12, 2), "month") == [date(2026, 11, 1), date(2026, 12, 1)]
    assert len(R.buckets(date(2026, 12, 10), date(2026, 12, 16), "day")) == 7


def row(day, kind, site, visits, pages=None, bots=0):
    return {"day": day, "kind": kind, "site": site, "visits": visits, "pages": visits if pages is None else pages, "mobile": 0,
            "bots": bots, "bot_pages": bots}


APPS = [{"id": 3, "name": "Shop", "allowed_origins": ["https://www.shop.example.com", "https://shop.example.com"]},
        {"id": 4, "name": "Portal", "allowed_origins": []}]
LAST = date(2026, 12, 16)


def day(n):
    return LAST - timedelta(days=n)


def test_assemble_joins_hosts_to_their_application():
    rows = [row(LAST, "rum", "3", 10, 30), row(LAST, "http", "shop.example.com", 40, 90, bots=7), row(LAST, "http", "www.shop.example.com", 5),
            row(LAST, "http", "blog.example.com", 12), row(LAST, "http", "203.0.113.9", 3), row(LAST, "http", "localhost", 3),
            row(LAST, "rum", "99", 4), row(LAST, "http", "portal.example.com", 1)]
    seen = [{"app_id": 4, "value": "portal.example.com"}, {"app_id": 4, "value": "shop.example.com"}]
    out = R.assemble(APPS, R.site_map(APPS, seen), rows, day(6), LAST, "day")
    assert [s["name"] for s in out] == ["Shop", "blog.example.com", "Portal"]
    shop = out[0]
    assert shop["estimated"]["visits"] == 45 and shop["measured"]["visits"] == 10 and shop["measured"]["pages"] == 30
    assert shop["bots"] == 7 and shop["measured"]["series"] == [0] * 6 + [10]
    assert out[1]["measured"] is None and out[1]["key"] == "host:blog.example.com"


def test_no_estimate_when_logs_are_missing_or_partial():
    rows = [row(LAST, "rum", "3", 10), row(LAST, "http", "shop.example.com", 2), row(LAST, "rum", "4", 1)]
    out = {s["name"]: s for s in R.assemble(APPS, R.site_map(APPS, []), rows, day(6), LAST, "day")}
    assert out["Shop"]["estimated"] is None and out["Portal"]["estimated"] is None


def test_change_compares_whole_days_only():
    rows = [row(day(n), "rum", "3", v) for n, v in [(0, 99)] + [(n, 20) for n in range(1, 8)] + [(n, 10) for n in range(8, 15)]]
    get = lambda r, s=None: next(x for x in R.assemble(APPS, R.site_map(APPS, []), r, day(6), LAST, "day", s)  # noqa: E731
                                 if x["name"] == "Shop")["measured"]
    # Mesure commencée le premier jour de la période comparée, qui peut être entamé : pas d'évolution.
    assert get(rows)["change"] is None
    assert get(rows, {"rum": day(14), "http": None})["change"] is None
    # La route ne charge jamais de ligne avant ce premier jour : la date de début vient de toute la table.
    assert get(rows, {"rum": day(40), "http": None})["change"] == 1.0


def test_link_tag():
    tag = A.link_tag
    assert tag('"GET /stop/x?utm_source=assistant.example HTTP/1.1"') == "assistant.example"
    assert tag('"GET /?a=1&utm_campaign=No%C3%ABl+2026&utm_source=Social&utm_medium=paid HTTP/1.1"') == "social · paid · noël 2026"
    assert tag('"GET /?utm_campaign=x HTTP/1.1"') == ""
    assert "<" not in tag('"GET /?utm_source=%3Cscript%3Ealert(1) HTTP/1.1"')
    assert tag(None) == tag('"GET /a HTTP/1.1"') == ""


def test_write_conflict_is_retried_then_dropped():
    import asyncio
    from contextlib import asynccontextmanager
    from types import SimpleNamespace

    import psycopg

    from hypha.ingest import extras

    class Conn:
        @asynccontextmanager
        async def transaction(self):
            yield

    warned, conn = [], Conn()
    state = SimpleNamespace(warn=lambda what, e: warned.append(type(e).__name__))

    def failing(times, error):
        calls = []

        async def fn():
            calls.append(1)
            if len(calls) <= times:
                raise error("x")
        return fn, calls

    fn, calls = failing(1, psycopg.errors.DeadlockDetected)
    assert asyncio.run(extras._isolated(conn, state, "t", fn)) is True and len(calls) == 2 and not warned
    fn, calls = failing(9, psycopg.errors.DeadlockDetected)
    assert asyncio.run(extras._isolated(conn, state, "t", fn)) is False and len(calls) == 2 and warned == ["DeadlockDetected"]
    fn, calls = failing(9, psycopg.OperationalError)
    with pytest.raises(psycopg.OperationalError):
        asyncio.run(extras._isolated(conn, state, "t", fn))
    assert len(calls) == 1


def test_visitor_merge_conflict_does_not_lose_the_rum_batch(monkeypatch):
    import asyncio
    from contextlib import asynccontextmanager

    import psycopg

    from hypha.ingest import extras

    class Conn:
        @asynccontextmanager
        async def transaction(self):
            yield

    async def none(*a, **k):
        return []

    async def done(*a, **k):
        return True

    async def deadlock():
        raise psycopg.errors.DeadlockDetected("x")
    monkeypatch.setattr(extras, "rules_for", none)
    monkeypatch.setattr(extras, "state_of", lambda r: None)
    monkeypatch.setattr(extras, "_isolated", done)
    asyncio.run(S._write_safely(Conn(), None, 1, S.Batch(), deadlock))


def test_rollup_purges_first_and_an_org_error_does_not_stop_the_others(monkeypatch):
    """Une erreur de calcul sur un espace ne bloque ni la purge des empreintes ni les autres espaces, et se voit."""
    import asyncio
    import contextlib

    sql, computed = [], []

    class Conn:
        async def execute(self, q, p=None):
            sql.append(q)

    class Db:
        @contextlib.asynccontextmanager
        async def writer(self):
            yield Conn()

    async def orgs(conn, q, p=None):
        return [{"org_id": 1}, {"org_id": 2}]

    async def oldest(conn, q, p=None):
        return None

    async def settings(conn, org):
        return {"tz": "Europe/Paris"}

    async def compute(conn, org, day, cfg):
        if org == 1:
            raise ValueError("délai SQL")
        computed.append((org, day))

    monkeypatch.setattr(A, "fetch_all", orgs)
    monkeypatch.setattr(A, "fetch_one", oldest)
    monkeypatch.setattr(A, "load_settings", settings)
    monkeypatch.setattr(A, "compute_day", compute)
    r = A.Rollup(Db())
    with pytest.raises(RuntimeError, match="1 espace"):
        asyncio.run(r.tick())
    assert any("audience_hits" in q and "DELETE" in q for q in sql)
    assert {o for o, _ in computed} == {2} and r.whole == {2}
