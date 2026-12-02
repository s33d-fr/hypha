"""Revue de sécurité du 01/12/2026, D2 : une expression saisie par une organisation (règle de masquage,
assertion synthétique, motif `*` des filtres et des portées) ne peut plus bloquer la boucle asyncio.
Expressions propres par RE2 (temps linéaire), motifs `*` par une recherche linéaire."""
import random
import re
import time

import pytest
from fausse_base import DB, OWNER, base_respond, mk, run  # noqa: F401  (mk : fixture)

from hypha.errors import QueryError
from hypha.ingest import sensitive as S
from hypha.query.logs_match import like_matcher

LONG = "a" * 100_000 + "!"


@pytest.mark.parametrize("pattern", [r"(a|aa)+$", r"(a+)+$", r"(\w*)*x", r"(x+x+)+y", r"(a|a)*b"])
def test_pathological_patterns_run_in_linear_time(pattern):
    rule = S.compile_rule({"id": 7, "name": "propre", "pattern": pattern})
    t0 = time.perf_counter()
    for _ in range(5):
        rule.apply(LONG)
    assert time.perf_counter() - t0 < 1.0, "100 000 caractères × 5 : linéaire"


@pytest.mark.parametrize("pattern", [r"(.)\1", r"(?<=x)y", r"(?=x)y", r"(?!x)y", r"(?<!x)y"])
def test_backtracking_only_syntax_is_refused(pattern):
    with pytest.raises(QueryError) as e:
        S.compile_pattern(pattern)
    assert "RE2" in str(e.value)


def test_refused_at_registration_with_a_clear_400(mk):
    c = mk()
    r = c.post("/api/v1/logs/sensitive", headers=OWNER, json={"name": "x", "pattern": r"(?<=mdp=)\S+"})
    assert r.status_code == 400 and r.json()["error"] == "invalid_pattern"
    assert "RE2" in r.json()["detail"]
    assert not any(s.startswith("INSERT INTO sensitive_rules") for s in c.db.sqls())


def test_stored_rule_refused_by_re2_is_ignored_with_an_event():
    stored = [{"id": 31, "name": "ancienne", "builtin": None, "pattern": r"(?<=mdp=)\S+", "replacement": "[x]",
               "scope_query": "", "targets": ["message"]},
              {"id": 32, "name": "matricule", "builtin": None, "pattern": r"MAT-\d{6}", "replacement": "[m]",
               "scope_query": "", "targets": ["message"]}]
    db = DB(base_respond(lambda s, p: stored if s.startswith("SELECT id, name, builtin, pattern") else None))
    bad: set = set()

    async def go():
        async with db.writer() as conn:
            return await S.load_rules(conn, 1, bad)
    rules = run(go())
    assert [r.id for r in rules] == [32] and bad == {31}
    events = db.params_of("INSERT INTO events")
    assert len(events) == 1 and events[0][0] == 1 and events[0][1] == "sensitive_rule_ignored"
    assert "ancienne" in events[0][2]
    run(go())
    assert len(db.params_of("INSERT INTO events")) == 1, "signalée une fois par processus"


def test_without_re2_custom_patterns_never_fall_back_to_re(monkeypatch):
    monkeypatch.setattr(S, "_re2", None)
    with pytest.raises(QueryError, match="RE2"):
        S.compile_pattern(r"MAT-\d{6}")


def _regex_like(parts, anchored):
    rx = re.compile(".*".join(re.escape(p) for p in parts), re.S)
    return (lambda s: rx.fullmatch(s) is not None) if anchored else (lambda s: rx.search(s) is not None)


def test_like_matcher_is_linear_and_same_as_before():
    rnd = random.Random(20261201)
    for _ in range(3000):
        parts = ["".join(rnd.choice("ab") for _ in range(rnd.randint(0, 2))) for _ in range(rnd.randint(1, 4))]
        text = "".join(rnd.choice("ab\n") for _ in range(rnd.randint(0, 8)))
        for anchored in (False, True):
            assert like_matcher(parts, anchored)(text) == _regex_like(parts, anchored)(text), (parts, text, anchored)
    many = ["a"] * 40 + ["b"]                      # *a*a*…*a*b : l'expression revenait en arrière à chaque étoile
    t0 = time.perf_counter()
    assert like_matcher(many, False)("a" * 50_000) is False
    assert like_matcher(many, True)("a" * 50_000) is False
    assert time.perf_counter() - t0 < 0.5
