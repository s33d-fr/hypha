---
id: traces
path: /nb/docs/traces/
title: Sporinger, OpenTelemetry, feil og RUM
nav: Sporinger og OpenTelemetry
section: Observer
order: 32
updated: 2026-11-19
description: Send OpenTelemetry-sporinger, -metrikker og -logger til HYPHA; APM, tjenestekart, feilsporing og overvåking av ekte brukere (RUM).
lead: HYPHA snakker OpenTelemetry. Applikasjonene dine sender sporingene sine, direkte eller via agenten på verten, og HYPHA utleder tjenester, ventetider, feil og et avhengighetskart.
---
## Send OpenTelemetry-data

HYPHA mottar OTLP over HTTP, som protobuf eller JSON:

| Signal | Adresse |
|---|---|
| Sporinger | `https://hypha.s33d.fr/v1/traces` |
| Metrikker | `https://hypha.s33d.fr/v1/metrics` |
| Logger | `https://hypha.s33d.fr/v1/logs` |

Innsamlingsnøkkelen legges i headeren `X-Hypha-Api-Key`, eller `Authorization: Bearer <key>`.

### Gjennom agenten (anbefalt)

Slå på agentens relé: applikasjonene peker på loopback, agenten legger til nøkkelen og prøver på nytt hvis serveren ikke kan nås.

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

### Direkte

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Hva HYPHA beholder

- `service.name` gir tjenesten; `host.name` knytter sporingen til verten med samme navn.
- Ressursen til en span kommer fra `http.route`, ellers `url.path`, ellers `db.statement` (200 tegn).
- En span med OTLP-statusen «error» er en feil.
- OTLP-metrikker: gauges og summer blir punkter (en kumulativ sum blir en rate); et histogram gir `.count`, `.sum`, `.avg` og tilnærmede kvantiler `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Tjenester**: gjennomstrømning, feilrate og ventetid p50, p95 og p99 for hver tjeneste.
- **Tjenestesiden**: operasjoner, ressurser, diagrammer, utrullinger lagt over, koblede logger og overvåkere.
- **Sporinger**: filtrer etter tjeneste, operasjon, status og minste varighet; en sporing vises som et fossefall med spanene, attributtene, hendelsene og koblede logger.
- **Tjenestekart**: avhengigheter tegnet ut fra spans (en tjeneste som kaller en annen, en database, en ekstern tjeneste), farget etter tilstand.
- **Tjenestekatalog**: team, nivå, lenker (driftshåndbok, depot, dokumentasjon, chat), overvåkere, SLO-er og feil for hver tjeneste. Lenken til driftshåndboken vises i varslene fra overvåkerne.

Overvåkingsmaler: HTTP 5xx-feil i en tjeneste, ventetid p95, ny applikasjonsfeil.

## Feilsporing

Siden **Feil** grupperer lignende feil i saker:

- feilspans med en `exception`-hendelse (`exception.type`, `exception.message`, `exception.stacktrace`);
- feillinjer i logger med en stakksporing (Python, Java, Go, Node) eller `error.kind` og `error.stack`;
- JavaScript-feil rapportert av RUM.

Fingeravtrykket til en sak tar hensyn til opprinnelsen, tjenesten, typen og de fem første rammene i stakken, uten linjenumre eller verdier. Hver sak viser stakken, histogrammet og de siste forekomstene med tilhørende sporing eller linje. En løst sak som kommer tilbake, åpnes på nytt og merkes «regressert». Knappene **Løs**, **Ignorer** og **Forklar**.

## RUM: overvåking av ekte brukere

Opprett en applikasjon på siden **RUM**, og legg deretter skriptet til sidene dine:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Valgfrie attributter: `data-env`, `data-version`, `data-sample` (andel økter som følges, 0 til 1), `data-full-url` (`true` for å beholde hele adressen, spørrestrengen inkludert).

Skriptet, uten avhengigheter, samler sidevisninger og lastetiden deres, web vitals LCP, CLS og INP, JavaScript-feil og ressurser som er tregere enn ett sekund. Det setter ingen informasjonskapsel: økten lever i fanen (`sessionStorage`) og utløper etter 30 minutter uten aktivitet. Siden RUM viser visninger, økter, feil, 75. persentil for web vitals og de tregeste sidene.

Klient-tokenen åpner bare for sending av RUM-hendelser: den kan stå på en offentlig side. For at den ikke skal være nok til å fylle dataene dine fra et annet nettsted, deklarer applikasjonens **tillatte opphav** (fanen Installasjon, ett per linje, `https://www.example.com`): en sending fra et annet opphav avvises da. Hver applikasjon mottar høyst 5 millioner hendelser per dag på den driftede tjenesten.
