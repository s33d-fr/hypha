"""Client ServiceNow (API REST Table, contrat § 57) : incidents ouverts, suivis par note de travail, résolus.

Doc lue le 19/12/2026 (www.servicenow.com/docs, Table API, Zurich à Brazil) ; ce qu'elle ne dit pas est réglable :
- POST /api/now/table/incident (insertion d'un seul enregistrement), PATCH /api/now/table/incident/{sys_id} ;
  `Accept` et `Content-Type` exigés (400 sinon).
- `correlation_id` est un champ standard de Task : il porte la référence HYPHA. Une partie invalide d'un
  `sysparm_query` est IGNORÉE sans erreur : chaque ligne trouvée est donc revérifiée sur sa référence.
- Les valeurs numériques de `state` et celles de `close_code` ne sont pas dans la doc officielle (6 « Resolved »,
  « Solution provided » d'après la communauté) : réglables (`resolve_state`, `close_code`). Un PATCH qui répond 200
  ne prouve rien : le ticket est relu, et une résolution non prise devient une erreur visible.
- Authentification basique, ou OAuth « client credentials » (POST /oauth_token.do, corps en formulaire ; désactivé
  par défaut chez ServiceNow, à ouvrir par l'administrateur de l'instance).
- 429 avec `Retry-After` en secondes quand une règle de débit de l'instance est atteinte.
- § 58 : un incident déclaré dans HYPHA devient un incident ; une maintenance planifiée, une demande de changement
  (`change_request`, type « normal », fenêtre dans `start_date` et `end_date`). La clôture d'un changement passe par
  son processus d'approbation et n'a pas été éprouvée sur une instance : à la fin de la maintenance, HYPHA écrit une
  note de travail et laisse la clôture à l'équipe.
"""
import time
from urllib.parse import quote

from .base import Remote, TicketError, raise_for, short

TABLE = "incident"
CHANGE_TABLE = "change_request"
FIELDS = "sys_id,number,state,active,assigned_to,correlation_id"
# Priorité HYPHA → (urgence, impact) ServiceNow (1 haute, 2 moyenne, 3 basse) ; la priorité est calculée par l'instance.
URGENCY_IMPACT = {1: (1, 1), 2: (1, 2), 3: (2, 2), 4: (2, 3), 5: (3, 3)}
DEFAULT_RESOLVE_STATE = "6"
DEFAULT_CLOSE_CODE = "Solution provided"
# Codes de résolution essayés dans l'ordre quand le canal n'en impose pas : « Solution provided » n'existe plus sur une
# instance de développeur de décembre 2026 (« Resolved – Permanent Fix Applied », « Workaround provided »…,
# et une politique de données qui exige le code). Le choix se lit dans sys_choice, une fois par instance.
CLOSE_CODE_PREFERENCE = ("Solution provided", "Resolved – Permanent Fix Applied", "Resolved – Fixed Without Action",
                         "Workaround provided")
_close_codes: dict[str, str] = {}                  # instance → code retenu
NEW_STATES = {"1"}
DONE_STATES = {"6", "7", "8"}
CHANGE_NEW_STATES = {"-5"}
CHANGE_DONE_STATES = {"3", "4"}              # fermé, annulé

_tokens: dict[tuple, tuple[str, float]] = {}       # (instance, client_id) → (jeton, échéance monotone)


def base_url(cfg: dict) -> str:
    return (cfg.get("url") or "").rstrip("/")


def _v(row: dict, field: str) -> str | None:
    """Valeur d'un champ rendu avec `sysparm_display_value=all` ({"value", "display_value"}) ou brut."""
    v = row.get(field)
    if isinstance(v, dict):
        v = v.get("value")
    return None if v in (None, "") else str(v)


def _shown(row: dict, field: str) -> str | None:
    v = row.get(field)
    if isinstance(v, dict):
        v = v.get("display_value") or v.get("value")
    return None if v in (None, "") else str(v)


def sn_time(ms: int) -> str:
    """Date ServiceNow en UTC (« AAAA-MM-JJ hh:mm:ss ») : l'API Table lit les dates en UTC sans display_value."""
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def urgency_impact(priority, state: str) -> tuple[int, int]:
    if priority in URGENCY_IMPACT:
        return URGENCY_IMPACT[priority]
    return (2, 2) if state == "ALERT" else (3, 2)


