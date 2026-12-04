"""Liens internes de la documentation publique générée (ui/) : chaque page visée existe, chaque ancre aussi.
    python -I -X utf8 site/verifier-liens.py
Code 1 s'il y a un lien mort."""
import os
import re
import sys

UI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui")
LANGS = ("en", "es", "de", "it", "pt", "pl", "el", "ar", "zh", "nl", "sv", "nb", "cs", "hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko")

pages = {}
for racine, _, fichiers in os.walk(UI):
    if "index.html" not in fichiers:
        continue
    chemin = "/" + os.path.relpath(racine, UI).replace(os.sep, "/").strip("./") + "/"
    if chemin == "//":
        continue
    pages[chemin] = open(os.path.join(racine, "index.html"), encoding="utf-8").read()
ids = {p: set(re.findall(r'id="([^"]+)"', s)) for p, s in pages.items()}

morts = {}
for p, s in pages.items():
    tete = p.split("/")[1]
    if not (p.startswith("/docs/") or tete in LANGS or tete in ("tarifs", "faq", "cgv", "confidentialite", "mentions-legales")):
        continue
    lang = tete if tete in LANGS else "fr"
    for cible, ancre in re.findall(r'href="(/[^"#?]*)(?:#([^"]*))?"', s):
        if cible.startswith(("/assets/", "/media/", "/install/")) or cible in ("/", "/en/") or not cible.endswith("/"):
            continue
        if cible not in pages:
            morts.setdefault(lang, []).append(f"{p} -> {cible}")
        elif ancre and ancre not in ids[cible]:
            morts.setdefault(lang, []).append(f"{p} -> {cible}#{ancre}")

total = 0
print("pages :", len(pages))
for lang in ("fr",) + LANGS:
    m = morts.get(lang, [])
    total += len(m)
    print(lang, "liens morts :", len(m), m[:4])
sys.exit(1 if total else 0)
