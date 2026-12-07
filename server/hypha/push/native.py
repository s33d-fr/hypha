"""Notifications des applications iOS et Android de HYPHA (APNs, FCM), chiffrées de bout en bout.

L'application tire sa paire P-256 et son secret de 16 octets comme un navigateur : le message part
chiffré par `webpush.encrypt` (RFC 8291) et seule l'application le déchiffre (extension de notification
sous iOS, service FCM sous Android). Apple et Google ne voient que le bloc chiffré et un texte de
repli sans contenu.

Ticket : l'application obtient de hypha.s33d.fr (POST /api/relay/inscription) un ticket qui chiffre son
jeton d'appareil, puis l'abonne sur son serveur comme une adresse `relay:<ticket>`. Le serveur qui tient
les clés APNs ou FCM de l'application ouvre le ticket et livre ; un serveur auto-hébergé envoie le bloc
chiffré au relais (HYPHA_PUSH_RELAY), qui seul sait ouvrir le ticket. Le jeton d'appareil ne quitte
donc jamais S33D, et le relais ne lit jamais le message.

Bornes : 2 400 octets de message en clair (APNs et FCM plafonnent la charge utile à 4 Kio, le bloc
chiffré passe en base64url) ; 10 s par appel ; une reprise sur 429, 5xx ou coupure.
"""
import asyncio
import base64
import hashlib
import hmac
import json
import logging
import re
import time

import httpx
import jwt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from ..config import Settings
from . import webpush

log = logging.getLogger("hypha.push")

TRANSPORTS = ("apns", "apns-dev", "fcm")
PREFIX = "relay:"
TICKET_RE = re.compile(r"^v1\.[A-Za-z0-9_-]{40,900}$")
TOKEN_RE = {"apns": re.compile(r"^[0-9a-fA-F]{64,200}$"), "apns-dev": re.compile(r"^[0-9a-fA-F]{64,200}$"),
            "fcm": re.compile(r"^[A-Za-z0-9_:\-]{20,4096}$")}
MAX_PLAINTEXT = 2400
TIMEOUT_S = 10.0
COLLAPSE_MAX = 64
APNS_HOSTS = {"apns": "https://api.push.apple.com", "apns-dev": "https://api.sandbox.push.apple.com"}
APNS_JWT_TTL_S = 40 * 60          # Apple : un jeton se renouvelle entre 20 et 60 minutes
FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
CATEGORY = "HYPHA_ALERTE"

# Texte affiché si l'appareil ne déchiffre pas (extension absente, clé perdue) : aucun contenu d'alerte.
FALLBACK = {
    "fr": "Nouvelle notification. Ouvrez HYPHA pour la lire.",
    "en": "New notification. Open HYPHA to read it.",
    "es": "Nueva notificación. Abre HYPHA para leerla.",
    "de": "Neue Benachrichtigung. Öffnen Sie HYPHA, um sie zu lesen.",
    "it": "Nuova notifica. Apri HYPHA per leggerla.",
    "pt": "Nova notificação. Abra o HYPHA para a ler.",
    "pl": "Nowe powiadomienie. Otwórz HYPHA, aby je przeczytać.",
    "el": "Νέα ειδοποίηση. Ανοίξτε το HYPHA για να τη διαβάσετε.",
    "ar": "إشعار جديد. افتح HYPHA لقراءته.",
    "zh": "新通知。打开 HYPHA 查看。",
    "nl": "Nieuwe melding. Open HYPHA om hem te lezen.",
    "sv": "Ny avisering. Öppna HYPHA för att läsa den.",
    "nb": "Nytt varsel. Åpne HYPHA for å lese det.",
    "cs": "Nové oznámení. Otevřete HYPHA a přečtěte si ho.",
    "hu": "Új értesítés. Nyisd meg a HYPHA-t az elolvasásához.",
    "ro": "Notificare nouă. Deschide HYPHA pentru a o citi.",
    "sk": "Nové oznámenie. Otvorte HYPHA a prečítajte si ho.",
    "hr": "Nova obavijest. Otvorite HYPHA da biste je pročitali.",
    "sl": "Novo obvestilo. Odprite HYPHA, da ga preberete.",
    "tr": "Yeni bildirim. Okumak için HYPHA'yı açın.",
    "ja": "新しい通知があります。HYPHA を開いて確認してください。",
    "ko": "새 알림이 있어요. HYPHA를 열어 확인하세요.",
}


class TicketError(ValueError):
    pass