class ServiceNow:
    name = "ServiceNow"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        self.base = base_url(cfg)
        self.change = obj == "downtime"
        self.table = CHANGE_TABLE if self.change else TABLE
        self.of = "de changement" if self.change else "d'incident"

    async def _headers(self) -> dict:
        h = {"Accept": "application/json", "Content-Type": "application/json"}
        if self.cfg.get("auth") == "oauth":
            h["Authorization"] = f"Bearer {await self._token()}"
        return h

    def _auth(self):
        if self.cfg.get("auth") == "oauth":
            return None
        return (self.cfg.get("username") or "", self.cfg.get("password") or "")

    async def _token(self) -> str:
        key = (self.base, self.cfg.get("client_id"))
        cached = _tokens.get(key)
        if cached and cached[1] > time.monotonic():
            return cached[0]
        r = await self.client.post(f"{self.base}/oauth_token.do",
                                   data={"grant_type": "client_credentials", "client_id": self.cfg.get("client_id", ""),
                                         "client_secret": self.cfg.get("client_secret", "")},
                                   headers={"Accept": "application/json"})
        raise_for(r, "jeton OAuth ServiceNow", ok=(200,))
        body = r.json() if r.content else {}
        token = body.get("access_token")
        if not token:
            raise TicketError("jeton OAuth ServiceNow : access_token absent de la réponse", permanent=True)
        ttl = float(body.get("expires_in") or 1800)
        _tokens[key] = (token, time.monotonic() + max(60.0, ttl - 60))
        return token

    async def _call(self, method: str, path: str, what: str, params=None, json=None, ok=(200, 201)):
        r = await self.client.request(method, f"{self.base}{path}", params=params, json=json,
                                      headers=await self._headers(), auth=self._auth())
        if r.status_code == 401 and self.cfg.get("auth") == "oauth":
            _tokens.pop((self.base, self.cfg.get("client_id")), None)      # jeton révoqué : un seul nouvel essai
            r = await self.client.request(method, f"{self.base}{path}", params=params, json=json,
                                          headers=await self._headers())
        raise_for(r, what, ok=ok)
        body = r.json() if r.content else {}
        return body.get("result") if isinstance(body, dict) else None

    def ticket_url(self, sys_id: str) -> str:
        return f"{self.base}/nav_to.do?uri={quote(f'{self.table}.do?sys_id={sys_id}', safe='')}"

    def _remote(self, row: dict) -> Remote:
        state = _v(row, "state")
        active = _v(row, "active")
        done, new = (CHANGE_DONE_STATES, CHANGE_NEW_STATES) if self.change else (DONE_STATES, NEW_STATES)
        category = "done" if (state in done or active == "false") else ("new" if state in new else "active")
        return Remote(id=_v(row, "sys_id") or "", key=_v(row, "number") or "", url=self.ticket_url(_v(row, "sys_id") or ""),
                      status=_shown(row, "state"), category=category, assignee=_shown(row, "assigned_to"))

    async def find(self, ref: str) -> Remote | None:
        rows = await self._call("GET", f"/api/now/table/{self.table}", f"recherche {self.of} ServiceNow",
                                params={"sysparm_query": f"correlation_id={ref}^active=true^ORDERBYDESCsys_created_on",
                                        "sysparm_fields": FIELDS, "sysparm_display_value": "all", "sysparm_limit": "5",
                                        "sysparm_exclude_reference_link": "true"}, ok=(200,))
        for row in rows or []:
            # Une partie de requête mal comprise est ignorée par l'instance : référence et activité revérifiées,
            # sinon une seconde alerte du même groupe reprendrait l'incident déjà résolu.
            if _v(row, "correlation_id") == ref and self._remote(row).category != "done":
                return self._remote(row)
        return None

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        urgency, impact = urgency_impact(priority, state)
        data = {"short_description": short(f"{title} [{ref}]", 160), "description": body[:30000],
                "urgency": str(urgency), "impact": str(impact), "correlation_id": ref, "correlation_display": "HYPHA"}
        if self.change:
            data["type"] = self.cfg.get("change_type") or "normal"
            for field, k in (("start_date", "start"), ("end_date", "end")):
                if (window or {}).get(k):
                    data[field] = sn_time((window or {})[k])
        for key in ("assignment_group", "caller_id", "category"):
            if self.cfg.get(key):
                data[key] = self.cfg[key]
        row = await self._call("POST", f"/api/now/table/{self.table}", f"création {self.of} ServiceNow", json=data,
                               params={"sysparm_fields": FIELDS, "sysparm_display_value": "all",
                                       "sysparm_exclude_reference_link": "true"})
        if not isinstance(row, dict) or not _v(row, "sys_id"):
            raise TicketError("création d'incident ServiceNow : sys_id absent de la réponse")
        return self._remote(row)

    async def comment(self, remote_id: str, text: str) -> None:
        await self._call("PATCH", f"/api/now/table/{self.table}/{quote(remote_id, safe='')}", "note de travail ServiceNow",
                         json={"work_notes": text[:30000]}, params={"sysparm_fields": "sys_id"}, ok=(200,))

    async def get(self, remote_id: str) -> Remote:
        row = await self._call("GET", f"/api/now/table/{self.table}/{quote(remote_id, safe='')}", f"lecture {self.of} ServiceNow",
                               params={"sysparm_fields": FIELDS, "sysparm_display_value": "all",
                                       "sysparm_exclude_reference_link": "true"}, ok=(200,))
        if not isinstance(row, dict):
            raise TicketError("lecture d'incident ServiceNow : réponse vide")
        return self._remote(row)

    async def _candidate_codes(self) -> list[str]:
        """Codes de résolution à essayer, dans l'ordre : celui déjà accepté par l'instance, puis ceux de sys_choice
        rangés selon CLOSE_CODE_PREFERENCE, puis CLOSE_CODE_PREFERENCE. Un compte au seul rôle itil ne lit pas sys_choice
        (éprouvé le 19/12 sur une instance de développeur) : la liste connue sert alors, essayée sur l'incident lui-même."""
        found: list[str] = []
        try:
            rows = await self._call("GET", "/api/now/table/sys_choice", "codes de résolution ServiceNow",
                                    params={"sysparm_query": "name=incident^element=close_code^inactive=false^language=en",
                                            "sysparm_fields": "value", "sysparm_limit": "50"}, ok=(200,))
            found = [str(r.get("value") or "") for r in rows or [] if isinstance(r, dict) and r.get("value")]
        except TicketError:
            found = []
        ranked = [c for c in CLOSE_CODE_PREFERENCE if c in found] + \
                 [v for v in found if v.lower().startswith("resolved") and v not in CLOSE_CODE_PREFERENCE]
        ordered = ([_close_codes[self.base]] if self.base in _close_codes else []) + ranked + list(CLOSE_CODE_PREFERENCE)
        return list(dict.fromkeys(ordered))

    async def resolve(self, remote_id: str, text: str) -> Remote:
        if self.change:                               # clôture laissée au processus du changement (voir l'en-tête)
            await self.comment(remote_id, text)
            return await self.get(remote_id)
        state = str(self.cfg.get("resolve_state") or DEFAULT_RESOLVE_STATE)
        fixed = self.cfg.get("close_code")
        codes = [fixed] if fixed else ([_close_codes[self.base]] if self.base in _close_codes else await self._candidate_codes())
        data: dict = {}
        for i, code in enumerate(codes):
            data = {"state": state, "close_code": code, "close_notes": text[:4000] or "HYPHA"}
            try:
                await self._call("PATCH", f"/api/now/table/{self.table}/{quote(remote_id, safe='')}",
                                 f"résolution {self.of} ServiceNow", json=data, params={"sysparm_fields": "sys_id"}, ok=(200,))
            except TicketError as e:
                # Code refusé par la politique de données : le suivant ; code réglé par le client ou dernier : l'erreur.
                if fixed or "Resolution code" not in str(e):
                    raise
                if i == 0 and len(codes) == 1:          # code gardé en mémoire devenu refusé : toute la liste
                    _close_codes.pop(self.base, None)
                    codes += [c for c in await self._candidate_codes() if c not in codes]
                if i == len(codes) - 1:
                    raise
                continue
            if not fixed:
                _close_codes[self.base] = code
            break
        after = await self.get(remote_id)
        if after.category != "done":
            raise TicketError(f"résolution d'incident ServiceNow non prise : l'incident {after.key} est resté "
                              f"« {after.status} » (état {state} et code « {data['close_code']} » à vérifier sur l'instance)",
                              permanent=True)
        return after
