---
id: traces
path: /de/docs/traces/
title: Traces, OpenTelemetry, Fehler und RUM
nav: Traces und OpenTelemetry
section: Beobachten
order: 32
updated: 2026-11-19
description: OpenTelemetry-Traces, -Metriken und -Logs an HYPHA senden; APM, Service-Map, Fehlerverfolgung und Real User Monitoring (RUM).
lead: HYPHA spricht OpenTelemetry. Ihre Anwendungen senden ihre Traces direkt oder über den Agent des Hosts, und HYPHA leitet daraus Services, Latenzen, Fehler und eine Abhängigkeitskarte ab.
---
## OpenTelemetry-Daten senden

HYPHA empfängt OTLP über HTTP, als Protobuf oder JSON:

| Signal | Adresse |
|---|---|
| Traces | `https://hypha.s33d.fr/v1/traces` |
| Metriken | `https://hypha.s33d.fr/v1/metrics` |
| Logs | `https://hypha.s33d.fr/v1/logs` |

Der Ingestion-Schlüssel gehört in den Header `X-Hypha-Api-Key` oder in `Authorization: Bearer <key>`.

### Über den Agent (empfohlen)

Schalten Sie das Relay des Agents ein: Die Anwendungen zielen auf das Loopback, der Agent fügt den Schlüssel hinzu und wiederholt den Versuch, wenn der Server nicht erreichbar ist.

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

### Direkt

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Was HYPHA behält

- `service.name` bestimmt den Service; `host.name` ordnet den Trace dem gleichnamigen Host zu.
- Die Ressource eines Spans stammt aus `http.route`, sonst `url.path`, sonst `db.statement` (200 Zeichen).
- Ein Span mit dem OTLP-Status „error“ ist ein Fehler.
- OTLP-Metriken: Gauges und Summen werden zu Punkten (eine kumulative Summe wird zu einer Rate); ein Histogramm ergibt `.count`, `.sum`, `.avg` und angenäherte Quantile `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Services**: Durchsatz, Fehlerrate und Latenz p50, p95 und p99 jedes Services.
- **Service-Seite**: Operationen, Ressourcen, Diagramme, eingeblendete Deployments, verknüpfte Logs und Monitore.
- **Traces**: Filtern nach Service, Operation, Status und Mindestdauer; ein Trace wird als Wasserfall mit seinen Spans, Attributen, Ereignissen und verknüpften Logs dargestellt.
- **Service-Map**: aus Spans gezeichnete Abhängigkeiten (ein Service ruft einen anderen, eine Datenbank, einen externen Dienst auf), nach Zustand eingefärbt.
- **Service-Katalog**: Team, Tier, Links (Runbook, Repository, Dokumentation, Chat), Monitore, SLOs und Fehler jedes Services. Der Runbook-Link erscheint in den Benachrichtigungen seiner Monitore.

Monitor-Vorlagen: HTTP-5xx-Fehler eines Services, p95-Latenz, neuer Anwendungsfehler.

## Fehlerverfolgung

Die Seite **Fehler** gruppiert ähnliche Fehler zu Issues:

- Fehler-Spans mit einem Ereignis `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- Fehler-Logzeilen mit Stacktrace (Python, Java, Go, Node) oder `error.kind` und `error.stack`;
- von RUM gemeldete JavaScript-Fehler.

Der Fingerprint eines Issues berücksichtigt Herkunft, Service, Typ und die ersten fünf Frames des Stacks, ohne Zeilennummern oder Werte. Jedes Issue zeigt seinen Stack, sein Histogramm und seine letzten Vorkommen mit dem passenden Trace oder der passenden Zeile. Ein behobenes Issue, das wiederkehrt, wird erneut geöffnet und als „regressed“ markiert. Schaltflächen **Beheben**, **Ignorieren** und **Erklären**.

## RUM: Real User Monitoring

Legen Sie auf der Seite **RUM** eine Anwendung an und fügen Sie dann ihr Skript in Ihre Seiten ein:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Optionale Attribute: `data-env`, `data-version`, `data-sample` (Anteil der verfolgten Sitzungen, 0 bis 1), `data-full-url` (`true`, um die vollständige Adresse einschließlich Query zu behalten).

Das abhängigkeitsfreie Skript erfasst Seitenaufrufe und ihre Ladezeit, die Web Vitals LCP, CLS und INP, JavaScript-Fehler und Ressourcen, die langsamer als eine Sekunde sind. Es setzt kein Cookie: Die Sitzung lebt im Tab (`sessionStorage`) und läuft nach 30 Minuten Inaktivität ab. Die Seite RUM zeigt Aufrufe, Sitzungen, Fehler, das 75. Perzentil der Web Vitals und die langsamsten Seiten.

Der Client-Token erlaubt nur das Senden von RUM-Ereignissen: Er darf in einer öffentlichen Seite stehen.
