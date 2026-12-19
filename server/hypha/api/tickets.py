"""Outils de tickets (contrat §§ 57, 58) : `viewer` lit les tickets ouverts par HYPHA et l'état des canaux de tickets."""
from fastapi import APIRouter, Depends, Query

from ..auth.principal import Principal, viewer
from ..db import fetch_all
from ..errors import bad_request
from ..runtime import rt
from ..tickets.service import TICKET_KINDS
from .common import ok

router = APIRouter()

LINK_FIELDS = """l.id, l.channel_id, c.name AS channel_name, c.kind AS channel_kind, l.monitor_id, m.name AS monitor_name,
                 l.group_key, l.ref, l.state, l.ext_key, l.ext_url, l.ext_status, l.ext_category, l.ext_assignee,
                 l.last_error, l.created_at, l.updated_at, l.resolved_at, l.synced_at, l.object_type, l.object_id,
                 CASE l.object_type WHEN 'incident' THEN 'INC-' || i.number || ' ' || i.title
                                    WHEN 'downtime' THEN d.name END AS object_name"""
LINK_JOINS = """JOIN notification_channels c ON c.id = l.channel_id
              LEFT JOIN monitors m ON m.id = l.monitor_id
              LEFT JOIN incidents i ON l.object_type = 'incident' AND i.id = l.object_id AND i.org_id = l.org_id
              LEFT JOIN downtimes d ON l.object_type = 'downtime' AND d.id = l.object_id AND d.org_id = l.org_id"""
OBJECTS = ("alert", "incident", "downtime")
STATES = ("pending", "open", "resolved", "closed", "abandoned")


@router.get("/tickets")
async def list_tickets(state: str | None = Query(None, max_length=60), monitor_id: int | None = None,
                       channel_id: int | None = None, object_type: str | None = None, object_id: int | None = None,
                       limit: int = Query(200, ge=1, le=1000), p: Principal = Depends(viewer)):
    """Tickets de l'espace, les plus récents d'abord ; `state` : liste séparée par des virgules (live = pending,open)."""
    wanted = None
    if state:
        wanted = [s for s in (state.replace("live", "pending,open")).split(",") if s in STATES]
    if object_type is not None and object_type not in OBJECTS:
        raise bad_request(f"object_type attendu : {'|'.join(OBJECTS)}")
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, f"""
            SELECT {LINK_FIELDS} FROM ticket_links l
              {LINK_JOINS}
             WHERE l.org_id = %s
               AND (%s::text[] IS NULL OR l.state = ANY(%s::text[]))
               AND (%s::bigint IS NULL OR l.monitor_id = %s)
               AND (%s::bigint IS NULL OR l.channel_id = %s)
               AND (%s::text IS NULL OR l.object_type = %s)
               AND (%s::bigint IS NULL OR l.object_id = %s)
             ORDER BY l.updated_at DESC, l.id DESC LIMIT %s
        """, (p.org_id, wanted, wanted, monitor_id, monitor_id, channel_id, channel_id, object_type, object_type,
              object_id, object_id, limit))
    return ok(rows)


@router.get("/tickets/channels")
async def ticket_channels(p: Principal = Depends(viewer)):
    """Par canal de tickets : tickets vivants, envois en attente, dernier échec de la file."""
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, """
            SELECT c.id, c.name, c.kind, c.enabled,
                   COALESCE((c.config->>'maintenances')::boolean, false) AS maintenances,
                   (SELECT count(*) FROM ticket_links l WHERE l.channel_id = c.id AND l.state = 'open') AS open,
                   (SELECT count(*) FROM ticket_links l WHERE l.channel_id = c.id AND l.state = 'pending') AS pending,
                   (SELECT count(*) FROM ticket_outbox o WHERE o.channel_id = c.id AND o.done_at IS NULL) AS queued,
                   COALESCE((SELECT o.outcome FROM ticket_outbox o WHERE o.channel_id = c.id AND o.done_at IS NULL
                                AND o.attempts > 0 ORDER BY o.id LIMIT 1),
                            (SELECT l.last_error FROM ticket_links l WHERE l.channel_id = c.id
                                AND l.state IN ('pending', 'open') AND l.last_error IS NOT NULL
                              ORDER BY l.updated_at DESC LIMIT 1)) AS failing,
                   (SELECT max(l.synced_at) FROM ticket_links l WHERE l.channel_id = c.id) AS synced_at
              FROM notification_channels c
             WHERE c.org_id = %s AND c.kind = ANY(%s::text[])
             ORDER BY c.name, c.id
        """, (p.org_id, list(TICKET_KINDS)))
    return ok(rows)
