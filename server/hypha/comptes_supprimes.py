"""Passe des comptes S33D supprimés (SaaS seulement).

Quand une personne supprime son compte S33D, le fournisseur d'identité inscrit son sujet OIDC dans une liste.
Le worker actif (un seul sur le parc : verrou consultatif du worker) la relève cinq minutes après son
démarrage, puis toutes les 24 heures : `GET <HYPHA_OIDC_ISSUER>/internal/comptes-supprimes`, authentification
HTTP Basic du client OIDC de HYPHA (le secret qui sert déjà à échanger le code de connexion). Chaque compte
retrouvé par son sujet est effacé par auth.suppression, une transaction par compte ; la télémétrie des
espaces vidés part ensuite, partition par partition.

Garde-fous :
1. liste non lue (secret absent, réseau, statut autre que 200, JSON illisible, sans tableau « comptes »,
   entrée sans sujet ou à date illisible) : passe sautée, erreur au journal ; jamais « liste vide » ;
2. plus de PLAFOND comptes à effacer (les comptes déjà effacés ne comptent pas) : rien n'est effacé ;
3. connexion postérieure à la suppression (`users.last_login_at`, posée à l'ouverture d'une session et
   jamais par une session déjà ouverte) : compte gardé, erreur au journal ; sans date, pas de contrôle ;
4. une ligne de bilan par passe : `comptes-supprimes : HTTP <statut>, <n> relevés, <m> effacés`, et les
   tables touchées si m > 0.

Le journal ne porte que le numéro HYPHA d'un compte, jamais son sujet ni son adresse ; d'une erreur, seul son
type (le texte d'une erreur de la base porte des valeurs).
"""
import base64
import json
import logging
import urllib.parse
from datetime import datetime

import httpx

from .auth import suppression
from .billing.stripe_api import Stripe
from .db import fetch_all

log = logging.getLogger("hypha.comptes_supprimes")

CHEMIN = "/internal/comptes-supprimes"
PLAFOND = 50
INTERVALLE_S = 86400
PREMIER_DELAI_S = 300
# Clôture des espaces vidés : une purge toutes les 10 minutes (rien à lire hors des espaces marqués), pour
# qu'un espace vidé à une passe soit clos dans les 20 minutes, et non à la passe du lendemain.
CLOTURE_S = 600

PRESENTS = """
    SELECT id, lower(sub) AS sub, last_login_at FROM users
     WHERE lower(sub) = ANY(%s::text[]) AND sub NOT LIKE 'invite:%%' AND sub NOT LIKE 'local:%%'
     ORDER BY id
"""


class ListeIllisible(ValueError):
    pass


