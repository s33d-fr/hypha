"""Envoi groupé d'un agent (contrat § 3.11) : plusieurs corps des routes `/api/v1/intake/*` en une requête.

Chaque partie passe par la route qu'elle nomme, avec sa propre identité, sa propre transaction et son
propre verdict : une partie refusée n'emporte pas les autres. La clé n'est contrôlée qu'une fois.
"""
import json
import time

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from ..errors import ApiError
from ..runtime import rt
from . import agent_routes as A
from . import body as B
from . import routes as R
from .store import extract_key

router = APIRouter()

MAX_PARTS = 200
# L'agent abandonne une requête après 30 s et renverrait alors tout, parties déjà écrites comprises :
# au-delà de ce délai, le reste est rendu « à réessayer ».
MAX_SECONDS = 12
ROUTE = "/api/v1/intake/batch"

HANDLERS = {
    "/api/v1/intake/host": R.intake_host,
    "/api/v1/intake/metrics": R.intake_metrics,
    "/api/v1/intake/logs": R.intake_logs,
    "/api/v1/intake/checks": R.intake_checks,
    "/api/v1/intake/events": R.intake_events,
    "/api/v1/intake/processes": R.intake_processes,
    "/api/v1/intake/connections": R.intake_connections,
    "/api/v1/intake/containers": R.intake_containers,
    "/api/v1/intake/inventory": A.intake_inventory,
    "/api/v1/intake/synthetics": A.intake_synthetics,
    "/api/v1/intake/dbm": A.intake_dbm,
}


async def _run(app, part: Request, handler) -> JSONResponse:
    """La route de la partie, avec les réponses d'erreur de l'application (même table que hors lot)."""
    try:
        return await handler(part)
    except Exception as exc:
        for cls in type(exc).__mro__:
            on_error = app.exception_handlers.get(cls)
            if on_error is not None:
                return await on_error(part, exc)
        raise


def _verdict(status: int, code: str, detail: str) -> dict:
    return {"status": status, "error": code, "detail": detail}


@router.post(ROUTE)
async def intake_batch(request: Request):
    if not rt().settings.intake_batch:
        raise ApiError(404, "not_found", "envoi groupé coupé sur ce serveur")
    key = await R.store().auth_ingest(extract_key(request.headers))
    data = B.decompress(await R.read_raw(request), request.headers.get("content-encoding"))
    parts = B.require_list(B.parse_json_object(data), "parts")
    del data
    if len(parts) > MAX_PARTS:
        raise B.BodyError(413, "payload_too_large", f"plus de {MAX_PARTS} parties")
    out, start, stopped = [], time.monotonic(), None
    for p in parts:
        if stopped is None and time.monotonic() - start > MAX_SECONDS:
            stopped = _verdict(503, "batch_timeout", "lot trop long : partie non traitée, à renvoyer")
        if stopped is not None:
            out.append(stopped)
            continue
        route, body = (p.get("route"), p.get("body")) if isinstance(p, dict) else (None, None)
        handler = HANDLERS.get(route) if isinstance(route, str) else None
        if handler is None:
            out.append(_verdict(404, "unknown_route", "route inconnue dans un lot : à envoyer seule"))
            continue
        if not isinstance(body, dict):
            out.append(_verdict(400, "invalid_body", "le corps d'une partie doit être un objet JSON"))
            continue
        response = await _run(request.app, R.Part(request, route, key, body), handler)
        out.append({**json.loads(response.body), "status": response.status_code})
        if response.status_code == 503:
            # Base absente ou saturée : les parties suivantes attendraient chacune leur délai.
            stopped = _verdict(503, "batch_stopped", "partie précédente en échec : partie non traitée, à renvoyer")
    return JSONResponse({"status": "ok", "parts": out}, status_code=202)
