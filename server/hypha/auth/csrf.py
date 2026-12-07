"""Contrôle d'origine des requêtes qui modifient (anti-CSRF), pour l'API authentifiée par le cookie de
session.

SameSite=Lax ne protège pas d'une requête venue d'un autre sous-domaine du même site (`*.s33d.fr`) :
une faille sur un site frère suffirait à faire approuver une action par un administrateur connecté.
Toute requête POST, PUT, PATCH ou DELETE qui porte le cookie de session doit donc venir de
l'adresse publique de HYPHA (HYPHA_PUBLIC_URL) :
- `Sec-Fetch-Site: same-origin` (navigateurs récents, en HTTPS) suffit ;
- sinon `Origin` doit valoir l'origine publique ;
- sinon `Referer` doit commencer par elle ;
- sinon, ou si l'un d'eux diffère : 403 `csrf_origin`.

Hors contrôle, parce qu'aucune n'est authentifiée par le cookie : les requêtes portant une clé
(X-Hypha-App-Key, X-Hypha-Provider-Key : `authenticate` les prend avant le cookie), l'ingestion des
agents, OTLP et RUM (le script RUM d'un site frère envoie le cookie Lax), le webhook Stripe, les
tableaux partagés et pages de statut publiques, la connexion (OIDC, comptes locaux).

Intergiciel ASGI pur : sur le chemin d'ingestion, un test de préfixe et rien d'autre.
"""
from urllib.parse import urlsplit

from starlette.requests import cookie_parser
from starlette.responses import JSONResponse

UNSAFE = frozenset({"POST", "PUT", "PATCH", "DELETE"})
EXEMPT_PREFIXES = (
    "/api/v1/intake/",          # agents, RUM (navigateurs des sites des clients)
    "/api/v1/agent/",           # compte rendu d'action de l'agent
    "/v1/",                     # OTLP/HTTP
    "/api/v1/provider/",        # API du fournisseur (clé)
    "/api/public/",             # tableaux partagés, pages de statut publiques
    "/api/stripe/webhook",      # signé par Stripe
    "/api/auth/connexion", "/api/auth/rappel", "/api/auth/local",
    "/api/auth/mobile/jeton",   # code + vérificateur PKCE d'une application
    "/api/relay/",              # relais des notifications des applications (ticket)
)
KEY_HEADERS = (b"x-hypha-app-key", b"x-hypha-provider-key")


def origin_of(url: str | None) -> str | None:
    """`schéma://hôte[:port]` en minuscules, port par défaut retiré ; None si illisible."""
    try:
        p = urlsplit((url or "").strip())
        host, port = p.hostname, p.port
    except ValueError:
        return None
    scheme = (p.scheme or "").lower()
    if scheme not in ("http", "https") or not host:
        return None
    host = f"[{host}]" if ":" in host else host.lower()
    default = 443 if scheme == "https" else 80
    return f"{scheme}://{host}" + (f":{port}" if port and port != default else "")


def same_origin(headers: dict[str, str], allowed: str | None) -> bool:
    if headers.get("sec-fetch-site", "").strip().lower() == "same-origin":
        return True
    origin = headers.get("origin", "").strip()
    if origin:
        return allowed is not None and origin.lower() != "null" and origin_of(origin) == allowed
    referer = headers.get("referer", "").strip()
    if referer:
        return allowed is not None and origin_of(referer) == allowed
    return False


class OriginCheck:
    def __init__(self, app, public_url: str, cookie_names: tuple[str, ...]):
        self.app = app
        self.allowed = origin_of(public_url)
        self.cookie_names = tuple(cookie_names)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") not in UNSAFE or \
                scope.get("path", "").startswith(EXEMPT_PREFIXES):
            return await self.app(scope, receive, send)
        headers: dict[str, str] = {}
        for k, v in scope.get("headers") or ():
            if k in KEY_HEADERS and v.strip():
                return await self.app(scope, receive, send)      # authentifiée par une clé
            name = k.decode("latin-1")
            value = v.decode("latin-1")
            headers[name] = headers[name] + "; " + value if name == "cookie" and name in headers else value
        cookies = cookie_parser(headers.get("cookie", "")) if "cookie" in headers else {}
        if not any(cookies.get(n) for n in self.cookie_names):
            return await self.app(scope, receive, send)          # sans session : 401 plus loin
        if same_origin(headers, self.allowed):
            return await self.app(scope, receive, send)
        response = JSONResponse({"error": "csrf_origin",
                                 "detail": "requête refusée : elle ne vient pas de l'adresse de HYPHA "
                                           "(HYPHA_PUBLIC_URL)"}, status_code=403)
        await response(scope, receive, send)
