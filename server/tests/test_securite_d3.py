"""Revue de sécurité du 01/12/2026, D3 : la règle `secrets` est active pour tout espace, y compris
antérieur à la migration 006 ; la migration 016 l'active là où personne ne l'a jamais touchée, sans
toucher aux autres règles, et l'inscrit au journal d'audit."""
import re
from pathlib import Path

import fausse_base  # noqa: F401  (environnement des tests sans base)

from hypha.ingest import sensitive as S

MIGRATION = Path(__file__).resolve().parents[2] / "schema" / "016_plafonds_rum_masquage.sql"


def test_seeding_activates_secrets_for_old_orgs_too():
    for new_org in (True, False):
        rows = S.builtin_rows(new_org)
        assert [r[1] for r in rows if r[3]] == ["secrets"], new_org


def test_migration_016_activates_only_untouched_secrets_rules():
    sql = MIGRATION.read_text(encoding="utf-8")
    d3 = sql[sql.index("WITH v AS"):sql.index("INSERT INTO hypha.schema_version")]
    flat = " ".join(d3.split())
    assert "r.builtin = 'secrets' AND NOT r.enabled" in flat
    assert "o.created_at < v.applied_at" in flat and "FROM hypha.schema_version WHERE version = 6" in flat
    assert "r.updated_at = r.created_at" in flat, "jamais modifiée par l'API (mise à jour, réordonnancement)"
    assert "NOT EXISTS (SELECT 1 FROM hypha.audit_log a" in flat, "jamais modifiée selon l'audit"
    assert "INSERT INTO hypha.audit_log" in flat and "FROM fait" in flat, "signalée au journal d'audit"
    code = "\n".join(line.split("--")[0] for line in sql.splitlines())
    assert "phone_fr" not in code, "la règle phone_fr (s33d) n'est pas touchée"
    assert len(re.findall(r"UPDATE hypha\.sensitive_rules", sql)) == 1


def test_migration_016_is_replayable_and_additive():
    sql = MIGRATION.read_text(encoding="utf-8")
    statements = [" ".join(s.split()) for s in sql.split(";") if s.strip() and not s.strip().startswith("--")]
    for s in statements:
        if s.startswith("ALTER TABLE"):
            assert "ADD COLUMN IF NOT EXISTS" in s and "NOT NULL DEFAULT" in s, s
        if s.startswith("CREATE TABLE"):
            assert "IF NOT EXISTS" in s, s
    assert not re.search(r"\b(DROP|RENAME)\b", sql), "rien de retiré ni de renommé : le code déployé continue"
    assert "INSERT INTO hypha.schema_version (version) VALUES (16) ON CONFLICT (version) DO NOTHING" in sql
    assert "\r" not in sql
