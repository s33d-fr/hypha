"""Client GLPI (API REST historique `apirest.php`, contrat § 58) : le canal GLPI de la vague 6 passe par la file des
outils de tickets. Il gagne le lien gardé en base, la relecture (statut, personne affectée) et la reprise d'un envoi
coupé ; les tickets qu'il ouvrait avant se retrouvent par la même référence dans le titre.

API éprouvée sur GLPI 12.0.2 pour la vague 6 ; doc lue le 19/12/2026 (apirest.md du dépôt glpi-project/glpi) :
- session par `initSession` (App-Token, `Authorization: user_token …`), fermée par `killSession` après chaque
  opération ;
- recherche par le moteur de GLPI (champ 1 titre « contains », 12 statut « notold » = ni résolu ni clos, 2 id) ;
- ticket (incident, ou demande si `ticket_type` = 2) pour un problème ou un incident déclaré ; changement (`Change`)
  pour une maintenance planifiée (fenêtre dans `time_to_resolve` et le texte) ;
- suivi (`ITILFollowup`), solution (`ITILSolution`) qui fait passer l'objet « résolu » ; à défaut, statut posé ;
- personne affectée : acteurs de type 2 (`Ticket_User`, `Change_User`), nom rendu par `expand_dropdowns`.
"""
import html
import json
from datetime import datetime, timezone
from urllib.parse import urlencode

from .base import Remote, TicketError, short

SOLVED = 5
DONE = {5, 6}                                   # résolu, clos
NEW = {1}
URGENCY = {1: 5, 2: 4, 3: 3, 4: 2, 5: 1}        # priorité HYPHA → urgence GLPI (5 = très haute)
STATUS = {"Ticket": {1: "Nouveau", 2: "En cours (attribué)", 3: "En cours (planifié)", 4: "En attente", 5: "Résolu",
                     6: "Clos"},
          "Change": {1: "Nouveau", 9: "Évaluation", 10: "Approbation", 7: "Accepté", 4: "En attente", 11: "Test",
                     12: "Qualification", 5: "Appliqué", 8: "En observation", 6: "Clos", 13: "Refusé", 14: "Annulé"}}
CHANGE_DONE = {5, 6, 13, 14}                    # appliqué, clos, refusé, annulé (src/Change.php de GLPI 12)


def base_url(cfg: dict) -> str:
    url = (cfg.get("url") or "").rstrip("/")
    if not url.endswith("apirest.php") and "/apirest.php/" not in url + "/":
        url += "/apirest.php"
    return url


def _html(text: str) -> str:
    return "<p>" + html.escape(text or "").replace("\n", "<br>") + "</p>"


def _error(r) -> str:
    """Message de GLPI : ["ERROR_…", "texte"] ou objet, jamais un en-tête (les jetons y sont)."""
    try:
        body = r.json()
        if isinstance(body, list) and body:
            return f"réponse {r.status_code} : " + " : ".join(str(x) for x in body[:2])[:300]
        if isinstance(body, dict):
            return f"réponse {r.status_code} : " + json.dumps(body, ensure_ascii=False)[:300]
    except ValueError:
        pass
    return f"réponse {r.status_code}"


def _check(r, what: str, ok=(200, 201)) -> None:
    if r.status_code in ok:
        return
    retry = None
    if r.status_code == 429:
        try:
            retry = float(r.headers.get("Retry-After") or 60)
        except ValueError:
            retry = 60.0
    raise TicketError(f"{what} : {_error(r)}", retry_after=retry, permanent=r.status_code in (400, 401, 403, 404))


