"""Appel du modèle de l'agent d'astreinte : API compatible OpenAI, sortie JSON contrainte par un schéma.

Les outils natifs (`tools`) ne sont pas employés : tous les serveurs de modèles ne les lisent pas, alors
que la sortie contrainte par un schéma JSON est commune à vLLM, llama.cpp et aux services en ligne."""
import json
import logging

import httpx

log = logging.getLogger("hypha.oncall")

ATTEMPTS = 3


class ModelError(Exception):
    pass


class Model:
    def __init__(self, url: str, model: str, key: str = "", timeout_s: float = 600,
                 transport: httpx.AsyncBaseTransport | None = None):
        self.url, self.model, self.timeout_s = url, model, timeout_s
        self.headers = {"Authorization": f"Bearer {key}"} if key else {}
        self.transport = transport          # essais seulement (httpx.MockTransport)
        self.tokens = 0

    async def ask(self, messages: list[dict], name: str, schema: dict, max_tokens: int = 3500) -> dict:
        """Objet JSON conforme au schéma ; ModelError après trois essais."""
        payload = {"model": self.model, "messages": messages, "temperature": 0.2, "max_tokens": max_tokens,
                   "response_format": {"type": "json_schema", "json_schema": {"name": name, "schema": schema}}}
        why = ""
        for n in range(ATTEMPTS):
            payload["seed"] = n + 1
            try:
                async with httpx.AsyncClient(timeout=self.timeout_s, transport=self.transport,
                                             headers=self.headers) as client:
                    r = await client.post(self.url + "/v1/chat/completions", json=payload)
            except httpx.HTTPError as e:
                why = f"modèle injoignable ({type(e).__name__})"
                continue
            if r.status_code != 200:
                why = f"réponse {r.status_code} du modèle"
                if 400 <= r.status_code < 500 and r.status_code != 429:
                    break
                continue
            try:
                body = r.json()
                out = json.loads(body["choices"][0]["message"]["content"])
            except (ValueError, KeyError, IndexError, TypeError):
                why = "réponse illisible du modèle"
                continue
            self.tokens += int((body.get("usage") or {}).get("total_tokens") or 0)
            if isinstance(out, dict) and all(k in out for k in schema.get("required", ())):
                return out
            why = "réponse incomplète du modèle"
        raise ModelError(why)
