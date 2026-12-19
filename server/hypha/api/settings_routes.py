"""Réglages (contrat §§ 7, 18) : clés d'API, canaux de notification, membres, installation de l'agent."""
import asyncio
import re
from urllib.parse import urlsplit

from fastapi import APIRouter, Body, Depends, Request
from pydantic import BaseModel, ConfigDict, Field

from .. import audit, plans
from ..auth import accounts
from ..auth.passwords import hash_password
from ..auth.principal import Principal, admin, viewer
from ..db import fetch_all, fetch_one
from ..errors import ApiError, bad_request, forbidden, not_found
from ..monitors import notify
from ..push import service as push
from ..runtime import rt
from ..synthetics.netguard import TargetRefused
from ..util import jdump
from . import fleet
from .common import done, ok

router = APIRouter()

KEY_FIELDS = "id, name, kind, prefix, created_at, last_used_at, revoked_at, created_by"
CHANNEL_FIELDS = "id, kind, name, config, enabled, created_at"
CHANNEL_KINDS = ("email", "webhook", "slack", "teams", "telegram", "discord", "googlechat", "mattermost", "ntfy",
                 "pagerduty", "opsgenie", "push", "glpi", "servicenow", "jira", "itop", "znuny", "redmine")
PUSH_MAX_USERS = 50
SECRET_FIELDS = ("headers", "bot_token", "routing_key", "api_key", "token", "app_token", "user_token",
                 "password", "client_secret", "api_token", "pat")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_TELEGRAM_TOKEN_RE = re.compile(r"^\d{3,15}:[A-Za-z0-9_-]{20,100}$")
_TELEGRAM_CHAT_RE = re.compile(r"^(-?\d{1,20}|@[A-Za-z0-9_]{4,64})$")
_NTFY_TOPIC_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_PAGERDUTY_KEY_RE = re.compile(r"^[A-Za-z0-9]{32}$")
_OPSGENIE_KEY_RE = re.compile(r"^[A-Za-z0-9-]{20,64}$")
_GLPI_TOKEN_RE = re.compile(r"^[A-Za-z0-9]{20,100}$")
KEY_PLACEHOLDER = "<HYPHA_API_KEY>"


# ── clés ───────────────────────────────────────────────────────────────────────

@router.get("/keys")
async def list_keys(p: Principal = Depends(admin)):
    async with rt().db.reader() as conn:
        return ok(await fetch_all(conn, f"SELECT {KEY_FIELDS} FROM api_keys WHERE org_id = %s "
                                        "ORDER BY revoked_at IS NOT NULL, created_at DESC", (p.org_id,)))


class KeyIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    kind: str = Field("ingest", pattern="^(ingest|app)$")


@router.post("/keys")
async def create_key(body: KeyIn, request: Request, p: Principal = Depends(admin)):
    async with rt().db.writer() as conn:
        row, key = await accounts.create_api_key(conn, p.org_id, body.name.strip(), body.kind, p.user_id)
        await audit.record(conn, org_id=p.org_id, principal=p, action="create", object_type="key", object_id=row["id"],
                           summary=f"clé {body.kind} « {row['name']} » créée ({row['prefix']}…)",
                           after={"name": row["name"], "kind": row["kind"], "prefix": row["prefix"]}, request=request)
    # La clé entière n'existe qu'ici : elle n'est stockée qu'en empreinte sha256.
    return ok({**row, "key": key}, 201)


@router.delete("/keys/{key_id}")
async def revoke_key(key_id: int, request: Request, p: Principal = Depends(admin)):
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, "UPDATE api_keys SET revoked_at = coalesce(revoked_at, now()) "
                                    "WHERE org_id = %s AND id = %s RETURNING key_hash, name, kind, prefix",
                              (p.org_id, key_id))
        if row is None:
            raise not_found("clé introuvable")
        await audit.record(conn, org_id=p.org_id, principal=p, action="revoke", object_type="key", object_id=key_id,
                           summary=f"clé {row['kind']} « {row['name']} » révoquée ({row['prefix']}…)", request=request)
    # Ce nœud oublie la clé tout de suite ; les autres au plus tard après 60 s (durée du cache).
    rt().ingest_keys.pop(bytes(row["key_hash"]))
    rt().app_keys.pop(bytes(row["key_hash"]))
    return done()


# ── canaux ─────────────────────────────────────────────────────────────────────

def _url(value, https_only: bool) -> str:
    if not isinstance(value, str) or len(value) > 2000:
        raise ValueError("config.url est obligatoire")
    parts = urlsplit(value)
    schemes = ("https",) if https_only else ("http", "https")
    if parts.scheme not in schemes or not parts.hostname:
        raise ValueError("config.url doit être une URL " + ("https://" if https_only else "http(s)://"))
    return value


def _match(value, regex, what: str) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        value = str(value)
    if not isinstance(value, str) or not regex.match(value.strip()):
        raise ValueError(what)
    return value.strip()


CHANNEL_LANGS = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh",
                 "nl", "sv", "nb", "cs", "hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko")


def validate_channel(kind: str, config) -> dict:
    """Configuration validée du canal, plus sa langue de messages (config.lang, absente = français ; le push suit
    la langue de chaque appareil)."""
    out = _validate_channel(kind, config)
    lang = config.get("lang") if isinstance(config, dict) else None
    if lang not in (None, "", "fr"):
        if lang not in CHANNEL_LANGS or kind == "push":
            raise ValueError(f"config.lang attendu : {'|'.join(CHANNEL_LANGS)} (sans objet pour push)")
        out["lang"] = lang
    return out


