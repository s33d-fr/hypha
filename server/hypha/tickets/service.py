"""Outils de tickets (contrat §§ 57 et 58) : file d'envoi, liens, relecture.

Trois objets ont un ticket chez l'outil : un problème d'un moniteur (« alert », clé <moniteur>:<groupe>), un incident
déclaré (« incident », clé incident:<id>, canaux de `orgs.settings.incident_channel_ids`) et une maintenance planifiée
(« downtime », clé downtime:<id>, un changement chez l'outil, canaux dont la configuration porte `maintenances`).

1. `enqueue` (DANS la transaction du changement d'état, de l'incident ou de la maintenance) : les notifications
   destinées à un canal de tickets sont écrites dans `ticket_outbox` au lieu de partir par la file en mémoire. Rien
   n'est perdu si le processus tombe.
2. `drain` (worker actif seul, toutes les 15 s) : pour chaque objet, la plus ancienne demande en attente, dans l'ordre
   (une ouverture passe toujours avant sa reprise). Un problème ouvre un ticket (si l'état atteint le seuil du canal),
   un incident et une maintenance toujours ; une notification suivante écrit une note, la fin résout. Avant toute
   création, la référence HYPHA est cherchée chez l'outil : un envoi coupé après création ne fait jamais un second
   ticket, et un ticket ouvert sans lien (ancien canal GLPI) est repris et résolu à la fin. Le lien vivant est unique
   par canal et par objet (index `ticket_links_vivant`). Échec : nouvel essai espacé (ou au délai demandé par
   l'outil), abandon visible au bout d'une journée.
3. `sync` (worker actif seul, toutes les 2 min) : relit les tickets ouverts (statut, personne affectée). Un ticket
   fermé dans l'outil passe « fermé » côté HYPHA ; l'objet HYPHA, lui, n'est jamais touché. Une fin perdue est
   rattrapée : problème rétabli (ou moniteur supprimé), incident résolu ou supprimé, maintenance finie, désactivée ou
   supprimée = ticket résolu. C'est aussi cette relecture qui clôt le changement d'une maintenance à sa fin.
"""
import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone

import httpx

from ..db import fetch_all, fetch_one
from ..synthetics.netguard import ALLOW_PRIVATE, TargetRefused
from ..util import dt_to_ms, jdump
from .base import Remote, TicketError, ref_of
from .jira import Jira
from .servicenow import ServiceNow

log = logging.getLogger("hypha.tickets")

TICKET_KINDS = ("servicenow", "jira", "glpi", "itop", "znuny", "redmine")
OBJECT_OF_KIND = {"incident": "incident", "downtime": "downtime"}      # kind de la notification → type d'objet
NOTICE_KINDS = ("alert", "renotify", "escalation", "flapping", "reminder", "incident", "downtime")
BACKOFF_S = (60, 120, 300, 900, 1800, 3600)
GIVE_UP_AFTER = timedelta(hours=24)
SYNC_BATCH = 100
CONCURRENCY = 4
END_TEXT = {"alert": "HYPHA : le problème est rétabli (rattrapage d'une reprise non transmise).",
            "incident": "HYPHA : l'incident est résolu ou a été supprimé.",
            "downtime": "HYPHA : la maintenance est terminée, désactivée ou supprimée."}


def provider(kind: str, client, cfg: dict, obj: str = "alert"):
    """Client de l'outil ; `obj` dit quel objet HYPHA il porte (une maintenance devient un changement)."""
    from .glpi import GLPI
    from .itop import ITop
    from .redmine import Redmine
    from .znuny import Znuny
    classes = {"servicenow": ServiceNow, "jira": Jira, "glpi": GLPI, "itop": ITop, "znuny": Znuny, "redmine": Redmine}
    cls = classes.get(kind)
    if cls is None:
        raise ValueError(f"outil de tickets inconnu : {kind}")
    return cls(client, cfg, obj)


def object_type_of(n) -> str:
    return OBJECT_OF_KIND.get(n.kind, "alert")


def object_id_of(key: str) -> int | None:
    head, _, tail = key.partition(":")
    return int(tail) if head in ("incident", "downtime") and tail.isdigit() else None


