"""Connexion des applications iOS et Android de HYPHA.

L'application ouvre le navigateur du système (ASWebAuthenticationSession, onglet personnalisé) sur
GET /api/auth/mobile?defi=<S256 du vérificateur>. La personne se connecte comme sur le site (SSO, ou
compte local d'un serveur auto-hébergé), puis confirme sur une page de HYPHA qui nomme son compte :
« Autoriser » ouvre une session propre à l'appareil (90 jours, prolongeable) et rend la main à
l'application par `fr.s33d.hypha://connexion?code=…`.

Le code (2 minutes) chiffre la session et le défi : intercepté par une autre application qui aurait pris
le même schéma, il ne sert à rien sans le vérificateur, resté dans l'application (PKCE, RFC 7636).
La confirmation est toujours demandée : une application malveillante qui lancerait elle-même le parcours
(avec son propre défi) ne reçoit rien sans un geste de la personne sur une page qui dit ce qu'elle
autorise.

POST /api/auth/mobile/jeton échange le code et le vérificateur contre le jeton, porté ensuite en
`Authorization: Bearer`. C'est une ligne de `sessions` : approbation des gestes, acquittement et
appareils push s'ouvrent comme pour une session du site.
"""
import base64
import hashlib
import html
import json
import re
import secrets
import time
from urllib.parse import quote

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from .. import audit
from ..db import fetch_one
from ..errors import ApiError
from ..runtime import rt
from . import accounts, signing
from .accounts import session_cookie_name
from .principal import Principal, _from_session, any_user

router = APIRouter()

SCHEME = "fr.s33d.hypha"
REDIRECT = SCHEME + "://connexion"
COOKIE = "hypha_mobile"
COOKIE_MAX_AGE = 600
CODE_TTL_S = 120
MOBILE_DAYS = 90
APP_UA = "HYPHA-App/"
CHALLENGE_RE = re.compile(r"^[A-Za-z0-9_-]{43}$")
VERIFIER_RE = re.compile(r"^[A-Za-z0-9._~-]{43,128}$")
LANGS = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh", "nl", "sv", "nb", "cs", "hu", "ro", "sk",
         "hr", "sl", "tr", "ja", "ko")

