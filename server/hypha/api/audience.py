"""Audience des sites (contrat § 56), côté interface : tous les sites côte à côte, détail d'un site, réglage."""
import ipaddress
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, available_timezones

from fastapi import APIRouter, Body, Depends, Query, Request

from .. import audience as A
from .. import audit
from ..auth.principal import Principal, admin, viewer
from ..db import fetch_all, fetch_one
from ..errors import bad_request, not_found
from ..runtime import rt
from .common import ok

router = APIRouter()

BUCKETS = ("day", "week", "month")
DIMS = ("page", "source", "campaign", "device", "lang")
SITE_KEY = re.compile(r"^(?:rum:\d{1,18}|host:[a-z0-9._-]{1,200})$")
_HOST = re.compile(r"^(?=.*[a-z])[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$")


def bucket_start(d: date, bucket: str) -> date:
    if bucket == "week":
        return d - timedelta(days=d.weekday())
    return d.replace(day=1) if bucket == "month" else d


def buckets(first: date, last: date, bucket: str) -> list[date]:
    out, d = [], first
    while d <= last:
        b = bucket_start(d, bucket)
        if not out or out[-1] != b:
            out.append(b)
        d += timedelta(days=1)
    return out


def origin_host(origin: str) -> str:
    m = re.match(r"^[a-z-]+://([^/:?#]+)", str(origin).lower())
    return m.group(1) if m else ""


def bare(host: str) -> str:
    return host[4:] if host.startswith("www.") else host


def site_map(apps: list[dict], seen: list[dict]) -> dict[str, int]:
    """Hôte (sans « www. ») → application RUM : ses origines déclarées d'abord, puis les hôtes vus dans ses pages."""
    out: dict[str, int] = {}
    for a in apps:
        for o in a["allowed_origins"] or []:
            if origin_host(o):
                out.setdefault(bare(origin_host(o)), a["id"])
    for s in seen:
        out.setdefault(s["value"], s["app_id"])
    return out


def assemble(apps: list[dict], hosts: dict[str, int], rows: list[dict], first: date, last: date, bucket: str,
             since: dict[str, date | None] | None = None) -> list[dict]:
    """Sites de la page. `rows` couvre deux fois la période, pour l'évolution sur des jours entiers : les N jours
    finis hier contre les N jours d'avant. Pas d'évolution quand la mesure n'existait pas au début des N jours d'avant.
    `since` : premier jour de chaque mesure dans toute la table. Les lignes chargées commencent au premier des N jours
    d'avant : leur plus petit jour ne dit jamais si la mesure existait déjà avant lui."""
    n = (last - first).days + 1
    bs = {b: i for i, b in enumerate(buckets(first, last, bucket))}
    cur = (last - timedelta(days=n), last - timedelta(days=1))
    prev = (cur[0] - timedelta(days=n), cur[0] - timedelta(days=1))
    if since is None:
        since = {k: min((r["day"] for r in rows if r["kind"] == k), default=None) for k in ("rum", "http")}
    since = {k: since.get(k) for k in ("rum", "http")}
    sites: dict[str, dict] = {}

    def site(key: str, name: str) -> dict:
        if key not in sites:
            blank = lambda: {"visits": 0, "pages": 0, "mobile": 0, "series": [0] * len(bs), "cur": 0, "prev": 0}  # noqa: E731
            sites[key] = {"key": key, "name": name, "hosts": set(), "bots": 0, "bot_pages": 0, "overlap": 0, "logs": False,
                          "rum": key.startswith("rum:"), "measured": blank(), "estimated": blank()}
        return sites[key]

    for a in apps:
        s = site(f"rum:{a['id']}", a["name"])
        s["hosts"] |= {h for h in (origin_host(o) for o in a["allowed_origins"] or []) if h}
    names = {a["id"]: a["name"] for a in apps}
    for r in rows:
        if r["kind"] == "rum":
            if not r["site"].isdigit() or int(r["site"]) not in names:
                continue                         # application supprimée
            s, m = site("rum:" + r["site"], ""), "measured"
        else:
            app = hosts.get(bare(r["site"]))
            if app is None and not _HOST.match(r["site"]):
                continue                         # adresse IP ou hôte inventé par un robot
            s = site(f"rum:{app}", "") if app in names else site("host:" + r["site"], r["site"])
            s["hosts"].add(r["site"])
            m = "estimated"
            s["logs"] = True
        x, d = s[m], r["day"]
        if first <= d <= last:
            for k in ("visits", "pages", "mobile"):
                x[k] += r[k]
            x["series"][bs[bucket_start(d, bucket)]] += r["visits"]
            if m == "estimated":
                s["bots"] += r["bots"]
                s["bot_pages"] += r["bot_pages"]
            elif since["http"] and d >= since["http"]:
                s["overlap"] += r["visits"]
        if cur[0] <= d <= cur[1]:
            x["cur"] += r["visits"]
        elif prev[0] <= d <= prev[1]:
            x["prev"] += r["visits"]
    out = []
    for s in sites.values():
        for m, k in (("measured", "rum"), ("estimated", "http")):
            x = s[m]
            # Le premier jour d'une mesure est entamé : il ne sert pas de point de comparaison.
            known = since[k] is not None and since[k] < prev[0] and x["prev"] > 0
            x["change"] = round((x["cur"] - x["prev"]) / x["prev"], 4) if known else None
            del x["cur"], x["prev"]
        # Estimation plus basse que la mesure : les journaux de ce site n'arrivent pas, ou pas tous. Rien plutôt qu'un faux nombre.
        if not s["rum"]:
            s["measured"] = None
        if not s["logs"] or s["estimated"]["visits"] < s["overlap"]:
            s["estimated"] = None
        del s["overlap"], s["logs"]
        s["hosts"] = sorted(s["hosts"])
        out.append(s)
    out.sort(key=lambda s: (-((s["estimated"] or s["measured"] or {"visits": 0})["visits"]), -((s["measured"] or {"visits": 0})["visits"]), s["name"].lower()))
    return out


