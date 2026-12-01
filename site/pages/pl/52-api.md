---
id: api
path: /pl/docs/api/
title: API HYPHA
nav: API
section: Administracja
order: 52
updated: 2026-11-19
description: "REST API HYPHA: uwierzytelnianie kluczem, przyjmowanie danych, OpenTelemetry, zdarzenia wdrożeń, monitory, okna serwisowe, metryki, logi, działania."
lead: Wszystko, co robi interfejs, przechodzi przez API JSON. Do jego automatyzacji wystarczy klucz aplikacji.
---
## Uwierzytelnianie

| Zastosowanie | Klucz | Nagłówek |
|---|---|---|
| Odczyt i zapis jak w interfejsie | aplikacji | `X-Hypha-App-Key: hph_…` |
| Wysyłanie danych | przyjmowania danych | `X-Hypha-Api-Key: hph_…` (OTLP: także `Authorization: Bearer hph_…`) |

Klucze tworzy się w **Ustawienia › Klucze API** (zobacz [Konta i role](/pl/docs/accounts-and-roles/#klucze)). Klucz aplikacji działa z rolą swojego autora. Adres bazowy: `https://hypha.s33d.fr/api/v1` (przy własnym hostingu Twój własny adres).

## Konwencje

- Treści i odpowiedzi JSON; znaczniki czasu w milisekundach Unix (`ts`, `from`, `to`). Bez `from` lub `to` obowiązuje ostatnia godzina.
- Błąd: status HTTP i `{"error": "short_code", "detail": "readable sentence"}`.
- Pusta lista zwraca `[]`; obiekt spoza przestrzeni roboczej zwraca 404 `not_found`.
- Paginacja: `limit` (domyślnie 100, najwyżej 1000) i `cursor`, gdy wymaga tego wolumen.
- Osiągnięty limit formuły zwraca 402 `plan_limit` ze szczegółem.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Odczyt

| Trasa | Zwraca |
|---|---|
| `GET /hosts` | hosty, ich stan i wartości z ostatnich 2 minut (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | host, jego agent, jego ostatnie kontrole |
| `GET /problems` | grupy w stanie innym niż OK, posortowane według priorytetu |
| `GET /monitors`, `GET /monitors/{id}/history` | monitory i historia monitora |
| `POST /metrics/query` | serie jednego lub kilku zapytań, z formułami |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | wyszukiwanie w logach |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | usługi, ślady, szczegóły śladu |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inwentarz i wyszukiwanie pakietów w całej flocie |
| `GET /certificates` | zebrane certyfikaty, posortowane według wygaśnięcia |
| `GET /usage` | zużycie dzień po dniu |

Przykład zapytania o metryki:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Zapis

| Trasa | Efekt |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitory |
| `POST /monitors/from-template` | monitor z szablonu: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | wyciszenie do `until` (ms) lub bezterminowo (`null`) |
| `POST /monitors/{id}/groups/ack` | potwierdzenie grupy, z komentarzem |
| `POST /downtimes` | okno serwisowe; `{"duration_s": 3600, "scope": {…}}` startuje od razu |
| `POST /incidents`, `POST /incidents/from-alert` | incydenty |
| `POST /synthetics`, `POST /synthetics/{id}/run` | testy syntetyczne, natychmiastowe uruchomienie |
| `POST /dashboards`, `POST /dashboards/import` | pulpity |
| `POST /actions`, `POST /actions/{id}/approve` | zaproponowanie i zatwierdzenie zdalnego działania |
| `POST /explain` | wyjaśnienie AI: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` może też być `host`, `log`, `trace` lub `error` |

## Zdarzenia

Zdarzenie pojawia się na osi czasu, nakłada się na wykresy i może wyzwolić monitor. Przykład, na końcu wdrożenia:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Wykresy APM i strona usługi nakładają zdarzenia `source:deploy`.

## Wysyłanie danych

| Trasa | Zawartość |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protokół agenta (treść JSON, gzip akceptowany, najwyżej 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf lub JSON) |
| `POST /api/v1/intake/rum?token=…` | przeglądarka (skrypt RUM) |

Dla własnych aplikacji wybierz raczej OpenTelemetry lub StatsD przez agenta: zobacz [Ślady](/pl/docs/traces/) i [Integracje](/pl/docs/integrations/#w-asne-metryki). Serwer akceptuje znaczniki czasu od 14 dni w przeszłości do 10 minut w przyszłości.

Odpowiedzi przyjmowania danych: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 nieznany klucz; 403 klucz unieważniony lub klucz aplikacji; 413 treść zbyt duża; 429 tempo; 402 limit formuły.

## Strony publiczne

- `GET /api/public/status/{slug}`: stan opublikowanej strony statusu, bez uwierzytelniania.
- `GET /api/public/dashboards/{token}`: pulpit udostępniony tylko do odczytu.
