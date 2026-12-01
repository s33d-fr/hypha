"""Contrôle d'une traduction de la documentation contre l'anglais (site/pages/en).
    python -I -X utf8 site/verifier-docs.py es
Vérifie : mêmes fichiers, mêmes id, order, kind et updated ; chemin /<langue>/… ; section connue du sommaire de la
langue ; titre, description et lead non vides ; même nombre de blocs de code et de vidéos ; liens internes vers la
langue (jamais /en/…) ; mention « version française » en tête des pages juridiques. Code 1 s'il y a un écart."""
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from build import SECTIONS  # noqa: E402

JURIDIQUES = {"92-terms.md", "93-privacy.md", "94-legal-notice.md"}


def lire(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        return None, raw
    meta = {}
    for line in m.group(1).split("\n"):
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2)


def main(lang):
    en_dir, tr_dir = os.path.join(ICI, "pages", "en"), os.path.join(ICI, "pages", lang)
    if not os.path.isdir(tr_dir):
        print(f"dossier absent : {tr_dir}")
        return 1
    ecarts = []
    for name in sorted(f for f in os.listdir(en_dir) if f.endswith(".md")):
        p = os.path.join(tr_dir, name)
        if not os.path.isfile(p):
            ecarts.append(f"{name} : absent")
            continue
        em, eb = lire(os.path.join(en_dir, name))
        tm, tb = lire(p)
        if tm is None:
            ecarts.append(f"{name} : en-tête absent")
            continue
        for k in ("id", "order", "kind", "updated"):
            if em.get(k, "") != tm.get(k, ""):
                ecarts.append(f"{name} : {k} « {tm.get(k)} » au lieu de « {em.get(k)} »")
        attendu = "/" + lang + em["path"][len("/en"):]
        if tm.get("path") != attendu:
            ecarts.append(f"{name} : path « {tm.get('path')} » au lieu de « {attendu} »")
        if em.get("section") and tm.get("section") not in SECTIONS.get(lang, []):
            ecarts.append(f"{name} : section « {tm.get('section')} » hors sommaire {SECTIONS.get(lang)}")
        for k in ("title", "description"):
            if not tm.get(k):
                ecarts.append(f"{name} : {k} vide")
        if em.get("lead") and not tm.get("lead"):
            ecarts.append(f"{name} : lead vide")
        for motif, nom in ((r"^```", "blocs de code"), (r"^::video\b|\{\{video", "vidéos")):
            a, b = len(re.findall(motif, eb, re.M)), len(re.findall(motif, tb, re.M))
            if a != b:
                ecarts.append(f"{name} : {nom} {b} au lieu de {a}")
        if re.search(r"\]\(/en/", tb):
            ecarts.append(f"{name} : lien interne vers /en/")
        if name in JURIDIQUES and not tb.lstrip().startswith(">"):
            ecarts.append(f"{name} : mention « Seule la version française fait foi » absente en tête (citation > attendue)")
    extra = sorted(set(os.listdir(tr_dir)) - set(os.listdir(en_dir)))
    for name in extra:
        ecarts.append(f"{name} : en trop")
    for e in ecarts:
        print(e)
    print(f"{lang} : {len(ecarts)} écart(s)")
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) > 1 else 2)
