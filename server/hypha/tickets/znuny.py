"""Client Znuny (et OTRS 6 communautaire ; interface générique REST, contrat § 58).

Doc lue le 19/12/2026 (doc.znuny.org, manuel d'administration « Web Services », et le modèle
`GenericTicketConnectorREST.yml` livré avec Znuny) :
- le service web n'existe pas d'office : l'administrateur importe ce modèle (Administration › Services web) ;
  adresse : <znuny>/otrs/nph-genericinterface.pl/Webservice/<nom du service> ;
- routes du modèle : POST /Ticket (TicketCreate), PATCH /Ticket/:TicketID (TicketUpdate), GET /Ticket/:TicketID
  (TicketGet), POST /Ticket/Search (TicketSearch, modèles de Znuny 6.5 et 7.3 lus) ; GET /Ticket dans le modèle de
  l'OTRS 6 communautaire, pris en repli ; POST /Session (SessionCreate) ; identifiants d'un agent (`UserLogin`,
  `Password`) dans le corps des POST et PATCH. Les GET n'ont pas de corps : ils portent un `SessionID` obtenu par
  SessionCreate, jamais le mot de passe, que le journal d'accès du serveur Znuny garderait à chaque relecture ;
- une erreur rend 200 avec {"Error": {"ErrorCode", "ErrorMessage"}} ;
- ticket créé avec un premier article interne ; note = article interne (TicketUpdate) ; résolution = état réglable
  (« closed successful » par défaut) ; type d'état (`StateType`) lu par TicketGet : new, open, pending…, closed.
- Les maintenances deviennent un ticket du type réglé (`change_type`) : la gestion des changements de Znuny ITSM est
  un module à part, non pris en charge.
"""
import hashlib
import time
from urllib.parse import quote

from .base import Remote, TicketError, raise_for, short

DONE_TYPES = {"closed", "removed", "merged"}
PRIORITY = {1: "5 very high", 2: "4 high", 3: "3 normal", 4: "2 low", 5: "1 very low"}
# Znuny prolonge une session à chaque appel (relecture toutes les 2 min) : elle est gardée jusqu'au refus, renouvelée
# alors une fois ; la borne évite de garder une session au-delà de sa durée de vie maximale (16 h par défaut).
SESSION_TTL_S = 4 * 3600
_SESSIONS: dict[tuple, tuple[str, float]] = {}