def _validate_channel(kind: str, config) -> dict:
    if kind not in CHANNEL_KINDS:
        raise ValueError(f"kind attendu : {'|'.join(CHANNEL_KINDS)}")
    if not isinstance(config, dict):
        raise ValueError("config doit être un objet")
    if kind == "email":
        to = config.get("to")
        if isinstance(to, str):
            to = [to]
        if not isinstance(to, list) or not to or len(to) > 20 or not all(
                isinstance(a, str) and _EMAIL_RE.match(a) for a in to):
            raise ValueError("config.to : liste d'adresses e-mail (20 au plus)")
        return {"to": to}
    if kind == "webhook":
        headers = config.get("headers", {}) or {}
        if not isinstance(headers, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in headers.items()):
            raise ValueError("config.headers doit être un objet {nom: valeur texte}")
        return {"url": _url(config.get("url"), False), "headers": headers}
    if kind == "telegram":
        return {"bot_token": _match(config.get("bot_token"), _TELEGRAM_TOKEN_RE,
                                    "config.bot_token : jeton du robot Telegram (123456:ABC…)"),
                "chat_id": _match(config.get("chat_id"), _TELEGRAM_CHAT_RE,
                                  "config.chat_id : identifiant numérique ou @canal")}
    if kind == "ntfy":
        out = {"url": _url(config.get("url") or "https://ntfy.sh", False),
               "topic": _match(config.get("topic"), _NTFY_TOPIC_RE, "config.topic : 1 à 64 caractères A-Z a-z 0-9 _ -")}
        token = config.get("token")
        if token:
            if not isinstance(token, str) or len(token) > 200:
                raise ValueError("config.token : jeton d'accès ntfy (texte)")
            out["token"] = token
        return out
    if kind == "pagerduty":
        return {"routing_key": _match(config.get("routing_key"), _PAGERDUTY_KEY_RE,
                                      "config.routing_key : clé d'intégration Events API v2 (32 caractères)")}
    if kind == "push":
        # Destinataires : tout l'espace, ou des membres nommés (ids) ; leurs appareils abonnés reçoivent.
        if config.get("all") is True:
            return {"all": True}
        users = config.get("users")
        if not isinstance(users, list) or not users or len(users) > PUSH_MAX_USERS or not all(
                isinstance(u, int) and not isinstance(u, bool) and u > 0 for u in users):
            raise ValueError(f"config.users : liste d'identifiants de membres (1 à {PUSH_MAX_USERS}), ou config.all = true")
        return {"users": sorted(set(users))}
    if kind == "opsgenie":
        region = config.get("region", "eu")
        if region not in ("eu", "us"):
            raise ValueError("config.region attendu : eu|us")
        return {"api_key": _match(config.get("api_key"), _OPSGENIE_KEY_RE, "config.api_key : clé d'API Opsgenie"),
                "region": region}
    if kind in ("servicenow", "jira", "itop", "znuny", "redmine"):
        return _validate_ticket_tool(kind, config)
    if kind == "glpi":
        # API REST de GLPI : adresse (…/apirest.php), jeton de l'application et jeton d'API d'un utilisateur ;
        # entité, catégorie, source de la demande et type (1 incident, 2 demande) facultatifs.
        out = {"url": _url(config.get("url"), False),
               "app_token": _match(config.get("app_token"), _GLPI_TOKEN_RE, "config.app_token : jeton du client d'API de GLPI"),
               "user_token": _match(config.get("user_token"), _GLPI_TOKEN_RE,
                                    "config.user_token : jeton d'API de l'utilisateur GLPI (Préférences › Clés d'accès distant)")}
        for key in ("entities_id", "itilcategories_id", "requesttypes_id"):
            v = config.get(key)
            if v in (None, ""):
                continue
            if isinstance(v, str) and v.strip().isdigit():
                v = int(v.strip())
            if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v < 10 ** 9:
                raise ValueError(f"config.{key} : identifiant numérique GLPI")
            out[key] = v
        t = config.get("ticket_type", 1)
        if isinstance(t, str) and t.strip().isdigit():
            t = int(t.strip())
        if t not in (1, 2):
            raise ValueError("config.ticket_type attendu : 1 (incident) ou 2 (demande)")
        out["ticket_type"] = t
        return {**out, **_ticket_common(config, "ALERT")}
    # slack, teams, discord, googlechat, mattermost : un webhook entrant en https.
    return {"url": _url(config.get("url"), True)}


def _text_field(config: dict, key: str, what: str, max_len: int = 200, required: bool = False,
                regex: re.Pattern | None = None) -> str | None:
    v = config.get(key)
    if v in (None, ""):
        if required:
            raise ValueError(what)
        return None
    if not isinstance(v, str) or len(v.strip()) > max_len or (regex and not regex.match(v.strip())):
        raise ValueError(what)
    return v.strip()


_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")


def _ticket_common(config: dict, default_min: str = "ALERT") -> dict:
    """Réglages communs aux outils de tickets (§§ 57, 58) : seuil d'ouverture, maintenances en changements."""
    min_state = config.get("min_state") or default_min
    if min_state not in ("ALERT", "WARN"):
        raise ValueError("config.min_state attendu : ALERT|WARN")
    out = {"min_state": min_state}
    m = config.get("maintenances", False)
    if not isinstance(m, bool):
        raise ValueError("config.maintenances : vrai ou faux")
    if m:
        out["maintenances"] = True
    return out


