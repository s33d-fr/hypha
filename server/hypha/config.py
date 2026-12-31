"""Configuration lue dans l'environnement, complétée par un fichier `.env` s'il existe.

Le `.env` ne remplace jamais une variable déjà posée (systemd `EnvironmentFile`, docker `env_file`) :
l'environnement du processus reste la référence.
"""
import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

# server/hypha/config.py -> server/ -> racine du dépôt : le schéma vit à côté de server/.
SERVER_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA_DIR = SERVER_DIR.parent / "schema"


def _load_dotenv() -> None:
    candidates = []
    if os.environ.get("HYPHA_ENV_FILE"):
        candidates.append(Path(os.environ["HYPHA_ENV_FILE"]))
    candidates += [Path.cwd() / ".env", SERVER_DIR / ".env"]
    for path in candidates:
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            if key.startswith("export "):
                key = key[7:].strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            os.environ.setdefault(key, value)
        return


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _bool(name: str, default: bool) -> bool:
    raw = _env(name)
    if not raw:
        return default
    return raw.lower() in ("1", "true", "yes", "oui", "on")


def _int(name: str, default: int) -> int:
    raw = _env(name)
    return int(raw) if raw else default


@dataclass(frozen=True)
class Settings:
    mode: str
    db_write: str
    db_read: str
    db_migrate: str
    public_url: str
    listen_host: str
    listen_port: int
    secret: bytes
    oidc_issuer: str
    oidc_client_id: str
    oidc_client_secret: str
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    smtp_from: str
    smtp_security: str          # starttls | ssl | none
    admin_login: str
    admin_password: str
    org_name: str
    schema_dir: Path
    grant_to: str
    log_level: str
    access_log: bool
    trusted_proxies: str
    workers: int
    pool_min: int
    pool_max: int
    agent_version: str
    agent_image: str
    synthetics_location: str
    allow_private_targets: bool
    ingest_rate_per_min: int
    rum_rate_per_min: int
    intake_batch: bool          # envoi groupé des agents ; faux = 404, chaque agent revient aux routes simples
    llm_url: str                # API de type Ollama ; vide = explication des pannes coupée
    llm_model: str
    llm_timeout_s: float
    otel_endpoint: str          # relais OTLP/HTTP (agent local) ; vide = aucune trace du serveur
    otel_sample: float          # part des traces racines gardées (0 à 1)
    install_dir: str = "/product/hypha/www/install"     # binaires publiés de l'agent (version.txt, § 27)
    stripe_secret_key: str = field(default="", repr=False)      # SaaS seulement ; jamais journalisée
    stripe_webhook_secret: str = field(default="", repr=False)  # signature du webhook HYPHA (whsec_…)
    billing_open: bool = False      # HYPHA_FACTURATION=ouverte : les abonnements payants s'ouvrent
    # Notifications push (Web Push) : clé privée VAPID P-256 en base64url ; vide = canal push coupé.
    vapid_private_key: str = field(default="", repr=False)
    vapid_subject: str = ""         # contact VAPID (mailto: ou https:) ; défaut : HYPHA_PUBLIC_URL
    # Applications iOS et Android (push/native.py). Le serveur qui tient les clés APNs ou FCM de
    # l'application (hypha.s33d.fr) livre lui-même et sert de relais ; un autre serveur passe par le
    # relais nommé dans HYPHA_PUSH_RELAY (vide = notifications des applications coupées).
    apns_key: str = field(default="", repr=False)   # contenu de la clé .p8 (HYPHA_APNS_KEY_FILE)
    apns_key_id: str = ""
    apns_team_id: str = ""
    apns_topic: str = "fr.s33d.hypha"
    fcm_account: dict = field(default_factory=dict, repr=False)  # compte de service (HYPHA_FCM_ACCOUNT_FILE)
    push_relay: str = ""
    # Plafonds d'ingestion par espace (SaaS, hors formule interne ; 0 = sans plafond) : voir CAPS.
    caps: dict = field(default_factory=dict)
    rum_app_events_per_day: int = 0     # par application RUM et par jour UTC (0 = sans plafond)
    # Passe des comptes S33D supprimés (comptes_supprimes.py) : SaaS seulement, HYPHA_COMPTES_SUPPRIMES=non la coupe.
    deleted_accounts: bool = False
    # Agent d'astreinte (contrat § 55) : API compatible OpenAI ; vide = agent coupé sur ce serveur.
    oncall_llm_url: str = ""
    oncall_llm_model: str = ""
    oncall_llm_key: str = field(default="", repr=False)
    oncall_parallel: int = 2        # enquêtes menées en même temps
    oncall_orgs: tuple[int, ...] = ()   # espaces admis (vide = tous) : le modèle est partagé

    @property
    def billing_enabled(self) -> bool:
        """Facturation possible : SaaS avec une clé Stripe (l'auto-hébergé n'a ni formule ni Stripe)."""
        return self.saas and bool(self.stripe_secret_key)

    @property
    def explain_enabled(self) -> bool:
        return bool(self.llm_url and self.llm_model)

    @property
    def oncall_enabled(self) -> bool:
        return bool(self.oncall_llm_url and self.oncall_llm_model)

    def oncall_open(self, org_id: int) -> bool:
        return self.oncall_enabled and (not self.oncall_orgs or org_id in self.oncall_orgs)

    @property
    def saas(self) -> bool:
        return self.mode == "saas"

    @property
    def oidc_enabled(self) -> bool:
        return bool(self.oidc_issuer and self.oidc_client_id)

    @property
    def cookie_secure(self) -> bool:
        # Un auto-hébergé servi en http simple (réseau local) ne recevrait jamais un cookie Secure.
        return not self.public_url.startswith("http://")


