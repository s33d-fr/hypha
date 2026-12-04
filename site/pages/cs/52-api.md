---
id: api
path: /cs/docs/api/
title: API HYPHA
nav: API
section: Správa
order: 52
updated: 2026-11-19
description: "REST API HYPHA: ověřování klíčem, příjem dat, OpenTelemetry, události nasazení, monitory, výpadky, metriky, záznamy, akce."
lead: Vše, co dělá rozhraní, prochází API ve formátu JSON. K jeho automatizaci stačí klíč aplikace.
---
## Ověřování

| Použití | Klíč | Hlavička |
|---|---|---|
| Čtení a zápis jako v rozhraní | aplikace | `X-Hypha-App-Key: hph_…` |
| Odesílání dat | příjem dat | `X-Hypha-Api-Key: hph_…` (OTLP: také `Authorization: Bearer hph_…`) |

Klíče se vytvářejí v **Nastavení › Klíče API** (viz [Účty a role](/cs/docs/accounts-and-roles/#keys)). Klíč aplikace jedná s rolí svého autora. Základní adresa: `https://hypha.s33d.fr/api/v1` (při vlastním hostování vaše vlastní adresa).

## Konvence

- Těla požadavků a odpovědí ve formátu JSON; časová razítka v milisekundách Unixu (`ts`, `from`, `to`). Bez `from` nebo `to` poslední hodina.
- Chyba: stav HTTP a `{"error": "short_code", "detail": "readable sentence"}`.
- Prázdný seznam vrací `[]`; objekt mimo prostor vrací 404 `not_found`.
- Stránkování: `limit` (ve výchozím stavu 100, nejvýše 1 000) a `cursor`, když to objem vyžaduje.
- Dosažený limit tarifu vrací 402 `plan_limit` s podrobností.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Čtení

| Cesta | Vrací |
|---|---|
| `GET /hosts` | hostitele, jejich stav a jejich hodnoty za poslední 2 minuty (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | hostitele, jeho agenta, jeho poslední kontroly |
| `GET /problems` | skupiny, které nejsou OK, seřazené podle priority |
| `GET /monitors`, `GET /monitors/{id}/history` | monitory a historii monitoru |
| `POST /metrics/query` | řady jednoho nebo více dotazů, se vzorci |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | hledání v záznamech |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | služby, trasy, detail trasy |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventář a hledání balíčků napříč flotilou |
| `GET /certificates` | shromážděné certifikáty seřazené podle vypršení |
| `GET /usage` | spotřebu po dnech |

Příklad dotazu na metriky:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Zápis

| Cesta | Účinek |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitory |
| `POST /monitors/from-template` | monitor ze šablony: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | ztlumit do `until` (ms) nebo neomezeně (`null`) |
| `POST /monitors/{id}/groups/ack` | potvrdit skupinu, s komentářem |
| `POST /downtimes` | výpadek; `{"duration_s": 3600, "scope": {…}}` začíná okamžitě |
| `POST /incidents`, `POST /incidents/from-alert` | incidenty |
| `POST /synthetics`, `POST /synthetics/{id}/run` | syntetické testy, okamžité spuštění |
| `POST /dashboards`, `POST /dashboards/import` | řídicí panely |
| `POST /actions` | navrhnout vzdálenou akci; její schválení nebo zamítnutí vyžaduje relaci otevřenou v rozhraní, nikdy klíč |
| `POST /explain` | vysvětlení AI: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` může být také `host`, `log`, `trace` nebo `error` |

## Události

Událost se zobrazí na časové ose, překryje grafy a může spustit monitor. Příklad na konci nasazení:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Grafy APM a stránka služby překrývají události `source:deploy`.

## Odesílání dat

| Cesta | Obsah |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protokol agenta (tělo JSON, gzip přijímán, nejvýše 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf nebo JSON) |
| `POST /api/v1/intake/rum?token=…` | prohlížeč (skript RUM) |

Pro vlastní aplikace dávejte přednost OpenTelemetry nebo StatsD přes agenta: viz [Trasy](/cs/docs/traces/) a [Integrace](/cs/docs/integrations/#your-own-metrics). Server přijímá časová razítka od 14 dní v minulosti do 10 minut v budoucnosti.

Odpovědi příjmu: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 neznámý klíč; 403 zrušený klíč nebo klíč aplikace; 413 příliš velké tělo; 429 četnost; 402 limit tarifu.

## Veřejné stránky

- `GET /api/public/status/{slug}`: stav zveřejněné stavové stránky, bez ověřování.
- `GET /api/public/dashboards/{token}`: řídicí panel sdílený jen pro čtení.
