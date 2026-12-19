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
déjà stockées l'envoient encore. Les tests synthétiques lancés par le serveur y ont aussi leurs gabarits (`T`).

Un texte reçu sans forme (agent d'avant la 0.18.0, ligne stockée avant elle) ou une valeur brute (sortie
d'un greffon) est reconnu d'après les gabarits français (`reconnaitre`) : la forme n'est gardée que si elle
redonne le texte exact. Les gabarits des greffons propres au parc vivent hors du dépôt public
(`greffons_i18n/<xx>.json`, posé au déploiement). Une valeur brute au format des durées de Go (« 14m0s »)
se rend dans les unités de la langue (`durees_i18n.json`, tiré du CLDR).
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

_ICI = os.path.dirname(__file__)
_DIRS = (os.path.join(_ICI, "agent_i18n"),
         os.environ.get("HYPHA_GREFFONS_I18N") or os.path.join(_ICI, "greffons_i18n"))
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


def _lire(chemin: str) -> dict:
    try:
        with open(chemin, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=None)
def table(lang: str) -> dict:
    out = {}
    for d in reversed(_DIRS):
        out.update(_lire(os.path.join(d, f"{lang}.json")))
    return out


# ── Durées ──────────────────────────────────────────────────────────────────────────────────────────
_GO_DUREE = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(\d+(?:\.\d+)?)(s|ms|µs|us|ns)")
_UNITE_NS = {"s": 10**9, "ms": 10**6, "µs": 10**3, "us": 10**3, "ns": 1}
_H, _M, _S, _MS = 3600 * 10**9, 60 * 10**9, 10**9, 10**6


@lru_cache(maxsize=1)
def _durees() -> dict:
    return _lire(os.path.join(_ICI, "durees_i18n.json"))


def go_ns(s: str) -> int | None:
    """Nanosecondes d'une durée écrite par Go (time.Duration.String : « 1h2m3.5s », « 350ms »), sinon None."""
    m = _GO_DUREE.fullmatch(s)
    if not m:
        return None
    h, mi, v, u = m.groups()
    ent, _, frac = v.partition(".")
    unit = _UNITE_NS[u]
    ns = int(ent) * unit + (int(frac[:9].ljust(9, "0")) * unit // 10**9 if frac else 0)
    return ns + int(h or 0) * _H + int(mi or 0) * _M


def _decimal(n: int, scale: int, dec: str) -> str:
    ent, reste = divmod(n, scale)
    if not reste:
        return str(ent)
    return f"{ent}{dec}{str(reste).rjust(len(str(scale)) - 1, '0').rstrip('0')}"


def duree(ns: int, lang: str) -> str:
    """Durée dans les unités de la langue : heures et minutes, minutes et secondes, secondes au dixième,
    millisecondes. Même règle que l'agent (agent/internal/i18n, cas communs dans testdata)."""
    t = _durees().get(lang) or _durees()["fr"]
    u, dec = t["u"], t["dec"]
    if ns >= _H:
        h, reste = divmod(ns, _H)
        m = (reste + _M // 2) // _M
        if m == 60:
            h, m = h + 1, 0
        parts = [(u["h"], str(h))] + ([(u["min"], str(m))] if m else [])
    elif ns >= _M:
        m, reste = divmod(ns, _M)
        s = (reste + _S // 2) // _S
        if s == 60:
            m, s = m + 1, 0
        parts = [(u["h"], "1")] if m == 60 else [(u["min"], str(m))] + ([(u["s"], str(s))] if s else [])
    elif ns >= _S:
        d = (ns + _S // 20) // (_S // 10)
        parts = [(u["min"], "1")] if d >= 600 else [(u["s"], _decimal(d, 10, dec))]
    elif ns >= _MS:
        d = (ns + _MS // 20) // (_MS // 10)
        parts = [(u["s"], "1")] if d >= 10000 else [(u["ms"], _decimal(d, 10, dec))]
    elif ns > 0:
        parts = [(u["ms"], _decimal((ns + 500) // 1000, 1000, dec))]
    else:
        parts = [(u["s"], "0")]
    return t["sep"].join(p.replace("{0}", v) for p, v in parts)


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


_DATE_FR = re.compile(r"(\d\d)/(\d\d)/(\d{4}) à (\d\d:\d\d(?::\d\d)?)( [A-Z]{2,5}| [+-]\d\d(?::?\d\d)?)?")


def render(forme, lang: str, durees: bool = True) -> str | None:
    """Texte dans la langue ; None si une clé manque dans sa table. La forme doit être valide. Une valeur
    brute au format des durées de Go se rend dans les unités de la langue, une date de l'agent en forme
    ISO hors du français (sauf durees=False)."""
    if isinstance(forme, str):
        if durees and forme[-1:] == "s":
            ns = go_ns(forme)
            if ns is not None:
                return duree(ns, lang)
        if durees and lang != "fr" and " à " in forme:
            m = _DATE_FR.fullmatch(forme)
            if m:  # date écrite par l'agent (« 05/12/2026 à 20:00:16 CET ») : forme ISO hors du français
                return f"{m[3]}-{m[2]}-{m[1]} {m[4]}{m[5] or ''}"
        return forme
    args = [render(x, lang, durees) for x in forme.get("a", [])]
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
    out = render(forme, "fr", durees=False)
    return out is None or out == fr or render(forme, "fr") == fr


# ── Reconnaissance des textes sans forme ────────────────────────────────────────────────────────────
MIN_LETTRES = 6       # un gabarit plus pauvre (« {0} : {1} ») avalerait n'importe quelle sortie
MAX_RECONNU = 2000
_PROFONDEUR = 4


class _Gabarit:
    __slots__ = ("key", "rx", "lit", "n", "tete", "long")

    def __init__(self, key, rx, lit, n, tete, long):
        self.key, self.rx, self.lit, self.n, self.tete, self.long = key, rx, lit, n, tete, long


@lru_cache(maxsize=1)
def _catalogue():
    """Gabarits français reconnaissables, rangés par leurs trois premiers caractères ; ceux qui
    commencent par une place, à part, avec leur plus long morceau de texte. Les gabarits pauvres en
    lettres (« {0} — {1} ») à part : retenus seulement quand une de leurs valeurs suit un gabarit."""
    par_tete, autres, pauvres = {}, [], []
    for key, tpl in table("fr").items():
        if not isinstance(tpl, str) or not _KEY.match(key):
            continue
        lits = _PLACE.split(tpl)[::2]
        places = [int(x) for x in _PLACE.findall(tpl)]
        if places != list(range(len(places))) or any(not x for x in lits[1:-1]):
            continue  # places dans le désordre ou collées : découpe ambiguë
        rx = re.compile("(.*?)".join(re.escape(x) for x in lits), re.S)
        g = _Gabarit(key, rx, sum(map(len, lits)), len(places), lits[0], max(lits, key=len))
        if sum(c.isalpha() for c in "".join(lits)) < MIN_LETTRES:
            if places and len(g.long.strip()) >= 1:
                pauvres.append(g)
        elif len(lits[0]) >= 3:
            par_tete.setdefault(lits[0][:3], []).append(g)
        else:
            autres.append(g)
    return par_tete, autres, pauvres


def _reconnu(text: str, depth: int):
    if depth > _PROFONDEUR or not text or len(text) > MAX_RECONNU:
        return text
    par_tete, autres, pauvres = _catalogue()
    best = None
    for g in par_tete.get(text[:3], ()):
        if text.startswith(g.tete):
            m = g.rx.fullmatch(text)
            if m and (best is None or (g.lit, -g.n) > (best[0].lit, -best[0].n)):
                best = (g, m)
    for g in autres:
        if g.long in text and text.startswith(g.tete):
            m = g.rx.fullmatch(text)
            if m and (best is None or (g.lit, -g.n) > (best[0].lit, -best[0].n)):
                best = (g, m)
    # Liste (Join de l'agent, « ; ».join des sondes du serveur) : préférée à un gabarit dont une valeur
    # avalerait le séparateur (« {0} (dernier passage {1}) » sur deux éléments).
    # « nom : message » (titre d'événement) seulement faute de mieux : « : » est partout dans les erreurs.
    for sep in (" ; ", "; ", "\n", " : "):
        if sep in text and (best is None or sep != " : " and any(sep in x for x in best[1].groups())):
            parts = [_reconnu(x, depth + 1) for x in text.split(sep)]
            if best is None and any(isinstance(x, dict) for x in parts) or all(isinstance(x, dict) for x in parts):
                return {"j": sep, "a": parts}
    if best is None:
        # Composition de l'agent (« horloge synchronisée (décalage …) — w32tm ») : le plus riche des
        # gabarits pauvres dont une valeur au moins suit elle-même un gabarit.
        choix = None
        for g in pauvres:
            if g.long in text and text.startswith(g.tete):
                m = g.rx.fullmatch(text)
                if m and (choix is None or g.lit > choix[0].lit):
                    args = [_reconnu(x, depth + 1) for x in m.groups()]
                    if any(isinstance(x, dict) for x in args):
                        choix = (g, args)
        return text if choix is None else {"k": choix[0].key, "a": choix[1]}
    g, m = best
    if not g.n:
        return {"k": g.key}
    return {"k": g.key, "a": [_reconnu(x, depth + 1) for x in m.groups()]}


@lru_cache(maxsize=50_000)
def reconnaitre(text: str):
    """Forme d'un texte sans forme, d'après les gabarits français ; None s'il n'en suit aucun."""
    f = _reconnu(text, 0)
    if not isinstance(f, dict) or not valid(f) or render(f, "fr", durees=False) != text:
        return None
    return f


def enrichir(forme):
    """Valeurs brutes d'une forme (sortie d'un greffon, texte d'un agent ancien) reconnues quand elles
    suivent un gabarit."""
    if isinstance(forme, str):
        return reconnaitre(forme) or forme
    if not isinstance(forme, dict) or not forme.get("a"):
        return forme
    return {**forme, "a": [enrichir(x) for x in forme["a"]]}


async def remember(conn, org_id: int, items) -> int:
    """Garde les formes reçues : items = (français stocké, forme, jours de garde). Jamais bloquant : une
    erreur (table absente d'une base pas encore migrée) laisse passer les signaux, en français."""
    today = datetime.date.today()
    rows = {}
    for fr, forme, days in items:
        if not isinstance(fr, str) or not fr:
            continue
        h = digest(fr)
        mark = (org_id, h, days)
        if _vus.get(mark) == today.toordinal() or h in rows:
            continue
        forme = reconnaitre(fr) if forme is None else enrichir(forme) if valid(forme) else forme
        if forme is None or not accept(forme, fr):
            continue
        rows[h] = (forme, today + datetime.timedelta(days=days), mark)
    if not rows:
        return 0
    hs = sorted(rows)          # même ordre partout : deux nœuds ne se bloquent pas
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
    """(français stocké, forme, garde) des éléments reçus dont la ligne a été gardée telle quelle ; forme
    None pour un texte reçu sans forme (agent ancien), que `remember` tente de reconnaître.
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
            if isinstance(fr, str) and fr:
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
    """Remplace, dans les lignes lues, les textes de l'agent par leur rendu dans la langue (en français
    aussi : les durées des lignes anciennes, « 14m0s », y prennent leurs unités)."""
    lang = catalogue_i18n.norm(lang) or "fr"
    if not rows:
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


# ── État de l'agent (Flotte, page de l'hôte) ───────────────────────────────────────────────────────
_CODES_ETAT = {"ok", "disabled", "absent"}   # codes, traduits par l'interface (fleet.coll.*)


def texte(v, lang: str):
    """Phrase française de l'agent envoyée sans forme (état d'un collecteur, erreur récente, échec de mise
    à jour), rendue dans la langue quand elle suit un gabarit ; telle quelle sinon."""
    if not isinstance(v, str) or not v or v in _CODES_ETAT:
        return v
    f = reconnaitre(v)
    return (render(f, lang) or v) if f is not None else v


def etat_agent(st, lang):
    """Rend sur place `collectors` et `errors` d'un état d'agent (agents.status)."""
    lang = catalogue_i18n.norm(lang) or "fr"
    if isinstance(st, dict):
        if isinstance(st.get("collectors"), dict):
            st["collectors"] = {k: texte(v, lang) for k, v in st["collectors"].items()}
        if isinstance(st.get("errors"), list):
            st["errors"] = [texte(x, lang) for x in st["errors"]]
    return st