def _int_field(config: dict, key: str, what: str, required: bool = False, lo: int = 0, hi: int = 10 ** 9) -> int | None:
    v = config.get(key)
    if v in (None, ""):
        if required:
            raise ValueError(what)
        return None
    if isinstance(v, str) and v.strip().isdigit():
        v = int(v.strip())
    if isinstance(v, bool) or not isinstance(v, int) or not lo <= v < hi:
        raise ValueError(what)
    return v


def _validate_ticket_tool(kind: str, config: dict) -> dict:
    """Outils de tickets (contrat §§ 57, 58) : adresse, accès, seuil d'ouverture et réglages de résolution. Les outils
    hébergés chez le client (iTop, Znuny, Redmine, comme GLPI) admettent http ; ServiceNow et Jira exigent https."""
    out: dict = {"url": _url(config.get("url"), kind in ("servicenow", "jira")), **_ticket_common(config)}
    if kind == "redmine":
        out["api_key"] = _text_field(config, "api_key", "config.api_key : clé d'API du compte Redmine", 200, True)
        out["project"] = _text_field(config, "project", "config.project : identifiant du projet Redmine", 100, True,
                                     _SLUG_RE)
        for key in ("tracker_id", "incident_tracker_id", "change_tracker_id", "resolve_status_id", "new_status_id"):
            v = _int_field(config, key, f"config.{key} : identifiant numérique Redmine", lo=1)
            if v:
                out[key] = v
        return out
    if kind == "itop":
        out["username"] = _text_field(config, "username", "config.username : compte iTop (profil REST)", required=True)
        out["password"] = _text_field(config, "password", "config.password : mot de passe du compte", 500, True)
        out["org_id"] = _int_field(config, "org_id", "config.org_id : identifiant de l'organisation iTop", True, 1)
        # Une demande iTop « nouvelle » ne se résout pas : HYPHA l'affecte d'abord à cette équipe et à cet agent
        # (chemin éprouvé contre iTop 3.2.2 ; sans eux, ev_resolve n'existe pas dans l'état « new »).
        out["team_id"] = _int_field(config, "team_id", "config.team_id : identifiant de l'équipe iTop qui reçoit les demandes", True, 1)
        out["agent_id"] = _int_field(config, "agent_id", "config.agent_id : identifiant de l'agent iTop, membre de l'équipe", True, 1)
        # Le demandeur est obligatoire sur une demande iTop (chemin éprouvé contre iTop 3.2.2 avec un demandeur).
        out["caller_id"] = _int_field(config, "caller_id", "config.caller_id : identifiant de la personne qui fait la demande", True, 1)
        for key in ("service_id", "servicesubcategory_id"):
            v = _int_field(config, key, f"config.{key} : identifiant numérique iTop", lo=1)
            if v:
                out[key] = v
        for key in ("class", "incident_class", "change_class"):
            v = _text_field(config, key, f"config.{key} : nom de classe iTop", 64, regex=_NAME_RE)
            if v:
                out[key] = v
        v = _text_field(config, "resolve_stimulus", "config.resolve_stimulus : stimulus iTop (ev_…)", 40,
                        regex=re.compile(r"^ev_[a-z_]{1,36}$"))
        if v:
            out["resolve_stimulus"] = v
        v = _text_field(config, "resolution_code", "config.resolution_code : code de résolution iTop", 100)
        if v:
            out["resolution_code"] = v
        v = _int_field(config, "impact", "config.impact attendu : 1, 2 ou 3", lo=1, hi=4)
        if v:
            out["impact"] = v
        return out
    if kind == "znuny":
        out["username"] = _text_field(config, "username", "config.username : identifiant de l'agent Znuny", required=True)
        out["password"] = _text_field(config, "password", "config.password : mot de passe de l'agent", 500, True)
        v = _text_field(config, "webservice", "config.webservice : nom du service web Znuny", 100, regex=_SLUG_RE)
        if v:
            out["webservice"] = v
        out["queue"] = _text_field(config, "queue", "config.queue : file Znuny (ex. Raw)", 200) or "Raw"
        # TicketCreate exige un client existant (ou une adresse) : éprouvé contre Znuny 7.3.8 avec un utilisateur client.
        out["customer_user"] = _text_field(config, "customer_user",
                                           "config.customer_user : identifiant d'un utilisateur client Znuny ou adresse e-mail",
                                           required=True)
        for key in ("ticket_type", "incident_type", "change_type", "new_state", "resolve_state"):
            v = _text_field(config, key, f"config.{key} : texte de 200 caractères au plus")
            if v:
                out[key] = v
        return out
    if kind == "servicenow":
        auth = config.get("auth") or "basic"
        if auth not in ("basic", "oauth"):
            raise ValueError("config.auth attendu : basic|oauth")
        out["auth"] = auth
        if auth == "basic":
            out["username"] = _text_field(config, "username", "config.username : compte de l'instance", required=True)
            out["password"] = _text_field(config, "password", "config.password : mot de passe du compte", 500, True)
        else:
            out["client_id"] = _text_field(config, "client_id", "config.client_id : identifiant du client OAuth", required=True)
            out["client_secret"] = _text_field(config, "client_secret", "config.client_secret : secret du client OAuth",
                                               500, True)
        for key in ("assignment_group", "caller_id", "category", "close_code", "change_type"):
            v = _text_field(config, key, f"config.{key} : texte de 200 caractères au plus")
            if v:
                out[key] = v
        rs = config.get("resolve_state")
        if rs not in (None, ""):
            rs = str(rs).strip()
            if not rs.isdigit() or len(rs) > 3:
                raise ValueError("config.resolve_state : valeur numérique de l'état « résolu » (6 par défaut)")
            out["resolve_state"] = rs
        return out
    deployment = config.get("deployment") or "cloud"
    if deployment not in ("cloud", "datacenter"):
        raise ValueError("config.deployment attendu : cloud|datacenter")
    out["deployment"] = deployment
    if deployment == "cloud":
        out["email"] = _text_field(config, "email", "config.email : adresse du compte Atlassian", 254, True, _EMAIL_RE)
        out["api_token"] = _text_field(config, "api_token", "config.api_token : jeton d'API du compte", 500, True)
    else:
        out["pat"] = _text_field(config, "pat", "config.pat : jeton d'accès personnel", 500, True)
    out["project_key"] = _text_field(config, "project_key", "config.project_key : clé du projet (ex. OPS)", 30, True,
                                     re.compile(r"^[A-Z][A-Z0-9_]{0,29}$"))
    out["issue_type"] = _text_field(config, "issue_type", "config.issue_type : nom du type de ticket", 100) or "Task"
    for key in ("resolve_transition", "resolution", "incident_issue_type", "change_issue_type"):
        v = _text_field(config, key, f"config.{key} : texte de 100 caractères au plus", 100)
        if v:
            out[key] = v
    return out


