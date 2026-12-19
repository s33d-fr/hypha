"""Outils de tickets (contrat § 57) : ce que tout client d'outil sait faire.

Un client reçoit le client HTTP partagé (garde réseau posée par l'appelant), la configuration du canal et rend des
`Remote` : identifiant chez l'outil, numéro affiché, adresse, statut et sa catégorie (new, active, done), personne
affectée. La référence HYPHA (« HYPHA-xxxxxxxxxx ») est écrite dans chaque ticket : `find` la cherche avant toute
création, pour qu'un envoi coupé après création ne fasse jamais un second ticket.
"""
import hashlib
import json
from dataclasses import dataclass


class TicketError(RuntimeError):
    """Refus ou panne de l'outil ; `retry_after` (secondes) quand l'outil demande d'attendre (429)."""

    def __init__(self, message: str, retry_after: float | None = None, permanent: bool = False):
        super().__init__(message)
        self.retry_after = retry_after
        self.permanent = permanent      # configuration refusée (401, 403, 400) : inutile d'insister vite


@dataclass
class Remote:
    id: str
    key: str
    url: str | None = None
    status: str | None = None
    category: str | None = None         # new | active | done
    assignee: str | None = None


def ref_of(key: str) -> str:
    """Référence stable d'un objet HYPHA (même calcul que le canal GLPI : un ticket se retrouve par elle)."""
    return "HYPHA-" + hashlib.sha1(key.encode()).hexdigest()[:10]


def error_text(r, limit: int = 300) -> str:
    """Message d'erreur d'un outil, sans jamais renvoyer d'en-tête (les jetons y sont)."""
    try:
        body = r.json()
    except ValueError:
        return f"réponse {r.status_code}"
    err = body.get("error") if isinstance(body, dict) else None
    if isinstance(err, dict) and err.get("message") and err.get("detail"):
        # ServiceNow : « Operation Failed » ne dit rien, la raison est dans le détail (politique de données…)
        return f"réponse {r.status_code} : {err['message']} : {' '.join(str(err['detail']).split())}"[:limit]
    for path in (("error", "message"), ("error", "detail"), ("errorMessages",), ("errors",), ("message",)):
        cur = body
        for p in path:
            cur = cur.get(p) if isinstance(cur, dict) else None
        if cur:
            text = "; ".join(map(str, cur)) if isinstance(cur, list) else (
                json.dumps(cur, ensure_ascii=False) if isinstance(cur, dict) else str(cur))
            return f"réponse {r.status_code} : {text}"[:limit]
    return f"réponse {r.status_code}"


def raise_for(r, what: str, ok=(200, 201, 204)) -> None:
    if r.status_code in ok:
        return
    retry = None
    if r.status_code == 429:
        try:
            retry = float(r.headers.get("Retry-After") or 60)
        except ValueError:
            retry = 60.0
    raise TicketError(f"{what} : {error_text(r)}", retry_after=retry,
                      permanent=r.status_code in (400, 401, 403, 404))


def short(text: str, n: int) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1] + "…"
