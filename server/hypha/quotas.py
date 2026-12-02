"""Limites de formule appliquées (contrat § 52) : à l'ingestion et dans l'API, jamais en silence.

Un refus rend HTTP 402 `{"error":"plan_limit","detail":…,"quota":…,"limit":…,"plan":…}` :
- l'agent abandonne le corps sans le renvoyer (pas de tampon qui déborderait à minuit) et journalise
  le détail une fois par minute ; un client OTLP fait de même (402 n'est pas « à réessayer ») ;
- l'interface montre le détail traduit et propose la formule Pro ;
- les hôtes refusés sont inscrits dans `org_refused_hosts`, les lignes et spans refusés comptés dans
  `usage_daily` : la page Formule les montre.

Hôte « actif » : vu dans la dernière heure. Quand une limite d'hôtes est atteinte, les hôtes les
plus anciens de l'espace (plus petit identifiant) gardent leur place, les autres sont refusés ; un
hôte refusé n'actualise pas `last_seen`, il ne prend donc la place de personne.
"""
import logging
from datetime import datetime, timezone

from .db import fetch_all, fetch_one
from .errors import ApiError
from .plans import DECOUVERTE, MB, OrgPlan, get_plan
from .util import TTLCache

log = logging.getLogger("hypha.quotas")

PLAN_NAMES = {"decouverte": "Découverte", "pro": "Pro", "entreprise": "Entreprise", "interne": "interne"}
UPGRADE = "passez à la formule Pro (Réglages › Formule et facturation)"

_hosts = TTLCache(60)        # (org, agent_id) → admis
_bytes_db = TTLCache(30)     # (org, jour) → octets de journaux et de traces déjà écrits en base
_month_db = TTLCache(30)     # (org, mois) → explications déjà comptées en base


class PlanLimit(ApiError):
    def __init__(self, quota: str, detail: str, limit, plan: str | None):
        super().__init__(402, "plan_limit", detail, quota=quota, limit=limit, plan=plan)


def _name(plan: OrgPlan) -> str:
    return PLAN_NAMES.get(plan.code or "", plan.code or "")


# ── hôtes, équipements et ressources cloud ─────────────────────────────────────

ADMIT_SQL = """
    WITH me AS (SELECT id FROM hosts WHERE org_id = %s AND agent_id = %s::uuid)
    SELECT count(*) AS n FROM hosts h
     WHERE h.org_id = %s AND h.kind = ANY(%s::text[]) AND h.last_seen > now() - interval '1 hour'
       AND h.agent_id <> %s::uuid AND NOT (h.meta ? 'hosted_by')
       AND (NOT EXISTS (SELECT 1 FROM me) OR h.id < (SELECT id FROM me))
"""

REFUSED_SQL = """
    INSERT INTO org_refused_hosts (org_id, agent_id, hostname, kind) VALUES (%s, %s::uuid, %s, %s)
    ON CONFLICT (org_id, agent_id) DO UPDATE
       SET hostname = EXCLUDED.hostname, kind = EXCLUDED.kind, last_at = now(),
           attempts = org_refused_hosts.attempts + 1
"""


async def admit_host(conn, org_id: int, agent_id: str, hostname: str, kind: str) -> None:
    plan = await get_plan(org_id, conn)
    cap = plan.limits.hosts if kind == "agent" else plan.limits.devices
    if cap is None:
        return
    key = (org_id, agent_id)
    allowed = _hosts.get(key)
    if allowed is None:
        kinds = ["agent"] if kind == "agent" else ["network_device", "cloud_resource"]
        row = await fetch_one(conn, ADMIT_SQL, (org_id, agent_id, org_id, kinds, agent_id))
        allowed = (row or {}).get("n", 0) < cap
        _hosts.set(key, allowed)
        if not allowed:
            await _record_refused(org_id, agent_id, hostname, kind)
    if not allowed:
        if kind == "agent":
            raise PlanLimit("hosts", f"Formule {_name(plan)} : {cap} hôtes au plus ; « {hostname} » est refusé "
                                     f"tant que {cap} autres hôtes envoient des données. Retirez l'agent d'un "
                                     f"hôte ou {UPGRADE}.", cap, plan.code)
        raise PlanLimit("devices", f"Formule {_name(plan)} : {cap} équipements réseau et ressources cloud au plus ; "
                                   f"« {hostname} » est refusé. Retirez-en un de la configuration de l'agent ou "
                                   f"{UPGRADE}.", cap, plan.code)


async def _record_refused(org_id: int, agent_id: str, hostname: str, kind: str) -> None:
    """Hors de la transaction de la requête (elle sera annulée par le refus)."""
    from .runtime import rt
    try:
        async with rt().db.writer(timeout=3) as c:
            await c.execute(REFUSED_SQL, (org_id, agent_id, (hostname or "?")[:255], kind))
    except Exception as e:
        log.warning("hôte refusé non inscrit (org %s, %s) : %s", org_id, hostname, e)


