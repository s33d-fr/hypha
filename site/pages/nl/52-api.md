---
id: api
path: /nl/docs/api/
title: HYPHA-API
nav: API
section: Beheren
order: 52
updated: 2026-11-19
description: "De REST-API van HYPHA: authenticatie met sleutels, gegevensinname, OpenTelemetry, deployment-gebeurtenissen, monitoren, downtimes, metrieken, logboeken, acties."
lead: Alles wat de interface doet, loopt via een JSON-API. Een applicatiesleutel volstaat om het te automatiseren.
---
## Authenticatie

| Gebruik | Sleutel | Header |
|---|---|---|
| Lezen en schrijven zoals de interface | applicatie | `X-Hypha-App-Key: hph_…` |
| Gegevens sturen | ingestie | `X-Hypha-Api-Key: hph_…` (OTLP: ook `Authorization: Bearer hph_…`) |

Sleutels worden aangemaakt in **Instellingen › API-sleutels** (zie [Accounts en rollen](/nl/docs/accounts-and-roles/#keys)). Een applicatiesleutel handelt met de rol van zijn auteur. Basisadres: `https://hypha.s33d.fr/api/v1` (bij zelf hosten je eigen adres).

## Conventies

- JSON-bodies en -antwoorden; tijdstempels in Unix-milliseconden (`ts`, `from`, `to`). Zonder `from` of `to` het laatste uur.
- Fout: een HTTP-status en `{"error": "short_code", "detail": "readable sentence"}`.
- Een lege lijst geeft `[]` terug; een object buiten de omgeving geeft 404 `not_found` terug.
- Paginering: `limit` (standaard 100, hoogstens 1.000) en `cursor` wanneer het volume dat vereist.
- Een bereikte abonnementslimiet geeft 402 `plan_limit` terug met de details.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Lezen

| Route | Geeft terug |
|---|---|
| `GET /hosts` | hosts, hun status en hun waarden over de laatste 2 minuten (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | een host, zijn agent, zijn laatste controles |
| `GET /problems` | groepen die niet OK zijn, gesorteerd op prioriteit |
| `GET /monitors`, `GET /monitors/{id}/history` | monitoren en de geschiedenis van een monitor |
| `POST /metrics/query` | reeksen van een of meer queries, met formules |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | zoeken in logboeken |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | services, traces, details van een trace |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventaris en zoeken naar pakketten in het hele serverpark |
| `GET /certificates` | verzamelde certificaten, gesorteerd op vervaldatum |
| `GET /usage` | verbruik per dag |

Voorbeeld van een metriekquery:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Schrijven

| Route | Effect |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitoren |
| `POST /monitors/from-template` | monitor vanuit een sjabloon: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | dempen tot `until` (ms) of voor onbepaalde tijd (`null`) |
| `POST /monitors/{id}/groups/ack` | een groep bevestigen, met een opmerking |
| `POST /downtimes` | downtime; `{"duration_s": 3600, "scope": {…}}` start meteen |
| `POST /incidents`, `POST /incidents/from-alert` | incidenten |
| `POST /synthetics`, `POST /synthetics/{id}/run` | synthetische tests, directe uitvoering |
| `POST /dashboards`, `POST /dashboards/import` | dashboards |
| `POST /actions` | een actie op afstand voorstellen; goedkeuren of afwijzen vereist een in de interface geopende sessie, nooit een sleutel |
| `POST /explain` | AI-uitleg: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` kan ook `host`, `log`, `trace` of `error` zijn |

## Gebeurtenissen

Een gebeurtenis verschijnt op de tijdlijn, ligt over grafieken heen en kan een monitor activeren. Voorbeeld, aan het einde van een deployment:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

De APM-grafieken en de servicepagina leggen de gebeurtenissen `source:deploy` eroverheen.

## Gegevens sturen

| Route | Inhoud |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | agentprotocol (JSON-body, gzip toegestaan, hoogstens 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf of JSON) |
| `POST /api/v1/intake/rum?token=…` | browser (RUM-script) |

Geef voor je eigen applicaties de voorkeur aan OpenTelemetry of StatsD via de agent: zie [Traces](/nl/docs/traces/) en [Integraties](/nl/docs/integrations/#your-own-metrics). De server accepteert tijdstempels van 14 dagen in het verleden tot 10 minuten in de toekomst.

Antwoorden van de inname: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 onbekende sleutel; 403 ingetrokken sleutel of applicatiesleutel; 413 body te groot; 429 snelheidslimiet; 402 abonnementslimiet.

## Openbare pagina’s

- `GET /api/public/status/{slug}`: de status van een gepubliceerde statuspagina, zonder authenticatie.
- `GET /api/public/dashboards/{token}`: een dashboard dat alleen-lezen is gedeeld.