# ── Tickets ──────────────────────────────────────────────────────────────────────────────────────

def _ticket_key(settings: Settings, purpose: bytes = b"") -> bytes:
    if not settings.secret:
        raise TicketError("HYPHA_SECRET absent : aucun ticket ne peut être émis")
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
                info=b"hypha push relay ticket v1" + purpose).derive(settings.secret)


def make_ticket(settings: Settings, transport: str, token: str) -> str:
    """Ticket déterministe : un même appareil rend toujours le même ticket, donc la même adresse
    d'abonnement (ON CONFLICT (endpoint) reprend la ligne au lieu d'en ajouter une). Le nonce est tiré du
    contenu par HMAC (IV synthétique) : deux contenus différents n'ont jamais le même nonce."""
    if transport not in TRANSPORTS:
        raise TicketError(f"transport inconnu : {transport!r}")
    if not TOKEN_RE[transport].match(token or ""):
        raise TicketError("jeton d'appareil illisible")
    plain = json.dumps({"t": transport, "k": token}, separators=(",", ":")).encode()
    nonce = hmac.new(_ticket_key(settings, b" nonce"), plain, hashlib.sha256).digest()[:12]
    return "v1." + webpush.b64u(nonce + AESGCM(_ticket_key(settings)).encrypt(nonce, plain, b"hypha-relay-v1"))


def open_ticket(settings: Settings, ticket: str) -> tuple[str, str]:
    """(transport, jeton) ; TicketError si le ticket n'a pas été émis par ce relais."""
    if not isinstance(ticket, str) or not TICKET_RE.match(ticket):
        raise TicketError("ticket illisible")
    try:
        raw = webpush.unb64u(ticket[3:])
        plain = AESGCM(_ticket_key(settings)).decrypt(raw[:12], raw[12:], b"hypha-relay-v1")
        data = json.loads(plain)
        transport, token = data["t"], data["k"]
    except TicketError:
        raise
    except Exception:
        raise TicketError("ticket refusé")
    if transport not in TRANSPORTS or not TOKEN_RE[transport].match(token):
        raise TicketError("ticket refusé")
    return transport, token


def is_native(endpoint) -> bool:
    return isinstance(endpoint, str) and endpoint.startswith(PREFIX) and bool(TICKET_RE.match(endpoint[len(PREFIX):]))


# ── Disponibilité ────────────────────────────────────────────────────────────────────────────────

def apns_ready(settings: Settings) -> bool:
    return bool(settings.apns_key and settings.apns_key_id and settings.apns_team_id and settings.apns_topic)


def fcm_ready(settings: Settings) -> bool:
    return bool(settings.fcm_account)


def direct(settings: Settings) -> bool:
    """Ce serveur tient les clés de l'application (et le secret qui ouvre les tickets) : il est le relais."""
    return bool(settings.secret) and (apns_ready(settings) or fcm_ready(settings))


def available(settings: Settings) -> bool:
    return direct(settings) or bool(settings.push_relay)


# ── Charge utile ─────────────────────────────────────────────────────────────────────────────────

