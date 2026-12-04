---
id: api
path: /sv/docs/api/
title: HYPHA-API
nav: API
section: Administrera
order: 52
updated: 2026-11-19
description: "HYPHA:s REST-API: autentisering med nycklar, datainmatning, OpenTelemetry, driftsättningshändelser, övervakare, driftstopp, mätvärden, loggar, åtgärder."
lead: Allt som gränssnittet gör går via ett JSON-API. En programnyckel räcker för att automatisera det.
---
## Autentisering

| Användning | Nyckel | Rubrik |
|---|---|---|
| Läsa och skriva som gränssnittet | program | `X-Hypha-App-Key: hph_…` |
| Skicka data | inmatning | `X-Hypha-Api-Key: hph_…` (OTLP: även `Authorization: Bearer hph_…`) |

Nycklar skapas i **Inställningar › API-nycklar** (se [Konton och roller](/sv/docs/accounts-and-roles/#keys)). En programnyckel agerar med sin upphovspersons roll. Basadress: `https://hypha.s33d.fr/api/v1` (vid egen drift din egen adress).

## Konventioner

- JSON-kroppar och -svar; tidsstämplar i Unix-millisekunder (`ts`, `from`, `to`). Utan `from` eller `to` den senaste timmen.
- Fel: en HTTP-status och `{"error": "short_code", "detail": "readable sentence"}`.
- En tom lista returnerar `[]`; ett objekt utanför miljön returnerar 404 `not_found`.
- Sidindelning: `limit` (100 som standard, högst 1 000) och `cursor` när volymen kräver det.
- En nådd plangräns returnerar 402 `plan_limit` med detaljerna.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Läsa

| Rutt | Returnerar |
|---|---|
| `GET /hosts` | värdar, deras tillstånd och deras värden de senaste 2 minuterna (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | en värd, dess agent, dess senaste kontroller |
| `GET /problems` | grupper som inte är OK, sorterade efter prioritet |
| `GET /monitors`, `GET /monitors/{id}/history` | övervakare och en övervakares historik |
| `POST /metrics/query` | serier från en eller flera frågor, med formler |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | sökning i loggar |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | tjänster, spårningar, detaljer för en spårning |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventering och sökning efter paket i hela serverparken |
| `GET /certificates` | insamlade certifikat, sorterade efter utgångsdatum |
| `GET /usage` | användning per dag |

Exempel på en mätvärdesfråga:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Skriva

| Rutt | Effekt |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | övervakare |
| `POST /monitors/from-template` | övervakare från en mall: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | tysta till `until` (ms) eller på obestämd tid (`null`) |
| `POST /monitors/{id}/groups/ack` | kvittera en grupp, med en kommentar |
| `POST /downtimes` | driftstopp; `{"duration_s": 3600, "scope": {…}}` startar direkt |
| `POST /incidents`, `POST /incidents/from-alert` | incidenter |
| `POST /synthetics`, `POST /synthetics/{id}/run` | syntetiska tester, omedelbar körning |
| `POST /dashboards`, `POST /dashboards/import` | instrumentpaneler |
| `POST /actions` | föreslå en fjärråtgärd; att godkänna eller avslå den kräver en session som är öppnad i gränssnittet, aldrig en nyckel |
| `POST /explain` | AI-förklaring: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` kan också vara `host`, `log`, `trace` eller `error` |

## Händelser

En händelse visas på tidslinjen, läggs över diagram och kan utlösa en övervakare. Exempel, i slutet av en driftsättning:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM-diagrammen och tjänstesidan lägger händelser med `source:deploy` över sig.

## Skicka data

| Rutt | Innehåll |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | agentprotokoll (JSON-kropp, gzip godtas, högst 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf eller JSON) |
| `POST /api/v1/intake/rum?token=…` | webbläsare (RUM-skript) |

För dina egna program, välj hellre OpenTelemetry eller StatsD via agenten: se [Spårningar](/sv/docs/traces/) och [Integrationer](/sv/docs/integrations/#your-own-metrics). Servern godtar tidsstämplar från 14 dagar bakåt i tiden till 10 minuter framåt.

Svar vid inmatning: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 okänd nyckel; 403 återkallad nyckel eller programnyckel; 413 för stor kropp; 429 hastighetsgräns; 402 plangräns.

## Publika sidor

- `GET /api/public/status/{slug}`: tillståndet för en publicerad statussida, utan autentisering.
- `GET /api/public/dashboards/{token}`: en instrumentpanel som delats skrivskyddat.
