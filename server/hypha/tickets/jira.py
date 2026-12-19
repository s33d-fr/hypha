"""Client Jira (Cloud et Data Center, Jira Service Management compris ; contrat § 57).

Doc lue le 19/12/2026 (spécification OpenAPI v3 de Jira Cloud, pages Atlassian) :
- Cloud : API v3, textes en ADF (document `doc`, version 1, paragraphes), authentification Basic « courriel:jeton
  d'API ». Data Center : API v2, textes en chaîne, jeton d'accès personnel en Bearer (Jira 8.14 et plus).
- Création par POST /issue (repli que la doc de Jira Service Management admet pour un projet de service ; le type
  de ticket est réglable, « [System] Incident » dans un projet ITSM).
- La référence HYPHA est posée en étiquette (pas d'espace, 255 caractères au plus) et cherchée en JQL. Sur Cloud,
  la recherche (/search/jql, l'ancienne /search est retirée) n'est pas garantie à jour juste après une écriture :
  un ticket créé puis perdu par un envoi coupé se retrouve à l'essai suivant (une minute plus tard au moins).
- Résolution par la transition nommée dans le canal, sinon la première qui mène à la catégorie « done » ; la
  résolution exigée par l'écran de transition est remplie (nom réglable). Le ticket est relu ensuite.
- 429 avec `Retry-After` (secondes).
- § 58 : un incident déclaré dans HYPHA et une maintenance planifiée ouvrent un ticket du même projet, du type réglé
  (`incident_issue_type`, `change_issue_type`, « Change » dans un projet ITSM), sinon du type des problèmes. La fenêtre
  d'une maintenance est écrite dans la description ; la fin de la maintenance résout le ticket comme une reprise.
"""
from urllib.parse import quote

from .base import Remote, TicketError, raise_for, short

CATEGORY = {"new": "new", "indeterminate": "active", "done": "done"}


def adf(text: str) -> dict:
    paragraphs = [{"type": "paragraph", "content": [{"type": "text", "text": line[:30000]}]}
                  for line in (text or "").splitlines() if line.strip()]
    return {"version": 1, "type": "doc", "content": paragraphs or [{"type": "paragraph", "content": []}]}


