---
id: metrics
path: /de/docs/metrics/
title: Metriken und Dashboards
nav: Metriken und Dashboards
section: Beobachten
order: 30
updated: 2026-11-20
description: Die Abfragesprache für HYPHA-Metriken, ihre Formeln und Funktionen, der Explorer, Dashboards, ihre Widgets und die öffentliche schreibgeschützte Freigabe.
lead: Eine kurze Abfrage, Formeln, Funktionen und ein Raster aus Widgets, das das ganze Team gemeinsam nutzt.
---
## Die Abfragesprache

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregationen** über Serien: `avg`, `sum`, `min`, `max`, `count`.
- **Filter**: `key:value`, `!key:value` zum Ausschließen, `key:prefix*`, `*` für alles.
- **Gruppierung**: `by {host}`, `by {host,mount}`.
- **Zeitaggregation** (optional): `.rollup(avg|sum|min|max|last, <seconds>)`.

Beispiele:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA liest Rohpunkte bis zu zwei Tagen, 5-Minuten-Aggregate bis zu 60 Tagen und danach Stundenaggregate.

### Formeln und Funktionen

Jede Abfrage hat einen Bezeichner (`a`, `b` …); eine Formel kombiniert sie: `a / b * 100`. Funktionen, auf eine Abfrage oder eine Formel angewendet:

| Familie | Funktionen |
|---|---|
| Arithmetik | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Glättung | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Vergleich | `timeshift(x, -86400)` (dieselbe Kurve einen Tag früher) |
| Auswahl | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analyse | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Der Explorer

Die Seite **Metriken** findet eine Metrik, schlägt ihre Tags vor, stellt die Abfrage und die Formel grafisch dar und speichert die Ansicht. Jede Metrik kann eine Einheit und eine Beschreibung tragen (Katalog für `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*` mitgeliefert).

## Dashboards

Zwei Dashboards sind eingebaut: **Vue système** (System) und **Vue réseau** (Netzwerk), mit französischen Titeln angelegt, die Sie umbenennen können. Ihre eigenen sind auf einem Raster mit 12 Spalten angeordnet.

Widgets: Zeitreihe, Abfragewert, Top-Liste, Log-Stream, Monitor-Übersicht, Notiz, Host-Karte, Prüfungsstatus, Heatmap, Verteilung, Tabelle, Änderung, Streudiagramm, Kreisdiagramm, Ereignis-Timeline, Monitor-Diagramm mit seinen Schwellenwerten, Monitor-Wert, Service-Map, Netzwerkkarte, Probleme, SLO-Liste, Bild, eingebetteter Frame (gleicher Ursprung), Gruppe.

Funktionen von Dashboards:

- Template-Variablen, auch mit mehreren Werten (`$host`, `$env`);
- Ereignis-Overlays, zum Beispiel Deployments (`source:deploy`);
- Vergleich mit dem vorherigen Zeitraum, logarithmische Achse, farbige Schwellenwerte;
- Klonen, Ordner, automatische Aktualisierung, Vollbild-TV-Modus;
- JSON-Export und -Import.

### Katalog fertiger Dashboards

**Dashboards › Katalog**: etwa dreißig fertige Dashboards, nach Familie sortiert, mit einem Klick in den Workspace installiert; ein installiertes Dashboard wird zu einem gewöhnlichen (bearbeitbar, klonbar, exportierbar), und zweimaliges Installieren ergibt zwei Dashboards. Ihre Abfragen zielen auf die Metriken, die der Agent veröffentlicht: Ein Dashboard bleibt leer, bis die Integration aktiv ist. Die Titel der Dashboards sind vorerst französisch; jedes Dashboard lässt sich umbenennen.

| Familie | Dashboards |
|---|---|
| System | Systemansicht, Netzwerkansicht, System im Detail, Hardware (SMART, Sensoren), Windows (IIS, SQL Server) |
| Datenbanken, Suche, Queues | PostgreSQL, MySQL und MariaDB, Redis und Valkey, Memcached, MongoDB, OpenSearch und Elasticsearch, RabbitMQ |
| Web, Mail, Netzwerk, Sicherheit | nginx und Apache, HAProxy, Mail (Postfix, Dovecot, rspamd, Exchange), BIND-DNS, SNMP-Geräte, Zertifikate und Zugriffe |
| Container, Virtualisierung, Cloud | Docker, Kubernetes, KVM und VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, Clouds (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Generische Erfassung | OpenMetrics-Ziele, node_exporter, Prometheus-Server, Plugins, über Syslog empfangene Logs (siehe [Generische Erfassung](/de/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Öffentliche schreibgeschützte Freigabe

Ein Administrator kann ein Dashboard über einen geheimen Link veröffentlichen (`/share/?t=…`). Der Link führt nur die Abfragen der Widgets des Dashboards aus, schreibgeschützt. Er kann jederzeit zurückgezogen werden.

## Ihre Metriken senden

- StatsD: siehe [Integrationen](/de/docs/integrations/#ihre-eigenen-metriken).
- `/metrics`-Seiten im Prometheus- oder OpenMetrics-Format: siehe [Generische Erfassung](/de/docs/generic-collection/).
- OpenTelemetry: OTLP-Metriken unter `/v1/metrics`, siehe [Traces](/de/docs/traces/).
- Deployment-Ereignisse: siehe [API](/de/docs/api/#ereignisse).
