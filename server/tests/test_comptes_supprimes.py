"""Passe des comptes S33D supprimés : lecture de la liste, garde-fous, suppression d'un compte (espace seul,
espace partagé, espace qui a eu un client de facturation), purge de la télémétrie, journal sans sujet ni
adresse. Fausse base et réponses HTTP fabriquées : aucun réseau, aucune base (règle du parc)."""
import base64
import json
import logging
import re
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import httpx
import pytest
from fausse_base import DB, run

from hypha import comptes_supprimes as cs
from hypha import worker
from hypha.auth import suppression
from hypha.config import get_settings

UTC = timezone.utc
NOW = datetime.now(UTC)
LE = datetime(2026, 12, 4, 10, 0, tzinfo=UTC)
EMAIL = "alice@example.org"
REGLAGES = SimpleNamespace(oidc_issuer="https://idp.example.org", oidc_client_id="hypha-app",
                           oidc_client_secret="s3cret-essai", billing_enabled=False, stripe_secret_key="")

FK = [
    {"tbl": "api_keys", "nom": "hypha.api_keys", "col": "org_id", "action": "c"},
    {"tbl": "memberships", "nom": "hypha.memberships", "col": "org_id", "action": "c"},
    {"tbl": "metric_series", "nom": "hypha.metric_series", "col": "org_id", "action": "c"},
    {"tbl": "monitors", "nom": "hypha.monitors", "col": "org_id", "action": "c"},
    {"tbl": "org_billing", "nom": "hypha.org_billing", "col": "org_id", "action": "c"},
    {"tbl": "orgs", "nom": "hypha.orgs", "col": "managed_by", "action": "n"},
    {"tbl": "sessions", "nom": "hypha.sessions", "col": "org_id", "action": "n"},
    {"tbl": "usage_daily", "nom": "hypha.usage_daily", "col": "org_id", "action": "c"},
    {"tbl": "usage_hourly", "nom": "hypha.usage_hourly", "col": "org_id", "action": "c"},
]
FEUILLES = [
    {"parent": "logs", "feuille": "hypha.logs_p20261204", "par_espace": True, "par_serie": False},
    {"parent": "metric_points", "feuille": "hypha.metric_points_p20261204", "par_espace": False, "par_serie": True},
    {"parent": "autre", "feuille": "hypha.autre_p1", "par_espace": False, "par_serie": False},
]
SANS_CLE = [
    {"parent": "alert_events", "feuille": "hypha.alert_events", "par_espace": True, "par_serie": False},
    {"parent": "host_packages", "feuille": "hypha.host_packages", "par_espace": True, "par_serie": False},
]


def seul(org_id=70, **kw):
    return {"org_id": org_id, "role": "owner", "plan": "decouverte", "stripe_customer_id": None,
            "usage_subscription_id": None, "commit_subscription_id": None, "facturation": None,
            "cancel_at": None, "autres": 0, **kw}


def monde(**k):
    """Fausse base d'un scénario : comptes présents, adhésions, textes, espaces à purger."""
    etat = {"annule": False}

    def respond(s, params):
        if s.startswith("SELECT id, lower(sub) AS sub, last_login_at FROM users"):
            return [u for u in k.get("presents", []) if u["sub"] in params[0]]
        if s.startswith("SELECT m.org_id, m.role, o.plan"):
            rows = [dict(a) for a in k.get("adhesions", [])]
            if etat["annule"]:
                for r in rows:
                    r["cancel_at"] = NOW
            return rows
        if s.startswith("SELECT * FROM org_billing"):
            return [k["facturation"]] if k.get("facturation") else []
        if s.startswith("UPDATE org_billing SET cancel_at"):
            etat["annule"] = True
            return [{}]
        if s.startswith("SELECT id, email FROM users WHERE id = %s FOR UPDATE"):
            return [] if k.get("absent") else [{"id": params[0], "email": k.get("email", EMAIL)}]
        if s.startswith("SELECT t.relname AS tbl"):
            return FK
        if s.startswith("SELECT m.user_id FROM memberships m JOIN users u"):
            return [{"user_id": i} for i in k.get("invites", [])]
        if s.startswith("SELECT count(*) AS n FROM memberships"):
            return [{"n": k.get("autres_owners", 0)}]
        if s.startswith("UPDATE memberships SET role = 'owner'"):
            return [{"user_id": k["promu"]}] if k.get("promu") else []
        if s.startswith("SELECT t.id, t.body FROM incident_timeline"):
            return k.get("fil", [])
        if s.startswith("SELECT id, title, summary, postmortem"):
            return k.get("incidents", [])
        if s.startswith("SELECT org_id, ts, id, title, text FROM events"):
            return k.get("events", [])
        if s.startswith("SELECT id, actor, summary, diff FROM audit_log"):
            return k.get("audit", [])
        if s.startswith("SELECT id, settings FROM orgs WHERE settings ? 'a_purger'"):
            return k.get("a_purger", [])
        if s.startswith("SELECT p.relname AS parent"):
            return FEUILLES
        if s.startswith("SELECT t.relname AS parent"):
            return SANS_CLE
        if s.startswith("DELETE FROM users WHERE id") and k.get("panne"):
            raise RuntimeError(f"valeur de la base {EMAIL}")
        if s.startswith(("DELETE", "UPDATE")):
            return [{}]                     # une ligne touchée
        return []
    return DB(respond)


