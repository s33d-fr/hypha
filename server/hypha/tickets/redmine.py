"""Client Redmine (API REST, contrat § 58) : demandes ouvertes, notes, fermées.

Doc lue le 19/12/2026 (redmine.org, Rest_api, Rest_Issues, Rest_IssueStatuses) :
- JSON, clé d'API dans l'en-tête `X-Redmine-API-Key` (« Mon compte », API REST activée par l'administrateur).
- POST /issues.json {"issue": {project_id, subject, description, tracker_id, priority_id, start_date, due_date}} ;
  PUT /issues/{id}.json : `notes` ajoute un commentaire, `status_id` change le statut (204 sans corps) ;
  GET /issues/{id}.json : `status` (`is_closed` depuis Redmine 5.1), `assigned_to`.
- Recherche par les filtres génériques (`f[]`, `op[]`, `v[]`) : sujet qui contient la référence HYPHA, demandes
  ouvertes (`status_id=o`) ; chaque demande rendue est revérifiée.
- Statut de résolution : `resolve_status_id` du canal, sinon le premier statut fermé de /issue_statuses.json
  (« Résolu » n'est PAS fermé dans la configuration par défaut de Redmine ; « Fermé » l'est).
- 422 avec {"errors": […]} pour une demande refusée.
"""
from .base import Remote, TicketError, raise_for, short

PRIORITY = {1: "immediate", 2: "urgent", 3: "high", 4: "normal", 5: "low"}


class Redmine:
    name = "Redmine"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        self.base = (cfg.get("url") or "").rstrip("/")
        self._statuses: list[dict] | None = None

    def _headers(self) -> dict:
        return {"X-Redmine-API-Key": self.cfg.get("api_key", ""), "Accept": "application/json",
                "Content-Type": "application/json"}

    async def _call(self, method: str, path: str, what: str, ok=(200, 201, 204), **kw):
        r = await self.client.request(method, f"{self.base}{path}", headers=self._headers(), **kw)
        raise_for(r, what, ok=ok)                       # 422 : {"errors": […]} rendu tel quel
        return r.json() if r.content and r.status_code != 204 else {}

    async def statuses(self) -> list[dict]:
        if self._statuses is None:
            body = await self._call("GET", "/issue_statuses.json", "statuts Redmine", ok=(200,))
            self._statuses = body.get("issue_statuses") or []
        return self._statuses

    def ticket_url(self, iid) -> str:
        return f"{self.base}/issues/{iid}"

    async def _remote(self, issue: dict) -> Remote:
        status = issue.get("status") or {}
        closed = status.get("is_closed")
        if closed is None:                               # Redmine avant 5.1 : statut lu dans la liste
            closed = any(s.get("id") == status.get("id") and s.get("is_closed") for s in await self.statuses())
        new_id = int(self.cfg.get("new_status_id") or 1)
        cat = "done" if closed else ("new" if status.get("id") == new_id else "active")
        return Remote(id=str(issue.get("id")), key=f"#{issue.get('id')}", url=self.ticket_url(issue.get("id")),
                      status=status.get("name"), category=cat, assignee=(issue.get("assigned_to") or {}).get("name"))

    def _tracker(self) -> int | None:
        own = {"incident": "incident_tracker_id", "downtime": "change_tracker_id"}.get(self.obj)
        v = (self.cfg.get(own) if own else None) or self.cfg.get("tracker_id")
        return int(v) if v not in (None, "") else None

    async def find(self, ref: str) -> Remote | None:
        params = [("project_id", self.cfg.get("project", "")), ("status_id", "o"), ("f[]", "subject"),
                  ("op[subject]", "~"), ("v[subject][]", ref), ("sort", "id:desc"), ("limit", "10")]
        body = await self._call("GET", "/issues.json", "recherche Redmine", ok=(200,), params=params)
        for issue in body.get("issues") or []:
            if ref in (issue.get("subject") or ""):      # sujet revérifié : un filtre mal compris rendrait tout
                remote = await self._remote(issue)
                if remote.category != "done":
                    return remote
        return None

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        from datetime import datetime, timezone
        issue = {"project_id": self.cfg.get("project", ""), "subject": short(f"{title} [{ref}]", 255),
                 "description": body[:60000]}
        tracker = self._tracker()
        if tracker:
            issue["tracker_id"] = tracker
        if self.cfg.get("priority_ids") and isinstance(self.cfg["priority_ids"], dict):
            pid = self.cfg["priority_ids"].get(str(priority))
            if pid:
                issue["priority_id"] = int(pid)
        for field, k in (("start_date", "start"), ("due_date", "end")):
            if (window or {}).get(k):
                issue[field] = datetime.fromtimestamp(window[k] / 1000, timezone.utc).strftime("%Y-%m-%d")
        created = await self._call("POST", "/issues.json", "création Redmine", ok=(201,), json={"issue": issue})
        out = created.get("issue") or {}
        if not out.get("id"):
            raise TicketError("création Redmine : identifiant absent de la réponse")
        return await self._remote(out)

    async def comment(self, remote_id: str, text: str) -> None:
        await self._call("PUT", f"/issues/{remote_id}.json", "note Redmine", ok=(200, 204),
                         json={"issue": {"notes": text[:60000]}})

    async def get(self, remote_id: str) -> Remote:
        body = await self._call("GET", f"/issues/{remote_id}.json", "lecture Redmine", ok=(200,))
        return await self._remote(body.get("issue") or {})

    async def resolve(self, remote_id: str, text: str) -> Remote:
        status_id = self.cfg.get("resolve_status_id")
        if not status_id:
            closed = [s for s in await self.statuses() if s.get("is_closed")]
            if not closed:
                raise TicketError("résolution Redmine : aucun statut fermé dans /issue_statuses.json", permanent=True)
            status_id = closed[0]["id"]
        await self._call("PUT", f"/issues/{remote_id}.json", "résolution Redmine", ok=(200, 204),
                         json={"issue": {"status_id": int(status_id), "notes": text[:60000]}})
        after = await self.get(remote_id)
        if after.category != "done":
            raise TicketError(f"résolution Redmine non prise : la demande {after.key} est restée « {after.status} » "
                              f"(statut {status_id} interdit par le flux de travail du tracker ?)", permanent=True)
        return after