class Znuny:
    name = "Znuny"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        url = (cfg.get("url") or "").rstrip("/")
        if "/nph-genericinterface.pl/" not in url:
            url = f"{url}/nph-genericinterface.pl/Webservice/{quote(cfg.get('webservice') or 'GenericTicketConnectorREST')}"
        self.base = url
        self.web = url.split("/nph-genericinterface.pl/")[0]

    def _auth(self) -> dict:
        return {"UserLogin": self.cfg.get("username", ""), "Password": self.cfg.get("password", "")}

    def _session_key(self) -> tuple:
        pw = hashlib.sha256(str(self.cfg.get("password", "")).encode()).hexdigest()[:16]
        return (self.base, self.cfg.get("username", ""), pw)

    async def _session(self, fresh: bool = False) -> str:
        key = self._session_key()
        cached = _SESSIONS.get(key)
        if cached and not fresh and cached[1] > time.monotonic():
            return cached[0]
        body = await self._send("POST", "/Session", "session Znuny", json=self._auth())
        sid = str(body.get("SessionID") or "")
        if not sid:
            raise TicketError("session Znuny : SessionID absent de la réponse")
        _SESSIONS[key] = (sid, time.monotonic() + SESSION_TTL_S)
        return sid

    async def _call(self, method: str, path: str, what: str, json=None, params=None) -> dict:
        if method != "GET":
            return await self._send(method, path, what, json={**self._auth(), **(json or {})})
        for fresh in (False, True):
            sid = await self._session(fresh)
            try:
                return await self._send("GET", path, what, params={"SessionID": sid, **(params or {})})
            except TicketError as e:
                if fresh or not any(k in str(e) for k in ("AuthFail", "Session")):
                    raise
                _SESSIONS.pop(self._session_key(), None)      # session expirée côté Znuny : une nouvelle, une fois

    async def _send(self, method: str, path: str, what: str, json=None, params=None) -> dict:
        r = await self.client.request(method, f"{self.base}{path}", json=json, params=params,
                                      headers={"Accept": "application/json"})
        raise_for(r, what, ok=(200, 201))
        body = r.json() if r.content else {}
        err = body.get("Error") if isinstance(body, dict) else None
        if err:
            code = str(err.get("ErrorCode") or "")
            raise TicketError(f"{what} : {code} : {str(err.get('ErrorMessage') or '')[:300]}",
                              permanent=code.endswith(("AuthFail", "InvalidParameter", "MissingParameter",
                                                       "AccessDenied")))
        return body

    def ticket_url(self, tid) -> str:
        return f"{self.web}/index.pl?Action=AgentTicketZoom;TicketID={tid}"

    def _remote(self, t: dict) -> Remote:
        stype = str(t.get("StateType") or "")
        owner = t.get("Owner")
        return Remote(id=str(t.get("TicketID")), key=f"#{t.get('TicketNumber') or t.get('TicketID')}",
                      url=self.ticket_url(t.get("TicketID")), status=t.get("State"),
                      category="done" if stype in DONE_TYPES else ("new" if stype == "new" else "active"),
                      assignee=None if owner in (None, "", "root@localhost", self.cfg.get("username")) else owner)

    async def _ticket(self, tid) -> dict:
        body = await self._call("GET", f"/Ticket/{quote(str(tid), safe='')}", "lecture Znuny")
        tickets = body.get("Ticket") or []
        if not tickets:
            raise TicketError(f"lecture Znuny : ticket {tid} introuvable", permanent=True)
        return tickets[0]

    def _article(self, subject: str, text: str) -> dict:
        return {"CommunicationChannel": "Internal", "IsVisibleForCustomer": 0, "SenderType": "system",
                "Subject": short(subject, 200), "Body": text[:60000], "ContentType": "text/plain; charset=utf8"}

    async def find(self, ref: str) -> Remote | None:
        query = {"Title": f"*{ref}*", "StateType": ["new", "open", "pending reminder", "pending auto"], "Limit": 10}
        try:
            body = await self._call("POST", "/Ticket/Search", "recherche Znuny", json=query)
        except TicketError as e:
            if "réponse 500" not in str(e) and "réponse 404" not in str(e):
                raise
            # modèle de l'OTRS 6 communautaire : la recherche y est en GET /Ticket
            body = await self._call("GET", "/Ticket", "recherche Znuny", params=query)
        ids = body.get("TicketID") or []
        for tid in sorted((int(x) for x in ids if str(x).isdigit()), reverse=True):
            t = await self._ticket(tid)
            if ref in str(t.get("Title") or ""):
                remote = self._remote(t)
                if remote.category != "done":
                    return remote
        return None

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        ticket = {"Title": short(f"{title} [{ref}]", 250), "Queue": self.cfg.get("queue") or "Raw",
                  "State": self.cfg.get("new_state") or "new", "Priority": PRIORITY.get(priority, "3 normal"),
                  "CustomerUser": self.cfg["customer_user"]}
        kind = {"downtime": "change_type", "incident": "incident_type"}.get(self.obj)
        ttype = (self.cfg.get(kind) if kind else None) or self.cfg.get("ticket_type")
        if ttype:
            ticket["Type"] = ttype
        out = await self._call("POST", "/Ticket", "création Znuny",
                               json={"Ticket": ticket, "Article": self._article(title, body)})
        if not out.get("TicketID"):
            raise TicketError("création Znuny : TicketID absent de la réponse")
        return self._remote(await self._ticket(out["TicketID"]))

    async def comment(self, remote_id: str, text: str) -> None:
        await self._call("PATCH", f"/Ticket/{quote(remote_id, safe='')}", "note Znuny",
                         json={"Article": self._article("HYPHA", text)})

    async def get(self, remote_id: str) -> Remote:
        return self._remote(await self._ticket(remote_id))

    async def resolve(self, remote_id: str, text: str) -> Remote:
        state = self.cfg.get("resolve_state") or "closed successful"
        await self._call("PATCH", f"/Ticket/{quote(remote_id, safe='')}", "résolution Znuny",
                         json={"Ticket": {"State": state}, "Article": self._article("HYPHA : rétabli", text)})
        after = await self.get(remote_id)
        if after.category != "done":
            raise TicketError(f"résolution Znuny non prise : {after.key} est resté « {after.status} » "
                              f"(état « {state} » à vérifier)", permanent=True)
        return after