# Plafonds quotidiens par espace (jour UTC) des signaux sans limite de formule, et des séries de
# métriques actives (vues sur 24 h). Défauts fixés au moins 10 fois au-dessus du plus gros espace
# mesuré en production le 01/12/2026 :
#   points de métriques 44,4 M/j · contrôles 2,8 M/j · événements 170/j · processus 2,6 M/j ·
#   connexions 4,9 M/j · conteneurs 32 k/j · paquets d'inventaire ≈ 0,2 M/j · requêtes DBM 38 k/j ·
#   RUM 367/j au plus · séries actives 10 247 (15 553 en tout).
# Les signaux rares (événements, conteneurs, DBM, RUM) gardent une marge plus large : un espace qui
# en produit beaucoup plus que S33D reste légitime. Un plafond atteint : 402 `plan_limit` (l'agent
# abandonne le lot), compté dans usage_daily.refused_rows, un événement de l'espace par jour.
CAPS = {
    "metric_points": ("HYPHA_CAP_METRIC_POINTS_PER_DAY", 450_000_000),
    "checks": ("HYPHA_CAP_CHECKS_PER_DAY", 30_000_000),
    "events": ("HYPHA_CAP_EVENTS_PER_DAY", 1_000_000),
    "processes": ("HYPHA_CAP_PROCESSES_PER_DAY", 30_000_000),
    "connections": ("HYPHA_CAP_CONNECTIONS_PER_DAY", 50_000_000),
    "containers": ("HYPHA_CAP_CONTAINERS_PER_DAY", 20_000_000),
    "inventory": ("HYPHA_CAP_INVENTORY_PER_DAY", 5_000_000),
    "dbm_queries": ("HYPHA_CAP_DBM_PER_DAY", 2_000_000),
    "rum_events": ("HYPHA_CAP_RUM_EVENTS_PER_DAY", 20_000_000),
    "active_series": ("HYPHA_CAP_ACTIVE_SERIES", 200_000),
}
# Débit par clé d'ingestion, en requêtes par minute et PAR PROCESSUS de l'API (chaque worker uvicorn a
# son seau). Production le 01/12/2026 : 973 requêtes/min au plus, toutes clés ensemble ; 6 000 tient
# ce pic 6 fois même si un seul processus recevait tout. 429 : l'agent retente.
# Auto-hébergé : 0 (un seul processus pour tout un parc derrière une clé), comme avant.
INGEST_RATE_SAAS = 6000
RUM_APP_EVENTS_PER_DAY = 5_000_000


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    _load_dotenv()
    mode = _env("HYPHA_MODE", "saas").lower()
    if mode not in ("saas", "selfhosted"):
        raise SystemExit(f"HYPHA_MODE invalide : {mode!r} (attendu saas ou selfhosted)")
    db_write = _env("HYPHA_DB_WRITE")
    listen = _env("HYPHA_LISTEN", "0.0.0.0:8231")
    host, _, port = listen.rpartition(":")
    secret_hex = _env("HYPHA_SECRET")
    try:
        secret = bytes.fromhex(secret_hex) if secret_hex else b""
    except ValueError:
        raise SystemExit("HYPHA_SECRET doit être en hexadécimal (64 caractères)")
    schema_dir = _env("HYPHA_SCHEMA_DIR")
    return Settings(
        mode=mode,
        db_write=db_write,
        db_read=_env("HYPHA_DB_READ") or db_write,
        db_migrate=_env("HYPHA_DB_MIGRATE") or db_write,
        public_url=_env("HYPHA_PUBLIC_URL", "https://hypha.s33d.fr").rstrip("/"),
        listen_host=host or "0.0.0.0",
        listen_port=int(port or 8231),
        secret=secret,
        oidc_issuer=_env("HYPHA_OIDC_ISSUER", "https://auth.s33d.fr" if mode == "saas" else "").rstrip("/"),
        oidc_client_id=_env("HYPHA_OIDC_CLIENT_ID", "hypha-app" if mode == "saas" else ""),
        oidc_client_secret=_env("HYPHA_OIDC_CLIENT_SECRET"),
        smtp_host=_env("HYPHA_SMTP_HOST"),
        smtp_port=_int("HYPHA_SMTP_PORT", 587),
        smtp_user=_env("HYPHA_SMTP_USER"),
        smtp_password=_env("HYPHA_SMTP_PASSWORD"),
        smtp_from=_env("HYPHA_SMTP_FROM"),
        smtp_security=_env("HYPHA_SMTP_SECURITY", "starttls").lower(),
        admin_login=_env("HYPHA_ADMIN_LOGIN").lower(),
        admin_password=os.environ.get("HYPHA_ADMIN_PASSWORD", ""),
        org_name=_env("HYPHA_ORG_NAME", "HYPHA"),
        schema_dir=Path(schema_dir) if schema_dir else DEFAULT_SCHEMA_DIR,
        grant_to=_env("HYPHA_GRANT_TO"),
        log_level=_env("HYPHA_LOG_LEVEL", "INFO").upper(),
        access_log=_bool("HYPHA_ACCESS_LOG", False),
        trusted_proxies=_env("HYPHA_TRUSTED_PROXIES", "127.0.0.1"),
        workers=max(1, _int("HYPHA_WORKERS", 1)),
        pool_min=_int("HYPHA_POOL_MIN", 2),
        pool_max=_int("HYPHA_POOL_MAX", 16),
        agent_version=_env("HYPHA_AGENT_VERSION", "0.4.3"),
        agent_image=_env("HYPHA_AGENT_IMAGE", "registre-vm.s33d.fr/hypha/agent-docker"),
        synthetics_location=_env("HYPHA_SYNTHETICS_LOCATION", "fr-s33d"),
        # En SaaS, un test ou un webhook vers une adresse privée sonderait le réseau d'S33D.
        allow_private_targets=_bool("HYPHA_ALLOW_PRIVATE_TARGETS", mode == "selfhosted"),
        ingest_rate_per_min=_int("HYPHA_INGEST_RATE_PER_MIN", INGEST_RATE_SAAS if mode == "saas" else 0),
        intake_batch=_bool("HYPHA_INTAKE_BATCH", True),
        rum_rate_per_min=_int("HYPHA_RUM_RATE_PER_MIN", 120),
        llm_url=_env("HYPHA_LLM_URL").rstrip("/"),
        llm_model=_env("HYPHA_LLM_MODEL", "qwen3.5:35b"),
        llm_timeout_s=float(_env("HYPHA_LLM_TIMEOUT_S") or 90),
        otel_endpoint=_env("HYPHA_OTEL_ENDPOINT").rstrip("/"),
        otel_sample=_sample(_env("HYPHA_OTEL_SAMPLE")),
        install_dir=_env("HYPHA_INSTALL_DIR", "/product/hypha/www/install").rstrip("/"),
        stripe_secret_key=_env("HYPHA_STRIPE_SECRET_KEY") if mode == "saas" else "",
        stripe_webhook_secret=_env("HYPHA_STRIPE_WEBHOOK_SECRET") if mode == "saas" else "",
        billing_open=mode == "saas" and _env("HYPHA_FACTURATION", "fermee").lower() in ("ouverte", "open"),
        vapid_private_key=_env("HYPHA_VAPID_PRIVATE_KEY"),
        vapid_subject=_env("HYPHA_VAPID_SUBJECT"),
        apns_key=_read_file(_env("HYPHA_APNS_KEY_FILE"), "HYPHA_APNS_KEY_FILE"),
        apns_key_id=_env("HYPHA_APNS_KEY_ID"),
        apns_team_id=_env("HYPHA_APNS_TEAM_ID"),
        apns_topic=_env("HYPHA_APNS_TOPIC", "fr.s33d.hypha"),
        fcm_account=_read_json(_env("HYPHA_FCM_ACCOUNT_FILE"), "HYPHA_FCM_ACCOUNT_FILE"),
        push_relay=_env("HYPHA_PUSH_RELAY").rstrip("/"),
        caps={name: max(0, _int(env, default)) for name, (env, default) in CAPS.items()},
        rum_app_events_per_day=max(0, _int("HYPHA_RUM_APP_EVENTS_PER_DAY", RUM_APP_EVENTS_PER_DAY)),
        deleted_accounts=mode == "saas" and _bool("HYPHA_COMPTES_SUPPRIMES", True),
        oncall_llm_url=_env("HYPHA_ONCALL_LLM_URL").rstrip("/").removesuffix("/v1"),
        oncall_llm_model=_env("HYPHA_ONCALL_LLM_MODEL"),
        oncall_llm_key=_env("HYPHA_ONCALL_LLM_KEY"),
        oncall_parallel=min(8, max(1, _int("HYPHA_ONCALL_PARALLEL", 2))),
        oncall_orgs=tuple(int(x) for x in _env("HYPHA_ONCALL_ORGS").replace(",", " ").split()),
    )


def _read_file(path: str, name: str) -> str:
    """Contenu d'un fichier de secret ; vide si la variable n'est pas posée. Un chemin posé mais
    illisible arrête le démarrage : une clé de push perdue en silence couperait les alertes."""
    if not path:
        return ""
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError as e:
        raise SystemExit(f"{name} : {path} illisible ({e.strerror})")


def _read_json(path: str, name: str) -> dict:
    import json
    raw = _read_file(path, name)
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except ValueError:
        raise SystemExit(f"{name} : {path} n'est pas un JSON")
    if not isinstance(data, dict) or not data.get("client_email") or not data.get("private_key") \
            or not data.get("project_id"):
        raise SystemExit(f"{name} : compte de service incomplet (client_email, private_key, project_id)")
    return data


def _sample(raw: str) -> float:
    """Taux d'échantillonnage : 0,2 par défaut, borné à [0, 1] ; une valeur illisible garde le défaut."""
    try:
        value = float(raw) if raw else 0.2
    except ValueError:
        return 0.2
    return min(1.0, max(0.0, value))
