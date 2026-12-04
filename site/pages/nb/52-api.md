---
id: api
path: /nb/docs/api/
title: HYPHA-API-et
nav: API
section: Administrer
order: 52
updated: 2026-11-19
description: "REST-API-et i HYPHA: autentisering med nøkkel, datainnsamling, OpenTelemetry, utrullingshendelser, overvåkere, nedetider, metrikker, logger, handlinger."
lead: Alt grensesnittet gjør, går gjennom et JSON-API. En applikasjonsnøkkel er nok til å automatisere det.
---
## Autentisering

| Bruk | Nøkkel | Header |
|---|---|---|
| Lese og skrive som grensesnittet | applikasjon | `X-Hypha-App-Key: hph_…` |
| Sende data | innsamling | `X-Hypha-Api-Key: hph_…` (OTLP: også `Authorization: Bearer hph_…`) |

Nøklene opprettes i **Innstillinger › API-nøkler** (se [Kontoer og roller](/nb/docs/accounts-and-roles/#keys)). En applikasjonsnøkkel handler med rollen til forfatteren sin. Basisadresse: `https://hypha.s33d.fr/api/v1` (ved egendrift, din egen adresse).

## Konvensjoner

- JSON i forespørsler og svar; tidsstempler i Unix-millisekunder (`ts`, `from`, `to`). Uten `from` eller `to`, den siste timen.
- Feil: en HTTP-status og `{"error": "short_code", "detail": "readable sentence"}`.
- En tom liste returnerer `[]`; et objekt utenfor arbeidsområdet returnerer 404 `not_found`.
- Paginering: `limit` (100 som standard, 1 000 på det meste) og `cursor` når volumet krever det.
- En abonnementsgrense som er nådd, returnerer 402 `plan_limit` med detaljene.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Les

| Rute | Returnerer |
|---|---|
| `GET /hosts` | verter, tilstanden deres og verdiene deres de siste 2 minuttene (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | en vert, agenten og de siste kontrollene |
| `GET /problems` | grupper som ikke er OK, sortert etter prioritet |
| `GET /monitors`, `GET /monitors/{id}/history` | overvåkere og historikken til en overvåker |
| `POST /metrics/query` | serier fra én eller flere spørringer, med formler |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | loggsøk |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | tjenester, sporinger, detaljer om en sporing |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventar og pakkesøk i hele serverparken |
| `GET /certificates` | innsamlede sertifikater, sortert etter utløp |
| `GET /usage` | forbruk per dag |

Eksempel på en metrikkspørring:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Skriv

| Rute | Virkning |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | overvåkere |
| `POST /monitors/from-template` | overvåker fra en mal: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | dempe til `until` (ms) eller på ubestemt tid (`null`) |
| `POST /monitors/{id}/groups/ack` | kvittere for en gruppe, med en kommentar |
| `POST /downtimes` | nedetid; `{"duration_s": 3600, "scope": {…}}` starter med en gang |
| `POST /incidents`, `POST /incidents/from-alert` | incidenter |
| `POST /synthetics`, `POST /synthetics/{id}/run` | syntetiske tester, umiddelbar kjøring |
| `POST /dashboards`, `POST /dashboards/import` | dashbord |
| `POST /actions` | foreslå en handling på avstand; å godkjenne eller avvise den krever en økt åpnet i grensesnittet, aldri en nøkkel |
| `POST /explain` | KI-forklaring: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` kan også være `host`, `log`, `trace` eller `error` |

## Hendelser

En hendelse vises på tidslinjen, legger seg over diagrammer og kan utløse en overvåker. Eksempel, ved slutten av en utrulling:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM-diagrammene og tjenestesiden viser hendelsene `source:deploy` lagt over.

## Send data

| Rute | Innhold |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | agentprotokoll (JSON-innhold, gzip godtas, 10 MB på det meste) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf eller JSON) |
| `POST /api/v1/intake/rum?token=…` | nettleser (RUM-skript) |

For dine egne applikasjoner bør du foretrekke OpenTelemetry eller StatsD via agenten: se [Sporinger](/nb/docs/traces/) og [Integrasjoner](/nb/docs/integrations/#your-own-metrics). Serveren godtar tidsstempler fra 14 dager tilbake i tid til 10 minutter fram i tid.

Svar fra innsamlingen: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 ukjent nøkkel; 403 tilbakekalt nøkkel eller applikasjonsnøkkel; 413 for stort innhold; 429 hastighetsgrense; 402 abonnementsgrense.

## Offentlige sider

- `GET /api/public/status/{slug}`: tilstanden til en publisert statusside, uten autentisering.
- `GET /api/public/dashboards/{token}`: et dashbord delt skrivebeskyttet.
