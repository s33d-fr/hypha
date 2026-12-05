"""Suppression d'un compte HYPHA : la fonction que la passe des comptes S33D supprimés appelle
(`comptes_supprimes.py`) et qu'appellerait un bouton « Supprimer mon compte ».

Ce qui part :
- le compte (`users`), ses sessions, ses abonnements push, ses adhésions et ses clés `app` (une clé
  sans auteur prendrait le rôle member, voir principal.py) ;
- chaque espace dont la personne est le seul membre (les invitations en attente ne comptent pas) :
  réglages, hôtes, agents, clés, moniteurs, tableaux, canaux, incidents, journal d'audit, invitations
  en attente, puis toute sa télémétrie, l'historique de ses alertes et l'inventaire de ses hôtes ;
- dans un espace qui reste, son adresse dans les textes que lisent les autres membres (fil et
  post-mortem des incidents, acquittements, journal d'audit) devient « compte supprimé » ; ses lignes
  du journal d'audit perdent aussi l'adresse IP et le navigateur.

Ce qui reste :
- un espace partagé avec d'autres membres : seule la place de la personne part. Si elle en était le
  seul owner, l'admin le plus ancien le devient ; sans admin, l'espace reste sans owner (signalé) ;
- un espace qui a eu un client de facturation garde, pour les pièces comptables et les paiements
  (10 ans), `org_billing` (sans raison sociale, adresse de facturation ni numéro de TVA),
  `usage_daily` et `usage_hourly`, sous une marque tirée au hasard, sans membre ni clé. Un abonnement
  en cours est résilié en fin de période, comme au bouton « Résilier » (billing.cancel) : la dernière
  facture porte l'usage jusqu'à la suppression ;
- les canaux de notification d'un espace qui reste : aucune adresse n'y est retirée d'après celle du
  compte (une adresse peut servir à d'autres).

Déroulé, rejouable à chaque étape : 1. résiliation des abonnements des espaces qui partent ; 2. une
transaction pour le compte (espaces vidés et marqués `a_purger`, places retirées, textes, compte) ;
3. télémétrie des espaces marqués, partition par partition (une requête courte chacune). Un espace
n'est clos (supprimé, ou réduit à sa facturation) qu'à une purge lancée au moins DELAI_CLOTURE après
la suppression : une ligne reçue entre-temps (clé encore en cache dans l'API) part à la purge suivante.
"""
import logging
import re
import secrets
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .. import audit
from ..billing import service as billing
from ..db import fetch_all, fetch_one
from ..util import jdump

log = logging.getLogger("hypha.suppression")
UTC = timezone.utc

MENTION = "compte supprimé"
MARQUE = "compte-supprime:"            # + 12 chiffres hexadécimaux tirés au hasard, jamais tirés du compte
FACTURATION = frozenset({"org_billing", "usage_daily", "usage_hourly"})
# Vidée après la télémétrie : les points de mesure ne se retrouvent que par leurs séries.
APRES_TELEMETRIE = frozenset({"metric_series"})
DELAI_CLOTURE = timedelta(minutes=10)
GARDE_FACTURATION = "10 years"
NOM_SUR = re.compile(r'^[A-Za-z0-9_."]{1,140}$')

ADHESIONS = """
    SELECT m.org_id, m.role, o.plan, b.stripe_customer_id, b.usage_subscription_id, b.commit_subscription_id,
           b.status AS facturation, b.cancel_at,
           (SELECT count(*) FROM memberships m2 JOIN users u2 ON u2.id = m2.user_id
             WHERE m2.org_id = m.org_id AND m2.user_id <> m.user_id AND u2.sub NOT LIKE 'invite:%%') AS autres
      FROM memberships m JOIN orgs o ON o.id = m.org_id
      LEFT JOIN org_billing b ON b.org_id = m.org_id
     WHERE m.user_id = %s
     ORDER BY m.org_id
"""

