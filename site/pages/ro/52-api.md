---
id: api
path: /ro/docs/api/
title: API-ul HYPHA
nav: API
section: Administrare
order: 52
updated: 2026-11-19
description: "API-ul REST HYPHA: autentificare prin cheie, ingestia datelor, OpenTelemetry, evenimente de implementare, monitoare, perioade de nefuncționare, metrici, jurnale, acțiuni."
lead: Tot ce face interfața trece printr-un API JSON. O cheie de aplicație este suficientă ca s-o automatizezi.
---
## Autentificare

| Utilizare | Cheie | Antet |
|---|---|---|
| Citire și scriere ca interfața | aplicație | `X-Hypha-App-Key: hph_…` |
| Trimiterea datelor | ingestie | `X-Hypha-Api-Key: hph_…` (OTLP: și `Authorization: Bearer hph_…`) |

Cheile se creează la **Setări › Chei API** (vezi [Conturi și roluri](/ro/docs/accounts-and-roles/#keys)). O cheie de aplicație acționează cu rolul autorului ei. Adresa de bază: `https://hypha.s33d.fr/api/v1` (în găzduire proprie, adresa ta).

## Convenții

- Corpuri și răspunsuri JSON; marcaje de timp în milisecunde Unix (`ts`, `from`, `to`). Fără `from` sau `to`, ultima oră.
- Eroare: un cod de stare HTTP și `{"error": "short_code", "detail": "readable sentence"}`.
- O listă goală returnează `[]`; un obiect din afara spațiului de lucru returnează 404 `not_found`.
- Paginare: `limit` (100 implicit, cel mult 1000) și `cursor` când volumul o cere.
- O limită de formulă atinsă returnează 402 `plan_limit` cu detaliul.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Citire

| Rută | Returnează |
|---|---|
| `GET /hosts` | gazdele, starea lor și valorile lor din ultimele 2 minute (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | o gazdă, agentul ei, ultimele ei verificări |
| `GET /problems` | grupurile care nu sunt OK, sortate după prioritate |
| `GET /monitors`, `GET /monitors/{id}/history` | monitoarele și istoricul unui monitor |
| `POST /metrics/query` | seriile uneia sau mai multor interogări, cu formule |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | căutare în jurnale |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | servicii, urme, detaliile unei urme |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventar și căutare de pachete în toată flota |
| `GET /certificates` | certificatele colectate, sortate după expirare |
| `GET /usage` | consumul pe zile |

Exemplu de interogare de metrici:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Scriere

| Rută | Efect |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitoare |
| `POST /monitors/from-template` | monitor dintr-un șablon: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | silențiere până la `until` (ms) sau pe termen nelimitat (`null`) |
| `POST /monitors/{id}/groups/ack` | confirmarea unui grup, cu un comentariu |
| `POST /downtimes` | perioadă de nefuncționare; `{"duration_s": 3600, "scope": {…}}` începe imediat |
| `POST /incidents`, `POST /incidents/from-alert` | incidente |
| `POST /synthetics`, `POST /synthetics/{id}/run` | teste sintetice, rulare imediată |
| `POST /dashboards`, `POST /dashboards/import` | panouri de control |
| `POST /actions` | propune o acțiune la distanță; aprobarea sau respingerea ei cere o sesiune deschisă în interfață, niciodată o cheie |
| `POST /explain` | explicație IA: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` poate fi și `host`, `log`, `trace` sau `error` |

## Evenimente

Un eveniment apare pe cronologie, se suprapune peste grafice și poate declanșa un monitor. Exemplu, la sfârșitul unei implementări:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Graficele APM și pagina serviciului suprapun evenimentele `source:deploy`.

## Trimiterea datelor

| Rută | Conținut |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protocolul agentului (corp JSON, gzip acceptat, cel mult 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf sau JSON) |
| `POST /api/v1/intake/rum?token=…` | browser (script RUM) |

Pentru aplicațiile tale, preferă OpenTelemetry sau StatsD prin agent: vezi [Urme](/ro/docs/traces/) și [Integrări](/ro/docs/integrations/#your-own-metrics). Serverul acceptă marcaje de timp de la 14 zile în trecut până la 10 minute în viitor.

Răspunsuri de ingestie: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 cheie necunoscută; 403 cheie revocată sau de aplicație; 413 corp prea mare; 429 limită de debit; 402 limită de formulă.

## Pagini publice

- `GET /api/public/status/{slug}`: starea unei pagini de stare publicate, fără autentificare.
- `GET /api/public/dashboards/{token}`: un panou de control partajat doar pentru citire.