class GLPI:
    name = "GLPI"

    def __init__(self, client, cfg: dict, obj: str = "alert"):
        self.client, self.cfg, self.obj = client, cfg, obj
        self.base = base_url(cfg)
        self.itemtype = "Change" if obj == "downtime" else "Ticket"
        self.token = None

    # ── session ──
    def _headers(self) -> dict:
        h = {"App-Token": self.cfg.get("app_token", ""), "Content-Type": "application/json"}
        if self.token:
            h["Session-Token"] = self.token
        return h

    async def __aenter__(self):
        r = await self.client.get(f"{self.base}/initSession",
                                  headers={**self._headers(), "Authorization": f"user_token {self.cfg.get('user_token', '')}"})
        _check(r, "ouverture de session GLPI", ok=(200,))
        self.token = (r.json() or {}).get("session_token")
        if not self.token:
            raise TicketError("ouverture de session GLPI : session_token absent", permanent=True)
        return self

    async def __aexit__(self, *exc):
        if self.token:
            try:
                await self.client.get(f"{self.base}/killSession", headers=self._headers())
            except Exception:  # noqa: BLE001 — la session expire d'elle-même
                pass
            self.token = None

    async def _req(self, method: str, path: str, what: str, ok=(200, 201), **kw):
        r = await self.client.request(method, f"{self.base}/{path}", headers=self._headers(), **kw)
        _check(r, what, ok)
        return r.json() if r.content else None

    # ── objets ──
    def ticket_url(self, oid: int) -> str:
        root = self.base[: -len("/apirest.php")] if self.base.endswith("/apirest.php") else self.base
        return f"{root}/front/{self.itemtype.lower()}.form.php?id={oid}"

    async def _remote(self, oid: int, row: dict | None = None) -> Remote:
        if row is None:
            row = await self._req("GET", f"{self.itemtype}/{oid}", f"lecture GLPI ({self.itemtype} {oid})", ok=(200,)) or {}
        status = int(row.get("status") or 0)
        done = CHANGE_DONE if self.itemtype == "Change" else DONE
        assignee = None
        try:
            actors = await self._req("GET", f"{self.itemtype}/{oid}/{self.itemtype}_User",
                                     "acteurs GLPI", ok=(200, 206), params={"expand_dropdowns": "true"}) or []
            names = [str(a.get("users_id")) for a in actors if isinstance(a, dict) and int(a.get("type") or 0) == 2
                     and a.get("users_id") not in (None, 0, "0", "")]
            assignee = ", ".join(names) or None
        except TicketError:
            pass                                       # droits de lecture des acteurs absents : la relecture continue
        return Remote(id=str(oid), key=f"{self.itemtype} {oid}" if self.itemtype == "Change" else f"#{oid}",
                      url=self.ticket_url(oid), status=STATUS[self.itemtype].get(status, str(status)),
                      category="done" if status in done else ("new" if status in NEW else "active"), assignee=assignee)

    async def find(self, ref: str) -> Remote | None:
        q = urlencode([("criteria[0][field]", "1"), ("criteria[0][searchtype]", "contains"), ("criteria[0][value]", ref),
                       ("criteria[1][link]", "AND"), ("criteria[1][field]", "12"), ("criteria[1][searchtype]", "equals"),
                       ("criteria[1][value]", "notold"), ("forcedisplay[0]", "2"), ("forcedisplay[1]", "1"),
                       ("range", "0-49")])
        async with self:
            body = await self._req("GET", f"search/{self.itemtype}?{q}", "recherche GLPI", ok=(200, 206)) or {}
            for row in body.get("data") or []:
                oid, name = row.get("2"), str(row.get("1") or "")
                if oid is not None and str(oid).isdigit() and ref in name:      # titre revérifié
                    remote = await self._remote(int(oid))
                    if remote.category != "done":
                        return remote
        return None

    async def create(self, ref: str, title: str, body: str, priority, state: str, window: dict | None = None) -> Remote:
        data = {"name": short(f"{title} [{ref}]", 250), "content": _html(body),
                "urgency": URGENCY.get(priority, 4 if state == "ALERT" else 3), "impact": 3}
        if self.itemtype == "Ticket":
            data["type"] = int(self.cfg.get("ticket_type") or 1)
            for key in ("itilcategories_id", "requesttypes_id"):
                if self.cfg.get(key) not in (None, ""):
                    data[key] = int(self.cfg[key])
        elif (window or {}).get("end"):
            data["time_to_resolve"] = datetime.fromtimestamp(window["end"] / 1000, timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S")
        if self.cfg.get("entities_id") not in (None, ""):
            data["entities_id"] = int(self.cfg["entities_id"])
        async with self:
            created = await self._req("POST", self.itemtype, f"création GLPI ({self.itemtype})", json={"input": data})
            row = created[0] if isinstance(created, list) and created else created
            oid = int((row or {}).get("id") or 0)
            if not oid:
                raise TicketError(f"création GLPI ({self.itemtype}) : identifiant absent de la réponse")
            return await self._remote(oid)

    async def comment(self, remote_id: str, text: str) -> None:
        async with self:
            await self._req("POST", f"{self.itemtype}/{remote_id}/ITILFollowup", "suivi GLPI",
                            json={"input": {"itemtype": self.itemtype, "items_id": int(remote_id), "content": _html(text)}})

    async def get(self, remote_id: str) -> Remote:
        async with self:
            return await self._remote(int(remote_id))

    async def resolve(self, remote_id: str, text: str) -> Remote:
        async with self:
            try:
                await self._req("POST", f"{self.itemtype}/{remote_id}/ITILSolution", "solution GLPI",
                                json={"input": {"itemtype": self.itemtype, "items_id": int(remote_id), "content": _html(text)}})
            except TicketError:
                await self._req("PUT", f"{self.itemtype}/{remote_id}", "statut GLPI", ok=(200, 201, 207),
                                json={"input": {"status": SOLVED}})
            after = await self._remote(int(remote_id))
        if after.category != "done":
            raise TicketError(f"résolution GLPI non prise : {after.key} est resté « {after.status} »", permanent=True)
        return after
