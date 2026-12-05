"""Catalogue dans la langue de l'interface : modèles de moniteurs, tableaux prêts, moniteurs de base.

Les textes du catalogue sont écrits en français dans le code (templates*.py, dashboard_catalogue*.py) ;
`catalogue_i18n/<xx>.json` en donne la traduction, clé = texte français exact. Un texte absent d'une
table reste en français. Un moniteur ou un tableau prend la langue de celui qui le crée, une fois pour
toutes : changer de langue ne réécrit pas ce qui existe.
"""
import json
import os
import re
from functools import lru_cache

LANGS = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh", "nl", "sv", "nb", "cs", "hu", "ro", "sk",
         "hr", "sl", "tr", "ja", "ko")
_ALIAS = {"no": "nb", "nn": "nb"}
_DIR = os.path.join(os.path.dirname(__file__), "catalogue_i18n")
_SEP = " : "
_NUM = re.compile(r"\d+(?:[.,]\d+)?")


def norm(lang) -> str | None:
    """Code de langue connu (« en-GB » → en, « no » → nb), None sinon."""
    code = str(lang or "").strip().lower().replace("_", "-").split("-")[0]
    code = _ALIAS.get(code, code)
    return code if code in LANGS else None


def from_request(request, explicit=None) -> str:
    """Langue demandée : paramètre explicite, en-tête `X-Hypha-Lang` de l'interface, cookie `s3_langue` des
    sites S33D, puis Accept-Language."""
    for value in (explicit, request.headers.get("x-hypha-lang") if request is not None else None,
                  request.cookies.get("s3_langue") if request is not None else None):
        if norm(value):
            return norm(value)
    header = request.headers.get("accept-language", "") if request is not None else ""
    for part in header.split(","):
        if norm(part.split(";")[0]):
            return norm(part.split(";")[0])
    return "fr"


@lru_cache(maxsize=None)
def table(lang: str) -> dict:
    if lang == "fr":
        return {}
    try:
        with open(os.path.join(_DIR, f"{lang}.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def tr(lang, text):
    """Texte traduit. Repli : nombres choisis par l'utilisateur (clé « Disque plein dans {n0} h »), puis
    « Préfixe : suite » dont seul le préfixe est connu (la suite, un nom de service, reste telle quelle)."""
    lang = norm(lang) or "fr"
    if lang == "fr" or not isinstance(text, str) or not text:
        return text
    t = table(lang)
    if text in t:
        return t[text]
    nums = _NUM.findall(text)
    if nums:
        parts = _NUM.split(text)
        key = parts[0] + "".join(f"{{n{i}}}{p}" for i, p in enumerate(parts[1:]))
        if key in t:
            out = t[key]
            for i, n in enumerate(nums):
                out = out.replace(f"{{n{i}}}", n)
            return out
    head, sep, tail = text.partition(_SEP)
    if sep and head in t:
        return f"{t[head]}{'：' if lang in ('ja', 'zh') else ': '}{tail}"
    return text


def monitor(definition: dict, lang) -> dict:
    """Nom et message d'une définition de moniteur tirée d'un modèle."""
    out = dict(definition)
    for key in ("name", "message"):
        if key in out:
            out[key] = tr(lang, out[key])
    return out


def template(item: dict, lang) -> dict:
    """Entrée du catalogue des modèles (famille, nom, description, libellés, définition par défaut)."""
    out = {**item, **{k: tr(lang, item.get(k)) for k in ("family", "name", "description") if k in item}}
    out["vars"] = [{**v, "label": tr(lang, v.get("label"))} for v in item.get("vars", [])]
    if isinstance(item.get("definition"), dict):
        out["definition"] = monitor(item["definition"], lang)
    return out


def board_summary(item: dict, lang) -> dict:
    """Entrée de la liste des tableaux prêts."""
    return {**item, **{k: tr(lang, item.get(k)) for k in ("family", "title", "description") if k in item}}


def board(definition: dict, lang) -> dict:
    """Tableau prêt à installer : titre, description, dossier et titres des widgets."""
    out = {**definition, **{k: tr(lang, definition.get(k)) for k in ("title", "description", "folder")
                            if k in definition}}
    if isinstance(definition.get("widgets"), list):
        out["widgets"] = [{**w, "title": tr(lang, w.get("title"))} if isinstance(w, dict) else w
                          for w in definition["widgets"]]
    return out
