---
id: api
path: /sl/docs/api/
title: API HYPHA
nav: API
section: Upravljanje
order: 52
updated: 2026-11-19
description: "REST API HYPHA: overjanje s ključem, zajem podatkov, OpenTelemetry, dogodki uvedbe, monitorji, časi nedelovanja, metrike, dnevniki, dejanja."
lead: Vse, kar naredi vmesnik, gre prek API-ja JSON. Za avtomatizacijo zadošča ključ aplikacije.
---
## Overjanje

| Uporaba | Ključ | Glava |
|---|---|---|
| Branje in pisanje kot vmesnik | aplikacija | `X-Hypha-App-Key: hph_…` |
| Pošiljanje podatkov | zajem | `X-Hypha-Api-Key: hph_…` (OTLP: tudi `Authorization: Bearer hph_…`) |

Ključi se ustvarijo v **Nastavitve › Ključi API** (glejte [Računi in vloge](/sl/docs/accounts-and-roles/#keys)). Ključ aplikacije deluje z vlogo svojega avtorja. Osnovni naslov: `https://hypha.s33d.fr/api/v1` (pri lastnem gostovanju vaš lasten naslov).

## Dogovori

- Telesa in odgovori v JSON; časovni žigi v milisekundah Unix (`ts`, `from`, `to`). Brez `from` ali `to` velja zadnja ura.
- Napaka: stanje HTTP in `{"error": "short_code", "detail": "readable sentence"}`.
- Prazen seznam vrne `[]`; predmet zunaj prostora vrne 404 `not_found`.
- Oštevilčenje strani: `limit` (privzeto 100, največ 1000) in `cursor`, kadar to zahteva obseg.
- Dosežena omejitev paketa vrne 402 `plan_limit` s podrobnostjo.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Branje

| Pot | Vrne |
|---|---|
| `GET /hosts` | gostitelje, njihovo stanje in njihove vrednosti v zadnjih 2 minutah (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | gostitelja, njegovega agenta, njegova zadnja preverjanja |
| `GET /problems` | skupine, ki niso OK, razvrščene po prioriteti |
| `GET /monitors`, `GET /monitors/{id}/history` | monitorje in zgodovino monitorja |
| `POST /metrics/query` | serije ene ali več poizvedb, s formulami |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | iskanje po dnevnikih |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | storitve, sledi, podrobnosti sledi |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | popis in iskanje paketov po vsej floti |
| `GET /certificates` | zbrana potrdila, razvrščena po poteku |
| `GET /usage` | poraba po dnevih |

Primer poizvedbe po metrikah:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Pisanje

| Pot | Učinek |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitorji |
| `POST /monitors/from-template` | monitor iz predloge: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | utišanje do `until` (ms) ali za nedoločen čas (`null`) |
| `POST /monitors/{id}/groups/ack` | potrditev skupine, s komentarjem |
| `POST /downtimes` | čas nedelovanja; `{"duration_s": 3600, "scope": {…}}` se začne takoj |
| `POST /incidents`, `POST /incidents/from-alert` | incidenti |
| `POST /synthetics`, `POST /synthetics/{id}/run` | sintetični testi, takojšnja izvedba |
| `POST /dashboards`, `POST /dashboards/import` | nadzorne plošče |
| `POST /actions` | predlog oddaljenega dejanja; za odobritev ali zavrnitev je potrebna seja, odprta v vmesniku, nikoli ključ |
| `POST /explain` | razlaga umetne inteligence: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` je lahko tudi `host`, `log`, `trace` ali `error` |

## Dogodki

Dogodek se pojavi na časovnici, prekrije grafe in lahko sproži monitor. Primer, ob koncu uvedbe:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Grafi APM in stran storitve prekrijejo dogodke `source:deploy`.

## Pošiljanje podatkov

| Pot | Vsebina |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protokol agenta (telo JSON, gzip sprejet, največ 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf ali JSON) |
| `POST /api/v1/intake/rum?token=…` | brskalnik (skript RUM) |

Za lastne aplikacije raje uporabite OpenTelemetry ali StatsD prek agenta: glejte [Sledi](/sl/docs/traces/) in [Integracije](/sl/docs/integrations/#your-own-metrics). Strežnik sprejema časovne žige od 14 dni v preteklosti do 10 minut v prihodnosti.

Odgovori zajema: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 neznan ključ; 403 preklican ključ ali ključ aplikacije; 413 telo preveliko; 429 omejitev hitrosti; 402 omejitev paketa.

## Javne strani

- `GET /api/public/status/{slug}`: stanje objavljene strani stanja, brez overjanja.
- `GET /api/public/dashboards/{token}`: nadzorna plošča, deljena samo za branje.
