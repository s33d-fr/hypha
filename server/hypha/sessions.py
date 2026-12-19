"""Sessions des utilisateurs (contrat § 54) : qui est là, ce qu'il a fait, et par quelles cibles.

Deux sources alimentent la même table `user_sessions` :
- le RUM (navigateur et applications mobiles) : la session porte l'identifiant tiré par le script ou le
  SDK, que le script pose aussi dans le cookie `hypha_sid` du site ;
- les journaux d'accès (HAProxy, nginx, Apache) : chaque requête est rangée sous une clé de session,
  dans cet ordre de préférence :
    1. l'identifiant RUM lu dans le cookie `hypha_sid` (la même session que le navigateur) ;
    2. `k:` + l'empreinte du cookie de session de l'application, calculée par le proxy (HMAC-SHA256
       avec le secret de l'espace, 8 premiers octets en hexadécimal) ;
    3. `v:` + l'empreinte de l'adresse du client et de son agent utilisateur (visiteur sans cookie).
  La valeur d'un cookie n'est JAMAIS reçue ni gardée : un cookie de session rejoue la connexion de
  son titulaire. L'empreinte suffit à suivre la session et à la retrouver : coller la valeur du
  cookie dans la recherche, le serveur calcule l'empreinte et cherche.

`user_session_targets` compte, par session, les requêtes et les erreurs de chaque cible (hôte
demandé, proxy qui a journalisé, backend, serveur) : c'est la base des « utilisateurs à l'instant T »
par application, par nœud et par serveur. Robots et machines (agents HYPHA, sondes, robots
d'indexation) sont gardés à part (`is_bot`) et ne comptent jamais comme utilisateurs.
"""
import hashlib
import hmac
import ipaddress
import re
import logging
import secrets
import time
from base64 import b64encode
from dataclasses import dataclass, field
from datetime import datetime

from .util import ms_to_dt

log = logging.getLogger(__name__)

ACTIVE_WINDOW_S = 300            # « actif » = vu dans les 5 dernières minutes
SID_RE = re.compile(r"^[0-9a-f]{32}")
FP_RE = re.compile(r"^[0-9a-fA-F]{16}$")

# Robots, sondes et clients programmés : jamais comptés comme utilisateurs. okhttp, CFNetwork et
# Dalvik restent des utilisateurs : ce sont les applications mobiles.
_BOT = re.compile(
    r"bot\b|bot/|crawl|spider|slurp|archiver|facebookexternalhit|embedly|preview|monitor|uptime|"
    r"pingdom|statuscake|nagios|zabbix|check_http|hypha-agent|hypha-synthetics|prometheus|"
    r"curl/|wget/|python-requests|python-urllib|aiohttp|httpx|go-http-client|java/|apache-httpclient|"
    r"libwww|lwp::|scrapy|node-fetch|axios/|undici|headlesschrome|phantomjs|ahrefs|semrush|mj12|"
    r"dataforseo|petalbot|bytespider|gptbot|claudebot|perplexity|ccbot|amazonbot|applebot|"
    # Robots qui se nomment dans un agent de navigateur : « (compatible; nom/version) » (les vieux Internet
    # Explorer portent aussi « compatible; MSIE ») et « +https://… », l'adresse de leur notice.
    r"compatible;(?! ?MSIE)|\+https?://|googleother|google-adstxt|google-read-aloud",
    re.I)


def is_bot(user_agent: str | None) -> bool:
    return not user_agent or user_agent == "-" or bool(_BOT.search(user_agent))


# Fichier statique : ce qu'un vrai navigateur charge avec chaque page, et qu'un aspirateur ne demande pas.
_ASSET = re.compile(r"\.(?:js|mjs|css|png|jpe?g|gif|webp|avif|svg|ico|woff2?|ttf|otf|map|mp3|ogg|m4a|wav|opus|"
                    r"mp4|webm|glb|gltf|wasm)$|^/(?:_next|assets|static)/", re.I)


def is_asset(path: str | None) -> bool:
    return bool(path) and bool(_ASSET.search(str(path).split("?", 1)[0]))


def browser_agent(user_agent: str | None) -> bool:
    """Agent d'un navigateur de bureau ou de mobile. Les vues web des applications (Android « ; wv) »,
    iOS sans « Safari/ ») chargent leurs fichiers en local : elles ne se jugent pas sur les statiques."""
    ua = user_agent or ""
    if not ua.startswith("Mozilla/") or "; wv)" in ua:
        return False
    if ("iPhone" in ua or "iPad" in ua or "iPod" in ua) and "Safari/" not in ua:
        return False
    return True


def traceless_candidate(s: "Sess") -> bool:
    """Visiteur que la règle des statiques peut classer robot : ni RUM ni cookie, agent de navigateur."""
    return s.kind == "visitor" and not s.cookie_fp and not s.bot and browser_agent(s.user_agent)