# title, text ({email}), allow, cancel, expired
TEXTS = {
    "fr": ("Connecter l'application HYPHA", "L'application HYPHA de cet appareil pourra lire et acquitter les alertes du compte {email}.", "Autoriser", "Annuler", "Demande expirée. Recommencez depuis l'application."),
    "en": ("Connect the HYPHA app", "The HYPHA app on this device will be able to read and acknowledge alerts for {email}.", "Allow", "Cancel", "Request expired. Start again from the app."),
    "es": ("Conectar la aplicación HYPHA", "La aplicación HYPHA de este dispositivo podrá leer y reconocer las alertas de la cuenta {email}.", "Permitir", "Cancelar", "Solicitud caducada. Vuelve a empezar desde la aplicación."),
    "de": ("HYPHA-App verbinden", "Die HYPHA-App auf diesem Gerät kann die Alarme des Kontos {email} lesen und bestätigen.", "Erlauben", "Abbrechen", "Anfrage abgelaufen. Starten Sie erneut in der App."),
    "it": ("Collega l'app HYPHA", "L'app HYPHA su questo dispositivo potrà leggere e confermare gli avvisi dell'account {email}.", "Consenti", "Annulla", "Richiesta scaduta. Ricomincia dall'app."),
    "pt": ("Ligar a aplicação HYPHA", "A aplicação HYPHA deste dispositivo poderá ler e reconhecer os alertas da conta {email}.", "Permitir", "Cancelar", "Pedido expirado. Recomece a partir da aplicação."),
    "pl": ("Połącz aplikację HYPHA", "Aplikacja HYPHA na tym urządzeniu będzie mogła czytać i potwierdzać alerty konta {email}.", "Zezwól", "Anuluj", "Prośba wygasła. Zacznij ponownie w aplikacji."),
    "el": ("Σύνδεση της εφαρμογής HYPHA", "Η εφαρμογή HYPHA σε αυτή τη συσκευή θα μπορεί να διαβάζει και να επιβεβαιώνει τις ειδοποιήσεις του λογαριασμού {email}.", "Να επιτρέπεται", "Ακύρωση", "Το αίτημα έληξε. Ξεκινήστε ξανά από την εφαρμογή."),
    "ar": ("ربط تطبيق HYPHA", "سيتمكن تطبيق HYPHA على هذا الجهاز من قراءة تنبيهات الحساب {email} والإقرار بها.", "السماح", "إلغاء", "انتهت صلاحية الطلب. ابدأ من جديد من التطبيق."),
    "zh": ("连接 HYPHA 应用", "此设备上的 HYPHA 应用将可以查看并确认账户 {email} 的告警。", "允许", "取消", "请求已过期。请在应用中重新开始。"),
    "nl": ("De HYPHA-app koppelen", "De HYPHA-app op dit apparaat kan de alarmen van het account {email} lezen en bevestigen.", "Toestaan", "Annuleren", "Verzoek verlopen. Begin opnieuw in de app."),
    "sv": ("Anslut HYPHA-appen", "HYPHA-appen på den här enheten kan läsa och kvittera larmen för kontot {email}.", "Tillåt", "Avbryt", "Begäran har gått ut. Börja om från appen."),
    "nb": ("Koble til HYPHA-appen", "HYPHA-appen på denne enheten kan lese og kvittere alarmene for kontoen {email}.", "Tillat", "Avbryt", "Forespørselen er utløpt. Start på nytt fra appen."),
    "cs": ("Připojit aplikaci HYPHA", "Aplikace HYPHA v tomto zařízení bude moci číst a potvrzovat výstrahy účtu {email}.", "Povolit", "Zrušit", "Žádost vypršela. Začněte znovu v aplikaci."),
    "hu": ("A HYPHA alkalmazás összekapcsolása", "Az eszközön lévő HYPHA alkalmazás olvashatja és nyugtázhatja a(z) {email} fiók riasztásait.", "Engedélyezés", "Mégse", "A kérés lejárt. Kezdd újra az alkalmazásból."),
    "ro": ("Conectează aplicația HYPHA", "Aplicația HYPHA de pe acest dispozitiv va putea citi și confirma alertele contului {email}.", "Permite", "Anulează", "Cererea a expirat. Reîncepe din aplicație."),
    "sk": ("Pripojiť aplikáciu HYPHA", "Aplikácia HYPHA v tomto zariadení bude môcť čítať a potvrdzovať výstrahy účtu {email}.", "Povoliť", "Zrušiť", "Žiadosť vypršala. Začnite znova v aplikácii."),
    "hr": ("Poveži aplikaciju HYPHA", "Aplikacija HYPHA na ovom uređaju moći će čitati i potvrđivati alarme računa {email}.", "Dopusti", "Odustani", "Zahtjev je istekao. Počnite ponovno iz aplikacije."),
    "sl": ("Poveži aplikacijo HYPHA", "Aplikacija HYPHA v tej napravi bo lahko brala in potrjevala alarme računa {email}.", "Dovoli", "Prekliči", "Zahteva je potekla. Začnite znova v aplikaciji."),
    "tr": ("HYPHA uygulamasını bağla", "Bu cihazdaki HYPHA uygulaması {email} hesabının alarmlarını okuyabilecek ve onaylayabilecek.", "İzin ver", "İptal", "İsteğin süresi doldu. Uygulamadan yeniden başlayın."),
    "ja": ("HYPHA アプリを接続", "このデバイスの HYPHA アプリが、アカウント {email} のアラートを閲覧・確認できるようになります。", "許可", "キャンセル", "リクエストの有効期限が切れました。アプリからやり直してください。"),
    "ko": ("HYPHA 앱 연결", "이 기기의 HYPHA 앱이 {email} 계정의 경보를 읽고 확인할 수 있게 됩니다.", "허용", "취소", "요청이 만료되었어요. 앱에서 다시 시작하세요."),
}


def _cookie_name() -> str:
    return "__Host-" + COOKIE if rt().settings.cookie_secure else COOKIE


def _lang(lang: str | None) -> str:
    return lang if lang in LANGS else "en"