def _redact(row: dict, p: Principal) -> dict:
    """Une URL de webhook, un jeton ou une clé valent un secret : seuls les administrateurs les voient."""
    if p.at_least("admin"):
        return row
    cfg = dict(row.get("config") or {})
    if "url" in cfg:
        parts = urlsplit(cfg["url"])
        cfg["url"] = f"{parts.scheme}://{parts.hostname}/…"
    for key in SECRET_FIELDS:
        cfg.pop(key, None)
    return {**row, "config": cfg}


class ChannelIn(BaseModel):
    kind: str
    name: str = Field(min_length=1, max_length=200)
    config: dict = Field(default_factory=dict)
    enabled: bool = True


@router.get("/channels")
async def list_channels(p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        rows = await fetch_all(conn, f"SELECT {CHANNEL_FIELDS} FROM notification_channels WHERE org_id = %s "
                                     "ORDER BY name, id", (p.org_id,))
    return ok([_redact(r, p) for r in rows])


async def _check_push_members(conn, org_id: int, kind: str, config: dict) -> None:
    """Un canal push ne nomme que des membres de l'espace."""
    if kind != "push" or not config.get("users"):
        return
    rows = await fetch_all(conn, "SELECT user_id FROM memberships WHERE org_id = %s AND user_id = ANY(%s::bigint[])",
                           (org_id, config["users"]))
    missing = sorted(set(config["users"]) - {r["user_id"] for r in rows})
    if missing:
        raise bad_request(f"config.users : pas membres de l'espace : {', '.join(map(str, missing))}", "invalid_channel")


async def _email_outside_members(conn, org_id: int, kind: str, config: dict) -> list[str]:
    """Adresses d'un canal e-mail qui ne sont pas celles d'un membre de l'espace, en SaaS et en formule
    Découverte seulement (vide sinon).

    Sans cette règle, tout compte S33D ouvrait un espace à sa première connexion, créait un canal vers vingt
    adresses de son choix et répétait « Tester » : le courrier partait par le SMTP de S33D, sous notre nom,
    portant un nom de canal qu'il écrivait. Une formule payante garde les adresses libres (client identifié
    par son paiement) ; l'auto-hébergé envoie par son propre SMTP. Un compte réservé par invitation
    (`invite:`) n'est pas un membre tant qu'il ne s'est pas connecté avec une adresse vérifiée."""
    if kind != "email" or not rt().settings.saas:
        return []
    if not (await plans.get_plan(org_id, conn)).limited:
        return []
    rows = await fetch_all(conn, "SELECT lower(u.email) AS email FROM memberships m JOIN users u ON u.id = m.user_id "
                                 "WHERE m.org_id = %s AND u.email IS NOT NULL AND u.sub NOT LIKE 'invite:%%'",
                           (org_id,))
    known = {r["email"] for r in rows}
    return sorted({a for a in (config.get("to") or []) if a.lower() not in known})


def _members_only_detail(outside: list[str]) -> str:
    return ("config.to : en formule Découverte, un canal e-mail ne s'adresse qu'aux membres de l'espace "
            f"(invitation acceptée) : {', '.join(outside)}")


async def _check_email_members(conn, org_id: int, kind: str, config: dict) -> None:
    outside = await _email_outside_members(conn, org_id, kind, config)
    if outside:
        raise bad_request(_members_only_detail(outside), "invalid_channel")


@router.post("/channels")
async def create_channel(body: ChannelIn, request: Request, p: Principal = Depends(admin)):
    try:
        config = validate_channel(body.kind, body.config)
    except ValueError as e:
        raise bad_request(str(e), "invalid_channel")
    async with rt().db.writer() as conn:
        await _check_push_members(conn, p.org_id, body.kind, config)
        await _check_email_members(conn, p.org_id, body.kind, config)
        row = await fetch_one(conn, f"""
            INSERT INTO notification_channels (org_id, kind, name, config, enabled)
            VALUES (%s, %s, %s, %s::jsonb, %s) RETURNING {CHANNEL_FIELDS}
        """, (p.org_id, body.kind, body.name.strip(), jdump(config), body.enabled))
        await audit.record(conn, org_id=p.org_id, principal=p, action="create", object_type="channel",
                           object_id=row["id"], summary=f"canal {body.kind} « {row['name']} » créé",
                           after={"kind": body.kind, "name": row["name"], "config": config, "enabled": body.enabled},
                           request=request)
    return ok(row, 201)


async def _update_channel(channel_id: int, data: dict, p: Principal, request: Request):
    async with rt().db.writer() as conn:
        cur = await fetch_one(conn, f"SELECT {CHANNEL_FIELDS} FROM notification_channels WHERE org_id = %s AND id = %s",
                              (p.org_id, channel_id))
        if cur is None:
            raise not_found("canal introuvable")
        kind = data.get("kind", cur["kind"])
        name = data.get("name", cur["name"])
        enabled = data.get("enabled", cur["enabled"])
        if not isinstance(name, str) or not name.strip() or not isinstance(enabled, bool):
            raise bad_request("name (texte) et enabled (booléen) attendus", "invalid_channel")
        try:
            config = validate_channel(kind, data.get("config", cur["config"]))
        except ValueError as e:
            raise bad_request(str(e), "invalid_channel")
        await _check_push_members(conn, p.org_id, kind, config)
        await _check_email_members(conn, p.org_id, kind, config)
        row = await fetch_one(conn, f"""
            UPDATE notification_channels SET kind = %s, name = %s, config = %s::jsonb, enabled = %s
             WHERE org_id = %s AND id = %s RETURNING {CHANNEL_FIELDS}
        """, (kind, name.strip(), jdump(config), enabled, p.org_id, channel_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="channel",
                           object_id=channel_id, summary=f"canal {kind} « {name.strip()} » modifié",
                           before={k: cur[k] for k in ("kind", "name", "config", "enabled")},
                           after={"kind": kind, "name": name.strip(), "config": config, "enabled": enabled},
                           request=request)
    return ok(row)


async def _delete_channel(channel_id: int, p: Principal, request: Request):
    async with rt().db.writer() as conn:
        row = await fetch_one(conn, "DELETE FROM notification_channels WHERE org_id = %s AND id = %s "
                                    "RETURNING id, kind, name", (p.org_id, channel_id))
        if row is None:
            raise not_found("canal introuvable")
        # Un moniteur ne doit pas garder l'id d'un canal disparu.
        await conn.execute("UPDATE monitors SET channel_ids = array_remove(channel_ids, %s::bigint) "
                           "WHERE org_id = %s AND %s::bigint = ANY(channel_ids)", (channel_id, p.org_id, channel_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="delete", object_type="channel",
                           object_id=channel_id, summary=f"canal {row['kind']} « {row['name']} » supprimé",
                           before=row, request=request)
    return done()


@router.put("/channels/{channel_id}")
async def update_channel(channel_id: int, request: Request, data: dict = Body(...), p: Principal = Depends(admin)):
    return await _update_channel(channel_id, data, p, request)


@router.put("/channels")
async def update_channel_body(request: Request, data: dict = Body(...), p: Principal = Depends(admin)):
    if not isinstance(data.get("id"), int):
        raise bad_request("id du canal attendu dans le corps (ou PUT /channels/{id})")
    return await _update_channel(data["id"], data, p, request)


@router.delete("/channels/{channel_id}")
async def delete_channel(channel_id: int, request: Request, p: Principal = Depends(admin)):
    return await _delete_channel(channel_id, p, request)


@router.delete("/channels")
async def delete_channel_query(id: int, request: Request, p: Principal = Depends(admin)):
    return await _delete_channel(id, p, request)


@router.post("/channels/{channel_id}/test")
async def test_channel(channel_id: int, request: Request, p: Principal = Depends(admin)):
    """Envoie un message d'essai, un seul essai (pas de reprise) : rend {ok, detail}."""
    runtime = rt()
    settings = runtime.settings
    async with runtime.db.reader() as conn:
        channel = await fetch_one(conn, "SELECT id, kind, name, config FROM notification_channels "
                                        "WHERE org_id = %s AND id = %s", (p.org_id, channel_id))
        if channel is None:
            raise not_found("canal introuvable")
        org = await fetch_one(conn, "SELECT settings FROM orgs WHERE id = %s", (p.org_id,))
        # Relu à l'essai : un canal écrit avant la règle, ou dont un membre est parti depuis.
        outside = await _email_outside_members(conn, p.org_id, channel["kind"], channel.get("config") or {})
    allow = settings.allow_private_targets or bool(((org or {}).get("settings") or {}).get("allow_private_targets"))
    who = p.email or (f"clé:{p.app_key_id}" if p.app_key_id else "")
    notice = notify.Notice(channel, {"id": 0, "name": "Essai de canal", "type": "test"}, "*", "OK", None, None,
                           f"Message d'essai envoyé depuis HYPHA par {who}. Si vous le lisez, le canal "
                           f"« {channel['name']} » fonctionne.", settings.public_url, allow_private=allow, kind="test",
                           dedup_key=f"test:{channel_id}")
    try:
        if outside:
            raise TargetRefused(_members_only_detail(outside))
        async with notify.make_client() as client:
            detail = await notify.send(settings, client, notice)
        result = {"ok": True, "detail": detail or "message d'essai envoyé"}
    except TargetRefused as e:
        result = {"ok": False, "detail": f"adresse refusée : {e}"}
    except push.PushRefused as e:
        result = {"ok": False, "detail": str(e)}
    except Exception as e:
        result = {"ok": False, "detail": str(e) or type(e).__name__}
    async with runtime.db.writer() as conn:
        await audit.record(conn, org_id=p.org_id, principal=p, action="test", object_type="channel",
                           object_id=channel_id, summary=f"essai du canal {channel['kind']} « {channel['name']} » : "
                           + ("réussi" if result["ok"] else "échec"), after=result, request=request)
    return ok(result)


# ── membres ────────────────────────────────────────────────────────────────────

MEMBER_SQL = """
    SELECT u.id AS user_id, u.email, u.name, m.role, m.created_at, u.last_login_at,
           (u.sub LIKE 'invite:%%') AS pending,
           CASE WHEN u.sub LIKE 'local:%%' THEN substr(u.sub, 7) END AS login
      FROM memberships m JOIN users u ON u.id = m.user_id
     WHERE m.org_id = %s
"""


@router.get("/org/members")
async def list_members(p: Principal = Depends(viewer)):
    async with rt().db.reader() as conn:
        return ok(await fetch_all(conn, MEMBER_SQL + " ORDER BY u.email NULLS LAST, u.id", (p.org_id,)))


class MemberIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    role: str = Field("member", pattern="^(owner|admin|member|viewer)$")
    login: str | None = Field(None, min_length=1, max_length=100, pattern=r"^[a-z0-9._\-]+$")
    password: str | None = Field(None, min_length=8, max_length=500)
    name: str | None = Field(None, max_length=200)


MEMBERS_LOCK = 7268011     # pg_advisory_xact_lock : une écriture de membres à la fois par espace

TARGET_SQL = """
    SELECT m.role, u.email, u.name, u.sub,
           (SELECT count(*) FROM memberships m2 WHERE m2.user_id = u.id AND m2.org_id <> m.org_id) AS autres
      FROM memberships m JOIN users u ON u.id = m.user_id
     WHERE m.org_id = %s AND m.user_id = %s
"""


def _account_kind(sub: str | None) -> str:
    """local : compte à mot de passe (auto-hébergé) ; invite : invitation en attente ; sso : compte du
    fournisseur d'identité, dont le nom et l'adresse sont réécrits à chaque connexion (accounts.oidc_login)."""
    sub = sub or ""
    return "local" if sub.startswith("local:") else "invite" if sub.startswith("invite:") else "sso"


async def _lock_members(conn, org_id: int) -> None:
    # Le décompte des owners et l'écriture qui suit se tiennent : deux admins ne retirent pas chacun l'un
    # des deux derniers owners en même temps.
    await conn.execute("SELECT pg_advisory_xact_lock(%s, (%s)::int)", (MEMBERS_LOCK, int(org_id) % 2_000_000_000))


async def _other_owners(conn, org_id: int, user_id: int) -> int:
    row = await fetch_one(conn, "SELECT count(*) AS n FROM memberships WHERE org_id = %s AND role = 'owner' "
                                "AND user_id <> %s", (org_id, user_id))
    return int(row["n"]) if row else 0


async def _cached_by(conn, user_id: int) -> tuple[list[bytes], list[str]]:
    """Empreintes des clés `app` et sessions du compte : ce nœud les oublie après l'écriture (rôle ou
    accès changés) ; les autres nœuds au plus tard après la durée de leur cache (60 s, 5 s)."""
    keys = await fetch_all(conn, "SELECT key_hash FROM api_keys WHERE created_by = %s AND kind = 'app'", (user_id,))
    sids = await fetch_all(conn, "SELECT id FROM sessions WHERE user_id = %s", (user_id,))
    return [bytes(k["key_hash"]) for k in keys], [s["id"] for s in sids]


def _forget(key_hashes: list[bytes], sids: list[str]) -> None:
    runtime = rt()
    for digest in key_hashes:
        runtime.app_keys.pop(digest)
    for sid in sids:
        runtime.sessions.pop(sid)


@router.post("/org/members")
async def add_member(body: MemberIn, request: Request, p: Principal = Depends(admin)):
    if body.role == "owner" and p.role != "owner":
        raise forbidden("seul un owner nomme un autre owner")
    email = body.email.strip().lower()
    if not _EMAIL_RE.match(email):
        raise bad_request("adresse e-mail invalide")
    runtime = rt()
    async with runtime.db.writer() as conn:
        await _lock_members(conn, p.org_id)
        if body.login and body.password:
            if runtime.settings.saas:
                raise bad_request("les comptes locaux n'existent qu'en auto-hébergé")
            # Jamais le mot de passe d'un compte qui existe déjà : un admin prendrait la place de son
            # titulaire, owner compris, dans cet espace comme dans les autres. Modifier un compte local
            # passe par PUT /org/members/{id}, avec ses gardes.
            if await fetch_one(conn, "SELECT id FROM users WHERE sub = %s", ("local:" + body.login,)):
                raise ApiError(409, "login_taken", "cet identifiant existe déjà")
            pw_hash = await asyncio.to_thread(hash_password, body.password)
            user_id = await accounts.upsert_local_user(conn, body.login, pw_hash, email, body.name)
        else:
            # Toujours le compte réservé, jamais un compte existant retrouvé par son adresse : celle-ci a pu
            # venir d'un fournisseur ou d'un fournisseur d'identité qui ne l'a pas vérifiée. La connexion SSO
            # dont l'adresse est vérifiée le reprend (nouveau compte) ou en reçoit les adhésions (compte
            # existant) : accounts.oidc_login.
            row = await fetch_one(conn, "INSERT INTO users (sub, email, name) VALUES (%s, %s, %s) "
                                        "ON CONFLICT (sub) DO UPDATE SET email = EXCLUDED.email RETURNING id",
                                  ("invite:" + email, email, body.name))
            user_id = row["id"]
        before = await fetch_one(conn, "SELECT role FROM memberships WHERE org_id = %s AND user_id = %s",
                                 (p.org_id, user_id))
        if before and before["role"] == "owner" and p.role != "owner":
            raise forbidden("seul un owner modifie un owner", "owner_required")
        await accounts.add_membership(conn, p.org_id, user_id, body.role)
        member = await fetch_one(conn, MEMBER_SQL + " AND u.id = %s", (p.org_id, user_id))
        await audit.record(conn, org_id=p.org_id, principal=p, action="update" if before else "create",
                           object_type="member", object_id=user_id,
                           summary=f"membre {email} : rôle {body.role}" + (f" (avant {before['role']})" if before else ""),
                           before=before, after={"email": email, "role": body.role, "login": body.login},
                           request=request)
    return ok(member, 201)


class MemberUpdate(BaseModel):
    """Champs absents : inchangés. Nom, adresse et mot de passe : comptes locaux (et nom d'une invitation)
    seulement ; ceux d'un compte SSO viennent de son fournisseur d'identité à chaque connexion."""
    model_config = ConfigDict(extra="forbid")
    role: str | None = Field(None, pattern="^(owner|admin|member|viewer)$")
    name: str | None = Field(None, max_length=200)
    email: str | None = Field(None, min_length=3, max_length=320)
    password: str | None = Field(None, min_length=8, max_length=500)


@router.put("/org/members/{user_id}")
async def update_member(user_id: int, body: MemberUpdate, request: Request, p: Principal = Depends(admin)):
    fields = body.model_dump(exclude_none=True)
    if not fields:
        raise bad_request("rien à modifier")
    email = fields["email"].strip().lower() if "email" in fields else None
    if email is not None and not _EMAIL_RE.match(email):
        raise bad_request("adresse e-mail invalide")
    if "password" in fields and p.session_id is None:
        raise forbidden("session interactive requise : une clé d'application ne change pas un mot de passe",
                        "session_required")
    pw_hash = await asyncio.to_thread(hash_password, body.password) if body.password else None
    async with rt().db.writer() as conn:
        await _lock_members(conn, p.org_id)
        t = await fetch_one(conn, TARGET_SQL, (p.org_id, user_id))
        if t is None:
            raise not_found("membre introuvable")
        kind = _account_kind(t["sub"])
        role = fields.get("role", t["role"])
        if p.role != "owner" and (t["role"] == "owner" or role == "owner"):
            raise forbidden("seul un owner modifie un owner ou en nomme un", "owner_required")
        if t["role"] == "owner" and role != "owner" and await _other_owners(conn, p.org_id, user_id) == 0:
            raise bad_request("l'organisation garderait zéro owner", "last_owner")
        identity = [k for k in ("name", "email", "password") if k in fields]
        if identity:
            if kind == "sso":
                raise bad_request("le nom et l'adresse de ce compte viennent de son fournisseur d'identité",
                                  "identity_from_provider")
            if kind == "invite" and identity != ["name"]:
                raise bad_request("une invitation ne porte qu'un nom : pour une autre adresse, annulez-la et "
                                  "invitez de nouveau", "invite_name_only")
            # Un compte qui tient une place ailleurs n'appartient pas à cet espace seul : son admin n'en
            # change ni le nom, ni l'adresse, ni le mot de passe.
            if t["autres"]:
                raise forbidden("ce compte appartient aussi à une autre organisation", "account_shared")
        changes, before, after = [], {}, {}
        if role != t["role"]:
            await conn.execute("UPDATE memberships SET role = %s WHERE org_id = %s AND user_id = %s",
                               (role, p.org_id, user_id))
            changes.append(f"rôle {role} (avant {t['role']})")
            before["role"], after["role"] = t["role"], role
        if "name" in fields:
            name = fields["name"].strip() or None
            if name != t["name"]:
                await conn.execute("UPDATE users SET name = %s WHERE id = %s", (name, user_id))
                changes.append("nom")
                before["name"], after["name"] = t["name"], name
        if email is not None and email != t["email"]:
            await conn.execute("UPDATE users SET email = %s WHERE id = %s", (email, user_id))
            changes.append(f"adresse {email}")
            before["email"], after["email"] = t["email"], email
        key_hashes, sids = await _cached_by(conn, user_id)
        if pw_hash:
            await conn.execute("UPDATE users SET password_hash = %s WHERE id = %s", (pw_hash, user_id))
            # Les sessions ouvertes du compte se ferment, sauf celle qui fait le geste.
            closed = await fetch_all(conn, "DELETE FROM sessions WHERE user_id = %s AND id <> %s RETURNING id",
                                     (user_id, p.session_id or ""))
            changes.append(f"mot de passe changé, {len(closed)} session(s) fermée(s)")
            after["password"] = "changé"
        if changes:
            await audit.record(conn, org_id=p.org_id, principal=p, action="update", object_type="member",
                               object_id=user_id, summary=f"membre {t['email'] or user_id} : " + ", ".join(changes),
                               before=before, after=after, request=request)
        member = await fetch_one(conn, MEMBER_SQL + " AND u.id = %s", (p.org_id, user_id))
    _forget(key_hashes, sids)
    return ok(member)


@router.delete("/org/members/{user_id}")
async def remove_member(user_id: int, request: Request, p: Principal = Depends(admin)):
    """Retire la place du compte dans l'espace et révoque ses clés `app` de l'espace. Une invitation en
    attente, ou un compte local, qui ne tient plus aucune place est effacé ; un compte SSO reste (il
    appartient à la personne, et à son fournisseur d'identité)."""
    async with rt().db.writer() as conn:
        await _lock_members(conn, p.org_id)
        t = await fetch_one(conn, TARGET_SQL, (p.org_id, user_id))
        if t is None:
            raise not_found("membre introuvable")
        if t["role"] == "owner":
            if p.role != "owner":
                raise forbidden("seul un owner retire un owner", "owner_required")
            if await _other_owners(conn, p.org_id, user_id) == 0:
                raise bad_request("l'organisation garderait zéro owner", "last_owner")
        kind = _account_kind(t["sub"])
        key_hashes, sids = await _cached_by(conn, user_id)
        gone = kind in ("invite", "local") and not t["autres"]
        # Clés `app` : celles de cet espace ; toutes, si le compte part (une clé sans auteur prendrait le
        # rôle member, voir principal.py).
        revoked = await fetch_all(conn, "UPDATE api_keys SET revoked_at = now() WHERE created_by = %s AND kind = 'app' "
                                        "AND revoked_at IS NULL AND (org_id = %s OR %s) RETURNING id, prefix",
                                  (user_id, p.org_id, gone))
        await conn.execute("DELETE FROM memberships WHERE org_id = %s AND user_id = %s", (p.org_id, user_id))
        deleted = None
        if gone:
            deleted = await fetch_one(conn, "DELETE FROM users u WHERE u.id = %s "
                                            "AND (u.sub LIKE 'invite:%%' OR u.sub LIKE 'local:%%') "
                                            "AND NOT EXISTS (SELECT 1 FROM memberships m WHERE m.user_id = u.id) "
                                            "RETURNING u.id", (user_id,))
        summary = f"membre {t['email'] or user_id} retiré"
        if revoked:
            summary += f", {len(revoked)} clé(s) d'application révoquée(s) (" + ", ".join(
                f"{r['prefix']}…" for r in revoked) + ")"
        if deleted:
            summary += ", invitation annulée" if kind == "invite" else ", compte local supprimé"
        await audit.record(conn, org_id=p.org_id, principal=p, action="delete", object_type="member",
                           object_id=user_id, summary=summary,
                           before={"role": t["role"], "email": t["email"], "account": kind}, request=request)
    _forget(key_hashes, sids)
    return done()


# ── installation de l'agent ────────────────────────────────────────────────────

@router.get("/install")
async def install(p: Principal = Depends(viewer)):
    s = rt().settings
    url = s.public_url
    # La version publiée (version.txt), comme la mise à jour de la flotte : la valeur de la
    # configuration retarde dès qu'un agent est publié sans redéployer le serveur.
    version = fleet.published_version(s.install_dir) or s.agent_version
    custom = s.public_url != "https://hypha.s33d.fr"
    linux_env = f"HYPHA_API_KEY={KEY_PLACEHOLDER}" + (f" HYPHA_URL={url}" if custom else "")
    win_env = f"$env:HYPHA_API_KEY='{KEY_PLACEHOLDER}'; " + (f"$env:HYPHA_URL='{url}'; " if custom else "")
    # SYS_PTRACE et apparmor=unconfined : sans eux, l'agent en conteneur ne peut pas lire les
    # descripteurs des processus de l'hôte et ne rattache aucune connexion à son processus.
    docker = (f"docker run -d --name hypha-agent --restart unless-stopped --network host --pid host "
              f"--cap-add SYS_PTRACE --security-opt apparmor=unconfined "
              f"-v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro "
              f"-v /var/run/docker.sock:/var/run/docker.sock:ro "
              f"-v hypha-agent:/var/lib/hypha -e HYPHA_API_KEY={KEY_PLACEHOLDER} -e HYPHA_URL={url} "
              f"{s.agent_image}:{version}")
    return ok({
        "url": url,
        "linux": f"curl -fsSL {url}/install/install.sh | sudo {linux_env} bash",
        # install.sh reconnaît macOS (Apple Silicon et Intel) et pose le démon launchd.
        "macos": f"curl -fsSL {url}/install/install.sh | sudo {linux_env} bash",
        # PowerShell 5.1 (Windows Server 2016/2019) ne propose pas TLS 1.2 par défaut : sans ce
        # préfixe, le premier téléchargement échoue avant même que install.ps1 ne s'exécute.
        "windows": (f"[Net.ServicePointManager]::SecurityProtocol = "
                    f"[Net.ServicePointManager]::SecurityProtocol -bor 3072; "
                    f"{win_env}iwr -useb {url}/install/install.ps1 | iex"),
        "docker": docker,
        "version": version,
        "key_placeholder": KEY_PLACEHOLDER,
    })
