"""Revue de sécurité du 01/12/2026, B1 : une clé « provider » ne reprend une invitation `invite:<email>`
que si chaque espace qui l'a invitée est géré par ce fournisseur ; sinon un compte neuf. Comptes S33D
supprimés (04/12/2026) : et seulement si le fournisseur dit l'adresse vérifiée."""
import fausse_base  # noqa: F401  (environnement des tests sans base)
import test_provider as TP
from fastapi.testclient import TestClient

from hypha.app import create_app
from hypha.config import get_settings
from hypha.runtime import Runtime, set_runtime


def test_provider_takes_only_invites_of_managed_orgs():
    get_settings.cache_clear()
    db = TP.DB()
    set_runtime(Runtime(settings=get_settings(), db=db))
    try:
        c = TestClient(create_app(), raise_server_exceptions=True)
        r = c.post("/api/v1/provider/tenants", headers=TP.PROV,
                   json={"sub": "bob-sso", "email": "Bob@Example.org", "name": "Bob", "email_verified": True})
        assert r.status_code == 200, r.text
        logged = [(" ".join(e[1].split()), e[2]) for e in db.log if e[0] == "SQL"]
        take = [(s, p) for s, p in logged if s.startswith("UPDATE users u SET sub = %s")]
        assert len(take) == 1
        sql, params = take[0]
        assert "o.managed_by IS DISTINCT FROM %s" in sql and "EXISTS (SELECT 1 FROM memberships" in sql
        assert params == ("bob-sso", "invite:bob@example.org", 1), "espace fournisseur de la clé"
        assert not any(s.startswith("UPDATE users SET sub = %s WHERE sub = %s") for s, _ in logged), \
            "plus de reprise sans condition"
        # Invitation d'un espace non géré (la fausse base ne rend rien) : un compte neuf porte le sujet.
        inserted = [p for s, p in logged if s.startswith("INSERT INTO users")]
        assert inserted and inserted[0][0] == "bob-sso"
    finally:
        set_runtime(None)


def test_provider_never_takes_an_invite_with_an_unverified_address():
    get_settings.cache_clear()
    db = TP.DB()
    set_runtime(Runtime(settings=get_settings(), db=db))
    try:
        c = TestClient(create_app(), raise_server_exceptions=True)
        for corps in ({"sub": "eve-sso", "email": "bob@example.org", "name": "Eve"},
                      {"sub": "eve-sso", "email": "bob@example.org", "name": "Eve", "email_verified": False}):
            db.log.clear()
            r = c.post("/api/v1/provider/tenants", headers=TP.PROV, json=corps)
            assert r.status_code == 200, r.text
            logged = [(" ".join(e[1].split()), e[2]) for e in db.log if e[0] == "SQL"]
            assert not any(s.startswith("UPDATE users u SET sub = %s") for s, _ in logged),                 "adresse non vérifiée : aucune invitation reprise"
            inserted = [p for s, p in logged if s.startswith("INSERT INTO users")]
            assert inserted and inserted[0][0] == "eve-sso"
    finally:
        set_runtime(None)
