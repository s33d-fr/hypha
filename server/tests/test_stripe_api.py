"""Le client Stripe envoie un vrai formulaire (faux transport, aucun réseau)."""
import asyncio
from urllib.parse import parse_qs

import httpx

from hypha.billing import stripe_api


def _appel(monkeypatch, methode, params):
    vues = []

    def reponse(requete):
        vues.append(requete)
        return httpx.Response(200, json={"id": "ok"})

    vrai = httpx.AsyncClient
    monkeypatch.setattr(stripe_api.httpx, "AsyncClient",
                        lambda **k: vrai(transport=httpx.MockTransport(reponse), **k))
    assert asyncio.run(getattr(stripe_api.Stripe("sk_essai"), methode)("/v1/x", params)) == {"id": "ok"}
    return vues[0]


def test_post_en_formulaire(monkeypatch):
    r = _appel(monkeypatch, "post", {"a": 1, "b": {"c": "é&"}, "l": [{"p": True}]})
    assert r.headers["content-type"] == "application/x-www-form-urlencoded"
    assert parse_qs(r.content.decode()) == {"a": ["1"], "b[c]": ["é&"], "l[0][p]": ["true"]}


def test_post_sans_parametre(monkeypatch):
    assert _appel(monkeypatch, "post", None).content == b""


def test_get_dans_l_adresse(monkeypatch):
    assert _appel(monkeypatch, "get", {"limit": 5}).url.query == b"limit=5"
