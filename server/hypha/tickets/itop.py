"""Client iTop (API REST/JSON `webservices/rest.php`, contrat § 58) : demandes ou incidents, journal, résolution.

Doc lue le 19/12/2026 (iTop 3.2, « REST/JSON services ») :
- POST en formulaire sur /webservices/rest.php?version=1.3 : `auth_user`, `auth_pwd` (compte au profil
  « REST Services User » en plus de ses droits) et `json_data` (l'opération). Réponse {"code": 0, "objects": {…}} ;
  un code non nul est une erreur, même en HTTP 200.
- `core/get` (clé = identifiant ou requête OQL), `core/create`, `core/update`, `core/apply_stimulus` ; `output_fields`.
- Une journalisation (`private_log`) reçoit une entrée par {"add_item": {"message", "format"}}.
- Classe réglable (`UserRequest` par défaut, `Incident` si le module de gestion des incidents est installé) ;
  organisation et demandeur obligatoires (`org_id`, `caller_id`). Maintenance planifiée : `NormalChange` (classe
  réglable), fenêtre dans `start_date` et `end_date`.
- Résolution par le stimulus `ev_resolve` avec la `solution` ; une demande encore « nouvelle » doit souvent être
  affectée d'abord (`ev_assign` : équipe et agent du canal). La demande est relue ensuite.
"""
import json
from datetime import datetime, timezone

from .base import Remote, TicketError, raise_for, short

DONE = {"resolved", "closed", "rejected", "implemented", "monitored"}
NEW = {"new"}
URGENCY = {1: 1, 2: 2, 3: 3, 4: 4, 5: 4}          # priorité HYPHA → urgence iTop (1 critique … 4 basse)


def _oql_text(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'")


class ITop:
    name = "iTop"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        url = (cfg.get("url") or "").rstrip("/")
        self.root = url[: -len("/webservices/rest.php")] if url.endswith("/webservices/rest.php") else url
        if obj == "downtime":
            self.cls = cfg.get("change_class") or "NormalChange"
        elif obj == "incident":
            self.cls = cfg.get("incident_class") or cfg.get("class") or "UserRequest"
        else:
            self.cls = cfg.get("class") or "UserRequest"

    async def _op(self, what: str, **op) -> dict:
        data = {"auth_user": self.cfg.get("username", ""), "auth_pwd": self.cfg.get("password", ""),
                "json_data": json.dumps(op, ensure_ascii=False)}
        r = await self.client.post(f"{self.root}/webservices/rest.php", params={"version": "1.3"}, data=data,
                                   headers={"Accept": "application/json"})
        raise_for(r, what, ok=(200,))
        try:
            body = r.json()
        except ValueError:
            raise TicketError(f"{what} : réponse illisible ({r.status_code})")
        code = body.get("code")
        if code not in (0, "0"):
            # 1 : authentification refusée, 2-3 : paramètres, 100 : erreur interne (doc iTop)
            raise TicketError(f"{what} : iTop code {code} : {str(body.get('message') or '')[:300]}",
                              permanent=code in (1, 2, 3, 4, 5, 6, "1", "2", "3"))
        return body

    def ticket_url(self, oid) -> str:
        return f"{self.root}/pages/UI.php?operation=details&class={self.cls}&id={oid}"

    def _remote(self, obj: dict) -> Remote:
        f = obj.get("fields") or {}
        status = str(f.get("status") or "")
        return Remote(id=str(obj.get("key") or f.get("id")), key=f.get("ref") or f.get("friendlyname") or str(obj.get("key")),
                      url=self.ticket_url(obj.get("key") or f.get("id")), status=status,
                      category="done" if status in DONE else ("new" if status in NEW else "active"),
                      assignee=(f.get("agent_id_friendlyname") or "").strip() or None)

    def _objects(self, body: dict) -> list[dict]:
        return [o for o in (body.get("objects") or {}).values() if isinstance(o, dict)]

    async def _get(self, key) -> dict:
        body = await self._op("lecture iTop", operation="core/get", **{"class": self.cls}, key=key,
                              output_fields="id,ref,friendlyname,status,title,agent_id_friendlyname")
        objs = self._objects(body)
        if not objs:
            raise TicketError(f"lecture iTop : {self.cls} {key} introuvable", permanent=True)
        return objs[0]

    async def find(self, ref: str) -> Remote | None:
        oql = f"SELECT {self.cls} WHERE title LIKE '%{_oql_text(ref)}%'"
        body = await self._op("recherche iTop", operation="core/get", **{"class": self.cls}, key=oql,
                              output_fields="id,ref,friendlyname,status,title,agent_id_friendlyname")
        for o in sorted(self._objects(body), key=lambda o: -int(o.get("key") or 0)):
            if ref in str((o.get("fields") or {}).get("title") or ""):
                remote = self._remote(o)
                if remote.category != "done":
                    return remote
        return None

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        fields = {"org_id": self.cfg.get("org_id"), "title": short(f"{title} [{ref}]", 255),
                  "description": body[:60000]}
        if self.cfg.get("caller_id"):
            fields["caller_id"] = self.cfg["caller_id"]
        if self.obj == "downtime":
            for field, k in (("start_date", "start"), ("end_date", "end")):
                if (window or {}).get(k):
                    fields[field] = datetime.fromtimestamp(window[k] / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        else:
            fields["urgency"] = str(URGENCY.get(priority, 2 if state == "ALERT" else 3))
            fields["impact"] = str(self.cfg.get("impact") or 2)
        for key in ("team_id", "service_id", "servicesubcategory_id"):
            if self.cfg.get(key) and (key != "team_id" or self.obj != "downtime"):
                fields[key] = self.cfg[key]
        out = await self._op("création iTop", operation="core/create", **{"class": self.cls}, fields=fields,
                             comment="HYPHA", output_fields="id,ref,friendlyname,status,title,agent_id_friendlyname")
        objs = self._objects(out)
        if not objs:
            raise TicketError("création iTop : objet absent de la réponse")
        return self._remote(objs[0])

    async def comment(self, remote_id: str, text: str) -> None:
        await self._op("journal iTop", operation="core/update", **{"class": self.cls}, key=remote_id, comment="HYPHA",
                       fields={"private_log": {"add_item": {"message": text[:60000], "format": "text"}}},
                       output_fields="id")

    async def get(self, remote_id: str) -> Remote:
        return self._remote(await self._get(remote_id))

    async def resolve(self, remote_id: str, text: str) -> Remote:
        if self.obj == "downtime":
            # Le cycle d'un changement iTop (approbation, mise en œuvre) appartient à l'équipe : HYPHA écrit la fin.
            await self.comment(remote_id, text)
            return await self.get(remote_id)
        current = self._remote(await self._get(remote_id))
        if current.category == "new":
            await self._op("affectation iTop", operation="core/apply_stimulus", **{"class": self.cls}, key=remote_id,
                           stimulus="ev_assign", comment="HYPHA",
                           fields={"team_id": self.cfg["team_id"], "agent_id": self.cfg["agent_id"]}, output_fields="id")
        fields = {"solution": text[:60000] or "HYPHA"}
        if self.cfg.get("resolution_code"):
            fields["resolution_code"] = self.cfg["resolution_code"]
        await self._op("résolution iTop", operation="core/apply_stimulus", **{"class": self.cls}, key=remote_id,
                       stimulus=self.cfg.get("resolve_stimulus") or "ev_resolve", comment="HYPHA", fields=fields,
                       output_fields="id")
        after = await self.get(remote_id)
        if after.category != "done":
            raise TicketError(f"résolution iTop non prise : {after.key} est resté « {after.status} »", permanent=True)
        return after
