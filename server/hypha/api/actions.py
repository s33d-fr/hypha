"""Actions à distance, côté interface (contrat § 28) : proposer (member), approuver ou rejeter (admin),
suivre. Le canal de l'agent (`/agent/control`, `/agent/actions/{id}/result`) est servi ailleurs.

Revue de sécurité A3 : approuver et rejeter demandent une session interactive (jamais une clé
d'application) ; l'organisation peut exiger qu'une autre personne que l'auteur approuve
(`orgs.settings.actions_four_eyes`, coupé par défaut pour garder la réparation d'un clic d'un
administrateur seul). A2 : l'approbation signe l'action (actions/signing.py)."""
from fastapi import APIRouter, Body, Depends, Query, Request

from .. import audit
from ..actions import propose as P
from ..actions import signing
from ..actions.service import host_agent
from ..auth.principal import Principal, admin_session, member, viewer
from ..db import fetch_all, fetch_one
from ..errors import ApiError, bad_request, forbidden, not_found
from ..runtime import rt
from ..util import jdump
from .common import ok

router = APIRouter()

STATUSES = ("pending_approval", "approved", "sent", "running", "succeeded", "failed", "rejected", "expired",
            "refused_by_agent")
FIELDS = """a.id, a.host_id, h.hostname, a.agent_id, a.kind, a.params, a.reason, a.origin, a.status, a.proposed_by,
            pu.email AS proposed_by_email, a.proposed_by_ai, a.approved_by, au.email AS approved_by_email,
            a.approved_at, a.sent_at, a.finished_at, a.exit_code, a.output, a.expires_at, a.created_at,
            a.signing_key_id, a.grant_id"""
FROM = """FROM agent_actions a LEFT JOIN hosts h ON h.id = a.host_id AND h.org_id = a.org_id
          LEFT JOIN users pu ON pu.id = a.proposed_by LEFT JOIN users au ON au.id = a.approved_by"""


async def _load(conn, org_id: int, action_id: int) -> dict:
    row = await fetch_one(conn, f"SELECT {FIELDS} {FROM} WHERE a.org_id = %s AND a.id = %s", (org_id, action_id))
    if row is None:
        raise not_found("action introuvable")
    return row


def _origin(value) -> dict:
    if value is None:
        return {}
    if not isinstance(value, dict) or len(value) > 10:
        raise bad_request("origin doit être un objet ({\"monitor_id\",\"group\"} ou {\"explain\":true})")
    out = {}
    for k, v in value.items():
        if k not in ("monitor_id", "group", "explain", "incident_id", "kind"):
            raise bad_request(f"origin : clé inconnue {k}")
        if isinstance(v, str) and len(v) > 1000:
            raise bad_request("origin : valeur trop longue")
        out[k] = v
    return out


@router.post("/actions")
async def propose_action(request: Request, data: dict = Body(...), p: Principal = Depends(member)):
    host_id = data.get("host_id")
    if isinstance(host_id, bool) or not isinstance(host_id, int):
        raise bad_request("host_id (entier) est obligatoire")
    reason = data.get("reason") or ""
    if not isinstance(reason, str) or len(reason) > 2000:
        raise bad_request("reason : chaîne de 2 000 caractères au plus")
    origin = _origin(data.get("origin"))
    if origin.get("explain") and data.get("kind") in P.AI_REFUSED_KINDS:
        raise bad_request("geste refusé depuis une explication de l'IA : proposez-le à la main", "ai_refused")
    async with rt().db.writer() as conn:
        host = await host_agent(conn, p.org_id, host_id=host_id)
        if host is None:
            raise not_found("hôte introuvable")
        try:
            params = P.validate_params(data.get("kind"), data.get("params"), host["os"])
        except ValueError as e:
            raise bad_request(str(e), "invalid_action")
        if host["agent_id"] is None or host.get("kind") != "agent":
            raise ApiError(409, "capability_missing", "cet hôte n'a pas d'agent qui exécute des actions")
        capable, why = P.capable(host["capabilities"], data["kind"], params)
        if not capable:
            raise ApiError(409, "capability_missing", why)
        row = await fetch_one(conn, """
            INSERT INTO agent_actions (org_id, host_id, agent_id, kind, params, reason, origin, proposed_by, proposed_by_ai)
            VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s::jsonb, %s, %s) RETURNING id
        """, (p.org_id, host_id, host["agent_id"], data["kind"], jdump(params), reason, jdump(origin), p.user_id,
              bool(origin.get("explain"))))
        action = await _load(conn, p.org_id, row["id"])
        await audit.record(conn, org_id=p.org_id, principal=p, action="propose", object_type="action",
                           object_id=row["id"],
                           summary=f"{P.label(data['kind'], params, host['hostname'], 'fr')} : proposé",
                           after={"kind": data["kind"], "params": params, "host_id": host_id, "reason": reason,
                                  "origin": origin}, request=request)
    return ok(action, 201)


async def four_eyes(conn, org_id: int) -> bool:
    org = await fetch_one(conn, "SELECT settings FROM orgs WHERE id = %s", (org_id,))
    return bool(((org or {}).get("settings") or {}).get("actions_four_eyes"))