# ── 1. écriture dans la file (transaction de l'appelant) ─────────────────────────

def serialize(n) -> dict:
    return {"monitor": n.monitor, "group": n.group, "state": n.state, "previous": n.previous, "value": n.value,
            "message": n.message, "url": n.url, "renotify": n.renotify, "allow_private": bool(n.allow_private),
            "kind": n.kind, "threshold": n.threshold, "explain_url": n.explain_url,
            "subject": n.subject_override, "dedup_key": n.dedup_key, "extra": n.extra}


async def enqueue(conn, org_id: int, notices: list) -> list:
    """Écrit dans la file les notifications des canaux de tickets ; rend les autres, à envoyer après COMMIT."""
    rest = []
    for n in notices:
        if n.channel.get("kind") not in TICKET_KINDS:
            rest.append(n)
            continue
        if n.kind not in NOTICE_KINDS:
            continue
        await conn.execute("""
            INSERT INTO ticket_outbox (org_id, channel_id, object_type, object_key, notice)
            VALUES (%s, %s, %s, %s, %s::jsonb)
        """, (org_id, n.channel["id"], object_type_of(n), n.key, jdump(serialize(n))))
    return rest


def notice_of(channel: dict, data: dict):
    from ..monitors.notify import Notice
    return Notice(channel, data.get("monitor") or {}, data.get("group") or "*", data.get("state") or "ALERT",
                  data.get("previous"), data.get("value"), data.get("message") or "", data.get("url") or "",
                  bool(data.get("renotify")), bool(data.get("allow_private")), kind=data.get("kind") or "alert",
                  threshold=data.get("threshold"), explain_url=data.get("explain_url"),
                  subject_override=data.get("subject"), dedup_key=data.get("dedup_key"), extra=data.get("extra"))


def opens(cfg: dict, state: str, obj: str = "alert") -> bool:
    """Seuil d'ouverture : un incident ou une maintenance ouvre toujours (sauf à sa fin) ; un problème à ALERT
    seule par défaut, WARN (et NODATA) si le canal le demande."""
    if obj != "alert":
        return state != "OK"
    if state == "ALERT":
        return True
    return state in ("WARN", "NODATA") and cfg.get("min_state") == "WARN"


# ── maintenances planifiées (§ 58) ───────────────────────────────────────────────

async def maintenance_channels(conn, org_id: int) -> list[dict]:
    return await fetch_all(conn, """
        SELECT id, kind, name, config FROM notification_channels
         WHERE org_id = %s AND enabled AND kind = ANY(%s::text[]) AND COALESCE((config->>'maintenances')::boolean, false)
         ORDER BY id
    """, (org_id, list(TICKET_KINDS)))


def _fmt(ms: int | None) -> str:
    if ms is None:
        return "sans fin"
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def downtime_text(row: dict, nxt) -> str:
    scope = row.get("scope") or {}
    lines = [row.get("message") or ""]
    if nxt:
        lines.append(f"Fenêtre : {_fmt(dt_to_ms(nxt.start))} → {_fmt(dt_to_ms(nxt.end))}")
    rec = row.get("recurrence")
    if rec:
        lines.append(f"Récurrence : {rec.get('type')}" + (f", jusqu'au {_fmt(rec.get('until'))}" if rec.get("until") else ""))
    if scope.get("monitor_ids"):
        lines.append("Moniteurs : " + ", ".join(str(i) for i in scope["monitor_ids"]))
    if scope.get("tags"):
        lines.append("Étiquettes : " + ", ".join(f"{k}:{v}" for k, v in scope["tags"].items()))
    if scope.get("groups"):
        lines.append("Groupes : " + ", ".join(scope["groups"]))
    return "\n".join(x for x in lines if x)


