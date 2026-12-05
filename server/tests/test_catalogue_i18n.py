"""Catalogue dans les 22 langues : modèles de moniteurs, tableaux prêts, moniteurs de base d'un espace."""
import re
from collections import Counter

import pytest

from hypha import catalogue_i18n as C
from hypha.api import dashboard_catalogue as D
from hypha.monitors import templates as T
from hypha.monitors.defaults import DEFAULT_TEMPLATES, default_monitors

LANGUES = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh",
           "nl", "sv", "nb", "cs", "hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko")
MUST = re.compile(r"\{\{[^{}]*\}\}")
PLACE = re.compile(r"(?<!\{)\{[^{}]*\}(?!\})")
CODE = re.compile(r"`[^`]*`")


def _exemple(var):
    if var["default"] is not None:
        return var["default"]
    return "*" if var["type"] == "scope" else 1


def textes() -> set[str]:
    """Textes français que le serveur sert ou pose : modèles (et moniteurs qu'ils construisent), tableaux."""
    out = set()
    for t in T.TEMPLATES:
        out |= {t.get("family"), t.get("name"), t.get("description")} | {v["label"] for v in t["vars"]}
        m = t["build"]({v["name"]: _exemple(v) for v in t["vars"]})
        out.add(m.get("message"))
        if not any(v["required"] for v in t["vars"]):
            out.add(m.get("name"))
    for b in D.catalogue():
        out |= {b["family"], b["title"], b["description"]}
    for c in D.CATALOGUE:
        out.add(c["dashboard"].get("folder"))
        out |= {w.get("title") for w in c["dashboard"]["widgets"]}
    return {s for s in out if isinstance(s, str) and s.strip()}


def test_langues_alignees():
    assert C.LANGS == LANGUES


@pytest.mark.parametrize("lang", LANGUES[1:])
def test_chaque_texte_a_sa_traduction(lang):
    table = C.table(lang)
    manque = sorted(s for s in textes() if s not in table)
    assert not manque, (lang, len(manque), manque[:5])


@pytest.mark.parametrize("lang", LANGUES[1:])
def test_balises_variables_et_code_gardes(lang):
    for fr, tr in C.table(lang).items():
        assert tr.strip(), (lang, fr)
        for rx in (MUST, PLACE, CODE):
            assert Counter(rx.findall(fr)) == Counter(rx.findall(tr)), (lang, fr, tr)


def test_modele_et_definition_dans_la_langue():
    item = next(t for t in T.catalogue() if t["id"] == "cpu_high")
    en = C.template(item, "en")
    assert en["name"] == C.table("en")["Processeur saturé"] != item["name"]
    assert en["definition"]["message"] == C.table("en")[item["definition"]["message"]]
    assert all(v["label"] == C.table("en")[w["label"]] for v, w in zip(en["vars"], item["vars"]))
    assert C.template(item, "fr") == item


def test_tableau_installe_dans_la_langue():
    src = D.get(D.catalogue()[0]["id"])
    ja = C.board(src, "ja")
    assert ja["title"] == C.table("ja")[src["title"]]
    assert [w["title"] for w in ja["widgets"]] == [C.table("ja")[w["title"]] for w in src["widgets"]]
    assert [w["queries"] for w in ja["widgets"] if "queries" in w] == [w["queries"] for w in src["widgets"] if "queries" in w]


def test_moniteurs_de_base_dans_la_langue():
    fr = default_monitors([])
    de = default_monitors([], "de")
    assert len(de) == len(DEFAULT_TEMPLATES)
    for a, b in zip(fr, de):
        assert b["name"] == C.table("de")[a["name"]] and b["message"] == C.table("de")[a["message"]]
        assert b["query"] == a["query"] and b["thresholds"] == a["thresholds"]


def test_replis(monkeypatch):
    t = {"Disque plein dans {n0} h": "Disk full within {n0} h", "Erreurs HTTP 5xx": "HTTP 5xx errors"}
    monkeypatch.setattr(C, "table", lambda lang: t)
    assert C.tr("en", "Disque plein dans 24 h") == "Disk full within 24 h"
    assert C.tr("en", "Erreurs HTTP 5xx : checkout") == "HTTP 5xx errors: checkout"
    assert C.tr("ja", "Erreurs HTTP 5xx : checkout") == "HTTP 5xx errors：checkout"
    assert C.tr("en", "Texte inconnu 3") == "Texte inconnu 3"
    assert C.tr("fr", "Erreurs HTTP 5xx") == "Erreurs HTTP 5xx"
    assert C.tr("xx", "Erreurs HTTP 5xx") == "Erreurs HTTP 5xx"


class _Req:
    def __init__(self, cookies=None, headers=None):
        self.cookies = cookies or {}
        self.headers = headers or {}


def test_langue_demandee():
    assert C.from_request(_Req(), "ja") == "ja"
    assert C.from_request(_Req({"s3_langue": "de"}), None) == "de"
    assert C.from_request(_Req({"s3_langue": "xx"}, {"accept-language": "nb-NO,en;q=0.8"})) == "nb"
    assert C.from_request(_Req(headers={"accept-language": "no"})) == "nb"
    assert C.from_request(_Req(headers={"accept-language": "en-GB,en;q=0.9"})) == "en"
    assert C.from_request(_Req(headers={"accept-language": "xx"})) == "fr"
    assert C.from_request(None) == "fr"