# Clés étrangères vers `orgs` : ce que ferait DELETE FROM orgs, table par table, pour vider un espace
# sans perdre sa facturation. Une table ajoutée plus tard est prise d'elle-même.
FK_ESPACE = """
    SELECT t.relname AS tbl, quote_ident(n.nspname) || '.' || quote_ident(t.relname) AS nom,
           quote_ident(a.attname) AS col, c.confdeltype::text AS action
      FROM pg_constraint c
      JOIN pg_class t ON t.oid = c.conrelid
      JOIN pg_namespace n ON n.oid = t.relnamespace
      JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
     WHERE c.contype = 'f' AND c.confrelid = 'hypha.orgs'::regclass AND c.conparentid = 0
       AND cardinality(c.conkey) = 1
     ORDER BY t.relname, a.attname
"""

# Partitions de la télémétrie (tables partitionnées, sans clé étrangère vers `orgs`).
FEUILLES = """
    SELECT p.relname AS parent, quote_ident(nf.nspname) || '.' || quote_ident(f.relname) AS feuille,
           bool_or(a.attname = 'org_id') AS par_espace, bool_or(a.attname = 'series_id') AS par_serie
      FROM pg_class p
      JOIN pg_namespace n ON n.oid = p.relnamespace
      CROSS JOIN LATERAL pg_partition_tree(p.oid::regclass) t
      JOIN pg_class f ON f.oid = t.relid
      JOIN pg_namespace nf ON nf.oid = f.relnamespace
      JOIN pg_attribute a ON a.attrelid = p.oid AND a.attnum > 0 AND NOT a.attisdropped
     WHERE n.nspname = 'hypha' AND p.relkind = 'p' AND NOT p.relispartition AND t.isleaf
     GROUP BY p.relname, nf.nspname, f.relname
     ORDER BY p.relname, f.relname
"""
# Tables ordinaires qui portent `org_id` sans clé étrangère vers `orgs` (aujourd'hui alert_events et
# host_packages, dont les lignes partent déjà avec leurs moniteurs et leurs hôtes, en cascade) : filet
# pour une ligne qui n'y serait pas rattachée et pour une table ajoutée plus tard, purgée comme la
# télémétrie. Le journal d'audit part dans la transaction du compte ; les événements de facturation
# restent, détachés, avec les pièces comptables.
SANS_CLE = """
    SELECT t.relname AS parent, quote_ident(n.nspname) || '.' || quote_ident(t.relname) AS feuille,
           true AS par_espace, false AS par_serie
      FROM pg_class t
      JOIN pg_namespace n ON n.oid = t.relnamespace
      JOIN pg_attribute a ON a.attrelid = t.oid AND a.attname = 'org_id' AND NOT a.attisdropped
     WHERE n.nspname = 'hypha' AND t.relkind = 'r' AND NOT t.relispartition
       AND t.relname NOT IN ('audit_log', 'stripe_events')
       AND NOT EXISTS (SELECT 1 FROM pg_constraint c
                        WHERE c.conrelid = t.oid AND c.contype = 'f' AND a.attnum = ANY(c.conkey))
     ORDER BY t.relname
"""

INVITES_DE = """
    SELECT m.user_id FROM memberships m JOIN users u ON u.id = m.user_id
     WHERE m.org_id = %s AND u.sub LIKE 'invite:%%'
"""
INVITES_ORPHELINES = """
    DELETE FROM users u WHERE u.id = ANY(%s::bigint[]) AND u.sub LIKE 'invite:%%'
       AND NOT EXISTS (SELECT 1 FROM memberships m WHERE m.user_id = u.id)
"""
PROMOTION = """
    UPDATE memberships SET role = 'owner'
     WHERE org_id = %s AND user_id = (
           SELECT m.user_id FROM memberships m JOIN users u ON u.id = m.user_id
            WHERE m.org_id = %s AND m.role = 'admin' AND m.user_id <> %s AND u.sub NOT LIKE 'invite:%%'
            ORDER BY m.created_at, m.user_id LIMIT 1)
    RETURNING user_id
"""
A_PURGER = "SELECT id, settings FROM orgs WHERE settings ? 'a_purger' ORDER BY id"
PURGE_COQUILLES = """
    DELETE FROM orgs WHERE slug LIKE %s AND NOT settings ? 'a_purger'
       AND (settings->>'compte_supprime_le')::timestamptz < now() - interval '10 years'
"""