class Jira:
    name = "Jira"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        self.base = (cfg.get("url") or "").rstrip("/")
        self.cloud = cfg.get("deployment", "cloud") == "cloud"
        self.api = f"{self.base}/rest/api/{'3' if self.cloud else '2'}"

    def _headers(self) -> dict:
        h = {"Accept": "application/json", "Content-Type": "application/json"}
        if not self.cloud:
            h["Authorization"] = f"Bearer {self.cfg.get('pat', '')}"
        return h

    def _auth(self):
        return (self.cfg.get("email") or "", self.cfg.get("api_token") or "") if self.cloud else None

    def _text(self, text: str):
        return adf(text) if self.cloud else (text or "")[:30000]

    async def _call(self, method: str, url: str, what: str, json=None, params=None, ok=(200, 201, 204)):
        r = await self.client.request(method, url, json=json, params=params, headers=self._headers(), auth=self._auth())
        raise_for(r, what, ok=ok)
        return r.json() if r.content else {}

    def ticket_url(self, key: str) -> str:
        return f"{self.base}/browse/{quote(key, safe='')}"

    def _remote(self, issue: dict) -> Remote:
        f = issue.get("fields") or {}
        status = f.get("status") or {}
        cat = ((status.get("statusCategory") or {}).get("key") or "").lower()
        key = issue.get("key") or ""
        return Remote(id=str(issue.get("id") or ""), key=key, url=self.ticket_url(key) if key else None,
                      status=status.get("name"), category=CATEGORY.get(cat, "active"),
                      assignee=(f.get("assignee") or {}).get("displayName"))

    async def find(self, ref: str) -> Remote | None:
        jql = f'labels = "{ref}" AND statusCategory != Done ORDER BY created DESC'
        if self.cloud:
            body = await self._call("POST", f"{self.api}/search/jql", "recherche de ticket Jira",
                                    json={"jql": jql, "fields": ["status", "assignee", "labels"], "maxResults": 5},
                                    ok=(200,))
        else:
            body = await self._call("GET", f"{self.api}/search", "recherche de ticket Jira",
                                    params={"jql": jql, "fields": "status,assignee,labels", "maxResults": "5"}, ok=(200,))
        for issue in body.get("issues") or []:
            remote = self._remote(issue)
            if ref in ((issue.get("fields") or {}).get("labels") or []) and remote.category != "done":   # revérifiés
                return remote
        return None

    def issue_type(self) -> str:
        own = {"incident": "incident_issue_type", "downtime": "change_issue_type"}.get(self.obj)
        return (self.cfg.get(own) if own else None) or self.cfg.get("issue_type") or "Task"

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        fields = {"project": {"key": self.cfg.get("project_key", "")}, "summary": short(f"{title} [{ref}]", 250),
                  "description": self._text(body), "issuetype": {"name": self.issue_type()},
                  "labels": ["hypha", ref]}
        created = await self._call("POST", f"{self.api}/issue", "création de ticket Jira", json={"fields": fields},
                                   ok=(200, 201))
        if not created.get("key"):
            raise TicketError("création de ticket Jira : clé absente de la réponse")
        try:
            return await self.get(created["key"])
        except TicketError:
            return Remote(id=str(created.get("id") or ""), key=created["key"], url=self.ticket_url(created["key"]))

    async def comment(self, remote_id: str, text: str) -> None:
        await self._call("POST", f"{self.api}/issue/{quote(remote_id, safe='')}/comment", "commentaire Jira",
                         json={"body": self._text(text)}, ok=(200, 201))

    async def get(self, remote_id: str) -> Remote:
        issue = await self._call("GET", f"{self.api}/issue/{quote(remote_id, safe='')}", "lecture de ticket Jira",
                                 params={"fields": "status,assignee"}, ok=(200,))
        return self._remote(issue)

    async def resolve(self, remote_id: str, text: str) -> Remote:
        path = f"{self.api}/issue/{quote(remote_id, safe='')}/transitions"
        body = await self._call("GET", path, "transitions Jira", params={"expand": "transitions.fields"}, ok=(200,))
        transitions = body.get("transitions") or []
        wanted = (self.cfg.get("resolve_transition") or "").strip().lower()
        if wanted:
            chosen = next((t for t in transitions if (t.get("name") or "").strip().lower() == wanted), None)
        else:
            chosen = next((t for t in transitions
                           if ((t.get("to") or {}).get("statusCategory") or {}).get("key") == "done"), None)
        if not chosen:
            names = ", ".join(t.get("name") or "?" for t in transitions) or "aucune"
            raise TicketError(f"résolution Jira : aucune transition {'« ' + wanted + ' »' if wanted else 'vers un statut terminé'} "
                              f"depuis l'état actuel (transitions possibles : {names})", permanent=True)
        if text:
            await self.comment(remote_id, text)       # à part : un écran de transition peut refuser un commentaire
        data: dict = {"transition": {"id": str(chosen.get("id"))}}
        res = (chosen.get("fields") or {}).get("resolution")
        if res is not None:
            name = self.cfg.get("resolution") or ""
            allowed = [v.get("name") for v in res.get("allowedValues") or [] if v.get("name")]
            if not name and allowed:
                name = allowed[0]
            if name:
                data["fields"] = {"resolution": {"name": name}}
        await self._call("POST", path, "résolution Jira", json=data, ok=(204, 200))
        after = await self.get(remote_id)
        if after.category != "done":
            raise TicketError(f"résolution Jira non prise : le ticket {after.key} est resté « {after.status} »",
                              permanent=True)
        return after