def batch_is_bot(s: "Sess") -> bool:
    """Robot vu du lot seul : agent de robot, ou visiteur sans trace venu au moins deux fois sans un
    seul fichier statique. La base refait le second calcul avec les compteurs cumulés."""
    return s.bot or (traceless_candidate(s) and s.assets == 0 and s.requests >= 2)


def parse_user_agent(ua: str | None) -> tuple[str | None, str | None, str | None]:
    """(navigateur, système, appareil) lus dans un agent utilisateur ; None quand on ne sait pas."""
    if not ua:
        return None, None, None
    browser = None
    for name, pat in (("Edge", r"Edg(?:e|A|iOS)?/"), ("Opera", r"OPR/|Opera"), ("Samsung Internet", r"SamsungBrowser/"),
                      ("Firefox", r"Firefox/|FxiOS/"), ("Chrome", r"Chrome/|CriOS/"), ("Safari", r"Version/[\d.]+.*Safari/"),
                      ("Android app", r"okhttp/|Dalvik/"), ("iOS app", r"CFNetwork/")):
        if re.search(pat, ua):
            browser = name
            break
    os_ = None
    for name, pat in (("iOS", r"iPhone|iPad|iPod|CFNetwork/"), ("Android", r"Android|Dalvik/|okhttp/"),
                      ("Windows", r"Windows"), ("macOS", r"Mac OS X|Macintosh"), ("ChromeOS", r"CrOS"),
                      ("Linux", r"Linux")):
        if re.search(pat, ua):
            os_ = name
            break
    if re.search(r"iPad|Tablet", ua) or (os_ == "Android" and "Mobile" not in ua and "Dalvik" not in ua
                                         and "okhttp" not in ua):
        device = "tablet"
    elif re.search(r"Mobi|iPhone|iPod|Dalvik/|okhttp/|CFNetwork/", ua):
        device = "mobile"
    else:
        device = "desktop"
    return browser, os_, device


def fingerprint(secret: bytes, value: str) -> str:
    """Empreinte d'une valeur de cookie, identique à celle du proxy :
    `req.cook(<nom>),hmac(sha256,<secret en base64>),bytes(0,8),hex` (casse ignorée)."""
    return hmac.new(secret, value.encode("utf-8"), hashlib.sha256).digest()[:8].hex()


def visitor_key(secret: bytes, ip: str, ua: str) -> str:
    return "v:" + fingerprint(secret, "v|" + ip + "|" + ua)


def clean_sid(value: str | None) -> str | None:
    """Identifiant RUM lu dans un cookie `hypha_sid` (32 caractères hexadécimaux, suivis ou non de
    la décision d'échantillonnage)."""
    if not value or value == "-":
        return None
    m = SID_RE.match(value.strip().lower())
    return m.group(0) if m else None


def last_forwarded(xff: str | None) -> str | None:
    """Dernière adresse d'un X-Forwarded-For : celle qu'a vue le reverse de confiance, la seule qu'un
    client ne peut pas choisir (les précédentes sont écrites par lui)."""
    if not xff or xff == "-":
        return None
    cand = xff.split(",")[-1].strip()
    try:
        return str(ipaddress.ip_address(cand))
    except ValueError:
        return None


def conflict(e: Exception) -> bool:
    """Deux écritures se sont gênées (interblocage, sérialisation) : la connexion reste bonne, le point de sauvegarde suffit."""
    import psycopg
    return isinstance(e, (psycopg.errors.DeadlockDetected, psycopg.errors.SerializationFailure))


async def org_secret(conn, runtime, org_id: int) -> bytes:
    """Secret HMAC de l'espace (32 octets), créé à la première demande, gardé en mémoire 10 min."""
    cache = getattr(runtime, "_session_secrets", None)
    if cache is None:
        cache = runtime._session_secrets = {}
    hit = cache.get(org_id)
    if hit and hit[1] > time.monotonic():
        return hit[0]
    cur = await conn.execute("SELECT secret FROM hypha.session_secrets WHERE org_id = %s", (org_id,))
    row = await cur.fetchone()
    if row is None:
        await conn.execute("INSERT INTO hypha.session_secrets (org_id, secret) VALUES (%s, %s) "
                           "ON CONFLICT (org_id) DO NOTHING", (org_id, secrets.token_bytes(32)))
        cur = await conn.execute("SELECT secret FROM hypha.session_secrets WHERE org_id = %s", (org_id,))
        row = await cur.fetchone()
    value = bytes(row[0] if not isinstance(row, dict) else row["secret"])
    cache[org_id] = (value, time.monotonic() + 600)
    return value


def secret_b64(secret: bytes) -> str:
    return b64encode(secret).decode()


# ── agrégation d'un lot ────────────────────────────────────────────────────────