def forget_hosts(org_id: int) -> None:
    for key in [k for k in list(_hosts._data) if k[0] == org_id]:
        _hosts.pop(key)


# ── journaux et traces : volume quotidien (Découverte) ─────────────────────────

def _today():
    return datetime.now(timezone.utc).date()


async def bytes_today(conn, org_id: int, usage) -> int:
    """Octets de journaux et de traces reçus aujourd'hui (UTC) : base (30 s) + ce processus."""
    day = _today()
    key = (org_id, day)
    stored = _bytes_db.get(key)
    if stored is None:
        row = await fetch_one(conn, "SELECT log_bytes + span_bytes AS b FROM usage_daily "
                                    "WHERE org_id = %s AND day = %s", (org_id, day))
        stored = int((row or {}).get("b") or 0)
        _bytes_db.set(key, stored)
    return stored + usage.pending_count(org_id, day, "log_bytes") + usage.pending_count(org_id, day, "span_bytes")


async def admit_ingest(conn, org_id: int, what: str, count: int, usage) -> None:
    """Refuse un lot de journaux (`logs`) ou de spans (`spans`) quand le volume du jour est atteint."""
    plan = await get_plan(org_id, conn)
    cap = plan.limits.ingest_bytes_per_day
    if cap is None:
        return
    used = await bytes_today(conn, org_id, usage)
    if used < cap:
        return
    usage.add(org_id, **({"refused_log_lines": count} if what == "logs" else {"refused_spans": count}))
    raise PlanLimit("ingest_bytes_per_day",
                    f"Formule {_name(plan)} : {cap // MB} Mo de journaux et de traces par jour, atteints "
                    f"({used // MB} Mo reçus aujourd'hui) ; envois refusés jusqu'à minuit UTC. Ajoutez des "
                    f"filtres d'exclusion (Réglages › Journaux) ou {UPGRADE}.", cap, plan.code)


# ── plafonds quotidiens des autres signaux (revue de sécurité du 01/12/2026, C3) ─
# Protection du service commun contre l'abus d'une inscription gratuite, pas une limite commerciale :
# SaaS, formule Découverte seule. Pro et Entreprise (payées à l'hôte, abonnement Stripe) et la formule
# interne n'en ont pas, l'auto-hébergé non plus ; la limite de débit par clé vaut pour tous. Valeurs :
# config.CAPS. Les refus du jour s'affichent en bandeau sur la page Formule (api/billing.py).

DAILY_LABELS = {
    "metric_points": "points de métriques", "checks": "résultats de contrôles", "events": "événements",
    "processes": "lignes de processus", "connections": "lignes de connexions réseau",
    "containers": "lignes de conteneurs", "inventory": "paquets d'inventaire", "dbm_queries": "requêtes DBM",
    "rum_events": "événements RUM",
}
_usage_db = TTLCache(30)          # (org, jour) → ligne usage_daily du jour
_reported: dict = {}              # (org, plafond, jour) → déjà signalé par ce processus


def _capped(plan: OrgPlan) -> bool:
    return plan.code == DECOUVERTE


async def _usage_row(conn, org_id: int, day) -> dict:
    key = (org_id, day)
    row = _usage_db.get(key)
    if row is None:
        row = await fetch_one(conn, "SELECT * FROM usage_daily WHERE org_id = %s AND day = %s", (org_id, day)) or {}
        _usage_db.set(key, row)
    return row


async def report_cap(org_id: int, quota: str, title: str, text: str) -> None:
    """Journal (une fois par jour et par processus) et événement de l'espace (une fois par jour), écrit
    hors de la transaction de la requête : le refus l'annule."""
    from .runtime import rt
    from .system_events import once_a_day
    day = _today()
    if _reported.get((org_id, quota)) == day:
        return
    _reported[(org_id, quota)] = day
    log.warning("plafond %s atteint pour l'espace %s : %s", quota, org_id, text)
    try:
        async with rt().db.writer(timeout=3) as c:
            await once_a_day(c, org_id, "quota_reached", f"quota:{quota}:{day.isoformat()}", title, text)
    except Exception as e:
        log.warning("événement de plafond non écrit (org %s, %s) : %s", org_id, quota, e)


