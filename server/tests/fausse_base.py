"""Fausse base commune aux tests de la revue de sécurité du 01/12/2026 (lot B) : une connexion qui
répond selon le test et vérifie que chaque requête reçoit autant de paramètres qu'elle a de `%s`.
Aucun réseau, aucune base (règle du parc)."""
import asyncio
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import pytest

import test_routes_nodb  # noqa: F401  (remplace psycopg sur un poste qui ne l'a pas, pose l'environnement)
from conftest import placeholders
from fastapi.testclient import TestClient

from hypha import plans
from hypha.app import create_app
from hypha.config import get_settings
from hypha.runtime import Runtime, set_runtime
from hypha.util import generate_api_key, key_hash

NOW = datetime.now(timezone.utc)
OWNER_KEY = generate_api_key()
MEMBER_KEY = generate_api_key()
INGEST_KEY = generate_api_key()
ROLES = {key_hash(OWNER_KEY): "owner", key_hash(MEMBER_KEY): "member"}
OWNER = {"X-Hypha-App-Key": OWNER_KEY}
MEMBER = {"X-Hypha-App-Key": MEMBER_KEY}


class Cur:
    def __init__(self, rows, log):
        self.rows, self.rowcount, self.log = rows, len(rows), log

    async def fetchall(self):
        return self.rows

    async def fetchone(self):
        return self.rows[0] if self.rows else None

    async def execute(self, sql, params=None):
        return self

    async def executemany(self, sql, params_seq):
        self.log.append((sql, list(params_seq)))
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    @asynccontextmanager
    async def copy(self, sql):
        rows = []

        class Copy:
            async def write_row(self, row):
                rows.append(row)
        yield Copy()
        cols = re.search(r"\((.*)\) FROM STDIN", sql).group(1).split(", ")
        assert all(len(r) == len(cols) for r in rows), sql
        self.log.append(("COPY", sql, rows))


class Conn:
    def __init__(self, db):
        self.db = db

    async def execute(self, sql, params=None):
        n = placeholders(sql)
        assert n == len(params or ()), f"{n} %s pour {len(params or ())} paramètres :\n{sql}\n{params}"
        self.db.log.append(("SQL", sql, params))
        return Cur(self.db.respond(" ".join(sql.split()), params), self.db.log)

    def cursor(self):
        return Cur([], self.db.log)

    @asynccontextmanager
    async def transaction(self):
        yield self


class DB:
    def __init__(self, respond):
        self.respond, self.log, self.state = respond, [], "ok"

    def mark(self, ok):
        self.state = "ok" if ok else "erreur"

    @asynccontextmanager
    async def writer(self, timeout=5.0):
        yield Conn(self)

    reader = writer

    def sqls(self) -> list[str]:
        return [" ".join(e[1].split()) for e in self.log if e[0] == "SQL"]

    def params_of(self, start: str) -> list:
        return [e[2] for e in self.log if e[0] == "SQL" and " ".join(e[1].split()).startswith(start)]

    def copies(self, table: str) -> list:
        return [e[2] for e in self.log if e[0] == "COPY" and f"COPY {table} (" in e[1]]


def base_respond(extra=None):
    """Clés d'application (rôle selon la clé), clé d'ingestion de l'organisation 1, puis `extra`."""
    def respond(s, params):
        if extra is not None:
            rows = extra(s, params)
            if rows is not None:
                return rows
        if "FROM api_keys k" in s:
            return [{"id": 2, "org_id": 1, "kind": "app", "revoked": False, "created_by": 1,
                     "role": ROLES.get(params[0], "owner"), "email": "alice@example.org", "name": "Alice"}]
        if "FROM api_keys WHERE key_hash" in s:
            return [{"id": 1, "org_id": 1, "kind": "ingest", "revoked": False}]
        if s.startswith("INSERT INTO hosts"):
            return [{"id": 10}]
        if s.startswith("INSERT INTO metric_series"):
            return [{"id": 100 + i, "name": n, "tags_hash": h} for i, (n, h) in enumerate(zip(params[2], params[4]))]
        return []
    return respond


@pytest.fixture()
def mk():
    """Fabrique de clients : mk(extra) rend un TestClient sur une fausse base neuve."""
    def make(extra=None):
        get_settings.cache_clear()
        plans._cache.clear()
        db = DB(base_respond(extra))
        set_runtime(Runtime(settings=get_settings(), db=db))
        c = TestClient(create_app(), raise_server_exceptions=True)
        c.db = db
        return c
    yield make
    set_runtime(None)
    get_settings.cache_clear()
    plans._cache.clear()


def run(coro):
    return asyncio.run(coro)