@dataclass
class Sess:
    key: str
    kind: str
    first: int
    last: int
    rum_app_id: int | None = None
    app: str | None = None
    platform: str | None = None
    user_id: str | None = None
    client_ip: str | None = None
    country: str | None = None
    user_agent: str | None = None
    cookie_fp: str | None = None
    bot: bool = False
    views: int = 0
    actions: int = 0
    errors: int = 0
    requests: int = 0
    http_errors: int = 0
    assets: int = 0
    last_url: str | None = None
    targets: dict = field(default_factory=dict)   # (app, proxy, backend, server) → [first, last, req, err]

    def seen(self, ts: int) -> None:
        if ts < self.first:
            self.first = ts
        if ts >= self.last:
            self.last = ts


class Batch:
    """Sessions d'un lot de journaux ou d'un envoi RUM, prêtes pour l'écriture."""

    def __init__(self) -> None:
        self.by_key: dict[str, Sess] = {}

    def get(self, key: str, kind: str, ts: int) -> Sess:
        s = self.by_key.get(key)
        if s is None:
            s = self.by_key[key] = Sess(key=key, kind=kind, first=ts, last=ts)
        else:
            s.seen(ts)
        return s

    def __bool__(self) -> bool:
        return bool(self.by_key)

    def rekey(self, old: str, new: str, kind: str) -> None:
        """Rattache la session `old` du lot à `new` (même navigateur reconnu) : compteurs additionnés,
        cibles fusionnées, premiers champs connus gardés."""
        s = self.by_key.pop(old, None)
        if s is None or old == new:
            if s is not None:
                self.by_key[old] = s
            return
        d = self.by_key.get(new)
        if d is None:
            s.key, s.kind = new, kind
            self.by_key[new] = s
            return
        d.seen(s.first)
        d.seen(s.last)
        for name in ("views", "actions", "errors", "requests", "http_errors", "assets"):
            setattr(d, name, getattr(d, name) + getattr(s, name))
        for name in ("app", "platform", "user_id", "client_ip", "country", "user_agent", "cookie_fp", "last_url"):
            if getattr(d, name) is None:
                setattr(d, name, getattr(s, name))
        d.bot = d.bot and s.bot
        for tk, (first, last, req, err) in s.targets.items():
            t = d.targets.get(tk)
            if t is None:
                d.targets[tk] = [first, last, req, err]
            else:
                t[0], t[1], t[2], t[3] = min(t[0], first), max(t[1], last), t[2] + req, t[3] + err


def _get(attrs: dict, dotted: str):
    if dotted in attrs:
        return attrs[dotted]
    cur = attrs
    for p in dotted.split("."):
        if not isinstance(cur, dict) or p not in cur:
            return None
        cur = cur[p]
    return cur


def session_of_access(attrs: dict, secret: bytes) -> tuple[str, str] | None:
    """(clé, nature) d'une ligne d'accès décodée, ou None quand rien ne permet de la rattacher."""
    sid = clean_sid(_get(attrs, "session.rum_id"))
    if sid:
        return sid, "rum"
    fp = _get(attrs, "session.cookie_fp")
    if isinstance(fp, str) and FP_RE.match(fp):
        return "k:" + fp.lower(), "cookie"
    ip = _get(attrs, "network.client.ip")
    ua = _get(attrs, "http.useragent")
    if ip and ua:
        return visitor_key(secret, str(ip), str(ua)), "visitor"
    return None


def add_access(batch: Batch, attrs: dict, ts: int, hostname: str | None, secret: bytes) -> str | None:
    """Range une requête décodée dans le lot ; rend la clé de session (posée ensuite dans
    `session.id` des attributs de la ligne) ou None."""
    found = session_of_access(attrs, secret)
    if found is None:
        return None
    key, kind = found
    s = batch.get(key, kind, ts)
    ua = _get(attrs, "http.useragent")
    if ua and not s.user_agent:
        s.user_agent = str(ua)[:500]
        s.bot = is_bot(s.user_agent)
    elif not ua and not s.user_agent:
        s.bot = True
    ip = _get(attrs, "network.client.ip")
    if ip:
        s.client_ip = str(ip)[:64]
    fp = _get(attrs, "session.cookie_fp")
    if isinstance(fp, str) and FP_RE.match(fp):
        s.cookie_fp = fp.lower()
    host = _get(attrs, "http.host")
    if host:
        s.app = str(host)[:200]
    if kind != "rum":
        s.platform = s.platform or "web"     # une session RUM tient sa plateforme du kit (web, ios, android)
    status = _get(attrs, "http.status_code")
    failed = isinstance(status, int) and status >= 500
    s.requests += 1
    if isinstance(status, int) and status >= 400:
        s.http_errors += 1
    path = _get(attrs, "http.url_path")
    if path:
        s.last_url = str(path)[:500]
        if is_asset(path):
            s.assets += 1
    tkey =(str(host or "")[:200], str(hostname or "")[:120], str(_get(attrs, "haproxy.backend") or "")[:120],
            str(_get(attrs, "haproxy.server") or "")[:120])
    t = s.targets.get(tkey)
    if t is None:
        s.targets[tkey] = [ts, ts, 1, 1 if failed else 0]
    else:
        t[0] = min(t[0], ts)
        t[1] = max(t[1], ts)
        t[2] += 1
        t[3] += 1 if failed else 0
    return key


