"""Gabarits des erreurs des tests synthétiques lancés par le serveur (`synthetics/`).

Relevés dans le code (f-strings et chaînes des erreurs : `error=`, `raise`, `errors.append`, `["error"] =`,
retours de `describe_failure`), {0}, {1}… à la place des valeurs, clé comme celle de l'agent (12 premiers
chiffres hexadécimaux du SHA-256 du gabarit). Ils vivent dans les tables `agent_i18n/<xx>.json` ; à
l'insertion d'un résultat, `agent_i18n.remember` reconnaît l'erreur d'après eux.

  python -m hypha.gabarits_serveur > gabarits.json     (puis deploy/i18n-agent.py fusionner gabarits.json)
"""
import ast
import hashlib
import itertools
import json
import os
import re
import sys

_DOSSIER = os.path.join(os.path.dirname(__file__), "synthetics")
_LISTES = {"errors", "warnings"}
_RETOURS = {"describe_failure"}
# Valeurs mises dans une erreur depuis une table (verdicts, état d'une clé DKIM).
SUPPLEMENTS = ("présente", "absente", "révoquée (p vide)", "propre", "inconnue", "inconnue (requête refusée par la liste)",
               "listée ({0})", "PBL ({0})")


def cle(tpl: str) -> str:
    return hashlib.sha256(tpl.encode("utf-8")).hexdigest()[:12]


def _morceaux(node) -> list[list]:
    """Variantes d'une expression de texte : listes de morceaux (chaîne littérale ou None pour une valeur)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [[node.value]]
    if isinstance(node, ast.JoinedStr):
        out = []
        for v in node.values:
            out.append(v.value if isinstance(v, ast.Constant) else None)
        return [out]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return [a + b for a, b in itertools.product(_morceaux(node.left), _morceaux(node.right))]
    if isinstance(node, ast.IfExp):
        return _morceaux(node.body) + _morceaux(node.orelse)
    if isinstance(node, ast.BoolOp):
        return [m for v in node.values for m in _morceaux(v)]
    return [[None]]


def _gabarit(morceaux: list) -> str | None:
    out, n, prec = [], 0, False
    for m in morceaux:
        if m is None:
            if prec:
                continue
            out.append("{%d}" % n)
            n, prec = n + 1, True
        else:
            out.append(m)
            prec = prec and not m
    tpl = "".join(out)
    nu = re.sub(r"\{\d+\}", "", tpl)
    if "{" in nu or "}" in nu:
        return None
    return tpl if sum(c.isalpha() for c in nu) >= 3 else None


def _textes(arbre) -> list:
    exprs = []
    for node in ast.walk(arbre):
        if isinstance(node, ast.Call):
            exprs += [k.value for k in node.keywords if k.arg == "error"]
            f = node.func
            if (isinstance(f, ast.Attribute) and f.attr == "append" and isinstance(f.value, ast.Name)
                    and f.value.id in _LISTES and node.args):
                exprs.append(node.args[0])
        elif isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args:
            exprs.append(node.exc.args[0])
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if (isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)
                        and t.slice.value == "error"):
                    exprs.append(node.value)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in _RETOURS:
            exprs += [r.value for r in ast.walk(node) if isinstance(r, ast.Return) and r.value is not None]
    return exprs


def extraire(dossier: str = _DOSSIER) -> dict:
    tpls = set(SUPPLEMENTS)
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith(".py") or nom == "validate.py":
            continue
        with open(os.path.join(dossier, nom), encoding="utf-8") as f:
            arbre = ast.parse(f.read())
        for e in _textes(arbre):
            for m in _morceaux(e):
                tpl = _gabarit(m)
                if tpl:
                    tpls.add(tpl)
    return {cle(t): t for t in sorted(tpls)}


if __name__ == "__main__":
    json.dump(extraire(), sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
    sys.stdout.write("\n")
