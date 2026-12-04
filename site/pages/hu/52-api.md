---
id: api
path: /hu/docs/api/
title: HYPHA API
nav: API
section: Adminisztráció
order: 52
updated: 2026-11-19
description: "A HYPHA REST API-ja: kulcsos hitelesítés, adatbetöltés, OpenTelemetry, telepítési események, monitorok, leállások, metrikák, naplók, műveletek."
lead: Minden, amit a felület csinál, egy JSON API-n megy át. Az automatizáláshoz egy alkalmazáskulcs elég.
---
## Hitelesítés

| Használat | Kulcs | Fejléc |
|---|---|---|
| Olvasás és írás, mint a felületen | alkalmazás | `X-Hypha-App-Key: hph_…` |
| Adatok küldése | betöltési | `X-Hypha-Api-Key: hph_…` (OTLP: `Authorization: Bearer hph_…` is) |

A kulcsokat a **Beállítások › API-kulcsok** alatt hozod létre (lásd: [Fiókok és szerepek](/hu/docs/accounts-and-roles/#keys)). Az alkalmazáskulcs a szerzője szerepével működik. Alapcím: `https://hypha.s33d.fr/api/v1` (saját üzemeltetésnél a saját címed).

## Konvenciók

- JSON törzsek és válaszok; az időbélyegek Unix-ezredmásodpercben (`ts`, `from`, `to`). `from` vagy `to` nélkül az utolsó óra.
- Hiba: egy HTTP-állapot és `{"error": "short_code", "detail": "readable sentence"}`.
- Az üres lista `[]`-t ad vissza; a munkaterületen kívüli objektum 404 `not_found` választ ad.
- Lapozás: `limit` (alapértelmezés szerint 100, legfeljebb 1000) és `cursor`, ha a mennyiség megköveteli.
- Az elért csomagkorlát 402 `plan_limit` választ ad a részlettel.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Olvasás

| Útvonal | Mit ad vissza |
|---|---|
| `GET /hosts` | a gazdagépek, állapotuk és az utolsó 2 perc értékeik (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | egy gazdagép, az ügynöke, a legutóbbi ellenőrzései |
| `GET /problems` | a nem OK csoportok, prioritás szerint rendezve |
| `GET /monitors`, `GET /monitors/{id}/history` | a monitorok és egy monitor előzményei |
| `POST /metrics/query` | egy vagy több lekérdezés adatsorai, képletekkel |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | naplókeresés |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | szolgáltatások, nyomkövetések, egy nyomkövetés részletei |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | leltár és csomagkeresés a teljes gépparkban |
| `GET /certificates` | a gyűjtött tanúsítványok, lejárat szerint rendezve |
| `GET /usage` | használat naponta |

Példa metrikalekérdezésre:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Írás

| Útvonal | Hatás |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitorok |
| `POST /monitors/from-template` | monitor egy sablonból: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | némítás az `until` (ms) időpontig vagy határozatlan ideig (`null`) |
| `POST /monitors/{id}/groups/ack` | egy csoport nyugtázása megjegyzéssel |
| `POST /downtimes` | leállás; a `{"duration_s": 3600, "scope": {…}}` azonnal elindul |
| `POST /incidents`, `POST /incidents/from-alert` | incidensek |
| `POST /synthetics`, `POST /synthetics/{id}/run` | szintetikus tesztek, azonnali futtatás |
| `POST /dashboards`, `POST /dashboards/import` | irányítópultok |
| `POST /actions` | távoli művelet javaslata; a jóváhagyásához vagy elutasításához a felületen megnyitott munkamenet kell, soha nem kulcs |
| `POST /explain` | MI-magyarázat: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; a `kind` lehet még `host`, `log`, `trace` vagy `error` |

## Események

Egy esemény megjelenik az idővonalon, rákerül a grafikonokra, és monitort indíthat. Példa egy telepítés végén:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Az APM-grafikonokra és a szolgáltatás oldalára rákerülnek a `source:deploy` események.

## Adatok küldése

| Útvonal | Tartalom |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | ügynökprotokoll (JSON törzs, gzip elfogadott, legfeljebb 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf vagy JSON) |
| `POST /api/v1/intake/rum?token=…` | böngésző (RUM-szkript) |

A saját alkalmazásaidhoz inkább az OpenTelemetryt vagy a StatsD-t válaszd az ügynökön keresztül: lásd: [Nyomkövetések](/hu/docs/traces/) és [Integrációk](/hu/docs/integrations/#your-own-metrics). A szerver a 14 nappal korábbi és a 10 perccel későbbi időbélyegeket fogadja el.

Betöltési válaszok: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 ismeretlen kulcs; 403 visszavont vagy alkalmazáskulcs; 413 túl nagy törzs; 429 sebességkorlát; 402 csomagkorlát.

## Nyilvános oldalak

- `GET /api/public/status/{slug}`: egy közzétett állapotoldal állapota, hitelesítés nélkül.
- `GET /api/public/dashboards/{token}`: csak olvasásra megosztott irányítópult.