def http(statut=200, corps=None, vu=None):
    def handler(request: httpx.Request):
        if vu is not None:
            vu.append(request)
        if isinstance(corps, Exception):
            raise corps
        contenu = corps if isinstance(corps, bytes) else json.dumps(corps if corps is not None else {"comptes": []}).encode()
        return httpx.Response(statut, content=contenu, headers={"Location": "https://idp.example.org/connexion"})
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def liste(*comptes):
    return {"comptes": [{"sub": s, "le": le} for s, le in comptes]}


def passer(db, corps=None, statut=200, stripe=None, reglages=REGLAGES):
    async def go():
        async with http(statut, corps) as client:
            return await cs.passe(db, reglages, http=client, stripe=stripe)
    return run(go())


# ── liste ────────────────────────────────────────────────────────────────────────────────

def test_liste_lue_sujets_en_minuscules_et_dates():
    corps = json.dumps(liste(("Alice", "2026-12-04T10:00:00Z"), ("bob", None))).encode()
    assert cs.lire_liste(corps) == {"alice": LE, "bob": None}


def test_meme_sujet_deux_fois_garde_la_suppression_la_plus_recente():
    corps = json.dumps(liste(("alice", "2026-12-01T00:00:00Z"), ("alice", "2026-12-04T10:00:00Z"),
                             ("alice", None))).encode()
    assert cs.lire_liste(corps) == {"alice": LE}


@pytest.mark.parametrize("corps", [
    b"pas du json", b"[]", b'{"autre": []}', b'{"comptes": {}}', b'{"comptes": [{"le": null}]}',
    b'{"comptes": [{"sub": "  ", "le": null}]}', b'{"comptes": ["alice"]}',
    b'{"comptes": [{"sub": "invite:alice@example.org", "le": null}]}',
    b'{"comptes": [{"sub": "alice", "le": "2026-12-04T10:00:00"}]}',
    b'{"comptes": [{"sub": "alice", "le": 1764842400}]}',
    b'{"comptes": [{"sub": "alice", "le": "hier"}]}',
])
def test_liste_illisible_jamais_liste_vide(corps):
    with pytest.raises(cs.ListeIllisible):
        cs.lire_liste(corps)


def test_releve_authentification_du_client_oidc_sans_redirection():
    vu = []

    async def go():
        async with http(200, liste(("alice", None)), vu) as client:
            return await cs.relever(client, "https://idp.example.org/internal/comptes-supprimes", "hypha-app",
                                    "s3cret-essai")
    statut, lue, motif = run(go())
    assert (statut, lue, motif) == (200, {"alice": None}, None)
    attendu = "Basic " + base64.b64encode(b"hypha-app:s3cret-essai").decode()
    assert vu[0].headers["authorization"] == attendu
    assert str(vu[0].url) == "https://idp.example.org/internal/comptes-supprimes"


@pytest.mark.parametrize("statut,corps", [(503, None), (302, None), (401, None), (200, b"<html>")])
def test_releve_sans_liste_hors_200_lisible(statut, corps):
    async def go():
        async with http(statut, corps) as client:
            return await cs.relever(client, "https://idp.example.org/x", "hypha-app", "s3cret-essai")
    code, lue, motif = run(go())
    assert code == statut and lue is None and motif


