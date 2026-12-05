"""Textes de l'agent dans la langue de l'interface : messages des contrôles, titres et textes des événements.

L'agent (0.18.0 et après) envoie le français et, à côté, sa forme traduisible (`message_i18n`,
`title_i18n`, `text_i18n`, `error_i18n` d'un résultat de test synthétique) :
  {"k": clé, "a": [formes]}       gabarit `agent_i18n/<xx>.json[clé]`, {0}, {1}… remplacés par les valeurs ;
  {"j": séparateur, "a": [formes]} liste ;
  "texte"                          valeur brute (nom, nombre, sortie d'un outil tiers), jamais traduite.
À la réception, la forme est gardée dans `textes_i18n`, une fois par texte distinct d'un espace (clé : MD5
du français stocké), si elle redonne ce français exact, ou si une de ses clés est inconnue de ce serveur
(agent plus récent). À l'affichage, un texte dont une clé manque dans la langue reste en français entier.
Les tables `agent_i18n/<xx>.json` ne perdent jamais une clé : les hôtes pas encore mis à jour et les lignes
déjà stockées l'envoient encore.
"""
import datetime
import hashlib
import json
import logging
import os
import re
import uuid
from functools import lru_cache

import psycopg

from . import catalogue_i18n
from .db import fetch_all

log = logging.getLogger(__name__)

_DIR = os.path.join(os.path.dirname(__file__), "agent_i18n")
_KEY = re.compile(r"^[0-9a-f]{12}$")
_PLACE = re.compile(r"\{(\d+)\}")
MAX_NODES = 300
MAX_DEPTH = 8
GARDE_CONTROLE = 2
GARDE_EVENEMENT = 400
GARDE_SYNTHETIQUE = 92  # rétention de synthetic_results
_MAX_VUS = 300_000
# Séparateurs d'une liste (forme « j ») selon la typographie de la langue.
_SEPS = {"ja": {" ; ": "；", " : ": "：", ", ": "、"}, "zh": {" ; ": "；", " : ": "：", ", ": "、"},
         "ar": {" ; ": "؛ ", " : ": ": ", ", ": "، "}}
_SEPS_AUTRES = {" ; ": "; ", " : ": ": "}

_vus: dict[tuple, int] = {}  # (espace, h) → jour de la dernière écriture par ce processus
_alerte = {"jour": 0}