async def admit_daily(conn, org_id: int, signal: str, count: int, usage) -> None:
    """Refuse (402) un lot de `count` lignes du signal quand l'espace a atteint son plafond du jour."""
    from .runtime import rt
    settings = rt().settings
    cap = settings.caps.get(signal, 0)
    if count <= 0 or cap <= 0 or not settings.saas:
        return
    plan = await get_plan(org_id, conn)
    if not _capped(plan):
        return
    day = _today()
    used = int((await _usage_row(conn, org_id, day)).get(signal) or 0) + usage.pending_count(org_id, day, signal)
    if used < cap:
        return
    usage.add(org_id, refused_rows=count)
    label = DAILY_LABELS.get(signal, signal)
    detail = (f"Plafond de {cap} {label} par jour atteint ({used} reçus aujourd'hui) : envois refusés jusqu'à "
              f"minuit UTC. Ce plafond protège le service commun ; écrivez à contact@s33d.fr s'il gêne un "
              f"usage normal.")
    await report_cap(org_id, signal, f"Plafond quotidien atteint : {label}", detail)
    raise PlanLimit(f"daily_{signal}", detail, cap, plan.code)


# Séries actives : vues dans les dernières 24 h (last_seen n'est touché qu'une fois par heure et par
# processus : la fenêtre d'un jour les compte toutes). Les séries plus anciennes ne sont jamais purgées.
ACTIVE_SERIES_SQL = "SELECT count(*) AS n FROM metric_series WHERE org_id = %s AND last_seen > now() - interval '1 day'"
EXISTING_SERIES_SQL = """
    SELECT name, tags_hash FROM metric_series WHERE org_id = %s AND name = ANY(%s::text[]) AND tags_hash = ANY(%s::bytea[])
"""
SERIES_COUNT_TTL_S = 60
_series_count: dict = {}          # org → [séries actives estimées, lues à (monotonic)]


async def refuse_new_series(conn, runtime, org_id: int, specs: list[tuple]) -> tuple[set[int], int]:
    """(indices des entrées du lot refusées, nombre de séries refusées) par le plafond de séries
    actives de l'espace ; `specs` : (nom, type, unité, étiquettes). Seules les CRÉATIONS sont
    refusées, les séries connues passent toujours. À appeler par la route, pour l'organisation de la
    clé, avant Store.resolve_series (jamais dans Store : il sert aussi d'autres espaces)."""
    import time
    from .util import tags_hash
    cap = runtime.settings.caps.get("active_series", 0)
    if cap <= 0 or not runtime.settings.saas or not specs:
        return set(), 0
    plan = await get_plan(org_id, conn)
    if not _capped(plan):
        return set(), 0
    unseen: dict = {}
    for i, (name, _type, _unit, tags) in enumerate(specs):
        k = (org_id, name, tags_hash(tags))
        if k not in runtime.series:
            unseen.setdefault(k, []).append(i)
    if not unseen:
        return set(), 0
    now = time.monotonic()
    entry = _series_count.get(org_id)
    if entry is None or now - entry[1] > SERIES_COUNT_TTL_S:
        row = await fetch_one(conn, ACTIVE_SERIES_SQL, (org_id,))
        entry = _series_count[org_id] = [int((row or {}).get("n") or 0), now]
    if entry[0] + len(unseen) <= cap:
        entry[0] += len(unseen)          # estimation haute : une série connue hors cache compte aussi
        return set(), 0
    # Près du plafond : une série déjà en base (cache vide après un redémarrage) n'est pas une création.
    keys = list(unseen)
    rows = await fetch_all(conn, EXISTING_SERIES_SQL, (org_id, sorted({k[1] for k in keys}), [k[2] for k in keys]))
    existing = {(org_id, r["name"], bytes(r["tags_hash"])) for r in rows}
    new = [k for k in keys if k not in existing]
    room = max(0, cap - entry[0])
    entry[0] += min(room, len(new))
    refused = new[room:]
    return {i for k in refused for i in unseen[k]}, len(refused)


async def series_refused(org_id: int, n_series: int, n_points: int, usage) -> None:
    from .runtime import rt
    cap = rt().settings.caps.get("active_series", 0)
    usage.add(org_id, refused_series=n_series, refused_rows=n_points)
    await report_cap(org_id, "active_series", "Plafond de séries de métriques atteint",
                     f"Plafond de {cap} séries de métriques actives (vues sur 24 h) atteint : les nouvelles séries "
                     f"sont refusées (aujourd'hui au moins {n_series}), les séries connues continuent. Une étiquette "
                     f"à valeurs uniques (identifiant de requête, horodatage) en crée souvent sans fin.")


# ── RUM : plafond quotidien par application (C5) ───────────────────────────────

_rum_app_db = TTLCache(30)        # (application, jour) → événements déjà comptés en base


async def rum_app_today(conn, app_id: int, rum_pending: dict) -> int:
    day = _today()
    stored = _rum_app_db.get((app_id, day))
    if stored is None:
        row = await fetch_one(conn, "SELECT events FROM rum_app_daily WHERE app_id = %s AND day = %s", (app_id, day))
        stored = int((row or {}).get("events") or 0)
        _rum_app_db.set((app_id, day), stored)
    pending = sum(v[0] for (a, _o, d), v in rum_pending.items() if a == app_id and d == day)
    return stored + pending