def add_rum(batch: Batch, session_id: str, app_id: int, app_name: str, platform: str, user_id: str | None,
            user_agent: str | None, country: str | None, client_ip: str | None, events: list[dict],
            now: int) -> Sess:
    """Range un envoi RUM (événements déjà validés : ts en ms, type, url) dans le lot."""
    ts_list = [e["ts"] for e in events] or [now]
    s = batch.get(session_id, "rum", min(ts_list))
    s.seen(max(ts_list))
    s.rum_app_id = app_id          # le nom de l'application se lit dans rum_apps ; `app` reste l'hôte demandé
    s.platform = platform
    if user_id:
        s.user_id = user_id[:200]
    s.user_agent = (user_agent or "")[:500] or None
    s.bot = False if platform in ("ios", "android") else is_bot(user_agent)
    s.country = country
    s.client_ip = client_ip
    for e in events:
        typ = e["type"]
        if typ == "view":
            s.views += 1
            if e.get("url"):
                s.last_url = e["url"][:500]
        elif typ == "action":
            s.actions += 1
        elif typ == "error":
            s.errors += 1
        elif typ == "resource":
            # Appel en échec vu par l'utilisateur (réseau coupé : statut 0, ou réponse ≥ 400) : une
            # erreur de la session. `requests` et `http_errors` ne comptent que ce que le proxy a vu,
            # sinon un appel journalisé des deux côtés compterait deux fois.
            st = (e.get("attributes") or {}).get("status")
            if isinstance(st, int) and (st == 0 or st >= 400):
                s.errors += 1
    return s


UPSERT_SESSION = """
INSERT INTO hypha.user_sessions AS u
  (org_id, session_key, kind, first_seen, last_seen, rum_app_id, app, platform, user_id, client_ip,
   country, user_agent, browser, os, device, is_bot, cookie_fp, views, actions, errors, requests,
   http_errors, last_url, agent_bot, assets, assets_connus)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, true)
ON CONFLICT (org_id, session_key) DO UPDATE SET
  first_seen = least(u.first_seen, excluded.first_seen),
  last_seen = greatest(u.last_seen, excluded.last_seen),
  kind = CASE WHEN u.kind = 'rum' OR excluded.kind = 'rum' THEN 'rum' ELSE excluded.kind END,
  rum_app_id = coalesce(excluded.rum_app_id, u.rum_app_id),
  app = coalesce(u.app, excluded.app),
  platform = CASE WHEN excluded.rum_app_id IS NOT NULL THEN excluded.platform
                  ELSE coalesce(u.platform, excluded.platform) END,
  user_id = coalesce(excluded.user_id, u.user_id),
  client_ip = coalesce(excluded.client_ip, u.client_ip),
  country = coalesce(excluded.country, u.country),
  user_agent = CASE WHEN excluded.rum_app_id IS NOT NULL THEN coalesce(excluded.user_agent, u.user_agent)
       ELSE coalesce(u.user_agent, excluded.user_agent) END,
  browser = CASE WHEN excluded.rum_app_id IS NOT NULL THEN coalesce(excluded.browser, u.browser)
       ELSE coalesce(u.browser, excluded.browser) END,
  os = CASE WHEN excluded.rum_app_id IS NOT NULL THEN coalesce(excluded.os, u.os)
       ELSE coalesce(u.os, excluded.os) END,
  device = CASE WHEN excluded.rum_app_id IS NOT NULL THEN coalesce(excluded.device, u.device)
       ELSE coalesce(u.device, excluded.device) END,
  -- la clé d'un visiteur contient son agent : le dernier classement de l'agent fait foi pour les lignes existantes
  agent_bot = CASE WHEN u.kind = 'visitor' AND excluded.kind = 'visitor' THEN excluded.agent_bot
                   ELSE coalesce(u.agent_bot, u.is_bot) AND excluded.agent_bot END,
  assets = u.assets + excluded.assets,
  -- dernier paramètre : visiteur sans trace possible (traceless_candidate) ; règle des statiques sur les cumuls,
  -- requêtes comptées depuis le début du compte des statiques (requests_avant : passé d'une ligne plus ancienne)
  is_bot = (CASE WHEN u.kind = 'visitor' AND excluded.kind = 'visitor' THEN excluded.agent_bot
                 ELSE coalesce(u.agent_bot, u.is_bot) AND excluded.agent_bot END)
        OR (%s AND u.kind = 'visitor' AND excluded.kind = 'visitor'
            AND u.cookie_fp IS NULL AND excluded.cookie_fp IS NULL AND u.assets + excluded.assets = 0
            AND u.requests + excluded.requests - u.requests_avant >= 2),
  cookie_fp = coalesce(excluded.cookie_fp, u.cookie_fp),
  views = u.views + excluded.views,
  actions = u.actions + excluded.actions,
  errors = u.errors + excluded.errors,
  requests = u.requests + excluded.requests,
  http_errors = u.http_errors + excluded.http_errors,
  last_url = CASE WHEN excluded.last_seen >= u.last_seen THEN coalesce(excluded.last_url, u.last_url)
                  ELSE coalesce(u.last_url, excluded.last_url) END
"""

