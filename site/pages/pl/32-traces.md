---
id: traces
path: /pl/docs/traces/
title: Ślady, OpenTelemetry, błędy i RUM
nav: Ślady i OpenTelemetry
section: Obserwacja
order: 32
updated: 2026-11-19
description: Wysyłaj ślady, metryki i logi OpenTelemetry do HYPHA; APM, mapa usług, śledzenie błędów i monitorowanie rzeczywistych użytkowników (RUM).
lead: HYPHA mówi OpenTelemetry. Twoje aplikacje wysyłają ślady, bezpośrednio lub przez agenta hosta, a HYPHA wyprowadza z nich usługi, opóźnienia, błędy i mapę zależności.
---
## Wysyłanie danych OpenTelemetry

HYPHA odbiera OTLP przez HTTP, jako protobuf lub JSON:

| Sygnał | Adres |
|---|---|
| Ślady | `https://hypha.s33d.fr/v1/traces` |
| Metryki | `https://hypha.s33d.fr/v1/metrics` |
| Logi | `https://hypha.s33d.fr/v1/logs` |

Klucz przyjmowania danych trafia do nagłówka `X-Hypha-Api-Key` lub `Authorization: Bearer <key>`.

### Przez agenta (zalecane)

Włącz przekaźnik agenta: aplikacje celują w pętlę zwrotną (loopback), agent dodaje klucz i ponawia próby, gdy serwer jest nieosiągalny.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### Bezpośrednio

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Co zachowuje HYPHA

- `service.name` wyznacza usługę; `host.name` przypisuje ślad do hosta o tej samej nazwie.
- Zasób spanu pochodzi z `http.route`, w przeciwnym razie z `url.path`, w przeciwnym razie z `db.statement` (200 znaków).
- Span ze statusem „error” OTLP jest błędem.
- Metryki OTLP: gauge'e i sumy stają się punktami (suma kumulatywna staje się tempem); histogram daje `.count`, `.sum`, `.avg` i przybliżone kwantyle `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Usługi**: przepustowość, odsetek błędów, opóźnienie p50, p95 i p99 każdej usługi.
- **Strona usługi**: operacje, zasoby, wykresy, nałożone wdrożenia, powiązane logi i monitory.
- **Ślady**: filtruj według usługi, operacji, statusu i minimalnego czasu trwania; ślad jest pokazywany jako wodospad ze swoimi spanami, atrybutami, zdarzeniami i powiązanymi logami.
- **Mapa usług**: zależności wyrysowane ze spanów (usługa wywołująca inną, bazę danych, usługę zewnętrzną), kolorowane według stanu.
- **Katalog usług**: zespół, warstwa (tier), linki (runbook, repozytorium, dokumentacja, czat), monitory, SLO i błędy każdej usługi. Link do runbooka pojawia się w powiadomieniach jej monitorów.

Szablony monitorów: błędy HTTP 5xx usługi, opóźnienie p95, nowy błąd aplikacji.

## Śledzenie błędów

Strona **Błędy** grupuje podobne błędy w zgłoszenia (issues):

- spany błędów niosące zdarzenie `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- wiersze logów błędów niosące ślad stosu (Python, Java, Go, Node) lub `error.kind` i `error.stack`;
- błędy JavaScript zgłaszane przez RUM.

Odcisk zgłoszenia uwzględnia pochodzenie, usługę, typ i pięć pierwszych ramek stosu, bez numerów wierszy ani wartości. Każde zgłoszenie pokazuje swój stos, histogram i ostatnie wystąpienia z odpowiednim śladem lub wierszem. Rozwiązane zgłoszenie, które wraca, otwiera się ponownie i jest oznaczane jako „regressed”. Przyciski **Rozwiąż**, **Ignoruj** i **Wyjaśnij**.

## RUM: monitorowanie rzeczywistych użytkowników

Utwórz aplikację na stronie **RUM**, a następnie dodaj jej skrypt do swoich stron:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Atrybuty opcjonalne: `data-env`, `data-version`, `data-sample` (udział śledzonych sesji, od 0 do 1), `data-full-url` (`true`, aby zachować pełny adres, wraz z zapytaniem).

Skrypt bez zależności zbiera odsłony stron i ich czas ładowania, wskaźniki web vitals LCP, CLS i INP, błędy JavaScript oraz zasoby wolniejsze niż jedna sekunda. Nie ustawia żadnego ciasteczka: sesja żyje w karcie (`sessionStorage`) i wygasa po 30 minutach bezczynności. Strona RUM pokazuje odsłony, sesje, błędy, 75. percentyl web vitals i najwolniejsze strony.

Token klienta otwiera wyłącznie wysyłanie zdarzeń RUM: może znajdować się na stronie publicznej.