def _date(texte) -> datetime:
    if not isinstance(texte, str):
        raise ListeIllisible("date de suppression illisible")
    try:
        dt = datetime.fromisoformat(texte.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ListeIllisible("date de suppression illisible")
    if dt.tzinfo is None:
        raise ListeIllisible("date de suppression sans fuseau")
    return dt


def lire_liste(corps: bytes) -> dict[str, datetime | None]:
    """{sujet en minuscules : date de suppression, ou None (marqueur ancien)}. Une réponse illisible en tout
    ou en partie lève ListeIllisible : jamais une liste partielle, jamais une liste vide par défaut. Un sujet
    du fournisseur d'identité ne porte pas « : » (ce caractère marque ici les comptes locaux et réservés)."""
    try:
        doc = json.loads(corps.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise ListeIllisible("JSON illisible")
    comptes = doc.get("comptes") if isinstance(doc, dict) else None
    if not isinstance(comptes, list):
        raise ListeIllisible("réponse sans tableau « comptes »")
    liste: dict[str, datetime | None] = {}
    for entree in comptes:
        sub = entree.get("sub") if isinstance(entree, dict) else None
        if not isinstance(sub, str) or not sub.strip() or ":" in sub or len(sub) > 200:
            raise ListeIllisible("entrée sans sujet lisible")
        le = None if entree.get("le") is None else _date(entree["le"])
        cle = sub.strip().lower()
        if cle in liste and (le is None or (liste[cle] is not None and liste[cle] >= le)):
            continue                                # même sujet deux fois : la suppression la plus récente
        liste[cle] = le
    return liste


async def relever(http: httpx.AsyncClient, url: str, client_id: str,
                  secret: str) -> tuple[int | None, dict | None, str | None]:
    """(statut HTTP ou None, liste ou None, motif ou None). La liste n'est rendue que lue en entier.
    Authentification Basic encodée comme à l'échange du code (oidc.OidcClient.exchange). Aucune
    redirection suivie : une page de connexion n'est jamais prise pour une liste."""
    if not secret:
        return None, None, "secret du client OIDC absent (HYPHA_OIDC_CLIENT_SECRET)"
    basic = f"{urllib.parse.quote(client_id)}:{urllib.parse.quote(secret)}"
    entetes = {"Authorization": "Basic " + base64.b64encode(basic.encode()).decode(),
               "Accept": "application/json"}
    try:
        r = await http.get(url, headers=entetes, timeout=30, follow_redirects=False)
    except httpx.HTTPError as e:
        return None, None, f"fournisseur d'identité injoignable ({type(e).__name__})"
    if r.status_code != 200:
        return r.status_code, None, f"statut {r.status_code}"
    try:
        return 200, lire_liste(r.content), None
    except ListeIllisible as e:
        return 200, None, str(e)


async def passe(db, settings, http: httpx.AsyncClient | None = None, stripe=None) -> dict:
    """Une passe complète. Ne lève jamais (tâche du worker)."""
    try:
        return await _passe(db, settings, http, stripe)
    except Exception as e:
        log.error("comptes-supprimes : ERREUR passe interrompue (%s)", type(e).__name__)
        return {"erreur": type(e).__name__}


async def tache(db, settings) -> None:
    await passe(db, settings)


async def _purge(db) -> tuple[int, int]:
    try:
        return await suppression.purger_espaces(db)
    except Exception as e:
        log.error("comptes-supprimes : ERREUR purge des espaces vidés interrompue (%s)", type(e).__name__)
        return 0, 0


async def cloture(db) -> None:
    """Purge des espaces vidés entre deux passes (tâche du worker). Ne lève jamais ; une ligne au journal
    seulement si elle a fait quelque chose."""
    lignes, clos = await _purge(db)
    if lignes or clos:
        log.info("comptes-supprimes : espaces vidés : %d lignes de télémétrie purgées, %d clos", lignes, clos)


def _purge_texte(lignes: int, clos: int) -> str:
    return f" ; espaces vidés : {lignes} lignes de télémétrie purgées, {clos} clos" if lignes or clos else ""


async def _passe(db, settings, http, stripe) -> dict:
    url = settings.oidc_issuer.rstrip("/") + CHEMIN
    if http is None:
        async with httpx.AsyncClient() as client:
            statut, liste, motif = await relever(client, url, settings.oidc_client_id, settings.oidc_client_secret)
    else:
        statut, liste, motif = await relever(http, url, settings.oidc_client_id, settings.oidc_client_secret)
    if liste is None:
        lignes, clos = await _purge(db)
        log.error("comptes-supprimes : HTTP %s, liste non lue, 0 effacés%s ; ERREUR passe sautée : %s",
                  statut or "-", _purge_texte(lignes, clos), motif)
        return {"statut": statut, "releves": None, "effaces": [], "erreur": motif}

    presents = []
    if liste:
        async with db.writer() as conn:
            presents = await fetch_all(conn, PRESENTS, (sorted(liste),))
    a_effacer, gardes = [], []
    for compte in presents:
        le, vu = liste.get(compte["sub"]), compte.get("last_login_at")
        if le is not None and vu is not None and vu > le:
            gardes.append(compte["id"])
            log.error("comptes-supprimes : ERREUR compte %s gardé : connexion le %s, après la suppression du "
                      "compte S33D le %s (identifiant recréé hors du fournisseur d'identité, ou compte encore "
                      "ouvert), relecture humaine", compte["id"], vu.isoformat(), le.isoformat())
            continue
        a_effacer.append(compte["id"])
    if len(a_effacer) > PLAFOND:
        log.error("comptes-supprimes : HTTP %s, %d relevés, 0 effacés ; ERREUR %d comptes à effacer, plus que "
                  "le plafond de %d : rien n'est effacé, relecture humaine", statut, len(liste), len(a_effacer),
                  PLAFOND)
        return {"statut": statut, "releves": len(liste), "effaces": [], "gardes": gardes, "erreur": "plafond"}

    if stripe is None and a_effacer and settings.billing_enabled:
        stripe = Stripe(settings.stripe_secret_key)
    effaces, echecs, alertes = [], [], []
    tables: dict[str, int] = {}
    for user_id in a_effacer:
        try:
            bilan = await suppression.supprimer(db, user_id, stripe)
        except suppression.SuppressionRefusee as e:
            echecs.append(user_id)
            log.error("comptes-supprimes : ERREUR compte %s gardé : %s", user_id, e)
            continue
        except Exception as e:
            echecs.append(user_id)
            log.error("comptes-supprimes : ERREUR compte %s non effacé (%s), repris à la passe suivante",
                      user_id, type(e).__name__)
            continue
        if bilan is None:
            continue                                # effacé entre-temps
        effaces.append(user_id)
        for t, n in bilan.tables.items():
            tables[t] = tables.get(t, 0) + n
        alertes += bilan.alertes

    lignes, clos = await _purge(db)
    ligne = f"comptes-supprimes : HTTP {statut}, {len(liste)} relevés, {len(effaces)} effacés"
    detail = ", ".join(f"{t} {n}" for t, n in sorted(tables.items()) if n)
    if effaces and detail:
        ligne += f" ({detail})"
    ligne += _purge_texte(lignes, clos)
    erreurs = []
    if gardes:
        erreurs.append(f"{len(gardes)} compte(s) gardé(s) : connexion après la suppression")
    if echecs:
        erreurs.append(f"{len(echecs)} compte(s) non effacé(s)")
    erreurs += alertes
    if erreurs:
        log.error("%s ; ERREUR %s", ligne, " ; ".join(erreurs))
    else:
        log.info("%s", ligne)
    return {"statut": statut, "releves": len(liste), "effaces": effaces, "gardes": gardes, "echecs": echecs,
            "alertes": alertes, "tables": tables, "purge": (lignes, clos)}
