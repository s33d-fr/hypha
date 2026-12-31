"""Audience des sites (contrat § 56) : visites mesurées par le RUM, visites estimées d'après les journaux d'accès.

Deux comptes, jamais additionnés :
- mesuré : sessions RUM des visiteurs qui acceptent la mesure ; exact, partiel, avec pages, sources et campagnes ;
- estimé : un visiteur (adresse + agent de navigateur) qui a vu au moins une page de l'hôte ce jour-là et chargé au
  moins un fichier statique, où que ce soit ; une nouvelle visite après 30 minutes sans requête. Elle se trompe dans
  les deux sens : un robot qui charge les fichiers comme un navigateur reste compté ; un visiteur dont le navigateur
  a déjà tous les fichiers en cache ne l'est pas.

Une « page » est une réponse réussie à un GET qui n'est ni un fichier statique, ni un appel d'API, ni un fichier lu
par les machines : un hôte qui ne sert que des scripts ou des tuiles aux autres sites n'a pas de visite.
Aucune adresse n'est gardée : l'empreinte HMAC du visiteur vit trois jours, puis restent des nombres par jour."""
import ipaddress
import logging
import re
import time
from datetime import date, datetime, timedelta, timezone
from urllib.parse import unquote_plus
from zoneinfo import ZoneInfo

from . import sessions as S
from .db import fetch_all, fetch_one
from .util import ms_to_dt

log = logging.getLogger(__name__)

DEFAULTS = {"tz": "Europe/Paris", "exclude": [], "hidden": []}
VISIT_GAP_S = 1800
HITS_DAYS = 3
KEEP_MONTHS = 25
RUM_DAYS = 29                   # les événements RUM vivent 30 jours : 29 jours entiers se recalculent au démarrage
TOP_N = 50
MAX_PAGES, MAX_HOSTS = 500, 12  # par visiteur et par jour, tous hôtes de l'espace confondus

_NOT_PAGE = re.compile(r"^/(?:api|rum|v\d+|ws|mcp|\.well-known|health|healthz|metrics)(?:/|$)|"
                       r"\.(?:xml|txt|json|geojson|webmanifest|pbf|mvt|pmtiles|rss|atom|csv|pdf|zip|gz|m3u8|ts|bin)$", re.I)
_MOBILE = re.compile(r"Mobi|iPhone|iPad|Android", re.I)

# Motif des robots, écrit pour PostgreSQL (limite de mot : \y).
BOT_SQL = S._BOT.pattern.replace(r"\b", r"\y")


def is_page(method, status, path) -> bool:
    if method != "GET" or not isinstance(status, int) or not (200 <= status < 300 or status == 304) or not path:
        return False
    p = str(path).split("?", 1)[0]
    return not S.is_asset(p) and not _NOT_PAGE.search(p)


_UTM = re.compile(r"[?&]utm_(source|medium|campaign)=([^&\s\"'#]{1,200})")
_TAG_OUT = re.compile(r"[^\w .:@+-]+")


def link_tag(text: str | None) -> str:
    """Provenance annoncée par un lien marqué : « source · medium · campaign » lus dans l'adresse demandée, rien d'autre
    de ses paramètres. Vide sans utm_source."""
    if not text or "utm_source=" not in text:
        return ""
    found: dict[str, str] = {}
    for k, v in _UTM.findall(text):
        found.setdefault(k, _TAG_OUT.sub("", unquote_plus(v)).strip().lower()[:80])
    return " · ".join(v for v in (found.get(k) for k in ("source", "medium", "campaign")) if v) if found.get("source") else ""


def networks(values) -> list:
    out = []
    for v in values or []:
        try:
            out.append(ipaddress.ip_network(str(v).strip(), strict=False))
        except ValueError:
            continue
    return out