class SuppressionRefusee(Exception):
    """Le compte n'est pas effacé maintenant. Le motif ne porte ni sujet ni adresse."""


@dataclass
class Bilan:
    tables: Counter = field(default_factory=Counter)
    alertes: list[str] = field(default_factory=list)
    vides: list[int] = field(default_factory=list)        # espaces vidés, télémétrie à purger


# ── adresse dans les textes lus par d'autres ─────────────────────────────────────────────

def motif_adresse(email: str) -> re.Pattern:
    """L'adresse entière, casse ignorée : jamais le bout d'une autre adresse (malice@… pour alice@…),
    ni une adresse au domaine plus long (alice@example.org.example)."""
    return re.compile(r"(?<![\w.+\-])" + re.escape(email) + r"(?![\w\-]|\.\w)", re.IGNORECASE)


def sans_adresse(valeur, motif: re.Pattern):
    """Copie de `valeur` (texte, liste ou dictionnaire, à toute profondeur) où l'adresse devient MENTION."""
    if isinstance(valeur, str):
        return motif.sub(MENTION, valeur)
    if isinstance(valeur, list):
        return [sans_adresse(v, motif) for v in valeur]
    if isinstance(valeur, dict):
        return {k: sans_adresse(v, motif) for k, v in valeur.items()}
    return valeur


# ── étapes ───────────────────────────────────────────────────────────────────────────────

def _seul(a: dict) -> bool:
    """Espace qui part avec la personne. L'espace interne de S33D n'est jamais supprimé."""
    return int(a.get("autres") or 0) == 0 and a.get("plan") != "interne"


def _abonnement_en_cours(a: dict) -> bool:
    if a.get("cancel_at") is not None:
        return False
    return bool((a.get("usage_subscription_id") and a.get("facturation") in billing.LIVE)
                or a.get("commit_subscription_id"))


async def resilier(db, adhesions: list[dict], stripe) -> int:
    """Abonnements des espaces qui partent : résiliés en fin de période (billing.cancel), avant toute
    écriture du compte. Un abonnement qui ne se résilie pas garde le compte pour la passe suivante."""
    n = 0
    for a in adhesions:
        if not _seul(a) or not _abonnement_en_cours(a):
            continue
        if stripe is None:
            raise SuppressionRefusee(f"espace {a['org_id']} : abonnement en cours, facturation non configurée")
        async with db.writer() as conn:
            if a.get("usage_subscription_id") and a.get("facturation") in billing.LIVE:
                await billing.cancel(conn, a["org_id"], stripe)
            else:
                await stripe.post(f"/v1/subscriptions/{a['commit_subscription_id']}", {"cancel_at_period_end": True})
                await conn.execute("UPDATE org_billing SET cancel_at = coalesce(commit_period_end, now()), "
                                   "updated_at = now() WHERE org_id = %s", (a["org_id"],))
        n += 1
    return n


async def _execute(conn, sql: str, params) -> int:
    cur = await conn.execute(sql, params)
    return max(0, cur.rowcount or 0)