async def _load(conn, org: int, days: int, bucket: str) -> dict:
    cfg = await A.load_settings(conn, org)
    last = datetime.now(A.zone(cfg["tz"])).date()
    first = last - timedelta(days=days - 1)
    apps = await fetch_all(conn, "SELECT id, name, coalesce(settings -> 'allowed_origins', '[]'::jsonb) AS allowed_origins FROM rum_apps WHERE org_id = %s ORDER BY id", (org,))
    seen = await fetch_all(conn, "SELECT app_id, value, sum(visits) AS n FROM audience_top WHERE org_id = %s AND dim = 'host' "
                                 "AND day >= %s GROUP BY 1, 2 ORDER BY n DESC, app_id LIMIT 2000", (org, first))
    rows = await fetch_all(conn, "SELECT day, kind, site, visits, pages, mobile, bots, bot_pages FROM audience_daily "
                                 "WHERE org_id = %s AND day >= %s AND day <= %s", (org, last - timedelta(days=2 * days), last))
    since = {r["kind"]: r["day"] for r in await fetch_all(
        conn, "SELECT kind, min(day) AS day FROM audience_daily WHERE org_id = %s GROUP BY kind", (org,))}
    sites = assemble(apps, site_map(apps, seen), rows, first, last, bucket, since)
    iso = lambda d: d.isoformat() if d else None  # noqa: E731
    return {"tz": cfg["tz"], "days": days, "bucket": bucket, "from": iso(first), "to": iso(last),
            "buckets": [iso(b) for b in buckets(first, last, bucket)], "measured_since": iso(since.get("rum")),
            "estimated_since": iso(since.get("http")), "exclude": cfg["exclude"], "hidden": cfg["hidden"], "sites": sites}


def _bucket(v: str) -> str:
    if v not in BUCKETS:
        raise bad_request(f"bucket : {'|'.join(BUCKETS)}")
    return v