def test_releve_reseau_coupe_ou_secret_absent():
    async def go(secret):
        async with http(200, httpx.ConnectError("coupé")) as client:
            return await cs.relever(client, "https://idp.example.org/x", "hypha-app", secret)
    assert run(go("s3cret-essai"))[:2] == (None, None)
    vu = []

    async def sans_secret():
        async with http(200, liste(), vu) as client:
            return await cs.relever(client, "https://idp.example.org/x", "hypha-app", "")
    assert run(sans_secret())[:2] == (None, None) and not vu


# ── garde-fous de la passe ───────────────────────────────────────────────────────────────

def test_liste_non_lue_passe_sautee_rien_n_est_efface(caplog):
    caplog.set_level(logging.INFO)
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}])
    out = passer(db, statut=500)
    assert out["erreur"] and not out["effaces"]
    assert not [s for s in db.sqls() if s.startswith(("SELECT id, lower(sub)", "DELETE", "UPDATE"))]
    assert "comptes-supprimes : HTTP 500, liste non lue, 0 effacés" in caplog.text and "passe sautée" in caplog.text


def test_liste_vide_ligne_de_bilan(caplog):
    caplog.set_level(logging.INFO)
    db = monde()
    out = passer(db, liste())
    assert out["releves"] == 0 and not out["effaces"]
    assert "comptes-supprimes : HTTP 200, 0 relevés, 0 effacés" in caplog.text and "ERREUR" not in caplog.text


def test_connexion_apres_la_suppression_garde_le_compte(caplog):
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": LE + timedelta(minutes=1)}],
               adhesions=[seul()])
    out = passer(db, liste(("alice", "2026-12-04T10:00:00Z")))
    assert out["gardes"] == [7] and not out["effaces"]
    assert not db.params_of("SELECT m.org_id")
    assert "compte 7 gardé" in caplog.text


def test_connexion_avant_la_suppression_ou_marqueur_ancien_efface():
    for le, vu in (("2026-12-04T10:00:00Z", LE - timedelta(days=1)), (None, NOW)):
        db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": vu}], adhesions=[seul()])
        assert passer(db, liste(("alice", le)))["effaces"] == [7]
        assert db.params_of("DELETE FROM users WHERE id = %s") == [(7,)]


def test_plafond_depasse_rien_n_est_efface(caplog):
    presents = [{"id": i, "sub": f"u{i}", "last_login_at": None} for i in range(1, cs.PLAFOND + 2)]
    db = monde(presents=presents)
    out = passer(db, liste(*[(p["sub"], None) for p in presents]))
    assert out["erreur"] == "plafond" and not out["effaces"]
    assert not [s for s in db.sqls() if s.startswith(("DELETE", "UPDATE"))]
    assert f"plus que le plafond de {cs.PLAFOND}" in caplog.text


def test_les_comptes_reserves_et_locaux_ne_sont_jamais_cherches():
    db = monde()
    passer(db, liste(("alice", None)))
    sql = [s for s in db.sqls() if s.startswith("SELECT id, lower(sub)")][0]
    assert "sub NOT LIKE 'invite:%%'" in sql and "sub NOT LIKE 'local:%%'" in sql
    assert db.params_of("SELECT id, lower(sub)") == [(["alice"],)]


# ── suppression d'un compte ──────────────────────────────────────────────────────────────