UPSERT_TARGET = """
INSERT INTO hypha.user_session_targets AS t
  (org_id, session_key, app, proxy, backend, server, first_seen, last_seen, requests, errors, is_bot)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (org_id, session_key, app, proxy, backend, server) DO UPDATE SET
  first_seen = least(t.first_seen, excluded.first_seen),
  last_seen = greatest(t.last_seen, excluded.last_seen),
  requests = t.requests + excluded.requests,
  errors = t.errors + excluded.errors,
  is_bot = excluded.is_bot
"""

# Cibles d'une session alignées sur son is_bot final (la règle des statiques se décide sur les cumuls de
# la base) ; verrous pris dans l'ordre de la clé, comme l'écriture des cibles.
SYNC_TARGETS = """
WITH c AS (
  SELECT t.org_id, t.session_key, t.app, t.proxy, t.backend, t.server, u.is_bot
    FROM hypha.user_session_targets t
    JOIN hypha.user_sessions u ON u.org_id = t.org_id AND u.session_key = t.session_key
   WHERE u.org_id = %s AND u.session_key = ANY(%s) AND t.is_bot IS DISTINCT FROM u.is_bot
   ORDER BY t.session_key, t.app, t.proxy, t.backend, t.server
   FOR UPDATE OF t)
UPDATE hypha.user_session_targets t SET is_bot = c.is_bot
  FROM c
 WHERE t.org_id = c.org_id AND t.session_key = c.session_key AND t.app = c.app AND t.proxy = c.proxy
   AND t.backend = c.backend AND t.server = c.server
"""


def _dt(ms: int) -> datetime:
    return ms_to_dt(ms)


async def write(conn, org_id: int, batch: Batch) -> int:
    """Écrit les sessions d'un lot (ordre des clés fixe : deux nœuds qui écrivent en même temps
    prennent les verrous de ligne dans le même ordre, sans interblocage)."""
    if not batch:
        return 0
    rows, trows, candidates = [], [], []
    for key in sorted(batch.by_key):
        s = batch.by_key[key]
        browser, os_, device = parse_user_agent(s.user_agent)
        if s.platform in ("ios", "android"):
            os_ = "iOS" if s.platform == "ios" else "Android"
            device = device if device in ("mobile", "tablet") else "mobile"
        cand = traceless_candidate(s)
        bot = batch_is_bot(s)
        if cand:
            candidates.append(s.key)
        rows.append((org_id, s.key, s.kind, _dt(s.first), _dt(s.last), s.rum_app_id, s.app, s.platform, s.user_id,
                     s.client_ip, s.country, s.user_agent, browser, os_, device, bot, s.cookie_fp, s.views,
                     s.actions, s.errors, s.requests, s.http_errors, s.last_url, s.bot, s.assets, cand))
        for (app, proxy, backend, server) in sorted(s.targets):
            first, last, req, err = s.targets[(app, proxy, backend, server)]
            trows.append((org_id, s.key, app, proxy, backend, server, _dt(first), _dt(last), req, err, bot))
    async with conn.cursor() as cur:
        await cur.executemany(UPSERT_SESSION, rows)
        if trows:
            await cur.executemany(UPSERT_TARGET, trows)
        if candidates:
            await cur.execute(SYNC_TARGETS, (org_id, candidates))
    return len(rows)


async def purge(db) -> None:
    """Sessions et cibles vues pour la dernière fois il y a plus de 30 jours (durée du RUM) ; robots et
    visiteurs à une requête après 48 heures."""
    async with db.writer() as conn:
        # Robots et visiteurs anonymes à une requête (≈ 90 % des sessions) : 48 heures suffisent aux
        # comptes de l'instant et de la veille ; leurs lignes de journal restent.
        await conn.execute("""
            WITH d AS (DELETE FROM hypha.user_sessions WHERE last_seen < now() - interval '48 hours'
                          AND (is_bot OR (kind = 'visitor' AND requests <= 1))
                       RETURNING org_id, session_key)
            DELETE FROM hypha.user_session_targets t USING d
             WHERE t.org_id = d.org_id AND t.session_key = d.session_key""")
        await conn.execute("DELETE FROM hypha.user_session_targets WHERE last_seen < now() - interval '30 days'")
        await conn.execute("DELETE FROM hypha.user_sessions WHERE last_seen < now() - interval '30 days'")