async def downtime_event(conn, settings, org_id: int, row: dict, event: str) -> int:
    """Création, modification ou suppression d'une maintenance (dans la transaction de la route) : une demande par
    canal qui reçoit les maintenances. Un changement par maintenance (pas par occurrence d'une récurrence) ; une
    maintenance déjà finie à sa création n'ouvre rien."""
    from ..monitors import downtime as D
    from ..monitors.notify import Notice
    channels = await maintenance_channels(conn, org_id)
    if not channels:
        return 0
    org = await fetch_one(conn, "SELECT settings FROM orgs WHERE id = %s", (org_id,))
    allow = bool(getattr(settings, "allow_private_targets", False)) or bool(((org or {}).get("settings") or {}).get(
        "allow_private_targets"))
    now = datetime.now(timezone.utc)
    nxt = None if event == "deleted" else D.next_window(row, now)
    finished = nxt is None
    if event == "created" and finished:
        return 0
    verb = {"created": "planifiée", "updated": "modifiée", "deleted": "supprimée"}[event]
    if event == "updated" and finished:
        verb = "terminée ou désactivée"
    subject = f"[HYPHA] Maintenance {verb} · {row['name']}"[:300]
    url = f"{getattr(settings, 'public_url', '')}/#/downtimes"
    extra = {"start": dt_to_ms(nxt.start) if nxt else None, "end": dt_to_ms(nxt.end) if nxt and nxt.end else None}
    mon = {"id": row["id"], "name": f"Maintenance « {row['name']} »", "type": "downtime", "priority": 4}
    notices = [Notice(c, mon, "*", "OK" if finished else "ALERT", None, None, downtime_text(row, nxt), url, False,
                      allow, kind="downtime", subject_override=subject, dedup_key=f"downtime:{row['id']}", extra=extra)
               for c in channels]
    await enqueue(conn, org_id, notices)
    return len(notices)


# ── 2. vidage de la file ──────────────────────────────────────────────────────────

def make_client() -> httpx.AsyncClient:
    from ..monitors.notify import make_client as notify_client
    return notify_client()


async def _link(conn, channel_id: int, obj: str, key: str) -> dict | None:
    return await fetch_one(conn, """
        SELECT * FROM ticket_links WHERE channel_id = %s AND object_type = %s AND object_key = %s
           AND state IN ('pending', 'open')
    """, (channel_id, obj, key))


async def _reserve(conn, row: dict, n) -> dict:
    """Pose le lien « en création » (un seul vivant par canal et objet) ; rend le lien vivant, posé ou trouvé."""
    obj = row["object_type"]
    monitor_id = (n.monitor or {}).get("id") if obj == "alert" else None
    await conn.execute("""
        INSERT INTO ticket_links (org_id, channel_id, object_type, object_key, object_id, monitor_id, group_key, ref)
        SELECT %s, %s, %s, %s, %s, m.id, %s, %s FROM (SELECT %s::bigint AS mid) x
          LEFT JOIN monitors m ON m.id = x.mid
        ON CONFLICT (channel_id, object_type, object_key) WHERE state IN ('pending', 'open') DO NOTHING
    """, (row["org_id"], row["channel_id"], obj, row["object_key"], object_id_of(row["object_key"]), n.group,
          ref_of(row["object_key"]), monitor_id))
    return await _link(conn, row["channel_id"], obj, row["object_key"])


async def _set_open(conn, link_id: int, remote: Remote) -> None:
    await conn.execute("""
        UPDATE ticket_links SET state = 'open', ext_id = %s, ext_key = %s, ext_url = %s, ext_status = %s,
               ext_category = %s, ext_assignee = %s, last_error = NULL, updated_at = now(), synced_at = now()
         WHERE id = %s
    """, (remote.id, remote.key, remote.url, remote.status, remote.category, remote.assignee, link_id))


async def _set_resolved(conn, link_id: int, remote: Remote | None, state: str = "resolved") -> None:
    await conn.execute("""
        UPDATE ticket_links SET state = %s, resolved_at = now(), updated_at = now(), synced_at = now(),
               ext_status = COALESCE(%s, ext_status), ext_category = COALESCE(%s, ext_category),
               ext_assignee = COALESCE(%s, ext_assignee), last_error = NULL
         WHERE id = %s
    """, (state, remote.status if remote else None, remote.category if remote else None,
          remote.assignee if remote else None, link_id))


async def _resolve(tool, ext_id: str, text: str) -> Remote:
    """Résout ; un ticket déjà fermé dans l'outil n'est pas une erreur."""
    try:
        return await tool.resolve(ext_id, text)
    except TicketError as e:
        current = await tool.get(ext_id)
        if current.category != "done":
            raise e
        return current


