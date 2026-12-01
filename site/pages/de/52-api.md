---
id: api
path: /de/docs/api/
title: HYPHA-API
nav: API
section: Verwalten
order: 52
updated: 2026-11-19
description: "Die REST-API von HYPHA: Authentifizierung per Schlüssel, Dateneingang, OpenTelemetry, Deployment-Ereignisse, Monitore, Wartungsfenster, Metriken, Logs, Aktionen."
lead: Alles, was die Oberfläche tut, läuft über eine JSON-API. Ein Anwendungsschlüssel genügt, um es zu automatisieren.
---
## Authentifizierung

| Verwendung | Schlüssel | Header |
|---|---|---|
| Lesen und Schreiben wie die Oberfläche | Anwendung | `X-Hypha-App-Key: hph_…` |
| Daten senden | Ingestion | `X-Hypha-Api-Key: hph_…` (OTLP: auch `Authorization: Bearer hph_…`) |

Schlüssel werden unter **Einstellungen › API-Schlüssel** angelegt (siehe [Konten und Rollen](/de/docs/accounts-and-roles/#schlussel)). Ein Anwendungsschlüssel handelt mit der Rolle seines Urhebers. Basisadresse: `https://hypha.s33d.fr/api/v1` (beim Selbst-Hosting Ihre eigene Adresse).

## Konventionen

- JSON-Bodys und -Antworten; Zeitstempel in Unix-Millisekunden (`ts`, `from`, `to`). Ohne `from` oder `to` die letzte Stunde.
- Fehler: ein HTTP-Status und `{"error": "short_code", "detail": "readable sentence"}`.
- Eine leere Liste liefert `[]`; ein Objekt außerhalb des Workspace liefert 404 `not_found`.
- Paginierung: `limit` (standardmäßig 100, höchstens 1.000) und `cursor`, wenn das Volumen es erfordert.
- Ein erreichtes Tariflimit liefert 402 `plan_limit` mit dem Detail.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Lesen

| Route | Liefert |
|---|---|
| `GET /hosts` | Hosts, ihren Zustand und ihre Werte der letzten 2 Minuten (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | einen Host, seinen Agent, seine letzten Prüfungen |
| `GET /problems` | Gruppen, die nicht OK sind, nach Priorität sortiert |
| `GET /monitors`, `GET /monitors/{id}/history` | Monitore und den Verlauf eines Monitors |
| `POST /metrics/query` | Serien einer oder mehrerer Abfragen, mit Formeln |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | Log-Suche |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | Services, Traces, Trace-Details |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | Inventar und flottenweite Paketsuche |
| `GET /certificates` | erfasste Zertifikate, nach Ablauf sortiert |
| `GET /usage` | Verbrauch pro Tag |

Beispiel einer Metrikabfrage:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Schreiben

| Route | Wirkung |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | Monitore |
| `POST /monitors/from-template` | Monitor aus einer Vorlage: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | stummschalten bis `until` (ms) oder unbefristet (`null`) |
| `POST /monitors/{id}/groups/ack` | eine Gruppe quittieren, mit Kommentar |
| `POST /downtimes` | Wartungsfenster; `{"duration_s": 3600, "scope": {…}}` beginnt sofort |
| `POST /incidents`, `POST /incidents/from-alert` | Incidents |
| `POST /synthetics`, `POST /synthetics/{id}/run` | Synthetic-Tests, sofortige Ausführung |
| `POST /dashboards`, `POST /dashboards/import` | Dashboards |
| `POST /actions`, `POST /actions/{id}/approve` | eine Remote-Aktion vorschlagen und freigeben |
| `POST /explain` | KI-Erklärung: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` kann auch `host`, `log`, `trace` oder `error` sein |

## Ereignisse

Ein Ereignis erscheint auf der Timeline, legt sich über Diagramme und kann einen Monitor auslösen. Beispiel, am Ende eines Deployments:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM-Diagramme und die Service-Seite blenden Ereignisse `source:deploy` ein.

## Daten senden

| Route | Inhalt |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host` … | Agent-Protokoll (JSON-Body, gzip akzeptiert, höchstens 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, Protobuf oder JSON) |
| `POST /api/v1/intake/rum?token=…` | Browser (RUM-Skript) |

Für Ihre eigenen Anwendungen bevorzugen Sie OpenTelemetry oder StatsD über den Agent: siehe [Traces](/de/docs/traces/) und [Integrationen](/de/docs/integrations/#ihre-eigenen-metriken). Der Server akzeptiert Zeitstempel von 14 Tagen in der Vergangenheit bis 10 Minuten in der Zukunft.

Antworten des Eingangs: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 unbekannter Schlüssel; 403 widerrufener oder Anwendungsschlüssel; 413 Body zu groß; 429 Rate; 402 Tariflimit.

## Öffentliche Seiten

- `GET /api/public/status/{slug}`: der Zustand einer veröffentlichten Statusseite, ohne Authentifizierung.
- `GET /api/public/dashboards/{token}`: ein schreibgeschützt freigegebenes Dashboard.
