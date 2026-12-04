---
id: traces
path: /nl/docs/traces/
title: Traces, OpenTelemetry, fouten en RUM
nav: Traces en OpenTelemetry
section: Observeren
order: 32
updated: 2026-11-19
description: Stuur OpenTelemetry-traces, -metrieken en -logboeken naar HYPHA; APM, servicekaart, foutopsporing en real user monitoring (RUM).
lead: "HYPHA spreekt OpenTelemetry. Je applicaties sturen hun traces, rechtstreeks of via de agent van de host, en HYPHA leidt er services, latenties, fouten en een afhankelijkhedenkaart uit af."
---
## OpenTelemetry-gegevens sturen

HYPHA ontvangt OTLP via HTTP, als protobuf of JSON:

| Signaal | Adres |
|---|---|
| Traces | `https://hypha.s33d.fr/v1/traces` |
| Metrieken | `https://hypha.s33d.fr/v1/metrics` |
| Logboeken | `https://hypha.s33d.fr/v1/logs` |

De ingestiesleutel komt in de header `X-Hypha-Api-Key`, of `Authorization: Bearer <key>`.

### Via de agent (aanbevolen)

Schakel het relay van de agent in: applicaties richten zich op de loopback, de agent voegt de sleutel toe en probeert opnieuw als de server onbereikbaar is.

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

### Rechtstreeks

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Wat HYPHA bewaart

- `service.name` geeft de service; `host.name` koppelt de trace aan de host met dezelfde naam.
- De resource van een span komt uit `http.route`, anders `url.path`, anders `db.statement` (200 tekens).
- Een span met de OTLP-status “error” is een fout.
- OTLP-metrieken: gauges en sums worden punten (een cumulatieve som wordt een snelheid); een histogram geeft `.count`, `.sum`, `.avg` en benaderde kwantielen `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Services**: doorvoer, foutpercentage en latentie p50, p95 en p99 van elke service.
- **Servicepagina**: operaties, resources, grafieken, over elkaar gelegde deployments, gekoppelde logboeken en monitoren.
- **Traces**: filteren op service, operatie, status en minimale duur; een trace wordt getoond als waterval met zijn spans, attributen, gebeurtenissen en gekoppelde logboeken.
- **Servicekaart**: afhankelijkheden getekend uit spans (een service die een andere aanroept, een database, een externe dienst), gekleurd naar status.
- **Servicecatalogus**: team, tier, links (runbook, repository, documentatie, chat), monitoren, SLO’s en fouten van elke service. De runbooklink verschijnt in de meldingen van zijn monitoren.

Monitorsjablonen: HTTP 5xx-fouten van een service, latentie p95, nieuwe applicatiefout.

## Foutopsporing

De pagina **Fouten** groepeert vergelijkbare fouten in issues:

- foutspans met een gebeurtenis `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- foutregels in logboeken met een stacktrace (Python, Java, Go, Node) of met `error.kind` en `error.stack`;
- JavaScript-fouten gemeld door RUM.

De vingerafdruk van een issue houdt rekening met de herkomst, de service, het type en de eerste vijf frames van de stack, zonder regelnummers of waarden. Elk issue toont zijn stack, zijn histogram en zijn laatste voorvallen met de bijbehorende trace of regel. Een opgelost issue dat terugkomt wordt heropend en gemarkeerd als “regressed”. Knoppen **Oplossen**, **Negeren** en **Uitleggen**.

## RUM: real user monitoring

Maak een applicatie aan op de pagina **RUM** en voeg daarna haar script toe aan je pagina’s:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Optionele attributen: `data-env`, `data-version`, `data-sample` (aandeel gevolgde sessies, 0 tot 1), `data-full-url` (`true` om het volledige adres te bewaren, query inbegrepen).

Het script zonder afhankelijkheden verzamelt paginaweergaven en hun laadtijd, de web vitals LCP, CLS en INP, JavaScript-fouten en resources die langzamer zijn dan een seconde. Het plaatst geen cookie: de sessie leeft in het tabblad (`sessionStorage`) en verloopt na 30 minuten inactiviteit. De pagina RUM toont weergaven, sessies, fouten, het 75e percentiel van de web vitals en de traagste pagina’s.

Het clienttoken opent alleen het versturen van RUM-gebeurtenissen: het mag in een openbare pagina staan. Zodat het niet volstaat om je gegevens vanaf een andere site te vullen, declareer je de **Toegestane origins** van de applicatie (tabblad Installatie, één per regel, `https://www.example.com`): een verzending vanaf een andere origin wordt dan geweigerd. Elke applicatie ontvangt in de gehoste dienst hooguit 5 miljoen gebeurtenissen per dag.