async def _vider_espace(conn, org_id: int, fk: list[dict], garder_facturation: bool, bilan: Bilan) -> None:
    """Tout ce que porte l'espace, sauf sa télémétrie (purge à part) et, s'il a eu un client de
    facturation, ses pièces. L'espace reste marqué `a_purger` jusqu'à la purge de sa télémétrie."""
    invites = [r["user_id"] for r in await fetch_all(conn, INVITES_DE, (org_id,))]
    for r in fk:
        if r["tbl"] in FACTURATION or r["tbl"] in APRES_TELEMETRIE:
            continue
        if not (NOM_SUR.match(r["nom"]) and NOM_SUR.match(r["col"])):
            raise SuppressionRefusee(f"nom de table inattendu : {r['tbl']}")
        if r["action"] == "c":
            bilan.tables[r["tbl"]] += await _execute(conn, f"DELETE FROM {r['nom']} WHERE {r['col']} = %s", (org_id,))
        elif r["action"] == "n":
            await _execute(conn, f"UPDATE {r['nom']} SET {r['col']} = NULL WHERE {r['col']} = %s", (org_id,))
        else:
            raise SuppressionRefusee(f"clé étrangère de {r['tbl']} sans effacement en cascade")
    bilan.tables["audit_log"] += await _execute(conn, "DELETE FROM audit_log WHERE org_id = %s", (org_id,))
    if invites:
        bilan.tables["users (invitations)"] += await _execute(conn, INVITES_ORPHELINES, (invites,))
    marque = MARQUE + secrets.token_hex(6)
    reglages = {"compte_supprime_le": datetime.now(UTC).isoformat(), "a_purger": True,
                "garder_facturation": garder_facturation}
    await conn.execute("UPDATE orgs SET slug = %s, name = %s, managed_by = NULL, settings = %s::jsonb WHERE id = %s",
                       (marque, marque, jdump(reglages), org_id))
    if garder_facturation:
        await conn.execute("UPDATE org_billing SET company = NULL, billing_email = NULL, vat_id = NULL, "
                           "updated_at = now() WHERE org_id = %s", (org_id,))
    bilan.tables["orgs"] += 1
    bilan.vides.append(org_id)


async def _quitter_espace(conn, a: dict, user_id: int, bilan: Bilan) -> None:
    """Espace qui reste : la place de la personne part (avec le compte) ; un owner reste nommé."""
    org_id = a["org_id"]
    if a.get("plan") == "interne" and int(a.get("autres") or 0) == 0:
        bilan.alertes.append(f"espace interne {org_id} laissé sans membre")
    if a.get("role") == "owner":
        row = await fetch_one(conn, "SELECT count(*) AS n FROM memberships WHERE org_id = %s AND role = 'owner' "
                                    "AND user_id <> %s", (org_id, user_id))
        if not row or not row["n"]:
            promu = await fetch_one(conn, PROMOTION, (org_id, org_id, user_id))
            if promu:
                await audit.record(conn, org_id=org_id, principal=None, action="update", object_type="member",
                                   object_id=promu["user_id"],
                                   summary=f"membre n° {promu['user_id']} nommé owner : le seul owner a supprimé "
                                           f"son compte S33D", after={"role": "owner"})
                bilan.tables["memberships (owner nommé)"] += 1
            elif int(a.get("autres") or 0) > 0:
                bilan.alertes.append(f"espace {org_id} sans owner : aucun admin à nommer")
    await audit.record(conn, org_id=org_id, principal=None, action="delete", object_type="member",
                       object_id=user_id, summary=f"membre n° {user_id} retiré : compte S33D supprimé")


async def _textes(conn, org_ids: list[int], email: str, bilan: Bilan) -> None:
    """Adresse de la personne dans les textes des espaces qui restent : remplacée par MENTION, seule."""
    motif = motif_adresse(email)
    cle = email.lower()
    for r in await fetch_all(conn, """
        SELECT t.id, t.body FROM incident_timeline t JOIN incidents i ON i.id = t.incident_id
         WHERE i.org_id = ANY(%s::bigint[]) AND strpos(lower(t.body), %s) > 0
    """, (org_ids, cle)):
        neuf = sans_adresse(r["body"], motif)
        if neuf != r["body"]:
            bilan.tables["incident_timeline"] += await _execute(
                conn, "UPDATE incident_timeline SET body = %s WHERE id = %s", (neuf, r["id"]))
    champs = ("title", "summary", "postmortem", "customer_impact", "public_message")
    for r in await fetch_all(conn, """
        SELECT id, title, summary, postmortem, customer_impact, public_message FROM incidents
         WHERE org_id = ANY(%s::bigint[])
           AND strpos(lower(title || ' ' || summary || ' ' || postmortem || ' ' || customer_impact || ' '
                            || public_message), %s) > 0
    """, (org_ids, cle)):
        neuf = {c: sans_adresse(r[c] or "", motif) for c in champs}
        if any(neuf[c] != (r[c] or "") for c in champs):
            bilan.tables["incidents"] += await _execute(
                conn, "UPDATE incidents SET title = %s, summary = %s, postmortem = %s, customer_impact = %s, "
                      "public_message = %s WHERE id = %s", tuple(neuf[c] for c in champs) + (r["id"],))
    for r in await fetch_all(conn, """
        SELECT org_id, ts, id, title, text FROM events
         WHERE org_id = ANY(%s::bigint[]) AND strpos(lower(title || ' ' || coalesce(text, '')), %s) > 0
    """, (org_ids, cle)):
        titre, texte = sans_adresse(r["title"], motif), sans_adresse(r["text"], motif)
        if titre != r["title"] or texte != r["text"]:
            bilan.tables["events"] += await _execute(
                conn, "UPDATE events SET title = %s, text = %s WHERE org_id = %s AND ts = %s AND id = %s",
                (titre, texte, r["org_id"], r["ts"], r["id"]))