def mask(batch: Batch, rules: list) -> None:
    """Règles de masquage de l'espace (contrat § 23, D1) appliquées aux champs texte des sessions,
    comme aux journaux : une adresse IP publique masquée dans les journaux l'est aussi ici."""
    if not rules:
        return
    from .ingest.sensitive import mask_text
    for s in batch.by_key.values():
        for name in ("client_ip", "user_id", "last_url", "user_agent", "app"):
            v = getattr(s, name)
            if v:
                setattr(s, name, mask_text(v, rules)[0])


async def from_logs(conn, runtime, org_id: int, rows: list[tuple]) -> list[tuple]:
    """Sessions des lignes d'accès d'un lot de journaux (après le découpage du § 12) : pose
    `session.id` dans les attributs de chaque ligne rattachée et écrit les sessions. Une erreur
    d'écriture des sessions ne fait jamais perdre les journaux."""
    import json

    from .ingest import extras
    from .ingest.body import LOG_COLUMNS
    i_attrs, i_ts, i_host = (LOG_COLUMNS.index(c) for c in ("attributes", "ts", "hostname"))
    candidates = [i for i, r in enumerate(rows) if r[i_attrs] and '"status_code"' in r[i_attrs]
                  and ('"useragent"' in r[i_attrs] or '"cookie_fp"' in r[i_attrs] or '"rum_id"' in r[i_attrs])]
    if not candidates:
        return rows
    try:
        return await _from_logs(conn, runtime, org_id, rows, candidates)
    except Exception as e:  # noqa: BLE001
        import psycopg
        if isinstance(e, psycopg.OperationalError):
            raise
        log.exception("sessions des journaux de l'espace %s non calculées", org_id)
        return rows


async def _from_logs(conn, runtime, org_id: int, rows: list[tuple], candidates: list[int]) -> list[tuple]:
    import json

    from . import audience
    from .ingest import extras
    from .ingest.body import LOG_COLUMNS
    i_attrs, i_ts, i_host, i_msg = (LOG_COLUMNS.index(c) for c in ("attributes", "ts", "hostname", "message"))
    async with conn.transaction():          # point de sauvegarde : un échec ne casse pas la transaction
        secret = await org_secret(conn, runtime, org_id)
        cfg = await audience.settings_for(conn, runtime, org_id)
    batch = Batch()
    hits = audience.Hits(secret, cfg["tz"], cfg["nets"])       # audience des sites (contrat § 56)
    out = list(rows)
    keyed = []
    for i in candidates:
        r = rows[i]
        attrs = json.loads(r[i_attrs])
        ts = r[i_ts]
        ts_ms = int(ts.timestamp() * 1000) if isinstance(ts, datetime) else int(ts)
        hits.add(attrs, ts_ms, r[i_msg])
        key = add_access(batch, attrs, ts_ms, r[i_host], secret)
        if key is not None:
            keyed.append((i, attrs, key))
    remap = {}
    try:
        async with conn.transaction():
            remap = await _visitors_of_rum(conn, org_id, batch)
    except Exception as e:  # noqa: BLE001 — sans rattachement, le visiteur reste une session à part
        import psycopg
        if isinstance(e, psycopg.OperationalError) and not conflict(e):
            raise
        log.warning("visiteurs de l'espace %s non rattachés au RUM : %s", org_id, e)
    for old, new in remap.items():
        batch.rekey(old, new, "rum")
    for i, attrs, key in keyed:
        sess = attrs.setdefault("session", {})
        if isinstance(sess, dict) and "id" not in sess:
            sess["id"] = remap.get(key, key)
            row = list(rows[i])
            row[i_attrs] = json.dumps(attrs, ensure_ascii=False, separators=(",", ":"))
            out[i] = tuple(row)
    then = None
    pending = merge_plan(batch, secret)
    if pending:
        async def then():
            for sid, first, keys in pending:
                await merge_visitors(conn, org_id, sid, keys, first - MERGE_WINDOW_S * 1000)
    if batch:
        await _write_safely(conn, runtime, org_id, batch, then)
    if hits.rows:
        await extras._isolated(conn, extras.state_of(runtime), "audience", lambda: audience.write_hits(conn, org_id, hits))
    return out


# Une page ouverte pour la première fois arrive au proxy sans le cookie `hypha_sid` (le script RUM le
# pose ensuite) : sans rattachement, chaque personne compterait deux fois (un visiteur, puis sa
# session RUM). Même IP et même agent (coupé à 200 caractères comme par HAProxy) dans les 30 minutes
# = même navigateur.
MERGE_WINDOW_S = 1800
UA_CUT = 200


def same_browser(ua_a: str | None, ua_b: str | None) -> bool:
    return bool(ua_a and ua_b) and ua_a[:UA_CUT] == ua_b[:UA_CUT]