def test_espace_seul_vide_marque_puis_purge(caplog):
    caplog.set_level(logging.INFO)
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], adhesions=[seul()], invites=[51],
               a_purger=[{"id": 70, "settings": {"compte_supprime_le": NOW.isoformat(), "a_purger": True,
                                                  "garder_facturation": False}}])
    out = passer(db, liste(("alice", None)))
    assert out["effaces"] == [7]
    sqls = db.sqls()
    for t in ("api_keys", "memberships", "monitors"):
        assert f"DELETE FROM hypha.{t} WHERE org_id = %s" in sqls
    for t in ("org_billing", "usage_daily", "usage_hourly", "metric_series"):
        assert not [s for s in sqls if s.startswith(f"DELETE FROM hypha.{t} ")], t
    assert "UPDATE hypha.orgs SET managed_by = NULL WHERE managed_by = %s" in sqls
    assert db.params_of("DELETE FROM audit_log WHERE org_id = %s") == [(70,)]
    assert db.params_of("DELETE FROM users u WHERE u.id = ANY") == [([51],)]
    marque, nom, reglages, org = db.params_of("UPDATE orgs SET slug = %s")[0]
    assert re.fullmatch(r"compte-supprime:[0-9a-f]{12}", marque) and nom == marque and org == 70
    assert json.loads(reglages)["a_purger"] is True and json.loads(reglages)["garder_facturation"] is False
    assert not db.params_of("UPDATE org_billing SET company")
    assert db.params_of("DELETE FROM api_keys WHERE created_by = %s AND kind = 'app'") == [(7,)]
    # Purge dans la même passe : partitions par espace et par série ; trop tôt pour clore l'espace.
    assert db.params_of("DELETE FROM hypha.logs_p20261204 WHERE org_id = %s") == [(70,)]
    assert db.params_of("DELETE FROM hypha.metric_points_p20261204 WHERE series_id IN") == [(70,)]
    # Tables ordinaires à org_id sans clé étrangère (historique des alertes, paquets des hôtes).
    assert db.params_of("DELETE FROM hypha.alert_events WHERE org_id = %s") == [(70,)]
    assert db.params_of("DELETE FROM hypha.host_packages WHERE org_id = %s") == [(70,)]
    assert not db.params_of("DELETE FROM hypha.autre_p1")
    assert not db.params_of("DELETE FROM orgs WHERE id") and not db.params_of("DELETE FROM metric_series")
    assert "comptes-supprimes : HTTP 200, 1 relevés, 1 effacés (" in caplog.text
    assert "autre sans org_id ni series_id" in caplog.text


@pytest.mark.parametrize("garder", [False, True])
def test_purge_close_l_espace_apres_le_delai(garder):
    db = monde(a_purger=[{"id": 70, "settings": {"compte_supprime_le": (NOW - timedelta(days=1)).isoformat(),
                                                  "a_purger": True, "garder_facturation": garder}}])
    lignes, clos = run(suppression.purger_espaces(db))
    assert clos == 1 and lignes >= 3
    assert db.params_of("DELETE FROM metric_series WHERE org_id = %s") == [(70,)]
    if garder:
        assert db.params_of("UPDATE orgs SET settings = settings - 'a_purger'") == [(70,)]
        assert not db.params_of("DELETE FROM orgs")
    else:
        assert db.params_of("UPDATE stripe_events SET org_id = NULL") == [(70,)]
        assert db.params_of("DELETE FROM orgs WHERE id = %s AND settings ? 'a_purger'") == [(70,)]


def test_purge_en_panne_reprise_a_la_passe_suivante(caplog):
    def respond(s, params):
        if s.startswith("SELECT id, settings FROM orgs"):
            return [{"id": 70, "settings": {"compte_supprime_le": "illisible", "a_purger": True}}]
        if s.startswith("SELECT p.relname"):
            return FEUILLES
        if s.startswith("SELECT t.relname"):
            return SANS_CLE
        return [{}]
    lignes, clos = run(suppression.purger_espaces(DB(respond)))
    assert clos == 0 and "purge de l'espace vidé 70 interrompue (ValueError)" in caplog.text