def seal(body: dict, p256dh: str, auth: str) -> str:
    """Bloc chiffré (base64url) d'une charge utile ; le corps est raccourci s'il dépasse MAX_PLAINTEXT."""
    body = dict(body)
    data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(data) > MAX_PLAINTEXT and body.get("body"):
        excess = len(data) - MAX_PLAINTEXT
        text = body["body"]
        cut = max(0, len(text) - max(20, excess // 2))
        body["body"] = text[:cut].rstrip() + "…" if cut else ""
        data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(data) > MAX_PLAINTEXT:
        body = {k: body[k] for k in ("v", "title", "url", "tag", "org_id", "monitor_id", "state", "kind", "lang", "ts")
                if k in body}
        data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return webpush.b64u(webpush.encrypt(data, webpush.unb64u(p256dh), webpush.unb64u(auth)))


def collapse_id(topic_key: str) -> str:
    return webpush.topic(topic_key)[:COLLAPSE_MAX]


# ── APNs ─────────────────────────────────────────────────────────────────────────────────────────

_clients: dict[str, httpx.AsyncClient] = {}
_apns_jwt: dict[str, tuple[float, str]] = {}
_fcm_token: dict[str, tuple[float, str]] = {}
_lock = asyncio.Lock()


def _client(kind: str) -> httpx.AsyncClient:
    """Clients gardés ouverts : Apple demande des connexions HTTP/2 durables (hôtes fixes, jamais fournis
    par un utilisateur : pas de garde réseau)."""
    c = _clients.get(kind)
    if c is None or c.is_closed:
        c = httpx.AsyncClient(http2=(kind == "apns"), timeout=TIMEOUT_S, follow_redirects=False,
                              headers={"User-Agent": "HYPHA-Push/1.0"})
        _clients[kind] = c
    return c


def set_client(kind: str, client: httpx.AsyncClient) -> None:
    """Tests : client à transport simulé."""
    _clients[kind] = client
    _apns_jwt.clear()
    _fcm_token.clear()


def _apns_token(settings: Settings) -> str:
    cached = _apns_jwt.get(settings.apns_key_id)
    now = time.time()
    if cached and now - cached[0] < APNS_JWT_TTL_S:
        return cached[1]
    token = jwt.encode({"iss": settings.apns_team_id, "iat": int(now)}, settings.apns_key, algorithm="ES256",
                       headers={"kid": settings.apns_key_id})
    _apns_jwt[settings.apns_key_id] = (now, token)
    return token


APNS_GONE = {"BadDeviceToken", "Unregistered", "DeviceTokenNotForTopic", "ExpiredToken"}


async def _send_apns(settings: Settings, transport: str, token: str, data: str, collapse: str, urgency: str,
                     ttl: int, lang: str) -> tuple[str, str]:
    payload = {"aps": {"alert": {"title": "HYPHA", "body": FALLBACK.get(lang, FALLBACK["en"])},
                       "sound": "default", "mutable-content": 1, "category": CATEGORY,
                       "thread-id": collapse[:16]},
               "e": data}
    headers = {"authorization": "bearer " + _apns_token(settings), "apns-topic": settings.apns_topic,
               "apns-push-type": "alert", "apns-priority": "10" if urgency == "high" else "5",
               "apns-expiration": str(int(time.time()) + ttl), "apns-collapse-id": collapse}
    url = f"{APNS_HOSTS[transport]}/3/device/{token}"
    detail = ""
    for attempt in (1, 2):
        try:
            r = await _client("apns").post(url, json=payload, headers=headers)
        except httpx.HTTPError as e:
            detail = f"APNs, réseau : {type(e).__name__}"
            if attempt == 1:
                await asyncio.sleep(2)
                continue
            return "fail", detail
        if r.status_code == 200:
            return "ok", ""
        reason = ""
        try:
            reason = str(r.json().get("reason", ""))
        except ValueError:
            pass
        if r.status_code == 410 or reason in APNS_GONE:
            return "gone", f"APNs {r.status_code} {reason}".strip()
        detail = f"APNs {r.status_code} {reason}".strip()
        if attempt == 1 and (r.status_code == 429 or r.status_code >= 500):
            await asyncio.sleep(2)
            continue
        if reason == "ExpiredProviderToken":
            _apns_jwt.clear()
        return "fail", detail
    return "fail", detail


# ── FCM ──────────────────────────────────────────────────────────────────────────────────────────

async def _fcm_access(settings: Settings) -> str:
    acct = settings.fcm_account
    cached = _fcm_token.get(acct["client_email"])
    now = time.time()
    if cached and cached[0] > now + 300:
        return cached[1]
    async with _lock:
        cached = _fcm_token.get(acct["client_email"])
        if cached and cached[0] > now + 300:
            return cached[1]
        uri = acct.get("token_uri") or "https://oauth2.googleapis.com/token"
        assertion = jwt.encode({"iss": acct["client_email"], "scope": FCM_SCOPE, "aud": uri,
                                "iat": int(now), "exp": int(now) + 3600}, acct["private_key"], algorithm="RS256",
                               headers={"kid": acct.get("private_key_id", "")})
        r = await _client("fcm").post(uri, data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                                  "assertion": assertion})
        if r.status_code != 200:
            raise RuntimeError(f"jeton FCM refusé ({r.status_code})")
        body = r.json()
        _fcm_token[acct["client_email"]] = (now + float(body.get("expires_in", 3600)), body["access_token"])
        return body["access_token"]


# INVALID_ARGUMENT n'en fait pas partie : il dit aussi une charge utile refusée, pas seulement un jeton faux.
FCM_GONE = {"UNREGISTERED", "SENDER_ID_MISMATCH"}


async def _send_fcm(settings: Settings, token: str, data: str, collapse: str, urgency: str,
                    ttl: int, lang: str) -> tuple[str, str]:
    try:
        access = await _fcm_access(settings)
    except Exception as e:
        return "fail", f"FCM : {e}"
    url = f"https://fcm.googleapis.com/v1/projects/{settings.fcm_account['project_id']}/messages:send"
    # Message « data » seul : l'application le déchiffre et compose la notification elle-même.
    msg = {"message": {"token": token, "data": {"v": "1", "e": data, "l": lang},
                       "android": {"priority": "HIGH" if urgency == "high" else "NORMAL", "ttl": f"{ttl}s",
                                   "collapse_key": collapse}}}
    detail = ""
    for attempt in (1, 2):
        try:
            r = await _client("fcm").post(url, json=msg, headers={"Authorization": "Bearer " + access})
        except httpx.HTTPError as e:
            detail = f"FCM, réseau : {type(e).__name__}"
            if attempt == 1:
                await asyncio.sleep(2)
                continue
            return "fail", detail
        if r.status_code == 200:
            return "ok", ""
        code = ""
        try:
            err = r.json().get("error", {})
            code = str(err.get("status", ""))
            for d in err.get("details") or []:
                code = str(d.get("errorCode") or code)
        except (ValueError, AttributeError):
            pass
        if r.status_code == 404 or code in FCM_GONE:
            return "gone", f"FCM {r.status_code} {code}".strip()
        detail = f"FCM {r.status_code} {code}".strip()
        if attempt == 1 and (r.status_code == 429 or r.status_code >= 500):
            await asyncio.sleep(2)
            continue
        if r.status_code == 401:
            _fcm_token.clear()
        return "fail", detail
    return "fail", detail


async def send_direct(settings: Settings, transport: str, token: str, data: str, collapse: str, urgency: str,
                      ttl: int, lang: str) -> tuple[str, str]:
    if transport in ("apns", "apns-dev"):
        if not apns_ready(settings):
            return "fail", "APNs non configuré sur ce serveur"
        return await _send_apns(settings, transport, token, data, collapse, urgency, ttl, lang)
    if not fcm_ready(settings):
        return "fail", "FCM non configuré sur ce serveur"
    return await _send_fcm(settings, token, data, collapse, urgency, ttl, lang)


# ── Livraison d'un abonnement `relay:` ───────────────────────────────────────────────────────────

async def deliver(settings: Settings, client: httpx.AsyncClient, sub: dict, body: dict, urgency: str,
                  topic_key: str, ttl: int) -> tuple[str, str]:
    """Rend ('ok' | 'gone' | 'fail', détail) ; même contrat que service._send_one."""
    ticket = sub["endpoint"][len(PREFIX):]
    try:
        data = seal(body, sub["p256dh"], sub["auth"])
    except ValueError as e:
        return "gone", f"clés de l'abonnement invalides : {e}"
    lang = sub.get("lang") or "fr"
    collapse = collapse_id(topic_key)
    if direct(settings):
        try:
            transport, token = open_ticket(settings, ticket)
        except TicketError as e:
            return "gone", str(e)
        return await send_direct(settings, transport, token, data, collapse, urgency, ttl, lang)
    if not settings.push_relay:
        return "fail", "notifications des applications coupées (HYPHA_PUSH_RELAY)"
    # Auto-hébergé : le relais reçoit le ticket et le bloc chiffré, rien d'autre.
    url = settings.push_relay + "/api/relay/envoi"
    req = {"ticket": ticket, "data": data, "collapse": collapse, "urgency": urgency, "ttl": ttl, "lang": lang}
    detail = ""
    for attempt in (1, 2):
        try:
            r = await client.post(url, json=req)
        except httpx.HTTPError as e:
            detail = f"relais, réseau : {type(e).__name__}"
            if attempt == 1:
                await asyncio.sleep(2)
                continue
            return "fail", detail
        if r.status_code == 200:
            return "ok", ""
        if r.status_code == 410:
            return "gone", "relais : appareil désinscrit"
        try:
            detail = "relais : " + str(r.json().get("detail", r.status_code))
        except ValueError:
            detail = f"relais : réponse {r.status_code}"
        if attempt == 1 and (r.status_code == 429 or r.status_code >= 500):
            await asyncio.sleep(2)
            continue
        return "fail", detail
    return "fail", detail


def device_label(transport: str) -> str:
    return {"apns": "iPhone", "apns-dev": "iPhone", "fcm": "Android"}.get(transport, "")


def token_digest(token: str) -> str:
    """Empreinte courte d'un jeton pour les journaux (le jeton vaut une adresse)."""
    return base64.b32encode(hashlib.sha256(token.encode()).digest())[:8].decode().lower()
