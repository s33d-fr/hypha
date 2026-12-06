"""Durées dans les unités de la langue, textes reconnus sans forme, erreurs des sondes du serveur, greffons."""
import asyncio
import json
import os

import pytest

from hypha import agent_i18n as A
from hypha import catalogue_i18n as C
from hypha import gabarits_serveur as G

ICI = os.path.dirname(__file__)
AGENT_I18N = os.path.join(ICI, "..", "..", "agent", "internal", "i18n")


def test_durees_communes_avec_l_agent():
    serveur = open(os.path.join(ICI, "..", "hypha", "durees_i18n.json"), encoding="utf-8").read()
    if not os.path.isdir(AGENT_I18N):
        pytest.skip("agent absent de cet arbre")
    assert open(os.path.join(AGENT_I18N, "durees.json"), encoding="utf-8").read() == serveur
    assert sorted(json.loads(serveur)) == sorted(C.LANGS)
    with open(os.path.join(AGENT_I18N, "testdata", "durees_cas.json"), encoding="utf-8") as f:
        for go, lang, attendu in json.load(f):
            assert A.duree(A.go_ns(go), lang) == attendu, (go, lang)


def test_durees_de_go_seulement():
    assert A.go_ns("1h2m3.5s") == 3723_500_000_000 and A.go_ns("350ms") == 350_000_000 and A.go_ns("0s") == 0
    for pas_une_duree in ("5m", "10", "abc", "1.5", "s", "", "web03s", "1h"):
        assert A.go_ns(pas_une_duree) is None, pas_une_duree
    assert A.duree(A.go_ns("14m0s"), "fr") == "14 min" and A.duree(A.go_ns("2.5s"), "de") == "2,5 Sek."
    assert A.duree(A.go_ns("1h30m0s"), "ja") == "1 時間 30 分" and A.duree(A.go_ns("1h30m0s"), "zh") == "1小时30分钟"


@pytest.fixture
def tables(monkeypatch):
    t = {"fr": {"aaaaaaaaaaaa": "{0} échec(s) d'authentification en {1}", "bbbbbbbbbbbb": "arrêté alors que démarrage automatique",
                "cccccccccccc": "{0} (dernier passage {1})", "dddddddddddd": "{0} : {1}",
                "eeeeeeeeeeee": "texte attendu absent de la réponse", "ffffffffffff": "statut {0} (attendu {1})"},
         "en": {"aaaaaaaaaaaa": "{0} authentication failure(s) in {1}", "bbbbbbbbbbbb": "stopped although set to start automatically",
                "cccccccccccc": "{0} (last run {1})", "eeeeeeeeeeee": "expected text missing from the response",
                "ffffffffffff": "status {0} (expected {1})"}}
    monkeypatch.setattr(A, "table", lambda lang: t.get(lang, {}))
    A._catalogue.cache_clear()
    A.reconnaitre.cache_clear()
    yield t
    A._catalogue.cache_clear()
    A.reconnaitre.cache_clear()


def test_rendu_des_durees_et_garde(tables):
    forme = {"k": "aaaaaaaaaaaa", "a": ["3", "10m0s"]}
    assert A.render(forme, "en") == "3 authentication failure(s) in 10 min"
    assert A.render(forme, "fr") == "3 échec(s) d'authentification en 10 min"
    assert A.render(forme, "fr", durees=False) == "3 échec(s) d'authentification en 10m0s"
    assert A.accept(forme, "3 échec(s) d'authentification en 10m0s")     # agent 0.18.0
    assert A.accept(forme, "3 échec(s) d'authentification en 10 min")    # agent qui écrit les durées en français
    assert not A.accept(forme, "3 échec(s) d'authentification en 11 min")


def test_reconnaissance(tables):
    assert A.reconnaitre("3 échec(s) d'authentification en 10m0s") == {"k": "aaaaaaaaaaaa", "a": ["3", "10m0s"]}
    assert A.reconnaitre("sortie d'un outil tiers") is None
    assert A.reconnaitre("x : y") is None                                  # gabarit trop pauvre, jamais pris
    # Liste préférée au gabarit dont une valeur avalerait le séparateur.
    f = A.reconnaitre("a.timer (dernier passage lun) ; b.timer (dernier passage mar)")
    assert f["j"] == " ; " and [x["a"][0] for x in f["a"]] == ["a.timer", "b.timer"]
    f = A.reconnaitre("statut 429 (attendu 200); texte attendu absent de la réponse")
    assert A.render(f, "en") == "status 429 (expected 200); expected text missing from the response"
    f = A.reconnaitre("Serveur DNS : arrêté alors que démarrage automatique")
    assert A.render(f, "en") == "Serveur DNS: stopped although set to start automatically"
    assert A.enrichir({"j": ", ", "a": ["arrêté alors que démarrage automatique", "x"]})["a"][0] == {"k": "bbbbbbbbbbbb"}