async def _audit(conn, user_id: int, email: str | None, garde: list[int], bilan: Bilan) -> None:
    """Journal d'audit (13 mois) : les lignes de la personne restent pour les autres membres, sans son
    numéro, son adresse, son IP ni son navigateur ; son adresse disparaît aussi des lignes écrites par
    les autres dans les espaces qui restent (membre ajouté, retiré). Les lignes des espaces vidés sont
    déjà effacées."""
    if email:
        motif = motif_adresse(email)
        cle = email.lower()
        for r in await fetch_all(conn, """
            SELECT id, actor, summary, diff FROM audit_log
             WHERE user_id = %s
                OR ((org_id = ANY(%s::bigint[]) OR org_id IS NULL)
                    AND (strpos(lower(actor), %s) > 0 OR strpos(lower(summary), %s) > 0
                         OR strpos(lower(diff::text), %s) > 0))
        """, (user_id, garde, cle, cle, cle)):
            acteur, resume, diff = (sans_adresse(r["actor"], motif), sans_adresse(r["summary"], motif),
                                    sans_adresse(r["diff"], motif))
            if (acteur, resume, diff) != (r["actor"], r["summary"], r["diff"]):
                bilan.tables["audit_log (textes)"] += await _execute(
                    conn, "UPDATE audit_log SET actor = %s, summary = %s, diff = %s::jsonb WHERE id = %s",
                    (acteur, resume, jdump(diff), r["id"]))
    bilan.tables["audit_log"] += await _execute(conn, """
        UPDATE audit_log SET user_id = NULL, actor = %s, ip = NULL, user_agent = NULL WHERE user_id = %s
    """, (MENTION, user_id))


async def effacer_compte(conn, user_id: int) -> Bilan | None:
    """Une transaction : le compte, ses espaces sans autre membre (vidés, télémétrie à purger) et sa place
    dans les autres. None si le compte n'existe plus (déjà effacé). Les abonnements des espaces qui partent
    doivent être résiliés avant (resilier) : sinon SuppressionRefusee, rien n'est écrit."""
    user = await fetch_one(conn, "SELECT id, email FROM users WHERE id = %s FOR UPDATE", (user_id,))
    if user is None:
        return None
    adhesions = await fetch_all(conn, ADHESIONS, (user_id,))
    if any(_seul(a) and _abonnement_en_cours(a) for a in adhesions):
        raise SuppressionRefusee("abonnement en cours dans un espace qui part")
    bilan = Bilan()
    partent = [a for a in adhesions if _seul(a)]
    restent = [a for a in adhesions if not _seul(a)]
    if partent:
        fk = await fetch_all(conn, FK_ESPACE)
        for a in partent:
            await _vider_espace(conn, a["org_id"], fk, bool(a.get("stripe_customer_id")), bilan)
    for a in restent:
        await _quitter_espace(conn, a, user_id, bilan)
    garde = [a["org_id"] for a in restent]
    email = (user.get("email") or "").strip() or None
    if email and garde:
        await _textes(conn, garde, email, bilan)
    await _audit(conn, user_id, email, garde, bilan)
    bilan.tables["api_keys"] += await _execute(
        conn, "DELETE FROM api_keys WHERE created_by = %s AND kind = 'app'", (user_id,))
    bilan.tables["push_subscriptions"] += await _execute(
        conn, "DELETE FROM push_subscriptions WHERE user_id = %s", (user_id,))
    bilan.tables["sessions"] += await _execute(conn, "DELETE FROM sessions WHERE user_id = %s", (user_id,))
    bilan.tables["memberships"] += await _execute(conn, "DELETE FROM memberships WHERE user_id = %s", (user_id,))
    bilan.tables["users"] += await _execute(conn, "DELETE FROM users WHERE id = %s", (user_id,))
    return bilan


