---
id: api
path: /sk/docs/api/
title: API HYPHA
nav: API
section: Správa
order: 52
updated: 2026-11-19
description: "REST API HYPHA: overovanie kľúčom, príjem údajov, OpenTelemetry, udalosti nasadenia, monitory, výpadky, metriky, záznamy, akcie."
lead: Všetko, čo robí rozhranie, prechádza API vo formáte JSON. Na jeho automatizáciu stačí kľúč aplikácie.
---
## Overovanie

| Použitie | Kľúč | Hlavička |
|---|---|---|
| Čítanie a zápis ako v rozhraní | aplikácia | `X-Hypha-App-Key: hph_…` |
| Odosielanie údajov | príjem údajov | `X-Hypha-Api-Key: hph_…` (OTLP: aj `Authorization: Bearer hph_…`) |

Kľúče sa vytvárajú v **Nastavenia › Kľúče API** (pozrite [Účty a roly](/sk/docs/accounts-and-roles/#keys)). Kľúč aplikácie koná s rolou svojho autora. Základná adresa: `https://hypha.s33d.fr/api/v1` (pri vlastnom hostovaní vaša vlastná adresa).

## Konvencie

- Telá požiadaviek a odpovedí vo formáte JSON; časové pečiatky v milisekundách Unixu (`ts`, `from`, `to`). Bez `from` alebo `to` posledná hodina.
- Chyba: stav HTTP a `{"error": "short_code", "detail": "readable sentence"}`.
- Prázdny zoznam vracia `[]`; objekt mimo priestoru vracia 404 `not_found`.
- Stránkovanie: `limit` (predvolene 100, najviac 1 000) a `cursor`, keď to objem vyžaduje.
- Dosiahnutý limit plánu vracia 402 `plan_limit` s podrobnosťou.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Čítanie

| Cesta | Vracia |
|---|---|
| `GET /hosts` | hostiteľov, ich stav a ich hodnoty za posledné 2 minúty (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | hostiteľa, jeho agenta, jeho posledné kontroly |
| `GET /problems` | skupiny, ktoré nie sú OK, zoradené podľa priority |
| `GET /monitors`, `GET /monitors/{id}/history` | monitory a históriu monitora |
| `POST /metrics/query` | rady jedného alebo viacerých dopytov, so vzorcami |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | vyhľadávanie v záznamoch |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | služby, trasy, detail trasy |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventár a vyhľadávanie balíčkov naprieč flotilou |
| `GET /certificates` | zhromaždené certifikáty zoradené podľa vypršania |
| `GET /usage` | spotrebu po dňoch |

Príklad dopytu na metriky:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Zápis

| Cesta | Účinok |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitory |
| `POST /monitors/from-template` | monitor zo šablóny: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | stlmiť do `until` (ms) alebo neobmedzene (`null`) |
| `POST /monitors/{id}/groups/ack` | potvrdiť skupinu, s komentárom |
| `POST /downtimes` | výpadok; `{"duration_s": 3600, "scope": {…}}` začína okamžite |
| `POST /incidents`, `POST /incidents/from-alert` | incidenty |
| `POST /synthetics`, `POST /synthetics/{id}/run` | syntetické testy, okamžité spustenie |
| `POST /dashboards`, `POST /dashboards/import` | prístrojové panely |
| `POST /actions` | navrhnúť vzdialenú akciu; jej schválenie alebo zamietnutie vyžaduje reláciu otvorenú v rozhraní, nikdy kľúč |
| `POST /explain` | vysvetlenie AI: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` môže byť aj `host`, `log`, `trace` alebo `error` |

## Udalosti

Udalosť sa zobrazí na časovej osi, prekryje grafy a môže spustiť monitor. Príklad na konci nasadenia:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Grafy APM a stránka služby prekrývajú udalosti `source:deploy`.

## Odosielanie údajov

| Cesta | Obsah |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protokol agenta (telo JSON, gzip prijímaný, najviac 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf alebo JSON) |
| `POST /api/v1/intake/rum?token=…` | prehliadač (skript RUM) |

Pre vlastné aplikácie uprednostnite OpenTelemetry alebo StatsD cez agenta: pozrite [Trasy](/sk/docs/traces/) a [Integrácie](/sk/docs/integrations/#your-own-metrics). Server prijíma časové pečiatky od 14 dní v minulosti do 10 minút v budúcnosti.

Odpovede príjmu: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 neznámy kľúč; 403 zrušený kľúč alebo kľúč aplikácie; 413 príliš veľké telo; 429 početnosť; 402 limit plánu.

## Verejné stránky

- `GET /api/public/status/{slug}`: stav zverejnenej stavovej stránky, bez overovania.
- `GET /api/public/dashboards/{token}`: prístrojový panel zdieľaný len na čítanie.
