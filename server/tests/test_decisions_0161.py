"""Décisions du 02/12/2026 sur la revue de sécurité (serveur 0.16.1) : bandeau des plafonds
quotidiens sur la page Formule ; adhésions d'une invitation reprises par un compte existant à sa connexion
SSO vérifiée ; cookie d'état OIDC préfixé __Host- en HTTPS."""
from types import SimpleNamespace

import pytest
from fausse_base import DB, base_respond, run

from hypha import plans
from hypha.api import billing
from hypha.auth import accounts
from hypha.auth import routes as auth_routes


def _now(rows=0, series=0) -> dict:
    return {"ingest_bytes_today": 0, "explanations_month": 0, "refused_log_lines_today": 0,
            "refused_spans_today": 0, "refused_rows_today": rows, "refused_series_today": series}


def test_daily_caps_banner_on_the_plan_page():
    plan = plans.from_row(1, {"plan": "decouverte"})
    alerts = billing._alerts(plan, _now(rows=12, series=3), [])
    assert {"quota": "daily_caps", "refused_rows": 12, "refused_series": 3} in alerts
    assert not [a for a in billing._alerts(plan, _now(), []) if a["quota"] == "daily_caps"]


def _login_existing(claims: dict, reserved: bool = True):
    def extra(s, params):
        if s.startswith("SELECT id FROM users WHERE sub"):
            if params and str(params[0]).startswith("invite:"):
                return [{"id": 50}] if reserved else []
            return [{"id": 7}]
        if "INSERT INTO memberships" in s:
            return [{"org_id": 9}]
        if "FROM memberships WHERE user_id" in s:
            return [{"org_id": 9, "role": "member"}]
        return None
    db = DB(base_respond(extra))

    async def go():
        async with db.writer() as conn:
            return await accounts.oidc_login(conn, claims, saas=True)
    return run(go()), db.sqls()


def test_existing_account_takes_its_invitations_with_a_verified_email():
    (user_id, _org), sqls = _login_existing({"sub": "sso-1", "email": "Dan@Example.org", "email_verified": True})
    assert user_id == 7
    moved = [s for s in sqls if "INSERT INTO memberships" in s]
    assert moved and "ON CONFLICT (org_id, user_id) DO NOTHING" in moved[0], "un rôle déjà tenu ne change pas"
    assert any(s.startswith("DELETE FROM memberships WHERE user_id") for s in sqls)


@pytest.mark.parametrize("verified", [None, False, "true"])
def test_unverified_email_takes_nothing(verified):
    claims = {"sub": "sso-1", "email": "dan@example.org"}
    if verified is not None:
        claims["email_verified"] = verified
    _, sqls = _login_existing(claims)
    assert not [s for s in sqls if "INSERT INTO memberships" in s]


def test_no_reserved_account_nothing_to_take():
    _, sqls = _login_existing({"sub": "sso-1", "email": "dan@example.org", "email_verified": True}, reserved=False)
    assert not [s for s in sqls if "INSERT INTO memberships" in s]


@pytest.mark.parametrize("secure, name", [(True, "__Host-hypha_oidc"), (False, "hypha_oidc")])
def test_oidc_state_cookie_is_host_prefixed_over_https(monkeypatch, secure, name):
    monkeypatch.setattr(auth_routes, "rt", lambda: SimpleNamespace(settings=SimpleNamespace(cookie_secure=secure)))
    assert auth_routes._state_cookie() == name
