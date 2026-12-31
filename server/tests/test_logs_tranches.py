"""Recherche de journaux en deux temps (hypha.db.fetch_recent) et migration 030."""
import asyncio
import re
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
import test_routes_nodb  # noqa: F401  (remplace psycopg sur un poste qui ne l'a pas)

import psycopg

from hypha.api.logs import cherche_texte
from hypha.db import fetch_recent
from hypha.query import logs_ql


class Conn:
    def __init__(self, coupee=False):
        self.sql, self.coupee, self.ouvertes = [], coupee, 0

    @asynccontextmanager
    async def transaction(self):
        self.ouvertes += 1
        yield self

    async def execute(self, sql, params=None):
        self.sql.append(sql)
        if self.coupee and sql.startswith("SELECT") and "SET LOCAL enable_indexscan = off" not in self.sql:
            raise psycopg.errors.QueryCanceled("canceling statement due to statement timeout")
        return self

    async def fetchall(self):
        return [{"id": 1}]


def test_sans_texte_une_seule_requete():
    c = Conn()
    assert asyncio.run(fetch_recent(c, "SELECT 1", [], False)) == [{"id": 1}]
    assert c.sql == ["SELECT 1"] and c.ouvertes == 0


def test_mot_courant_premier_parcours():
    c = Conn()
    assert asyncio.run(fetch_recent(c, "SELECT 1", [], True)) == [{"id": 1}]
    assert c.sql == ["SET LOCAL statement_timeout = '2s'", "SELECT 1"]


def test_mot_rare_second_parcours_dans_une_autre_transaction():
    c = Conn(coupee=True)
    assert asyncio.run(fetch_recent(c, "SELECT 1", [], True)) == [{"id": 1}]
    assert c.sql[-2:] == ["SET LOCAL enable_indexscan = off", "SELECT 1"] and c.ouvertes == 2


@pytest.mark.parametrize("q,attendu", [("timeout", True), ('"mot entier" service:nginx', True), ("-bruit", True),
                                       ("service:nginx", False), ("", False), ("@http.status_code:502", False)])
def test_cherche_texte(q, attendu):
    assert cherche_texte(logs_ql.compile_query(q)[0]) is attendu


def test_migration_030():
    sql = (Path(__file__).parents[2] / "schema" / "030_logs_tranches.sql").read_text(encoding="utf-8")
    corps = sql[sql.index("FUNCTION hypha.maintain_partitions()"):sql.index("FUNCTION hypha.index_closed_logs()")]
    assert "gin_trgm_ops" not in corps                      # aucune tranche ne naît avec l'index
    assert re.search(r"step = '3h'.*premake = 24", sql) and "VALUES (30)" in sql