async def _visitors_of_rum(conn, org_id: int, batch: Batch) -> dict[str, str]:
    """Sessions du lot à rattacher à une session RUM (clé → clé RUM) : visiteur du même navigateur
    (IP + agent), ou session de cookie dont l'empreinte est celle de la session RUM."""
    out = {}
    rum_batch = [s for s in batch.by_key.values() if s.kind == "rum"]
    by_fp = {r.cookie_fp: r.key for r in rum_batch if r.cookie_fp}
    for s in batch.by_key.values():
        if s.kind == "cookie" and s.cookie_fp in by_fp:
            out[s.key] = by_fp[s.cookie_fp]
    visitors = [s for s in batch.by_key.values() if s.kind == "visitor" and not s.bot and s.client_ip
                and s.user_agent]
    # Même IP et même agent : rattaché seulement quand UNE seule session RUM y correspond (deux collègues
    # derrière la même IP avec le même navigateur ne se mélangent pas).
    match = {s.key: {r.key for r in rum_batch if r.client_ip == s.client_ip
                     and same_browser(r.user_agent, s.user_agent)} for s in visitors}
    cookies = [s for s in batch.by_key.values() if s.kind == "cookie" and s.key not in out and s.cookie_fp]
    if not visitors and not cookies:
        return out
    async with conn.cursor() as cur:
        await cur.execute(
            "SELECT session_key, client_ip, user_agent, cookie_fp FROM hypha.user_sessions WHERE org_id = %s "
            "AND kind = 'rum' AND last_seen >= now() - make_interval(secs => %s) "
            "AND ((platform = 'web' AND client_ip = ANY(%s)) OR cookie_fp = ANY(%s)) ORDER BY last_seen DESC",
            (org_id, MERGE_WINDOW_S, sorted({s.client_ip for s in visitors}), sorted({s.cookie_fp for s in cookies})))
        rum = await cur.fetchall()
    for s in cookies:
        for key, _ip, _ua, fp in rum:
            if fp == s.cookie_fp:
                out[s.key] = key
                break
    for s in visitors:
        match[s.key] |= {key for key, ip, ua, _fp in rum if ip == s.client_ip and same_browser(ua, s.user_agent)}
        if len(match[s.key]) == 1:
            out[s.key] = next(iter(match[s.key]))
    return out


def merge_plan(batch: Batch, secret: bytes) -> list[tuple[str, int, list[str]]]:
    """(session RUM, première venue, clés à lui rattacher) pour chaque session RUM du lot : session de
    son cookie d'application et visiteurs de son navigateur déjà écrits."""
    plan = []
    for r in sorted(batch.by_key.values(), key=lambda x: x.key):
        if r.kind != "rum" or r.bot:
            continue
        keys = {"k:" + r.cookie_fp} if r.cookie_fp else set()
        if r.client_ip and r.user_agent:
            keys |= {visitor_key(secret, r.client_ip, r.user_agent[:UA_CUT]),
                     visitor_key(secret, r.client_ip, r.user_agent)}
        if keys:
            plan.append((r.key, r.first, sorted(keys)))
    return plan


MERGE_VISITORS = """
WITH r AS (SELECT 'k:' || cookie_fp AS k FROM hypha.user_sessions
            WHERE org_id = %(org)s AND session_key = %(sid)s AND cookie_fp IS NOT NULL),
me AS (SELECT client_ip, left(user_agent, 200) AS ua FROM hypha.user_sessions
         WHERE org_id = %(org)s AND session_key = %(sid)s),
twin AS (SELECT 1 FROM hypha.user_sessions o, me WHERE o.org_id = %(org)s AND o.kind = 'rum'
            AND o.session_key <> %(sid)s AND o.client_ip = me.client_ip AND left(o.user_agent, 200) = me.ua
            AND o.last_seen >= %(since)s LIMIT 1),
v AS (
  DELETE FROM hypha.user_sessions WHERE org_id = %(org)s AND last_seen >= %(since)s
     AND ((kind = 'visitor' AND session_key = ANY(%(keys)s) AND NOT EXISTS (SELECT 1 FROM twin))
          OR (kind = 'cookie' AND (session_key = ANY(%(keys)s) OR session_key IN (SELECT k FROM r))))
  RETURNING session_key, first_seen, requests, http_errors, assets, app, last_url, cookie_fp),
t AS (
  DELETE FROM hypha.user_session_targets WHERE org_id = %(org)s
     AND session_key IN (SELECT session_key FROM v)
  RETURNING app, proxy, backend, server, first_seen, last_seen, requests, errors),
ins AS (
  INSERT INTO hypha.user_session_targets AS x
    (org_id, session_key, app, proxy, backend, server, first_seen, last_seen, requests, errors, is_bot)
  SELECT %(org)s, %(sid)s, app, proxy, backend, server, min(first_seen), max(last_seen), sum(requests),
         sum(errors), false FROM t GROUP BY app, proxy, backend, server
  ON CONFLICT (org_id, session_key, app, proxy, backend, server) DO UPDATE SET
    first_seen = least(x.first_seen, excluded.first_seen), last_seen = greatest(x.last_seen, excluded.last_seen),
    requests = x.requests + excluded.requests, errors = x.errors + excluded.errors)
UPDATE hypha.user_sessions u SET
  first_seen = least(u.first_seen, (SELECT min(first_seen) FROM v)),
  requests = u.requests + (SELECT coalesce(sum(requests), 0) FROM v),
  http_errors = u.http_errors + (SELECT coalesce(sum(http_errors), 0) FROM v),
  assets = u.assets + (SELECT coalesce(sum(assets), 0) FROM v),
  app = coalesce(u.app, (SELECT app FROM v LIMIT 1)),
  last_url = coalesce(u.last_url, (SELECT last_url FROM v LIMIT 1)),
  cookie_fp = coalesce(u.cookie_fp, (SELECT cookie_fp FROM v WHERE cookie_fp IS NOT NULL LIMIT 1))
 WHERE u.org_id = %(org)s AND u.session_key = %(sid)s AND EXISTS (SELECT 1 FROM v)
"""


