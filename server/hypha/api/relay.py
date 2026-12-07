"""Relais des notifications des applications iOS et Android (push/native.py).

- POST /api/relay/inscription : l'application échange son jeton d'appareil (APNs ou FCM) contre un
  ticket chiffré, qu'elle abonne ensuite sur son serveur HYPHA (`relay:<ticket>`).
- POST /api/relay/envoi : un serveur auto-hébergé remet un bloc chiffré pour un ticket ; le relais
  ouvre le ticket et livre. Il ne lit jamais le message (chiffré pour l'appareil, RFC 8291).

Routes sans compte : un ticket ne s'obtient qu'avec le jeton de l'appareil, que seule l'application
connaît. Débits bornés par adresse et par ticket. Seul un serveur qui tient les clés de l'application
(hypha.s33d.fr) les sert ; ailleurs, 404 `relay_unavailable`.
"""
import logging
import re

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..errors import ApiError, bad_request
from ..push import native, webpush
from ..runtime import rt
from ..util import RateLimiter

log = logging.getLogger("hypha.push")
router = APIRouter()

LANGS = "^(fr|en|es|de|it|pt|pl|el|ar|zh|nl|sv|nb|cs|hu|ro|sk|hr|sl|tr|ja|ko)$"
COLLAPSE_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
MAX_DATA = 4000          # base64url d'un bloc chiffré de MAX_PLAINTEXT octets, avec la marge de l'en-tête
_enroll_ip = RateLimiter(20)
_send_ip = RateLimiter(1200)
_send_ticket = RateLimiter(60)


def _ip(request: Request) -> str:
    return request.client.host if request.client else "?"


def _ready():
    if not native.direct(rt().settings):
        raise ApiError(404, "relay_unavailable", "ce serveur ne relaie pas les notifications des applications")


class EnrollIn(BaseModel):
    transport: str = Field(pattern="^(apns|apns-dev|fcm)$")
    token: str = Field(min_length=20, max_length=4096)


@router.post("/api/relay/inscription")
async def enroll(body: EnrollIn, request: Request):
    _ready()
    if not _enroll_ip.allow(_ip(request)):
        raise ApiError(429, "rate_limited", "trop d'inscriptions ; réessayez dans une minute")
    try:
        ticket = native.make_ticket(rt().settings, body.transport, body.token.strip())
    except native.TicketError as e:
        raise bad_request(str(e), "invalid_token")
    return JSONResponse({"ticket": ticket, "endpoint": native.PREFIX + ticket})


class SendIn(BaseModel):
    ticket: str = Field(min_length=10, max_length=1000)
    data: str = Field(min_length=40, max_length=MAX_DATA)
    collapse: str = Field(min_length=1, max_length=64)
    urgency: str = Field("high", pattern="^(high|normal)$")
    ttl: int = Field(86400, ge=0, le=86400)
    lang: str = Field("fr", pattern=LANGS)


@router.post("/api/relay/envoi")
async def send(body: SendIn, request: Request):
    _ready()
    if not _send_ip.allow(_ip(request)) or not _send_ticket.allow(body.ticket):
        raise ApiError(429, "rate_limited", "trop d'envois ; réessayez dans une minute")
    if not COLLAPSE_RE.match(body.collapse):
        raise bad_request("collapse : 64 caractères base64url au plus", "invalid_collapse")
    try:
        if len(webpush.unb64u(body.data)) < 120:
            raise ValueError
    except Exception:
        raise bad_request("data : bloc chiffré (base64url) attendu", "invalid_data")
    settings = rt().settings
    try:
        transport, token = native.open_ticket(settings, body.ticket)
    except native.TicketError:
        return JSONResponse({"status": "gone", "detail": "ticket inconnu de ce relais"}, status_code=410)
    status, detail = await native.send_direct(settings, transport, token, body.data, body.collapse,
                                              body.urgency, body.ttl, body.lang)
    log.info("relais : %s %s pour %s (%s)", transport, status, native.token_digest(token), detail or "envoyé")
    if status == "ok":
        return JSONResponse({"status": "ok"})
    if status == "gone":
        return JSONResponse({"status": "gone", "detail": detail}, status_code=410)
    return JSONResponse({"status": "fail", "detail": detail}, status_code=502)