async def handle(db, client, row: dict) -> str:
    """Traite une demande de la file ; rend le détail, lève TicketError (ou une erreur réseau) en cas d'échec."""
    channel = {"id": row["channel_id"], "kind": row["kind"], "name": row["name"], "config": row["config"] or {}}
    n = notice_of(channel, row["notice"] or {})
    cfg = channel["config"]
    obj = row["object_type"]
    tool = provider(row["kind"], client, cfg, obj)
    from ..monitors.notify import text_body
    body = text_body(n)
    async with db.writer() as conn:
        link = await _link(conn, row["channel_id"], obj, row["object_key"])
    if n.state == "OK":
        if not link:
            # Aucun lien : un ticket ouvert avant le suivi (ancien canal GLPI) ou dont le lien s'est perdu est repris.
            remote = await tool.find(ref_of(row["object_key"]))
            if not remote:
                return "aucun ticket ouvert pour cet objet"
            after = await _resolve(tool, remote.id, body)
            return f"ticket {after.key} retrouvé chez l'outil et résolu"
        remote = None
        if link["state"] == "pending":
            remote = await tool.find(link["ref"])
            if not remote:
                async with db.writer() as conn:
                    await _set_resolved(conn, link["id"], None, "abandoned")
                return "création jamais aboutie : rien à résoudre"
        after = await _resolve(tool, remote.id if remote else link["ext_id"], body)
        async with db.writer() as conn:
            await _set_resolved(conn, link["id"], after)
        return f"ticket {after.key} résolu"
    if link and link["state"] == "open":
        await tool.comment(link["ext_id"], f"{n.subject}\n\n{body}")
        async with db.writer() as conn:
            await conn.execute("UPDATE ticket_links SET updated_at = now(), last_error = NULL WHERE id = %s", (link["id"],))
        return f"note ajoutée au ticket {link['ext_key']}"
    if not link:
        if not opens(cfg, n.state, obj):
            return f"état {n.state} sous le seuil d'ouverture du canal"
        async with db.writer() as conn:
            link = await _reserve(conn, row, n)
        if not link:
            raise TicketError("lien du ticket introuvable après réservation")
        if link["state"] == "open":                    # posé entre-temps par un autre traitement
            return f"ticket {link['ext_key']} déjà ouvert"
    remote = await tool.find(link["ref"])
    action = "retrouvé"
    if not remote:
        remote = await tool.create(link["ref"], n.subject, body, (n.monitor or {}).get("priority"), n.state,
                                   window=n.extra)
        action = "ouvert"
    async with db.writer() as conn:
        await _set_open(conn, link["id"], remote)
    return f"ticket {remote.key} {action}"


def _describe(e: Exception) -> str:
    """Texte d'une panne pour l'écran : le message de l'outil, sinon le type d'erreur réseau, jamais vide."""
    text = str(e).strip()
    if isinstance(e, OSError) and not isinstance(e, TicketError):
        text = f"outil injoignable ({type(e).__name__} : {text or 'sans détail'})"
    return (text or type(e).__name__)[:500]


def _delay(attempts: int, err: Exception) -> float:
    retry = getattr(err, "retry_after", None)
    base = BACKOFF_S[min(attempts - 1, len(BACKOFF_S) - 1)]
    return max(base, float(retry)) if retry else base


