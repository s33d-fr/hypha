"""Revue de sécurité du 01/12/2026, B2 : la connexion SSO ne reprend une invitation que si le jeton dit
l'adresse vérifiée (`email_verified` vrai) ; absente ou autre valeur = non vérifiée."""
import pytest
from fausse_base import DB, base_respond, run

from hypha.auth import accounts


def _login(claims: dict):
    def extra(s, params):
        if s.startswith("SELECT id FROM users WHERE sub"):
            return []
        if s.startswith("UPDATE users SET sub"):
            return [{"id": 42}]
        if s.startswith("INSERT INTO users"):
            return [{"id": 43}]
        if "FROM memberships WHERE user_id" in s:
            return [{"org_id": 9, "role": "member"}]
        return None
    db = DB(base_respond(extra))

    async def go():
        async with db.writer() as conn:
            return await accounts.oidc_login(conn, claims, saas=True)
    return run(go()), db.sqls()


@pytest.mark.parametrize("verified, taken", [(None, False), (False, False), ("true", False), (1, False), (True, True)])
def test_invite_needs_verified_email(verified, taken):
    claims = {"sub": "sso-1", "email": "Carol@Example.org"}
    if verified is not None:
        claims["email_verified"] = verified
    (user_id, _org_id), sqls = _login(claims)
    assert any(s.startswith("UPDATE users SET sub") for s in sqls) is taken
    assert user_id == (42 if taken else 43)