def _code_key() -> bytes:
    secret = rt().settings.secret
    if not secret:
        raise ApiError(500, "missing_secret", "HYPHA_SECRET absent : la connexion des applications est coupée")
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"hypha mobile code v1").derive(secret)


def _b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def make_code(sid: str, challenge: str, now: float | None = None) -> str:
    nonce = secrets.token_bytes(12)
    plain = json.dumps({"s": sid, "c": challenge, "e": int((now or time.time()) + CODE_TTL_S)}).encode()
    return _b64u(nonce + AESGCM(_code_key()).encrypt(nonce, plain, b"hypha-mobile-code"))


def open_code(code: str, verifier: str, now: float | None = None) -> str | None:
    """Session du code si le vérificateur correspond au défi et que le code n'a pas expiré."""
    try:
        raw = _unb64u(code)
        data = json.loads(AESGCM(_code_key()).decrypt(raw[:12], raw[12:], b"hypha-mobile-code"))
    except Exception:
        return None
    if int(data.get("e", 0)) < (now or time.time()):
        return None
    expected = _b64u(hashlib.sha256(verifier.encode()).digest())
    if not secrets.compare_digest(expected, str(data.get("c", ""))):
        return None
    return str(data.get("s") or "") or None


def _page(lang: str, body: str, status: int = 200) -> HTMLResponse:
    t = TEXTS[lang]
    rtl = ' dir="rtl"' if lang == "ar" else ""
    doc = f"""<!DOCTYPE html><html lang="{lang}"{rtl}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(t[0])}</title>
<style>body{{margin:0;font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:#0b1512;color:#e8f1ec;
display:flex;min-height:100vh;align-items:center;justify-content:center}}main{{max-width:26rem;padding:2rem}}
h1{{font-size:1.35rem;margin:0 0 1rem}}p{{color:#b9cbc2}}b{{color:#e8f1ec;word-break:break-all}}
.r{{display:flex;gap:.75rem;margin-top:1.75rem;flex-wrap:wrap}}button{{font:inherit;border-radius:.6rem;
padding:.75rem 1.4rem;border:1px solid #2f4a40;background:transparent;color:#e8f1ec;cursor:pointer}}
button.p{{background:#3fb489;border-color:#3fb489;color:#06110d;font-weight:600}}.m{{font-weight:700;
letter-spacing:.2em;color:#3fb489;margin-bottom:1.5rem}}</style></head><body><main><div class="m">HYPHA</div>
{body}</main></body></html>"""
    return HTMLResponse(doc, status_code=status, headers={
        "Cache-Control": "no-store", "X-Frame-Options": "DENY",
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"})


def _expired(lang: str) -> HTMLResponse:
    t = TEXTS[lang]
    return _page(lang, f"<h1>{html.escape(t[0])}</h1><p>{html.escape(t[4])}</p>", 400)


@router.get("/api/auth/mobile")
async def start(defi: str = "", lang: str = "en"):
    """Départ du parcours : défi mémorisé 10 min dans un cookie signé, puis connexion comme sur le site."""
    lang = _lang(lang)
    if not CHALLENGE_RE.match(defi):
        return _expired(lang)
    settings = rt().settings
    if not settings.secret:
        raise ApiError(500, "missing_secret", "HYPHA_SECRET absent : la connexion des applications est coupée")
    token = signing.sign({"c": defi, "l": lang}, settings.secret)
    nxt = "/api/auth/mobile/fin"
    target = (f"/api/auth/connexion?next={quote(nxt, safe='')}" if rt().oidc is not None
              else f"/?suite={quote(nxt, safe='')}")
    resp = RedirectResponse(target, status_code=302)
    resp.set_cookie(_cookie_name(), token, max_age=COOKIE_MAX_AGE, httponly=True,
                    secure=settings.cookie_secure, samesite="lax", path="/")
    return resp


async def _pending(request: Request) -> tuple[dict | None, Principal | None]:
    settings = rt().settings
    payload = signing.unsign(request.cookies.get(_cookie_name()), settings.secret, COOKIE_MAX_AGE) \
        if settings.secret else None
    sid = request.cookies.get(session_cookie_name(settings))
    principal = await _from_session(sid) if sid and len(sid) <= 100 else None
    return payload, principal


@router.get("/api/auth/mobile/fin")
async def confirm_page(request: Request, lang: str = ""):
    payload, p = await _pending(request)
    lg = _lang((payload or {}).get("l") or lang)
    if not payload or p is None or p.user_id is None:
        return _expired(lg)
    t = TEXTS[lg]
    who = html.escape(p.email or p.name or f"n° {p.user_id}")
    text = html.escape(t[1]).replace(html.escape("{email}"), f"<b>{who}</b>")
    body = (f"<h1>{html.escape(t[0])}</h1><p>{text}</p>"
            f'<form method="post" action="/api/auth/mobile/fin" class="r">'
            f'<button class="p" type="submit" name="choix" value="oui">{html.escape(t[2])}</button>'
            f'<button type="submit" name="choix" value="non">{html.escape(t[3])}</button></form>')
    return _page(lg, body)


@router.post("/api/auth/mobile/fin")
async def confirm(request: Request):
    """Geste de la personne (même origine : contrôle anti-CSRF du cookie de session)."""
    raw = (await request.body())[:2000].decode("latin-1")
    choix = (parse_qs(raw).get("choix") or ["non"])[0]
    payload, p = await _pending(request)
    lg = _lang((payload or {}).get("l"))
    if not payload or p is None or p.user_id is None:
        return _expired(lg)
    if choix != "oui":
        resp = RedirectResponse(REDIRECT + "?erreur=annulee", status_code=303)
    else:
        runtime = rt()
        ua = APP_UA + (request.headers.get("user-agent") or "")[:400]
        ip = request.client.host if request.client else None
        async with runtime.db.writer() as conn:
            sid = await accounts.create_session(conn, p.user_id, p.org_id, ip, ua, days=MOBILE_DAYS)
            await audit.record(conn, org_id=p.org_id, principal=Principal(p.user_id, p.email, p.name, p.org_id, p.role,
                                                                           session_id=sid),
                               action="login", object_type="session", object_id=p.user_id,
                               summary=f"application HYPHA connectée pour {p.email or p.user_id}", request=request)
        resp = RedirectResponse(REDIRECT + "?code=" + make_code(sid, payload["c"]), status_code=303)
    resp.delete_cookie(_cookie_name(), path="/", secure=rt().settings.cookie_secure)
    resp.headers["Cache-Control"] = "no-store"
    return resp


class TokenIn(BaseModel):
    code: str = Field(min_length=40, max_length=600)
    verifieur: str = Field(min_length=43, max_length=128)


@router.post("/api/auth/mobile/jeton")
async def token(body: TokenIn):
    if not VERIFIER_RE.match(body.verifieur):
        raise ApiError(400, "invalid_grant", "code ou vérificateur refusé")
    sid = open_code(body.code, body.verifieur)
    if sid is None:
        raise ApiError(400, "invalid_grant", "code ou vérificateur refusé")
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, "SELECT expires_at FROM sessions WHERE id = %s AND expires_at > now()", (sid,))
    if row is None:
        raise ApiError(400, "invalid_grant", "session expirée")
    return JSONResponse({"token": sid, "token_type": "Bearer", "expires_at": row["expires_at"].isoformat()},
                        headers={"Cache-Control": "no-store"})


@router.post("/api/auth/mobile/prolonger")
async def extend(p: Principal = Depends(any_user)):
    """Session d'une application : repoussée à 90 jours. Une session du site garde sa durée."""
    if p.session_id is None:
        raise ApiError(400, "not_a_session", "jeton de session attendu")
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, """
            UPDATE sessions SET expires_at = now() + make_interval(days => %s)
             WHERE id = %s AND user_agent LIKE %s RETURNING expires_at
        """, (MOBILE_DAYS, p.session_id, APP_UA + "%"))
        if row is None:
            row = await fetch_one(conn, "SELECT expires_at FROM sessions WHERE id = %s", (p.session_id,))
    return JSONResponse({"expires_at": row["expires_at"].isoformat() if row else None})