async def merge_visitors(conn, org_id: int, sid: str, keys: list[str], since: int) -> None:
    """Rattache à la session RUM `sid` les visiteurs du même navigateur et la session de son cookie
    d'application déjà écrits (requêtes arrivées avant le cookie `hypha_sid`)."""
    async with conn.cursor() as cur:
        await cur.execute(MERGE_VISITORS, {"org": org_id, "sid": sid, "keys": keys, "since": _dt(since)})


async def _write_safely(conn, runtime, org_id: int, batch: Batch, then=None) -> None:
    """Masque et écrit les sessions dans un point de sauvegarde : une erreur (données, ou défaut de
    ce module) est journalisée et n'empêche jamais l'écriture des journaux ou des événements."""
    import psycopg

    from .ingest import extras
    try:
        mask(batch, await extras.rules_for(conn, runtime, org_id))
        written = await extras._isolated(conn, extras.state_of(runtime), "sessions",
                                         lambda: write(conn, org_id, batch))
    except psycopg.OperationalError:
        raise
    except Exception:  # noqa: BLE001 — les sessions ne doivent jamais faire perdre l'ingestion
        log.exception("sessions de l'espace %s non écrites", org_id)
        return
    if not written or then is None:
        return
    try:
        async with conn.transaction():
            await then()
    except Exception as e:  # noqa: BLE001 — rattachement manqué : le visiteur reste une session à part
        if isinstance(e, psycopg.OperationalError) and not conflict(e):
            raise
        log.warning("visiteurs de l'espace %s non rattachés au RUM : %s", org_id, e)


_RUM_SID = re.compile(r"^[0-9A-Za-z_-]{8,100}$")


async def from_rum(conn, runtime, app: dict, body: dict, rows: list[tuple], client_ip: str | None,
                   user_agent: str | None, country: str | None) -> None:
    """Session d'un envoi RUM (navigateur ou SDK mobile), après l'écriture de ses événements. Un
    envoi sans événement (`"ping": true`, toutes les minutes tant que la page est visible ou
    l'application au premier plan) garde la session active."""
    import json

    from .ingest import extras
    from .ingest.body import RUM_COLUMNS
    sid = body.get("session_id")
    if not isinstance(sid, str) or not _RUM_SID.match(sid):
        return
    platform = body.get("platform") if body.get("platform") in ("web", "ios", "android") else "web"
    user = body.get("user") if isinstance(body.get("user"), dict) else {}
    user_id = user.get("id") if isinstance(user.get("id"), (str, int)) else None
    i_ts, i_type, i_url, i_attrs = (RUM_COLUMNS.index(c) for c in ("ts", "event_type", "view_url", "attributes"))
    events = []
    for r in rows:
        attrs = json.loads(r[i_attrs]) if r[i_type] == "resource" and r[i_attrs] else {}
        events.append({"ts": int(r[i_ts].timestamp() * 1000), "type": r[i_type], "url": r[i_url],
                       "attributes": attrs})
    if not events and not body.get("ping"):
        return
    ua = (user_agent or "")[:500] or None
    country = (country or "")[:2] or None
    batch = Batch()
    key = sid.lower() if SID_RE.match(sid.lower()) else sid
    s = add_rum(batch, key, app["id"], app.get("name") or f"rum-{app['id']}",
                platform, str(user_id)[:200] if user_id is not None else None, ua, country, client_ip, events,
                int(time.time() * 1000))
    then = None
    if platform == "web" and client_ip and ua and not s.bot:
        org_id, since = app["org_id"], s.first - MERGE_WINDOW_S * 1000

        async def then():
            secret = await org_secret(conn, runtime, org_id)
            keys = sorted({visitor_key(secret, client_ip, ua[:UA_CUT]), visitor_key(secret, client_ip, ua)})
            await merge_visitors(conn, org_id, key, keys, since)
    await _write_safely(conn, runtime, app["org_id"], batch, then)