@router.get("/audience")
async def overview(days: int = Query(30, ge=1, le=366), bucket: str = "day", p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        return ok(await _load(conn, p.org_id, days, _bucket(bucket)))


@router.get("/audience/site")
async def detail(key: str, days: int = Query(30, ge=1, le=366), bucket: str = "day", p: Principal = Depends(viewer)):
    if not SITE_KEY.match(key):
        raise bad_request("key : rum:<numéro> ou host:<hôte>")
    async with rt().db.reader() as conn:
        o = await _load(conn, p.org_id, days, _bucket(bucket))
        site = next((s for s in o.pop("sites") if s["key"] == key), None)
        if site is None:
            raise not_found("site introuvable sur cette période")
        top = {d: [] for d in DIMS}
        if site["rum"]:
            for r in await fetch_all(conn, """
                SELECT dim, value, visits, pages FROM (
                  SELECT dim, value, sum(visits) AS visits, sum(pages) AS pages,
                         row_number() OVER (PARTITION BY dim ORDER BY sum(visits) DESC, sum(pages) DESC, value) AS n
                    FROM audience_top WHERE org_id = %s AND app_id = %s AND day >= %s AND day <= %s AND dim = ANY(%s)
                   GROUP BY dim, value) x WHERE n <= %s ORDER BY dim, n
            """, (p.org_id, int(key[4:]), o["from"], o["to"], list(DIMS), A.TOP_N)):
                top[r["dim"]].append({"value": r["value"], "visits": int(r["visits"]), "pages": int(r["pages"])})
        tags = await fetch_all(conn, """
            SELECT value, sum(visitors) AS visitors FROM audience_tags WHERE org_id = %s AND host = ANY(%s) AND day >= %s AND day <= %s
             GROUP BY value ORDER BY 2 DESC, value LIMIT %s""", (p.org_id, site["hosts"], o["from"], o["to"], A.TOP_N)) if site["estimated"] else []
        total = await fetch_one(conn, "SELECT coalesce(sum(visitors), 0) AS n FROM audience_daily WHERE org_id = %s AND kind = 'http' "
                                      "AND site = ANY(%s) AND day >= %s AND day <= %s", (p.org_id, site["hosts"], o["from"], o["to"]))
    return ok({**o, "site": site, "top": top, "visitors": int(total["n"]),
               "tags": [{"value": r["value"], "visitors": int(r["visitors"])} for r in tags]})


@router.put("/audience/settings")
async def configure(request: Request, data: dict = Body(...), p: Principal = Depends(admin)):
    tz, exclude, hidden = data.get("tz"), data.get("exclude"), data.get("hidden")
    if tz is not None and (not isinstance(tz, str) or tz not in available_timezones()):
        raise bad_request("tz : fuseau horaire inconnu")
    if exclude is not None:
        if not isinstance(exclude, list) or len(exclude) > 100:
            raise bad_request("exclude : liste de 100 adresses ou réseaux au plus")
        try:
            exclude = sorted({str(ipaddress.ip_network(str(v).strip(), strict=False)) for v in exclude})
        except ValueError:
            raise bad_request("exclude : adresse IP ou réseau (203.0.113.7, 192.0.2.0/24)")
    if hidden is not None:
        if not isinstance(hidden, list) or len(hidden) > 500 or not all(isinstance(v, str) and SITE_KEY.match(v) for v in hidden):
            raise bad_request("hidden : clés de sites (rum:<numéro>, host:<hôte>)")
        hidden = sorted(set(hidden))
    async with rt().db.writer() as conn:
        before = await A.load_settings(conn, p.org_id)
        after = {"tz": tz or before["tz"], "exclude": before["exclude"] if exclude is None else exclude,
                 "hidden": before["hidden"] if hidden is None else hidden}
        await conn.execute("""
            INSERT INTO audience_settings (org_id, tz, exclude, hidden, updated_by) VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (org_id) DO UPDATE SET tz = EXCLUDED.tz, exclude = EXCLUDED.exclude, hidden = EXCLUDED.hidden,
                   updated_by = EXCLUDED.updated_by, updated_at = now()
        """, (p.org_id, after["tz"], after["exclude"], after["hidden"], p.user_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="audience_settings",
                           object_id=p.org_id, summary="audience des sites : réglage", before=before, after=after, request=request)
    return ok(after)
