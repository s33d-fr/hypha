"""Textes de l'agent dans les 22 langues : tables, rendu des formes, garde à la réception."""
import asyncio
import re
from collections import Counter

import pytest

from hypha import agent_i18n as A
from hypha import catalogue_i18n as C
from hypha.ingest import body as B

PLACE = re.compile(r"\{\d+\}")
CMD = re.compile(r"hypha-agent(?: [a-z_-]+)+")


def test_tables_completes_et_places_gardees():
    fr = A.table("fr")
    assert fr, "server/hypha/agent_i18n/fr.json absent"
    for lang in C.LANGS[1:]:
        t = A.table(lang)
        manque = sorted(fr[k] for k in fr if k not in t)
        assert not manque, (lang, len(manque), manque[:5])
        for k, tpl in t.items():
            assert k in fr and tpl.strip(), (lang, k)
            assert Counter(PLACE.findall(tpl)) == Counter(PLACE.findall(fr[k])), (lang, fr[k], tpl)
            for c in CMD.findall(fr[k]):
                assert c in tpl, (lang, c, tpl)


@pytest.fixture
def tables(monkeypatch):
    t = {"fr": {"aaaaaaaaaaaa": "{0} : {1} élément(s) ouvert(s)", "bbbbbbbbbbbb": "arrêté",
                "cccccccccccc": "lecture de {0} : {1}"},
         "en": {"aaaaaaaaaaaa": "{0}: {1} open item(s)", "bbbbbbbbbbbb": "stopped",
                "cccccccccccc": "reading {0}: {1}"},
         "ja": {"aaaaaaaaaaaa": "{0}：開いている項目 {1} 件", "bbbbbbbbbbbb": "停止"}}
    monkeypatch.setattr(A, "table", lambda lang: t.get(lang, {}))
    A._catalogue.cache_clear()
    A.reconnaitre.cache_clear()
    yield t
    A._catalogue.cache_clear()
    A.reconnaitre.cache_clear()


FORME = {"k": "aaaaaaaaaaaa", "a": ["box1", {"j": " ; ", "a": [{"k": "bbbbbbbbbbbb"}, "443/tcp"]}]}
FR = "box1 : arrêté ; 443/tcp élément(s) ouvert(s)"


def test_rendu_imbrique_et_listes(tables):
    assert A.render(FORME, "fr") == FR
    assert A.render(FORME, "en") == "box1: stopped; 443/tcp open item(s)"
    assert A.render(FORME, "ja") == "box1：開いている項目 停止；443/tcp 件"
    assert A.render({"k": "cccccccccccc", "a": ["/etc/x", "EOF"]}, "ja") is None   # clé absente : None
    assert A.render("brut", "de") == "brut"


def test_formes_valides_seulement():
    assert A.valid(FORME) and A.valid("x") and A.valid({"j": ", ", "a": []})
    for bad in ({"k": "zz"}, {"k": "aaaaaaaaaaaa", "x": 1}, {"j": "x" * 11, "a": []}, {"a": []}, 3, None,
                {"k": "aaaaaaaaaaaa", "a": "pas une liste"}, "x" * 4001):
        assert not A.valid(bad), bad
    profond = "x"
    for _ in range(12):
        profond = {"j": ",", "a": [profond]}
    assert not A.valid(profond)
    assert not A.valid({"j": ",", "a": ["x"] * (A.MAX_NODES + 1)})


def test_garde_seulement_si_le_francais_est_redonne(tables):
    assert A.accept(FORME, FR)
    assert not A.accept(FORME, FR + " (modifié)")
    assert A.accept({"k": "dddddddddddd", "a": ["x"]}, "texte d'un agent plus récent")   # clé inconnue
    assert not A.accept({"k": "zz"}, "x") and not A.accept(FORME, "")


def test_formes_des_lignes_gardees_telles_quelles(tables):
    items = [{"name": "box.exposure", "status": 1, "message": FR, "message_i18n": FORME},
             {"name": "x", "status": 0, "message": "sans forme"},
             {"name": "masqué", "status": 0, "message": "secret 1234", "message_i18n": {"k": "bbbbbbbbbbbb"}}]
    rows, _ = B.parse_checks(items, B.Window.around(), 1, 2)
    rows[2] = rows[2][:5] + ("secret ****",) + rows[2][6:]        # texte changé à la réception
    got = A.forms_of(items, rows, B.CHECK_COLUMNS, {"message": "message_i18n"}, A.GARDE_CONTROLE)
    assert got == [(FR, FORME, A.GARDE_CONTROLE), ("sans forme", None, A.GARDE_CONTROLE)]   # sans forme : à reconnaître
    ev = [{"title": "arrêté", "title_i18n": {"k": "bbbbbbbbbbbb"}, "text": "t", "ts": None}]
    erows, _ = B.parse_events(ev, B.Window.around(), 1, 2)
    assert A.forms_of(ev, erows, B.EVENT_COLUMNS, {"title": "title_i18n", "text": "text_i18n"}, 400) == \
        [("arrêté", {"k": "bbbbbbbbbbbb"}, 400), ("t", None, 400)]


class _Cur:
    def __init__(self, rows):
        self.rows = rows

    async def fetchall(self):
        return self.rows


class _Tx:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class _Conn:
    def __init__(self, stored):
        self.stored, self.sql = stored, []

    def transaction(self):
        return _Tx()

    async def execute(self, sql, params=None):
        self.sql.append((sql, params))
        if sql.lstrip().startswith("SELECT"):
            return _Cur([{"h": h, "forme": f} for h, f in self.stored.items() if h in params[1]])
        return _Cur([])


def test_lecture_dans_la_langue_et_repli(tables):
    asyncio.run(_lecture())


async def _lecture():
    conn = _Conn({A.digest(FR): FORME})
    rows = [{"message": FR}, {"message": "inconnu"}, {"message": None}]
    await A.translate(conn, 7, "en", rows)
    assert [r["message"] for r in rows] == ["box1: stopped; 443/tcp open item(s)", "inconnu", None]
    assert conn.sql[0][1][0] == 7
    rows = [{"message": FR}]
    await A.translate(conn, 7, "fr", rows)
    assert rows[0]["message"] == FR and len(conn.sql) == 2                # français : rendu aussi (durées)
    await A.translate(conn, 7, "ko", rows)
    assert rows[0]["message"] == FR                                       # clé absente en coréen : français


def test_ecriture_une_fois_par_jour_et_par_texte(tables):
    asyncio.run(_ecriture())


async def _ecriture():
    A._vus.clear()
    conn = _Conn({})
    items = [(FR, FORME, 2), (FR, FORME, 2), ("faux", FORME, 2)]
    assert await A.remember(conn, 7, items) == 1
    assert await A.remember(conn, 7, items) == 0                          # déjà écrit aujourd'hui
    assert len(conn.sql) == 1 and "ON CONFLICT" in conn.sql[0][0]