async def supprimer(db, user_id: int, stripe) -> Bilan | None:
    """Résiliation des abonnements des espaces qui partent, puis le compte en une transaction. La
    télémétrie des espaces vidés part ensuite par purger_espaces."""
    async with db.writer() as conn:
        adhesions = await fetch_all(conn, ADHESIONS, (user_id,))
    await resilier(db, adhesions, stripe)
    async with db.writer() as conn:
        return await effacer_compte(conn, user_id)


# ── télémétrie des espaces vidés ─────────────────────────────────────────────────────────

async def purger_telemetrie(db, org_id: int, feuilles: list[dict]) -> int:
    """Lignes de l'espace dans chaque partition, une requête courte par partition (jamais une transaction
    qui tiendrait toute une table pendant la maintenance des partitions). Une erreur arrête la purge :
    l'espace reste marqué, la passe suivante reprend."""
    total = 0
    sans_cle = set()
    for f in feuilles:
        if not NOM_SUR.match(f["feuille"]):
            raise ValueError("nom de partition inattendu")
        if f["par_espace"]:
            sql = f"DELETE FROM {f['feuille']} WHERE org_id = %s"
        elif f["par_serie"]:
            sql = f"DELETE FROM {f['feuille']} WHERE series_id IN (SELECT id FROM hypha.metric_series WHERE org_id = %s)"
        else:
            sans_cle.add(f["parent"])
            continue
        async with db.writer() as conn:
            total += await _execute(conn, sql, (org_id,))
    for parent in sorted(sans_cle):
        log.warning("table partitionnée %s sans org_id ni series_id : non purgée", parent)
    return total


async def purger_espaces(db, maintenant: datetime | None = None) -> tuple[int, int]:
    """Purge des espaces marqués `a_purger` ; rend (lignes effacées, espaces clos). Un espace est clos
    (supprimé, ou réduit à sa facturation) si sa suppression date d'au moins DELAI_CLOTURE au début de la
    purge ; sinon il le sera à la passe suivante, qui reprend aussi un espace dont la purge a échoué."""
    debut = maintenant or datetime.now(UTC)
    async with db.writer() as conn:
        espaces = await fetch_all(conn, A_PURGER)
        feuilles = (await fetch_all(conn, FEUILLES) + await fetch_all(conn, SANS_CLE)) if espaces else []
    lignes = clos = 0
    for e in espaces:
        reglages = e.get("settings") or {}
        try:
            lignes += await purger_telemetrie(db, e["id"], feuilles)
            le = datetime.fromisoformat(str(reglages.get("compte_supprime_le")))
            if le.tzinfo is None or debut - le < DELAI_CLOTURE:
                continue
            async with db.writer() as conn:
                lignes += await _execute(conn, "DELETE FROM metric_series WHERE org_id = %s", (e["id"],))
                if reglages.get("garder_facturation"):
                    await conn.execute("UPDATE orgs SET settings = settings - 'a_purger' WHERE id = %s", (e["id"],))
                else:
                    await conn.execute("UPDATE stripe_events SET org_id = NULL WHERE org_id = %s", (e["id"],))
                    await conn.execute("DELETE FROM orgs WHERE id = %s AND settings ? 'a_purger'", (e["id"],))
            clos += 1
        except Exception as err:
            log.error("comptes-supprimes : ERREUR purge de l'espace vidé %s interrompue (%s), reprise à la "
                      "passe suivante", e["id"], type(err).__name__)
    return lignes, clos