async def admit_rum_app(conn, app: dict, count: int, usage, rum_pending: dict) -> None:
    """Refuse (402) un envoi RUM quand l'application a atteint son plafond du jour."""
    from .runtime import rt
    settings = rt().settings
    cap = settings.rum_app_events_per_day
    if count <= 0 or cap <= 0 or not settings.saas:
        return
    plan = await get_plan(app["org_id"], conn)
    if not _capped(plan):
        return
    used = await rum_app_today(conn, app["id"], rum_pending)
    if used < cap:
        return
    day = _today()
    entry = rum_pending.setdefault((app["id"], app["org_id"], day), [0, 0])
    entry[1] += count
    usage.add(app["org_id"], refused_rows=count)
    name = app.get("name") or f"#{app['id']}"
    detail = (f"Plafond de {cap} événements RUM par jour atteint pour l'application « {name} » : envois refusés "
              f"jusqu'à minuit UTC.")
    await report_cap(app["org_id"], f"rum_app:{app['id']}", f"Plafond RUM atteint : {name}", detail)
    raise PlanLimit("rum_app_events_per_day", detail, cap, plan.code)


# ── tests synthétiques publics ─────────────────────────────────────────────────

async def check_synthetic(conn, org_id: int, test: dict, test_id: int | None = None) -> None:
    """Test lancé depuis S33D (`server` dans ses emplacements) : intervalle minimal et nombre de tests.
    Les tests privés (lancés par les agents du client) ne sont pas limités."""
    if "server" not in (test.get("locations") or []):
        return
    plan = await get_plan(org_id, conn)
    lim = plan.limits
    if plan.code in (None, "interne"):
        return
    if int(test.get("interval_s") or 0) < lim.public_interval_min_s:
        raise PlanLimit("public_interval_min_s",
                        f"Formule {_name(plan)} : un test lancé depuis S33D tourne au plus toutes les "
                        f"{lim.public_interval_min_s // 60} min (interval_s ≥ {lim.public_interval_min_s}). "
                        f"Un test lancé par vos agents n'a pas cette limite.", lim.public_interval_min_s, plan.code)
    if lim.public_tests is not None and test.get("enabled", True):
        row = await fetch_one(conn, """
            SELECT count(*) AS n FROM synthetic_tests
             WHERE org_id = %s AND enabled AND 'server' = ANY(locations) AND (%s::bigint IS NULL OR id <> %s)
        """, (org_id, test_id, test_id))
        if (row or {}).get("n", 0) >= lim.public_tests:
            raise PlanLimit("public_tests",
                            f"Formule {_name(plan)} : {lim.public_tests} tests lancés depuis S33D au plus. "
                            f"Désactivez-en un, faites-le lancer par un de vos agents (illimité), ou {UPGRADE}.",
                            lim.public_tests, plan.code)


# ── pages de statut ────────────────────────────────────────────────────────────

async def check_status_page(conn, org_id: int) -> None:
    plan = await get_plan(org_id, conn)
    cap = plan.limits.status_pages
    if cap is None:
        return
    row = await fetch_one(conn, "SELECT count(*) AS n FROM status_pages WHERE org_id = %s", (org_id,))
    if (row or {}).get("n", 0) >= cap:
        raise PlanLimit("status_pages", f"Formule {_name(plan)} : {cap} page de statut au plus ; {UPGRADE}.",
                        cap, plan.code)


# ── explications et post-mortem par l'IA ───────────────────────────────────────

async def explanations_this_month(conn, org_id: int, usage) -> int:
    now = datetime.now(timezone.utc)
    first = now.date().replace(day=1)
    key = (org_id, first)
    stored = _month_db.get(key)
    if stored is None:
        row = await fetch_one(conn, "SELECT coalesce(sum(explanations), 0)::bigint AS n FROM usage_daily "
                                    "WHERE org_id = %s AND day >= %s", (org_id, first))
        stored = int((row or {}).get("n") or 0)
        _month_db.set(key, stored)
    pending = sum(v[usage_index("explanations")] for (o, d), v in usage.pending.items() if o == org_id and d >= first)
    return stored + pending


def usage_index(name: str) -> int:
    from .ingest.usage import FIELDS
    return FIELDS.index(name)


async def check_explanation(conn, org_id: int, usage) -> None:
    plan = await get_plan(org_id, conn)
    cap = plan.limits.explanations_per_month
    if cap is None:
        return
    used = await explanations_this_month(conn, org_id, usage)
    if used >= cap:
        raise PlanLimit("explanations_per_month",
                        f"Formule {_name(plan)} : {cap} explications ou post-mortem par l'IA de S33D et par mois, "
                        f"atteints ; de nouveau disponibles le 1er du mois prochain, ou {UPGRADE}.", cap, plan.code)
