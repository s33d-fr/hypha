"""Revue de sécurité du 01/12/2026, C4 : l'adresse du client (journal d'audit, limite des liens publics)
est celle qu'uvicorn établit avec les proxies de confiance, jamais le premier élément de
X-Forwarded-For écrit par le client."""
from types import SimpleNamespace

from fausse_base import DB, base_respond, run

from hypha import audit
from hypha.api import public_dashboards as PD


def _request(xff: str, peer: str):
    return SimpleNamespace(headers={"x-forwarded-for": xff, "user-agent": "essai"}, client=SimpleNamespace(host=peer))


def test_client_address_ignores_raw_forwarded_for():
    req = _request("6.6.6.6, 198.51.100.9", "203.0.113.7")
    assert PD._client(req) == "203.0.113.7"
    db = DB(base_respond())

    async def go():
        async with db.writer() as conn:
            await audit.record(conn, org_id=1, principal=None, action="approve", object_type="action", object_id=1,
                               request=req)
    run(go())
    params = db.params_of("INSERT INTO hypha.audit_log")
    assert params and params[0][8] == "203.0.113.7", "IP de la connexion corrigée par uvicorn"
    # Limite des liens publics : une adresse inventée dans l'en-tête ne crée pas un nouveau seau.
    assert {PD._client(_request(f"198.51.100.{i}", "203.0.113.7")) for i in range(5)} == {"203.0.113.7"}