async def _process(db, client, row: dict, now: datetime) -> bool:
    token = ALLOW_PRIVATE.set(bool((row["notice"] or {}).get("allow_private")))
    try:
        detail = await handle(db, client, row)
        async with db.writer() as conn:
            await conn.execute("UPDATE ticket_outbox SET done_at = now(), outcome = %s, attempts = attempts + 1 "
                               "WHERE id = %s", (detail[:500], row["id"]))
        return True
    except Exception as e:  # noqa: BLE001 — une panne d'un outil (DNS, TLS, réponse illisible) ne doit bloquer ni la file ni les autres outils
        attempts = row["attempts"] + 1
        msg = _describe(e)
        if isinstance(e, TargetRefused):
            msg = f"adresse refusée : {msg}"[:500]
        give_up = now - row["created_at"] >= GIVE_UP_AFTER
        async with db.writer() as conn:
            if give_up:
                await conn.execute("UPDATE ticket_outbox SET done_at = now(), attempts = %s, outcome = %s WHERE id = %s",
                                   (attempts, f"abandonné : {msg}"[:500], row["id"]))
                await conn.execute("""
                    UPDATE ticket_links SET state = 'abandoned', last_error = %s, updated_at = now()
                     WHERE channel_id = %s AND object_type = %s AND object_key = %s AND state = 'pending'
                """, (msg, row["channel_id"], row["object_type"], row["object_key"]))
            else:
                await conn.execute("UPDATE ticket_outbox SET attempts = %s, outcome = %s, next_at = %s WHERE id = %s",
                                   (attempts, msg, now + timedelta(seconds=_delay(attempts, e)), row["id"]))
            await conn.execute("""
                UPDATE ticket_links SET last_error = %s, updated_at = now()
                 WHERE channel_id = %s AND object_type = %s AND object_key = %s AND state IN ('pending', 'open')
            """, (msg, row["channel_id"], row["object_type"], row["object_key"]))
        log.warning("canal de tickets %s (%s) : %s", row["channel_id"], row["object_key"], msg)
        return False
    finally:
        ALLOW_PRIVATE.reset(token)


async def drain(db, settings=None, rounds: int = 3) -> str:
    """Vide la file : par objet, la plus ancienne demande en attente si elle est échue ; jusqu'à `rounds` passes."""
    done = failed = 0
    async with make_client() as client:
        for _ in range(rounds):
            async with db.writer() as conn:
                await conn.execute("""
                    UPDATE ticket_outbox o SET done_at = now(), outcome = 'canal désactivé'
                      FROM notification_channels c
                     WHERE c.id = o.channel_id AND o.done_at IS NULL AND NOT c.enabled
                """)
                rows = await fetch_all(conn, """
                    SELECT * FROM (
                        SELECT DISTINCT ON (o.channel_id, o.object_key) o.*, c.kind, c.name, c.config
                          FROM ticket_outbox o JOIN notification_channels c ON c.id = o.channel_id
                         WHERE o.done_at IS NULL
                         ORDER BY o.channel_id, o.object_key, o.id
                    ) t WHERE t.next_at <= now() ORDER BY t.id LIMIT 200
                """)
            if not rows:
                break
            now = datetime.now(timezone.utc)
            sem = asyncio.Semaphore(CONCURRENCY)
            by_channel: dict[int, list[dict]] = {}
            for r in rows:
                by_channel.setdefault(r["channel_id"], []).append(r)

            async def one_channel(items: list[dict]) -> list[bool]:
                out = []
                async with sem:
                    for r in items:                     # un canal à la fois : on ménage le débit de l'outil
                        out.append(await _process(db, client, r, now))
                return out

            results = [x for xs in await asyncio.gather(*(one_channel(v) for v in by_channel.values())) for x in xs]
            done += sum(results)
            failed += len(results) - sum(results)
            if not any(results):
                break
    return f"{done} envoyée(s), {failed} en échec" if done or failed else ""


# ── 3. relecture des tickets ouverts ─────────────────────────────────────────────

def _ended(l: dict, now: datetime) -> bool:
    """L'objet HYPHA du lien est-il fini ? (problème rétabli, incident résolu, maintenance finie ; supprimé = fini)"""
    obj = l["object_type"]
    if obj == "incident":
        return l["incident_status"] is None or l["incident_status"] == "resolved"
    if obj == "downtime":
        if l["dt_id"] is None or not l["dt_enabled"]:
            return True
        from ..monitors import downtime as D
        dt = {"enabled": l["dt_enabled"], "start_ts": l["dt_start"], "end_ts": l["dt_end"], "recurrence": l["dt_rec"]}
        return D.next_window(dt, now) is None
    return (not l["monitor_alive"]) or (l["state_known"] and l["monitor_state"] == "OK") \
        or (l["monitor_alive"] and not l["state_known"])