@lru_cache(maxsize=None)
def table(lang: str) -> dict:
    try:
        with open(os.path.join(_DIR, f"{lang}.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def digest(text: str) -> uuid.UUID:
    return uuid.UUID(bytes=hashlib.md5(text.encode("utf-8")).digest())


def valid(forme) -> bool:
    """Forme bien faite et bornée (taille, profondeur)."""
    seen = [0]

    def ok(x, depth):
        seen[0] += 1
        if seen[0] > MAX_NODES or depth > MAX_DEPTH:
            return False
        if isinstance(x, str):
            return len(x) <= 4000
        if not isinstance(x, dict) or not isinstance(x.get("a", []), list):
            return False
        if "k" in x:
            if set(x) - {"k", "a"} or not isinstance(x["k"], str) or not _KEY.match(x["k"]):
                return False
        elif "j" in x:
            if set(x) - {"j", "a"} or not isinstance(x["j"], str) or len(x["j"]) > 10:
                return False
        else:
            return False
        return all(ok(y, depth + 1) for y in x.get("a", []))

    return ok(forme, 0)


def render(forme, lang: str) -> str | None:
    """Texte dans la langue ; None si une clé manque dans sa table. La forme doit être valide."""
    if isinstance(forme, str):
        return forme
    args = [render(x, lang) for x in forme.get("a", [])]
    if any(a is None for a in args):
        return None
    if "j" in forme:
        sep = forme["j"]
        if lang != "fr":
            sep = _SEPS.get(lang, _SEPS_AUTRES).get(sep, sep)
        return sep.join(args)
    tpl = table(lang).get(forme["k"])
    if not isinstance(tpl, str):
        return None
    try:
        return _PLACE.sub(lambda m: args[int(m.group(1))], tpl)
    except IndexError:
        return None


def accept(forme, fr: str) -> bool:
    """Forme à garder pour le texte français `fr` : valide, et redonnant `fr` quand ses clés sont connues."""
    if not fr or not valid(forme):
        return False
    out = render(forme, "fr")
    return out is None or out == fr


async def remember(conn, org_id: int, items) -> int:
    """Garde les formes reçues : items = (français stocké, forme, jours de garde). Jamais bloquant : une
    erreur (table absente d'une base pas encore migrée) laisse passer les signaux, en français."""
    today = datetime.date.today()
    rows = {}
    for fr, forme, days in items:
        if forme is None or not isinstance(fr, str) or not accept(forme, fr):
            continue
        h = digest(fr)
        mark = (org_id, h, days)
        if _vus.get(mark) == today.toordinal() or h in rows:
            continue
        rows[h] = (forme, today + datetime.timedelta(days=days), mark)
    if not rows:
        return 0
    hs = list(rows)
    try:
        async with conn.transaction():
            await conn.execute("""
                INSERT INTO textes_i18n (org_id, h, forme, garde)
                SELECT %s, h, f, g FROM unnest(%s::uuid[], %s::jsonb[], %s::date[]) AS t(h, f, g)
                ON CONFLICT (org_id, h) DO UPDATE SET forme = EXCLUDED.forme,
                       garde = GREATEST(textes_i18n.garde, EXCLUDED.garde)
            """, (org_id, hs, [json.dumps(rows[h][0], ensure_ascii=False) for h in hs], [rows[h][1] for h in hs]))
    except psycopg.Error as e:
        if _alerte["jour"] != today.toordinal():
            _alerte["jour"] = today.toordinal()
            log.warning("textes de l'agent : formes traduisibles non gardées (%s)", type(e).__name__)
        return 0
    if len(_vus) > _MAX_VUS:
        _vus.clear()
    for h in hs:
        _vus[rows[h][2]] = today.toordinal()
    return len(hs)


def forms_of(items: list, rows: list[tuple], columns, pairs: dict, days: int) -> list:
    """(français stocké, forme, garde) des éléments reçus dont la ligne a été gardée telle quelle.
    pairs : {champ JSON du texte: champ de sa forme}, ex. {"message": "message_i18n"}. Une ligne dont le
    texte a changé à la réception (masquage, coupe) ne garde pas sa forme : ses valeurs brutes pourraient
    porter ce que le masquage a retiré."""
    out = []
    idx = {k: columns.index(c) for k, c in (("message", "message"), ("title", "title"), ("text", "text"))
           if c in columns}
    by_text: dict[tuple, list] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        for field, ifield in pairs.items():
            forme, fr = item.get(ifield), item.get(field)
            if forme is not None and isinstance(fr, str) and fr:
                by_text.setdefault((field, fr), []).append(forme)
    if not by_text:
        return out
    for row in rows:
        for field in pairs:
            stored = row[idx[field]] if field in idx else None
            for forme in by_text.get((field, stored), [])[:1]:
                out.append((stored, forme, days))
    return out


async def translate(conn, org_id: int, lang, rows: list[dict], fields=("message",)) -> list[dict]:
    """Remplace, dans les lignes lues, les textes de l'agent par leur rendu dans la langue."""
    lang = catalogue_i18n.norm(lang) or "fr"
    if lang == "fr" or not rows:
        return rows
    texts = {r.get(f) for r in rows for f in fields if isinstance(r.get(f), str) and r.get(f)}
    if not texts:
        return rows
    by_h = {digest(t): t for t in texts}
    try:
        async with conn.transaction():
            got = await fetch_all(conn, "SELECT h, forme FROM textes_i18n WHERE org_id = %s AND h = ANY(%s)",
                                  (org_id, list(by_h)))
    except psycopg.Error:
        return rows
    done = {}
    for g in got:
        text = by_h.get(g["h"])
        if text and valid(g["forme"]):
            out = render(g["forme"], lang)
            if out:
                done[text] = out
    for r in rows:
        for f in fields:
            if r.get(f) in done:
                r[f] = done[r[f]]
    return rows


async def purge(db) -> int:
    """Efface les formes échues (worker, une fois par jour)."""
    async with db.writer() as conn:
        cur = await conn.execute("DELETE FROM textes_i18n WHERE garde < current_date")
        return cur.rowcount or 0