def zone(name: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(name or DEFAULTS["tz"])
    except Exception:  # noqa: BLE001 — fuseau retiré de la base du système : repli sur celui par défaut
        return ZoneInfo(DEFAULTS["tz"])


async def load_settings(conn, org_id: int) -> dict:
    row = await fetch_one(conn, "SELECT tz, exclude, hidden FROM hypha.audience_settings WHERE org_id = %s", (org_id,))
    return {**DEFAULTS, **(row or {})}


async def settings_for(conn, runtime, org_id: int) -> dict:
    """Réglage de l'espace, gardé une minute en mémoire (lu à chaque lot de journaux)."""
    cache = getattr(runtime, "_audience_settings", None)
    if cache is None:
        cache = runtime._audience_settings = {}
    hit = cache.get(org_id)
    if hit and hit[1] > time.monotonic():
        return hit[0]
    cfg = await load_settings(conn, org_id)
    value = {"tz": zone(cfg["tz"]), "nets": networks(cfg["exclude"])}
    cache[org_id] = (value, time.monotonic() + 60)
    return value


class Hits:
    """Pages et fichiers statiques d'un lot de lignes d'accès, par jour, hôte et visiteur."""

    def __init__(self, secret: bytes, tz: ZoneInfo, nets: list) -> None:
        self.secret, self.tz, self.nets = secret, tz, nets
        self.rows: dict[tuple, list] = {}        # (jour, hôte, visiteur) → [premier, dernier, visites, pages, statiques, robot, mobile, étiquette]

    def _excluded(self, ip: str) -> bool:
        if not self.nets:
            return False
        try:
            a = ipaddress.ip_address(ip)
        except ValueError:
            return False
        return any(a.version == n.version and a in n for n in self.nets)

    def add(self, attrs: dict, ts: int, message: str | None = None) -> None:
        g = S._get
        host, ua, ip = g(attrs, "http.host"), g(attrs, "http.useragent"), g(attrs, "network.client.ip")
        if not host or not ua or not ip:
            return
        ua, path = str(ua), g(attrs, "http.url_path")
        page = is_page(g(attrs, "http.method"), g(attrs, "http.status_code"), path)
        asset = not page and S.is_asset(path)
        bot = S.is_bot(ua)
        # Un robot ne compte que par ses pages ; une application native ou un script sans nom n'est pas un visiteur du site.
        if not (page or (asset and not bot)) or (not bot and not ua.startswith("Mozilla/")) or self._excluded(str(ip)):
            return
        tag = link_tag(message) if page and not bot else ""
        day = ms_to_dt(ts).astimezone(self.tz).date()
        key = (day, str(host).lower().split(":", 1)[0][:200], S.visitor_key(self.secret, str(ip), ua[:S.UA_CUT]))
        r = self.rows.get(key)
        if r is None:
            self.rows[key] = [ts, ts, 1, int(page), int(asset), bot, bool(_MOBILE.search(ua)), tag]
            return
        if ts - r[1] > VISIT_GAP_S * 1000:
            r[2] += 1
        r[0], r[1] = min(r[0], ts), max(r[1], ts)
        r[3] += int(page)
        r[4] += int(asset)
        r[7] = r[7] or tag


UPSERT_HIT = """
INSERT INTO hypha.audience_hits AS a
  (org_id, day, host, visitor, first_seen, last_seen, visits, pages, assets, is_bot, mobile, tag)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (org_id, day, host, visitor) DO UPDATE SET
  visits = a.visits + excluded.visits
         - CASE WHEN excluded.first_seen > a.last_seen + interval '30 minutes' THEN 0 ELSE 1 END,
  first_seen = least(a.first_seen, excluded.first_seen),
  last_seen = greatest(a.last_seen, excluded.last_seen),
  pages = a.pages + excluded.pages,
  assets = a.assets + excluded.assets,
  tag = CASE WHEN a.tag <> '' THEN a.tag ELSE excluded.tag END
"""


async def write_hits(conn, org_id: int, hits: Hits) -> None:
    """Ordre des clés fixe : deux nœuds qui écrivent ensemble prennent les verrous dans le même ordre."""
    rows = [(org_id, d, h, v, ms_to_dt(r[0]), ms_to_dt(r[1]), *r[2:]) for (d, h, v), r in sorted(hits.rows.items())]
    if rows:
        async with conn.cursor() as cur:
            await cur.executemany(UPSERT_HIT, rows)


# ── calcul d'un jour (worker) ──────────────────────────────────────────────────

# Visiteur humain : agent de navigateur qui a chargé au moins un fichier statique dans la journée, sur n'importe quel
# hôte, ou qui arrive par un lien étiqueté (de retour, il a déjà les fichiers), et qui ne lit pas comme une machine : pas plus de MAX_PAGES pages, moins de MAX_HOSTS hôtes, et jamais 30 pages
# ou plus à raison de plus de 20 par fichier chargé.
# Un seul passage (fenêtre) : une jointure sur une table que PostgreSQL n'a pas encore analysée prend des minutes.
HUMAN = """
WITH h AS (
  SELECT host, visits, pages, mobile, tag,
         NOT is_bot AND (sum(assets) OVER w > 0 OR bool_or(tag <> '') OVER w) AND sum(pages) OVER w <= %(max_pages)s
         AND count(*) FILTER (WHERE pages > 0) OVER w < %(max_hosts)s
         AND (sum(pages) OVER w < 30 OR sum(pages) OVER w <= 20 * sum(assets) OVER w) AS human
    FROM hypha.audience_hits WHERE org_id = %(org)s AND day = %(day)s
  WINDOW w AS (PARTITION BY visitor, is_bot))
"""
DAY_TAGS = HUMAN + """
INSERT INTO hypha.audience_tags (org_id, day, host, value, visitors)
SELECT %(org)s, %(day)s, host, tag, n FROM (
  SELECT host, tag, count(*) AS n, row_number() OVER (PARTITION BY host ORDER BY count(*) DESC, tag) AS k
    FROM h WHERE human AND pages > 0 AND tag <> '' GROUP BY host, tag) x WHERE k <= %(top)s
"""
DAY_HTTP = HUMAN + """
INSERT INTO hypha.audience_daily (org_id, day, kind, site, visits, visitors, pages, mobile, bots, bot_pages)
SELECT %(org)s, %(day)s, 'http', host,
       coalesce(sum(visits) FILTER (WHERE human), 0), count(*) FILTER (WHERE human),
       coalesce(sum(pages) FILTER (WHERE human), 0), coalesce(sum(visits) FILTER (WHERE human AND mobile), 0),
       count(*) FILTER (WHERE NOT human), coalesce(sum(pages) FILTER (WHERE NOT human), 0)
  FROM h WHERE pages > 0 GROUP BY host
"""

# Vues RUM d'un jour, sans les robots ni les réseaux exclus. `src` : site d'où vient la session, lu sur sa première
# vue ; « (internal) » quand la mesure n'a commencé qu'après la première page (accord donné en route).
RUM_VIEWS = """
WITH v AS MATERIALIZED (
  SELECT r.app_id, r.session_id, r.ts, coalesce(r.user_agent, '') AS ua, r.attributes AS a,
         regexp_replace(lower(coalesce(substring(r.view_url from '^[a-z-]+://([^/:?#]+)'), '')), '^www\\.', '') AS host,
         left(coalesce(nullif(regexp_replace(r.view_url, '^[a-z-]+://[^/]+', ''), ''), '/'), 300) AS page
    FROM hypha.rum_events r
   WHERE r.org_id = %(org)s AND r.event_type = 'view' AND r.ts >= %(lo)s AND r.ts < %(hi)s
     AND coalesce(r.user_agent, '') !~* %(bot)s
     AND NOT EXISTS (
       SELECT 1 FROM hypha.user_sessions u
        WHERE u.org_id = r.org_id AND u.session_key IN (r.session_id, lower(r.session_id))
          AND (u.is_bot OR CASE WHEN pg_input_is_valid(u.client_ip, 'inet')
                                THEN u.client_ip::inet <<= ANY(%(nets)s::inet[]) ELSE false END))),
f AS MATERIALIZED (
  SELECT DISTINCT ON (app_id, session_id) app_id, session_id, host, ua,
         CASE WHEN ua ~* 'iPad|Tablet' OR (ua ~* 'Android' AND ua !~* 'Mobile|okhttp|Dalvik') THEN 'tablet'
              WHEN ua ~* 'Mobi|iPhone|okhttp|Dalvik|CFNetwork' THEN 'mobile' ELSE 'desktop' END AS device,
         lower(left(split_part(a ->> 'lang', '-', 1), 3)) AS lang,
         left(concat_ws(' · ', nullif(a ->> 'utm_source', ''), nullif(a ->> 'utm_medium', ''), nullif(a ->> 'utm_campaign', '')), 300) AS campaign,
         regexp_replace(lower(substring(a ->> 'referrer' from '^[a-z-]+://([^/:?#]+)')), '^www\\.', '') AS ref
    FROM v ORDER BY app_id, session_id, ts)
"""
DAY_RUM = RUM_VIEWS + """
INSERT INTO hypha.audience_daily (org_id, day, kind, site, visits, pages, mobile)
SELECT %(org)s, %(day)s, 'rum', f.app_id::text, count(*), sum(n.pages), count(*) FILTER (WHERE f.device <> 'desktop')
  FROM f JOIN (SELECT app_id, session_id, count(*) AS pages FROM v GROUP BY 1, 2) n USING (app_id, session_id)
 GROUP BY f.app_id
"""
DAY_TOP = RUM_VIEWS + """,
own AS (
  SELECT a.id AS app_id, regexp_replace(lower(substring(o from '^[a-z-]+://([^/:?#]+)')), '^www\\.', '') AS host
    FROM hypha.rum_apps a, jsonb_array_elements_text(coalesce(a.settings -> 'allowed_origins', '[]'::jsonb)) o
   WHERE a.org_id = %(org)s),
x AS (
  SELECT app_id, 'page' AS dim, page AS value, count(DISTINCT session_id) AS visits, count(*) AS pages FROM v GROUP BY 1, 3
  UNION ALL
  SELECT app_id, 'host', host, count(DISTINCT session_id), count(*) FROM v WHERE host <> '' GROUP BY 1, 3
  UNION ALL
  SELECT app_id, 'source', CASE WHEN ref IS NULL THEN '(direct)'
                                WHEN ref = host OR EXISTS (SELECT 1 FROM own WHERE own.app_id = f.app_id AND own.host = f.ref)
                                THEN '(internal)' ELSE left(ref, 200) END, count(*), 0 FROM f GROUP BY 1, 3
  UNION ALL
  SELECT app_id, 'campaign', campaign, count(*), 0 FROM f WHERE campaign <> '' GROUP BY 1, 3
  UNION ALL
  SELECT app_id, 'device', device, count(*), 0 FROM f GROUP BY 1, 3
  UNION ALL
  SELECT app_id, 'lang', lang, count(*), 0 FROM f WHERE lang <> '' GROUP BY 1, 3),
r AS (SELECT x.*, row_number() OVER (PARTITION BY app_id, dim ORDER BY visits DESC, pages DESC, value) AS n FROM x)
INSERT INTO hypha.audience_top (org_id, day, app_id, dim, value, visits, pages)
SELECT %(org)s, %(day)s, app_id, dim, value, visits, pages FROM r WHERE n <= %(top)s
"""


def bounds(day: date, tz: ZoneInfo) -> tuple[datetime, datetime]:
    lo = datetime(day.year, day.month, day.day, tzinfo=tz)
    nxt = day + timedelta(days=1)
    return lo.astimezone(timezone.utc), datetime(nxt.year, nxt.month, nxt.day, tzinfo=tz).astimezone(timezone.utc)


async def compute_day(conn, org_id: int, day: date, cfg: dict) -> None:
    """Refait l'audience d'un jour. Un compte dont la source a disparu (rétention) garde sa dernière valeur."""
    lo, hi = bounds(day, zone(cfg["tz"]))
    p = {"org": org_id, "day": day, "lo": lo, "hi": hi, "bot": BOT_SQL, "top": TOP_N,
         "max_pages": MAX_PAGES, "max_hosts": MAX_HOSTS,
         "nets": [str(n) for n in networks(cfg["exclude"])]}
    if await fetch_one(conn, "SELECT 1 AS x FROM hypha.audience_hits WHERE org_id = %(org)s AND day = %(day)s LIMIT 1", p):
        await conn.execute("DELETE FROM hypha.audience_daily WHERE org_id = %(org)s AND day = %(day)s AND kind = 'http'", p)
        await conn.execute(DAY_HTTP, p)
        await conn.execute("DELETE FROM hypha.audience_tags WHERE org_id = %(org)s AND day = %(day)s", p)
        await conn.execute(DAY_TAGS, p)
    if await fetch_one(conn, "SELECT 1 AS x FROM hypha.rum_events WHERE org_id = %(org)s AND ts >= %(lo)s AND ts < %(hi)s LIMIT 1", p):
        await conn.execute("DELETE FROM hypha.audience_daily WHERE org_id = %(org)s AND day = %(day)s AND kind = 'rum'", p)
        await conn.execute("DELETE FROM hypha.audience_top WHERE org_id = %(org)s AND day = %(day)s", p)
        await conn.execute(DAY_RUM, p)
        await conn.execute(DAY_TOP, p)


class Rollup:
    """Tâche du worker : hier et aujourd'hui toutes les dix minutes ; au démarrage, les jours que le RUM garde entiers."""

    def __init__(self, db) -> None:
        self.db, self.whole = db, set()     # espaces dont tous les jours gardés ont été calculés depuis le démarrage

    async def tick(self) -> str:
        # La purge passe d'abord : une erreur de calcul ne garde jamais les empreintes au-delà de leur durée.
        async with self.db.writer() as conn:
            await conn.execute("DELETE FROM hypha.audience_hits WHERE day < current_date - %s", (HITS_DAYS,))
            for table in ("audience_daily", "audience_top", "audience_tags"):
                await conn.execute(f"DELETE FROM hypha.{table} WHERE day < current_date - make_interval(months => %s)", (KEEP_MONTHS,))
            orgs = await fetch_all(conn, "SELECT org_id FROM hypha.rum_apps UNION SELECT org_id FROM hypha.audience_hits ORDER BY 1")
        done, failed = 0, []
        for o in orgs:
            org = o["org_id"]
            try:
                async with self.db.writer() as conn:
                    cfg = await load_settings(conn, org)
                    today = datetime.now(zone(cfg["tz"])).date()
                    first = today - timedelta(days=1)
                    if org not in self.whole:
                        oldest = await fetch_one(conn, "SELECT min(ts) AS ts FROM hypha.rum_events WHERE org_id = %s", (org,))
                        if oldest and oldest["ts"]:
                            # Premier jour gardé : entamé par la rétention, il garde la valeur déjà calculée.
                            first = min(first, max(today - timedelta(days=RUM_DAYS),
                                                   oldest["ts"].astimezone(zone(cfg["tz"])).date() + timedelta(days=1)))
                for i in range((today - first).days + 1):
                    async with self.db.writer() as conn:
                        await compute_day(conn, org, first + timedelta(days=i), cfg)
                    done += 1
                self.whole.add(org)
            except Exception:
                # Un espace en erreur n'arrête pas les autres ; il reprend tous ses jours au tour suivant.
                log.exception("audience : calcul de l'espace %s en erreur", org)
                failed.append(org)
        if failed:
            raise RuntimeError(f"audience : {len(failed)} espace(s) en erreur ({', '.join(map(str, failed))}), {done} jour(s) calculés")
        return f"{done} jour(s)"