async def sync(db, settings=None) -> str:
    async with db.writer() as conn:
        links = await fetch_all(conn, """
            SELECT l.*, c.kind, c.config, c.enabled, ms.state AS monitor_state,
                   ms.monitor_id IS NOT NULL AS state_known, m.id IS NOT NULL AS monitor_alive,
                   i.status AS incident_status, d.id AS dt_id, d.enabled AS dt_enabled, d.start_ts AS dt_start,
                   d.end_ts AS dt_end, d.recurrence AS dt_rec, o.allow_private,
                   EXISTS (SELECT 1 FROM ticket_outbox q WHERE q.channel_id = l.channel_id
                              AND q.object_key = l.object_key AND q.done_at IS NULL) AS queued
              FROM ticket_links l
              JOIN notification_channels c ON c.id = l.channel_id
              LEFT JOIN monitors m ON m.id = l.monitor_id
              LEFT JOIN monitor_states ms ON ms.monitor_id = l.monitor_id AND ms.group_key = l.group_key
              LEFT JOIN incidents i ON l.object_type = 'incident' AND i.id = l.object_id AND i.org_id = l.org_id
              LEFT JOIN downtimes d ON l.object_type = 'downtime' AND d.id = l.object_id AND d.org_id = l.org_id
              LEFT JOIN LATERAL (SELECT COALESCE((settings->>'allow_private_targets')::boolean, false) AS allow_private
                                   FROM orgs WHERE id = l.org_id) o ON true
             WHERE l.state = 'open' AND c.enabled AND l.ext_id IS NOT NULL
             ORDER BY l.synced_at NULLS FIRST LIMIT %s
        """, (SYNC_BATCH,))
    if not links:
        return ""
    read = closed = caught_up = errors = 0
    now = datetime.now(timezone.utc)
    async with make_client() as client:
        for l in links:
            allow = bool(l["allow_private"]) or bool(getattr(settings, "allow_private_targets", False))
            token = ALLOW_PRIVATE.set(allow)
            try:
                tool = provider(l["kind"], client, l["config"] or {}, l["object_type"])
                if _ended(l, now) and not l["queued"]:
                    remote = await tool.get(l["ext_id"])
                    if remote.category != "done":
                        remote = await _resolve(tool, l["ext_id"], END_TEXT.get(l["object_type"], END_TEXT["alert"]))
                    async with db.writer() as conn:
                        await _set_resolved(conn, l["id"], remote)
                    caught_up += 1
                    continue
                remote = await tool.get(l["ext_id"])
                read += 1
                async with db.writer() as conn:
                    if remote.category == "done":
                        await _set_resolved(conn, l["id"], remote, "closed")
                        closed += 1
                    else:
                        await conn.execute("""
                            UPDATE ticket_links SET ext_status = %s, ext_category = %s, ext_assignee = %s,
                                   synced_at = now(), last_error = NULL WHERE id = %s
                        """, (remote.status, remote.category, remote.assignee, l["id"]))
            except Exception as e:  # noqa: BLE001 — même règle que la file : un outil injoignable ne bloque pas les autres
                errors += 1
                async with db.writer() as conn:
                    await conn.execute("UPDATE ticket_links SET synced_at = now(), last_error = %s WHERE id = %s",
                                       (_describe(e), l["id"]))
            finally:
                ALLOW_PRIVATE.reset(token)
    return f"{read} relus, {closed} fermés dans l'outil, {caught_up} rattrapés, {errors} en échec"


# ── essai d'un canal (bouton « Tester ») ─────────────────────────────────────────

async def test(client, n) -> str:
    """Ouvre un ticket d'essai, y écrit une note, le résout : prouve l'adresse, l'accès, le projet et la résolution."""
    from ..monitors.notify import text_body
    tool = provider(n.channel["kind"], client, n.channel.get("config") or {})
    ref = ref_of(f"essai:{n.channel.get('id')}:{time.time_ns()}")
    remote = await tool.create(ref, n.subject, text_body(n), 5, "WARN")
    await tool.comment(remote.id, "HYPHA : essai du canal, ce ticket est résolu aussitôt ouvert.")
    after = await tool.resolve(remote.id, "HYPHA : essai du canal terminé.")
    return f"ticket {after.key} ouvert puis résolu ({after.status})"
