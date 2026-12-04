---
id: api
path: /hr/docs/api/
title: API HYPHA
nav: API
section: Administracija
order: 52
updated: 2026-11-19
description: "REST API HYPHA: autentifikacija ključem, unos podataka, OpenTelemetry, događaji isporuke, monitori, vremena nedostupnosti, metrike, dnevnici, radnje."
lead: Sve što radi sučelje ide preko JSON API-ja. Za automatizaciju je dovoljan aplikacijski ključ.
---
## Autentifikacija

| Uporaba | Ključ | Zaglavlje |
|---|---|---|
| Čitanje i pisanje kao sučelje | aplikacijski | `X-Hypha-App-Key: hph_…` |
| Slanje podataka | za unos | `X-Hypha-Api-Key: hph_…` (OTLP: također `Authorization: Bearer hph_…`) |

Ključevi se stvaraju u **Postavke › API ključevi** (vidi [Računi i uloge](/hr/docs/accounts-and-roles/#keys)). Aplikacijski ključ djeluje s ulogom svojeg autora. Osnovna adresa: `https://hypha.s33d.fr/api/v1` (kod vlastitog hostinga vaša vlastita adresa).

## Konvencije

- JSON tijela i odgovori; vremenske oznake u Unix milisekundama (`ts`, `from`, `to`). Bez `from` ili `to` vrijedi zadnji sat.
- Pogreška: HTTP status i `{"error": "short_code", "detail": "readable sentence"}`.
- Prazan popis vraća `[]`; objekt izvan prostora vraća 404 `not_found`.
- Straničenje: `limit` (prema zadanim postavkama 100, najviše 1000) i `cursor` kad to zahtijeva volumen.
- Dosegnuto ograničenje paketa vraća 402 `plan_limit` s detaljem.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Čitanje

| Ruta | Vraća |
|---|---|
| `GET /hosts` | hostove, njihovo stanje i njihove vrijednosti u zadnje 2 minute (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | host, njegova agenta, njegove zadnje provjere |
| `GET /problems` | grupe koje nisu OK, sortirane po prioritetu |
| `GET /monitors`, `GET /monitors/{id}/history` | monitore i povijest monitora |
| `POST /metrics/query` | serije jednog ili više upita, s formulama |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | pretraživanje dnevnika |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | servise, tragove, detalje traga |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | popis i pretraživanje paketa kroz cijelu flotu |
| `GET /certificates` | prikupljene certifikate, sortirane po isteku |
| `GET /usage` | potrošnju po danima |

Primjer upita za metrike:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Pisanje

| Ruta | Učinak |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitori |
| `POST /monitors/from-template` | monitor iz predloška: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | utišavanje do `until` (ms) ili na neodređeno (`null`) |
| `POST /monitors/{id}/groups/ack` | potvrda grupe, s komentarom |
| `POST /downtimes` | vrijeme nedostupnosti; `{"duration_s": 3600, "scope": {…}}` počinje odmah |
| `POST /incidents`, `POST /incidents/from-alert` | incidenti |
| `POST /synthetics`, `POST /synthetics/{id}/run` | sintetički testovi, trenutno izvođenje |
| `POST /dashboards`, `POST /dashboards/import` | nadzorne ploče |
| `POST /actions` | prijedlog udaljene radnje; za njezino odobravanje ili odbijanje potrebna je sesija otvorena u sučelju, nikad ključ |
| `POST /explain` | objašnjenje umjetne inteligencije: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` može biti i `host`, `log`, `trace` ili `error` |

## Događaji

Događaj se pojavljuje na vremenskoj crti, preklapa grafikone i može pokrenuti monitor. Primjer, na kraju isporuke:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM grafikoni i stranica servisa preklapaju događaje `source:deploy`.

## Slanje podataka

| Ruta | Sadržaj |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protokol agenta (JSON tijelo, gzip prihvaćen, najviše 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf ili JSON) |
| `POST /api/v1/intake/rum?token=…` | preglednik (RUM skripta) |

Za vlastite aplikacije radije koristite OpenTelemetry ili StatsD preko agenta: vidi [Tragovi](/hr/docs/traces/) i [Integracije](/hr/docs/integrations/#your-own-metrics). Poslužitelj prihvaća vremenske oznake od 14 dana u prošlosti do 10 minuta u budućnosti.

Odgovori unosa: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 nepoznat ključ; 403 opozvan ključ ili aplikacijski ključ; 413 tijelo preveliko; 429 ograničenje brzine; 402 ograničenje paketa.

## Javne stranice

- `GET /api/public/status/{slug}`: stanje objavljene stranice statusa, bez autentifikacije.
- `GET /api/public/dashboards/{token}`: nadzorna ploča podijeljena samo za čitanje.
