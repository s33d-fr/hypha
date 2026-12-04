---
id: traces
path: /sv/docs/traces/
title: Spårningar, OpenTelemetry, fel och RUM
nav: Spårningar och OpenTelemetry
section: Observera
order: 32
updated: 2026-11-19
description: Skicka OpenTelemetry-spårningar, -mätvärden och -loggar till HYPHA; APM, tjänstekarta, felspårning och real user monitoring (RUM).
lead: "HYPHA talar OpenTelemetry. Dina applikationer skickar sina spårningar, direkt eller via värdens agent, och HYPHA härleder tjänster, latenser, fel och en beroendekarta."
---
## Skicka OpenTelemetry-data

HYPHA tar emot OTLP över HTTP, som protobuf eller JSON:

| Signal | Adress |
|---|---|
| Spårningar | `https://hypha.s33d.fr/v1/traces` |
| Mätvärden | `https://hypha.s33d.fr/v1/metrics` |
| Loggar | `https://hypha.s33d.fr/v1/logs` |

Inmatningsnyckeln läggs i rubriken `X-Hypha-Api-Key`, eller `Authorization: Bearer <key>`.

### Via agenten (rekommenderas)

Slå på agentens relä: applikationerna riktar sig mot loopback, agenten lägger till nyckeln och försöker igen om servern är onåbar.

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

### Vad HYPHA behåller

- `service.name` anger tjänsten; `host.name` kopplar spårningen till värden med samma namn.
- Ett spans resurs kommer från `http.route`, annars `url.path`, annars `db.statement` (200 tecken).
- Ett span med OTLP-statusen ”error” är ett fel.
- OTLP-mätvärden: gauges och sums blir punkter (en kumulativ summa blir en takt); ett histogram ger `.count`, `.sum`, `.avg` och approximativa kvantiler `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Tjänster**: genomströmning, felfrekvens samt latens p50, p95 och p99 för varje tjänst.
- **Tjänstesida**: operationer, resurser, diagram, överlagrade driftsättningar, länkade loggar och övervakare.
- **Spårningar**: filtrera på tjänst, operation, status och minsta varaktighet; en spårning visas som ett vattenfall med sina span, attribut, händelser och länkade loggar.
- **Tjänstekarta**: beroenden ritade utifrån span (en tjänst som anropar en annan, en databas, en extern tjänst), färgade efter tillstånd.
- **Tjänstekatalog**: team, nivå (tier), länkar (runbook, förråd, dokumentation, chatt), övervakare, SLO och fel för varje tjänst. Runbook-länken visas i aviseringarna från dess övervakare.

Övervakarmallar: HTTP 5xx-fel i en tjänst, latens p95, nytt applikationsfel.

## Felspårning

Sidan **Fel** grupperar liknande fel i ärenden (issues):

- felspan med en händelse `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- felrader i loggar med en stackspårning (Python, Java, Go, Node) eller med `error.kind` och `error.stack`;
- JavaScript-fel som rapporterats av RUM.

Ett ärendes fingeravtryck tar hänsyn till ursprunget, tjänsten, typen och stackens fem första ramar, utan radnummer eller värden. Varje ärende visar sin stack, sitt histogram och sina senaste förekomster med motsvarande spårning eller rad. Ett löst ärende som kommer tillbaka öppnas på nytt och markeras som ”regressed”. Knapparna **Lös**, **Ignorera** och **Förklara**.

## RUM: real user monitoring

Skapa en applikation på sidan **RUM** och lägg sedan till dess skript på dina sidor:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Valfria attribut: `data-env`, `data-version`, `data-sample` (andel följda sessioner, 0 till 1), `data-full-url` (`true` för att behålla hela adressen, frågesträngen inräknad).

Skriptet utan beroenden samlar in sidvisningar och deras laddningstid, webbvitalerna LCP, CLS och INP, JavaScript-fel och resurser som är långsammare än en sekund. Det sätter ingen cookie: sessionen lever i fliken (`sessionStorage`) och går ut efter 30 minuters inaktivitet. Sidan RUM visar visningar, sessioner, fel, den 75:e percentilen av webbvitalerna och de långsammaste sidorna.

Klienttoken öppnar bara sändningen av RUM-händelser: den kan finnas på en offentlig sida. För att det inte ska räcka för att fylla dina data från en annan webbplats deklarerar du applikationens **Tillåtna ursprung** (fliken Installation, ett per rad, `https://www.example.com`): en sändning från något annat ursprung nekas då. Varje applikation tar emot högst 5 miljoner händelser per dag i den hostade tjänsten.
