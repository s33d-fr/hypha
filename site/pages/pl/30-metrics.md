---
id: metrics
path: /pl/docs/metrics/
title: Metryki i pulpity
nav: Metryki i pulpity
section: Obserwacja
order: 30
updated: 2026-11-20
description: Język zapytań o metryki HYPHA, jego formuły i funkcje, eksplorator, pulpity, ich widżety i publiczne udostępnianie tylko do odczytu.
lead: Krótkie zapytanie, formuły, funkcje i siatka widżetów, z której korzysta cały zespół.
---
## Język zapytań

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregacje** po seriach: `avg`, `sum`, `min`, `max`, `count`.
- **Filtry**: `key:value`, `!key:value` do wykluczenia, `key:prefix*`, `*` dla wszystkiego.
- **Grupowanie**: `by {host}`, `by {host,mount}`.
- **Agregacja w czasie** (opcjonalna): `.rollup(avg|sum|min|max|last, <seconds>)`.

Przykłady:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA czyta surowe punkty do dwóch dni, agregaty 5-minutowe do 60 dni, a potem agregaty godzinowe.

### Formuły i funkcje

Każde zapytanie ma identyfikator (`a`, `b`…); formuła je łączy: `a / b * 100`. Funkcje, na zapytaniu lub formule:

| Rodzina | Funkcje |
|---|---|
| Arytmetyka | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Wygładzanie | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Porównanie | `timeshift(x, -86400)` (ta sama krzywa dzień wcześniej) |
| Wybór | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analiza | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Eksplorator

Strona **Metryki** znajduje metrykę, podpowiada jej tagi, rysuje zapytanie i formułę oraz zapisuje widok. Każda metryka może mieć jednostkę i opis (katalog dostarczany dla `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Pulpity

Dwa pulpity są wbudowane: **Vue système** (system) i **Vue réseau** (sieć), tworzone z francuskimi tytułami, które możesz zmienić. Twoje własne są układane na siatce 12-kolumnowej.

Widżety: szereg czasowy, wartość zapytania, lista top, strumień logów, podsumowanie monitorów, notatka, mapa hostów, stan kontroli, mapa cieplna, rozkład, tabela, zmiana, wykres punktowy, wykres kołowy, oś czasu zdarzeń, wykres monitora z jego progami, wartość monitora, mapa usług, mapa sieci, problemy, lista SLO, obraz, osadzona ramka (ten sam origin), grupa.

Funkcje pulpitów:

- zmienne szablonu, z wieloma wartościami (`$host`, `$env`);
- nakładki zdarzeń, na przykład wdrożeń (`source:deploy`);
- porównanie z poprzednim okresem, oś logarytmiczna, progi kolorowe;
- klonowanie, foldery, automatyczne odświeżanie, pełnoekranowy tryb TV;
- eksport i import JSON.

### Katalog gotowych pulpitów

**Pulpity › Katalog**: około trzydziestu gotowych pulpitów, posortowanych według rodzin, instalowanych jednym kliknięciem w przestrzeni roboczej; zainstalowany pulpit staje się zwykłym (edytowalnym, klonowalnym, eksportowalnym), a dwukrotna instalacja daje dwa pulpity. Ich zapytania celują w metryki publikowane przez agenta: pulpit pozostaje pusty, dopóki integracja nie jest aktywna. Tytuły pulpitów są na razie po francusku; każdy pulpit można przemianować.

| Rodzina | Pulpity |
|---|---|
| System | widok systemu, widok sieci, system szczegółowo, sprzęt (SMART, czujniki), Windows (IIS, SQL Server) |
| Bazy danych, wyszukiwanie, kolejki | PostgreSQL, MySQL i MariaDB, Redis i Valkey, Memcached, MongoDB, OpenSearch i Elasticsearch, RabbitMQ |
| WWW, poczta, sieć, bezpieczeństwo | nginx i Apache, HAProxy, poczta (Postfix, Dovecot, rspamd, Exchange), DNS BIND, urządzenia SNMP, certyfikaty i dostęp |
| Kontenery, wirtualizacja, chmura | Docker, Kubernetes, KVM i VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, chmury (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Zbieranie ogólne | cele OpenMetrics, node_exporter, serwer Prometheus, wtyczki, logi odebrane przez syslog (zobacz [Zbieranie ogólne](/pl/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Publiczne udostępnianie tylko do odczytu

Administrator może opublikować pulpit przez tajny link (`/share/?t=…`). Link uruchamia wyłącznie zapytania widżetów pulpitu, tylko do odczytu. Można go wycofać w dowolnej chwili.

## Wysyłanie własnych metryk

- StatsD: zobacz [Integracje](/pl/docs/integrations/#w-asne-metryki).
- Strony `/metrics` w formacie Prometheus lub OpenMetrics: zobacz [Zbieranie ogólne](/pl/docs/generic-collection/).
- OpenTelemetry: metryki OTLP na `/v1/metrics`, zobacz [Ślady](/pl/docs/traces/).
- Zdarzenia wdrożeń: zobacz [API](/pl/docs/api/#zdarzenia).