def test_espace_partage_seule_la_place_part_et_un_admin_devient_owner(caplog):
    caplog.set_level(logging.DEBUG)
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}],
               adhesions=[seul(80, autres=2)], promu=9,
               fil=[{"id": 1, "body": f"Incident déclaré (SEV-3) par {EMAIL}"}],
               incidents=[{"id": 4, "title": "Panne", "summary": "", "postmortem": f"- 10:00 [note] {EMAIL}",
                           "customer_impact": "", "public_message": ""}],
               events=[{"org_id": 80, "ts": NOW, "id": 3, "title": "Acquitté : Disque", "text": f"{EMAIL} : vu"}],
               audit=[{"id": 11, "actor": "bob@example.org", "summary": f"membre {EMAIL} : rôle member",
                       "diff": {"apres": {"email": EMAIL, "role": "member"}}},
                      {"id": 12, "actor": "bob@example.org", "summary": "membre malice@example.org : rôle viewer",
                       "diff": {}}])
    out = passer(db, liste(("alice", None)))
    assert out["effaces"] == [7] and not out["alertes"]
    sqls = db.sqls()
    assert not [s for s in sqls if s.startswith(("SELECT t.relname", "UPDATE orgs SET slug", "DELETE FROM orgs"))]
    assert db.params_of("UPDATE memberships SET role = 'owner'") == [(80, 80, 7)]
    resumes = [p[6] for p in db.params_of("INSERT INTO hypha.audit_log")]
    assert "membre n° 9 nommé owner : le seul owner a supprimé son compte S33D" in resumes
    assert "membre n° 7 retiré : compte S33D supprimé" in resumes
    assert db.params_of("UPDATE incident_timeline SET body") == [("Incident déclaré (SEV-3) par compte supprimé", 1)]
    assert db.params_of("UPDATE incidents SET title")[0][2] == "- 10:00 [note] compte supprimé"
    assert db.params_of("UPDATE events SET title")[0][:2] == ("Acquitté : Disque", "compte supprimé : vu")
    textes = db.params_of("UPDATE audit_log SET actor = %s, summary = %s")
    assert len(textes) == 1 and textes[0][0] == "bob@example.org" and textes[0][1] == "membre compte supprimé : rôle member"
    assert json.loads(textes[0][2]) == {"apres": {"email": "compte supprimé", "role": "member"}}
    assert db.params_of("UPDATE audit_log SET user_id = NULL") == [("compte supprimé", 7)]
    for debut in ("DELETE FROM sessions WHERE user_id", "DELETE FROM push_subscriptions WHERE user_id",
                  "DELETE FROM memberships WHERE user_id", "DELETE FROM users WHERE id"):
        assert db.params_of(debut) == [(7,)], debut
    assert EMAIL not in caplog.text and "alice" not in caplog.text


def test_espace_partage_sans_admin_reste_sans_owner_et_le_dit(caplog):
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], adhesions=[seul(80, autres=1)])
    out = passer(db, liste(("alice", None)))
    assert out["effaces"] == [7] and out["alertes"] == ["espace 80 sans owner : aucun admin à nommer"]
    assert "ERREUR espace 80 sans owner" in caplog.text


def test_un_autre_owner_reste_personne_n_est_nomme():
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], adhesions=[seul(80, autres=1)],
               autres_owners=1)
    assert passer(db, liste(("alice", None)))["effaces"] == [7]
    assert not db.params_of("UPDATE memberships SET role = 'owner'")


def test_espace_interne_jamais_supprime(caplog):
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], adhesions=[seul(1, plan="interne")])
    out = passer(db, liste(("alice", None)))
    assert out["effaces"] == [7] and "espace interne 1 laissé sans membre" in out["alertes"]
    assert not [s for s in db.sqls() if s.startswith(("SELECT t.relname", "UPDATE orgs SET slug"))]


class FauxStripe:
    def __init__(self):
        self.appels = []

    async def post(self, path, params=None, idempotency_key=None):
        self.appels.append((path, params))
        return {"cancel_at": 1767225600}


def test_espace_facture_abonnement_resilie_facturation_gardee_sous_une_marque():
    stripe = FauxStripe()
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}],
               adhesions=[seul(stripe_customer_id="cus_essai", usage_subscription_id="sub_essai",
                               facturation="active", plan="pro")],
               facturation={"org_id": 70, "usage_subscription_id": "sub_essai", "status": "active",
                            "commit_subscription_id": None, "commit_period_end": None, "period_end": None})
    out = passer(db, liste(("alice", None)), stripe=stripe)
    assert out["effaces"] == [7]
    assert stripe.appels == [("/v1/subscriptions/sub_essai", {"cancel_at_period_end": True})]
    sqls = db.sqls()
    for t in ("org_billing", "usage_daily", "usage_hourly"):
        assert not [s for s in sqls if s.startswith(f"DELETE FROM hypha.{t} ")], t
    assert db.params_of("UPDATE org_billing SET company = NULL, billing_email = NULL, vat_id = NULL") == [(70,)]
    reglages = json.loads(db.params_of("UPDATE orgs SET slug = %s")[0][2])
    assert reglages["garder_facturation"] is True


