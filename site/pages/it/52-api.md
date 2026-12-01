---
id: api
path: /it/docs/api/
title: API di HYPHA
nav: API
section: Amministrare
order: 52
updated: 2026-11-19
description: L’API REST di HYPHA: autenticazione con chiave, acquisizione dei dati, OpenTelemetry, eventi di deployment, monitor, manutenzioni, metriche, log, azioni.
lead: Tutto ciò che fa l’interfaccia passa da un’API JSON. Una chiave di applicazione basta per automatizzarla.
---
## Autenticazione

| Uso | Chiave | Header |
|---|---|---|
| Leggere e scrivere come l’interfaccia | applicazione | `X-Hypha-App-Key: hph_…` |
| Inviare dati | acquisizione | `X-Hypha-Api-Key: hph_…` (OTLP: anche `Authorization: Bearer hph_…`) |

Le chiavi si creano in **Impostazioni › Chiavi API** (vedi [Account e ruoli](/it/docs/accounts-and-roles/#chiavi)). Una chiave di applicazione agisce con il ruolo del suo autore. Indirizzo di base: `https://hypha.s33d.fr/api/v1` (in self-hosting, il tuo indirizzo).

## Convenzioni

- Body e risposte JSON; timestamp in millisecondi Unix (`ts`, `from`, `to`). Senza `from` o `to`, l’ultima ora.
- Errore: uno stato HTTP e `{"error": "short_code", "detail": "readable sentence"}`.
- Un elenco vuoto restituisce `[]`; un oggetto esterno al workspace restituisce 404 `not_found`.
- Paginazione: `limit` (100 per impostazione predefinita, al massimo 1.000) e `cursor` quando il volume lo richiede.
- Un limite della formula raggiunto restituisce 402 `plan_limit` con il dettaglio.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Lettura

| Route | Restituisce |
|---|---|
| `GET /hosts` | host, il loro stato e i loro valori degli ultimi 2 minuti (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | un host, il suo agente, i suoi ultimi controlli |
| `GET /problems` | gruppi non OK, ordinati per priorità |
| `GET /monitors`, `GET /monitors/{id}/history` | monitor e storico di un monitor |
| `POST /metrics/query` | serie di una o più query, con formule |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | ricerca nei log |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | servizi, tracce, dettaglio di una traccia |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventario e ricerca di pacchetti su tutta la flotta |
| `GET /certificates` | certificati raccolti, ordinati per scadenza |
| `GET /usage` | consumi per giorno |

Esempio di query di metrica:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Scrittura

| Route | Effetto |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitor |
| `POST /monitors/from-template` | monitor da un modello: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | silenzia fino a `until` (ms) o a tempo indeterminato (`null`) |
| `POST /monitors/{id}/groups/ack` | prende in carico un gruppo, con un commento |
| `POST /downtimes` | manutenzione; `{"duration_s": 3600, "scope": {…}}` parte subito |
| `POST /incidents`, `POST /incidents/from-alert` | incidenti |
| `POST /synthetics`, `POST /synthetics/{id}/run` | test sintetici, esecuzione immediata |
| `POST /dashboards`, `POST /dashboards/import` | dashboard |
| `POST /actions`, `POST /actions/{id}/approve` | proporre e approvare un’azione remota |
| `POST /explain` | spiegazione IA: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` può anche essere `host`, `log`, `trace` o `error` |

## Eventi

Un evento compare nella timeline, si sovrappone ai grafici e può far scattare un monitor. Esempio, al termine di un deployment:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

I grafici APM e la pagina del servizio sovrappongono gli eventi `source:deploy`.

## Inviare dati

| Route | Contenuto |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protocollo dell’agente (body JSON, gzip accettato, al massimo 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf o JSON) |
| `POST /api/v1/intake/rum?token=…` | browser (script RUM) |

Per le tue applicazioni, preferisci OpenTelemetry o StatsD tramite l’agente: vedi [Tracce](/it/docs/traces/) e [Integrazioni](/it/docs/integrations/#le-tue-metriche). Il server accetta timestamp da 14 giorni nel passato a 10 minuti nel futuro.

Risposte dell’acquisizione: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 chiave sconosciuta; 403 chiave revocata o di applicazione; 413 body troppo grande; 429 frequenza; 402 limite della formula.

## Pagine pubbliche

- `GET /api/public/status/{slug}`: lo stato di una pagina di stato pubblicata, senza autenticazione.
- `GET /api/public/dashboards/{token}`: una dashboard condivisa in sola lettura.