def test_composition_par_un_gabarit_pauvre(tables):
    tables["fr"].update({"111111111111": "{0} — {1}", "222222222222": "{0} (décalage {1} s, source {2})",
                         "333333333333": "horloge synchronisée"})
    tables["en"].update({"111111111111": "{0} — {1}", "222222222222": "{0} (offset {1} s, source {2})",
                         "333333333333": "clock synchronised"})
    A._catalogue.cache_clear()
    f = A.reconnaitre("horloge synchronisée (décalage +0.000004 s, source ntp.ubuntu.com (1.2.3.4)) — chronyc")
    assert A.render(f, "en") == "clock synchronised (offset +0.000004 s, source ntp.ubuntu.com (1.2.3.4)) — chronyc"
    assert A.reconnaitre("x — y") is None                  # aucune valeur reconnue : gabarit pauvre écarté
    assert A.reconnaitre("x : y") is None


def test_date_de_l_agent_hors_du_francais(tables):
    tables["fr"]["444444444444"] = "Hôte redémarré le {0}."
    tables["en"]["444444444444"] = "Host restarted on {0}."
    forme = {"k": "444444444444", "a": ["05/12/2026 à 20:00:16 CET"]}
    assert A.render(forme, "en") == "Host restarted on 2026-12-05 20:00:16 CET."
    assert A.render(forme, "fr") == "Hôte redémarré le 05/12/2026 à 20:00:16 CET."
    assert A.accept(forme, "Hôte redémarré le 05/12/2026 à 20:00:16 CET.")
    assert A.render({"k": "444444444444", "a": ["lundi à midi"]}, "en") == "Host restarted on lundi à midi."


def test_pays_des_greffons_reconnus(monkeypatch):
    racine = os.path.join(ICI, "..", "..", "deploy", "greffons_i18n")
    if not os.path.isdir(racine):
        pytest.skip("copie publique : greffons du parc absents")
    monkeypatch.setattr(A, "_DIRS", (A._DIRS[0], racine))
    for f in (A.table, A._catalogue, A.reconnaitre):
        f.cache_clear()
    f = A.reconnaitre("CRITICAL - couverture des états temps réel en baisse : Norvège et Suède : 41 % "
                      "(25000 points servis, plus haut 61763 le 05/12 00h UTC) ; France : 30 min")
    assert f is not None
    ja = A.render(f, "ja")
    assert "ノルウェーとスウェーデン" in ja and "Norvège" not in ja and "フランス" in ja, ja
    monkeypatch.undo()
    for f in (A.table, A._catalogue, A.reconnaitre):
        f.cache_clear()


def test_libelles_des_agents_0_17_reconnus():
    A._catalogue.cache_clear()
    A.reconnaitre.cache_clear()
    f = A.reconnaitre("0 échec(s) d'authentification en 10m0s depuis 0 adresse(s)")
    assert A.render(f, "en") == "0 authentication failure(s) in 10 min, from 0 address(es)"
    f = A.reconnaitre("relevé stats de 00:00:00 (en marche depuis 236h19m50s)")
    assert f is not None and "relevé" not in A.render(f, "de")


def test_garde_d_un_texte_sans_forme(tables):
    asyncio.run(_garde())


async def _garde():
    from test_agent_i18n import _Conn
    A._vus.clear()
    conn = _Conn({})
    n = await A.remember(conn, 7, [("3 échec(s) d'authentification en 10m0s", None, 2), ("inconnu", None, 2)])
    assert n == 1 and json.loads(conn.sql[0][1][2][0]) == {"k": "aaaaaaaaaaaa", "a": ["3", "10m0s"]}


def test_erreurs_des_sondes_du_serveur_dans_les_tables():
    gab = G.extraire()
    assert len(gab) > 60 and "délai dépassé ({0} s)" in gab.values() and "connexion impossible : {0}" in gab.values()
    fr = A.table("fr")
    manque = sorted(t for k, t in gab.items() if fr.get(k) != t)
    assert not manque, (len(manque), manque[:5])    # python -m hypha.gabarits_serveur > g.json ; i18n-agent.py fusionner


def test_greffons_hors_du_depot_public():
    racine = os.path.join(ICI, "..", "..", "deploy", "greffons_i18n")
    if not os.path.isdir(racine):
        pytest.skip("copie publique : greffons du parc absents")
    fr = json.load(open(os.path.join(racine, "fr.json"), encoding="utf-8"))
    for lang in C.LANGS[1:]:
        t = json.load(open(os.path.join(racine, f"{lang}.json"), encoding="utf-8"))
        assert set(t) == set(fr), lang
    assert not os.path.isdir(os.path.join(ICI, "..", "hypha", "greffons_i18n"))   # jamais dans server/ du dépôt


def test_etat_d_agent_rendu(tables):
    st = {"collectors": {"metrics": "ok", "docker": "absent", "auth": "3 échec(s) d'authentification en 1m0s"},
          "errors": ["sortie libre", "3 échec(s) d'authentification en 10m0s"]}
    A.etat_agent(st, "en")
    assert st["collectors"] == {"metrics": "ok", "docker": "absent", "auth": "3 authentication failure(s) in 1 min"}
    assert st["errors"] == ["sortie libre", "3 authentication failure(s) in 10 min"]
    assert A.etat_agent(None, "en") is None