def test_abonnement_en_cours_sans_facturation_configuree_garde_le_compte(caplog):
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}],
               adhesions=[seul(usage_subscription_id="sub_essai", facturation="active", stripe_customer_id="cus_x")])
    out = passer(db, liste(("alice", None)))
    assert out["echecs"] == [7] and not out["effaces"]
    assert not db.params_of("DELETE FROM users WHERE id")
    assert "compte 7 gardé : espace 70 : abonnement en cours" in caplog.text


def test_panne_pendant_la_suppression_seul_le_type_au_journal(caplog):
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], adhesions=[seul()], panne=True)
    out = passer(db, liste(("alice", None)))
    assert out["echecs"] == [7] and not out["effaces"]
    assert "compte 7 non effacé (RuntimeError)" in caplog.text and EMAIL not in caplog.text


def test_compte_deja_efface_rien_a_faire():
    db = monde(presents=[{"id": 7, "sub": "alice", "last_login_at": None}], absent=True)
    out = passer(db, liste(("alice", None)))
    assert out["effaces"] == [] and not out["echecs"]
    assert not db.params_of("DELETE FROM users WHERE id")


# ── adresse dans les textes ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("texte,attendu", [
    (f"par {EMAIL}.", "par compte supprimé."),
    ("par Alice@Example.ORG", "par compte supprimé"),
    (f"{EMAIL} : vu", "compte supprimé : vu"),
    ("membre malice@example.org", "membre malice@example.org"),
    ("alice@example.org.example", "alice@example.org.example"),
    ("x.alice@example.org", "x.alice@example.org"),
    ("alice@example.orgs", "alice@example.orgs"),
])
def test_adresse_remplacee_seule(texte, attendu):
    assert suppression.sans_adresse(texte, suppression.motif_adresse(EMAIL)) == attendu


def test_adresse_remplacee_a_toute_profondeur():
    motif = suppression.motif_adresse(EMAIL)
    assert suppression.sans_adresse({"a": [EMAIL, 3, None], "b": {"c": f"de {EMAIL}"}}, motif) == \
        {"a": ["compte supprimé", 3, None], "b": {"c": "de compte supprimé"}}


# ── réglage et worker ────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("mode,valeur,attendu", [("saas", None, True), ("saas", "non", False),
                                                  ("selfhosted", None, False), ("selfhosted", "oui", False)])
def test_reglage_saas_seulement(monkeypatch, mode, valeur, attendu):
    monkeypatch.setenv("HYPHA_MODE", mode)
    if valeur is None:
        monkeypatch.delenv("HYPHA_COMPTES_SUPPRIMES", raising=False)
    else:
        monkeypatch.setenv("HYPHA_COMPTES_SUPPRIMES", valeur)
    get_settings.cache_clear()
    try:
        assert get_settings().deleted_accounts is attendu
    finally:
        get_settings.cache_clear()


def test_facturation_d_un_compte_supprime_effacee_apres_dix_ans():
    db = DB(lambda s, p: [])
    run(worker.purge_billing(db))
    assert db.params_of("DELETE FROM orgs WHERE slug LIKE %s") == [("compte-supprime:%",)]
    assert "interval '10 years'" in [s for s in db.sqls() if s.startswith("DELETE FROM orgs")][0]


def test_cloture_entre_deux_passes(caplog, monkeypatch):
    """Tâche des 10 minutes : un espace vidé à une passe est clos sans attendre la passe du lendemain ;
    rien au journal quand il n'y a rien à faire."""
    caplog.set_level(logging.INFO, logger="hypha.comptes_supprimes")
    db = monde(a_purger=[{"id": 70, "settings": {"compte_supprime_le": (NOW - timedelta(minutes=11)).isoformat(),
                                                  "a_purger": True, "garder_facturation": False}}])
    run(cs.cloture(db))
    assert db.params_of("DELETE FROM orgs WHERE id = %s AND settings ? 'a_purger'") == [(70,)]
    assert "comptes-supprimes : espaces vidés :" in caplog.text and ", 1 clos" in caplog.text
    caplog.clear()

    async def rien(db):
        return 0, 0
    monkeypatch.setattr(suppression, "purger_espaces", rien)
    run(cs.cloture(DB(lambda s, p: [{}])))
    assert "comptes-supprimes" not in caplog.text