@router.post("/actions/{action_id}/approve")
async def approve_action(action_id: int, request: Request, p: Principal = Depends(admin_session)):
    async with rt().db.writer() as conn:
        current = await _load(conn, p.org_id, action_id)
        if current["status"] != "pending_approval":
            raise ApiError(409, "not_pending", f"action à l'état {current['status']} : rien à approuver")
        if current["proposed_by"] is not None and current["proposed_by"] == p.user_id and await four_eyes(conn, p.org_id):
            raise ApiError(403, "four_eyes_required",
                           "l'organisation exige qu'une autre personne que l'auteur approuve ce geste")
        row = await fetch_one(conn, """
            UPDATE agent_actions SET status = 'approved', approved_by = %s, approved_at = now(),
                   expires_at = now() + interval '10 minutes'
             WHERE org_id = %s AND id = %s AND status = 'pending_approval' AND expires_at > now()
            RETURNING id, agent_id, host_id, kind, params, expires_at, approved_at, proposed_by
        """, (p.user_id, p.org_id, action_id))
        if row is None:
            current = await _load(conn, p.org_id, action_id)
            raise ApiError(409, "not_pending", f"action à l'état {current['status']} : rien à approuver")
        try:
            signed = await signing.sign_action(conn, p.org_id, rt().settings, {**row, "approved_by": p.user_id})
        except signing.SigningUnavailable as e:
            # L'approbation est annulée avec la transaction : jamais d'action approuvée sans signature
            # quand l'organisation a une clé.
            raise ApiError(503, "signing_unavailable", str(e))
        if signed:
            await conn.execute("UPDATE agent_actions SET signed_payload = %s, signature = %s, signing_key_id = %s "
                               "WHERE org_id = %s AND id = %s", (*signed, p.org_id, action_id))
        current = await _load(conn, p.org_id, action_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="approve", object_type="action",
                           object_id=action_id,
                           summary=f"{P.label(current['kind'], current['params'], current['hostname'] or '?', 'fr')} : approuvé",
                           after={"kind": current["kind"], "params": current["params"],
                                  "cle_d_approbation": signed[2] if signed else None}, request=request)
    return ok(current)


@router.post("/actions/{action_id}/reject")
async def reject_action(action_id: int, request: Request, data: dict | None = Body(None),
                        p: Principal = Depends(member)):
    """Rejet par un administrateur, ou retrait par celui qui l'a proposée."""
    if p.app_key_id is not None or p.session_id is None:
        raise forbidden("session interactive requise : une clé d'application ne peut pas rejeter une action",
                        "session_required")
    comment = (data or {}).get("comment") or ""
    if not isinstance(comment, str) or len(comment) > 2000:
        raise bad_request("comment : chaîne de 2 000 caractères au plus")
    async with rt().db.writer() as conn:
        current = await _load(conn, p.org_id, action_id)
        if not p.at_least("admin") and current["proposed_by"] != p.user_id:
            raise forbidden("rôle « admin » requis (ou être l'auteur de la proposition)")
        row = await fetch_one(conn, """
            UPDATE agent_actions SET status = 'rejected', finished_at = now(),
                   output = CASE WHEN %s <> '' THEN %s ELSE output END
             WHERE org_id = %s AND id = %s AND status = 'pending_approval' RETURNING id
        """, (comment, comment, p.org_id, action_id))
        if row is None:
            raise ApiError(409, "not_pending", f"action à l'état {current['status']} : rien à rejeter")
        current = await _load(conn, p.org_id, action_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="reject", object_type="action",
                           object_id=action_id,
                           summary=f"{P.label(current['kind'], current['params'], current['hostname'] or '?', 'fr')} : rejeté",
                           after={"comment": comment}, request=request)
    return ok(current)


@router.get("/actions/settings")
async def action_settings(p: Principal = Depends(viewer)):
    """Règle d'approbation et clé publique d'approbation de l'organisation (à épingler dans la conf
    des agents : actions.signing_key). Déclarée avant /actions/{action_id}."""
    settings = rt().settings
    async with rt().db.writer() as conn:
        org = await fetch_one(conn, "SELECT settings FROM orgs WHERE id = %s", (p.org_id,))
        key = await signing.announce(conn, p.org_id, settings, create=True) if signing.enabled(settings) else None
    return ok({"four_eyes": bool(((org or {}).get("settings") or {}).get("actions_four_eyes")),
               "signing": {"enabled": signing.enabled(settings), "key": key}})


@router.put("/actions/settings")
async def set_action_settings(request: Request, data: dict = Body(...), p: Principal = Depends(admin_session)):
    value = data.get("four_eyes")
    if not isinstance(value, bool):
        raise bad_request("four_eyes (booléen) est obligatoire")
    async with rt().db.writer() as conn:
        before = await four_eyes(conn, p.org_id)
        await conn.execute("UPDATE orgs SET settings = settings || %s::jsonb WHERE id = %s",
                           (jdump({"actions_four_eyes": value}), p.org_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="org_settings",
                           object_id=p.org_id,
                           summary="approbation des actions par une autre personne : " + ("exigée" if value else "non exigée"),
                           before={"actions_four_eyes": before}, after={"actions_four_eyes": value}, request=request)
    return ok({"four_eyes": value})


@router.get("/actions")
async def list_actions(status: str | None = None, host_id: int | None = None,
                       limit: int = Query(100, ge=1, le=1000), p: Principal = Depends(viewer)):
    where, params = ["a.org_id = %s"], [p.org_id]
    if status:
        wanted = [s.strip() for s in status.split(",") if s.strip()]
        if not all(s in STATUSES for s in wanted):
            raise bad_request(f"status attendu : {'|'.join(STATUSES)}")
        where.append("a.status = ANY(%s::text[])")
        params.append(wanted)
    if host_id is not None:
        where.append("a.host_id = %s")
        params.append(host_id)
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, f"SELECT {FIELDS} {FROM} WHERE {' AND '.join(where)} "
                                     "ORDER BY a.created_at DESC, a.id DESC LIMIT %s", params + [limit])
    return ok(rows)


@router.get("/actions/{action_id}")
async def get_action(action_id: int, p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        return ok(await _load(conn, p.org_id, action_id))
