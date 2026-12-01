---
id: traces
path: /it/docs/traces/
title: Tracce, OpenTelemetry, errori e RUM
nav: Tracce e OpenTelemetry
section: Osservare
order: 32
updated: 2026-11-19
description: Invia tracce, metriche e log OpenTelemetry a HYPHA; APM, mappa dei servizi, tracciamento degli errori e real user monitoring (RUM).
lead: HYPHA parla OpenTelemetry. Le tue applicazioni inviano le loro tracce, direttamente o tramite l’agente dell’host, e HYPHA ricava servizi, latenze, errori e una mappa delle dipendenze.
---
## Inviare dati OpenTelemetry

HYPHA riceve OTLP su HTTP, in protobuf o JSON:

| Segnale | Indirizzo |
|---|---|
| Tracce | `https://hypha.s33d.fr/v1/traces` |
| Metriche | `https://hypha.s33d.fr/v1/metrics` |
| Log | `https://hypha.s33d.fr/v1/logs` |

La chiave di acquisizione va nell’header `X-Hypha-Api-Key`, oppure `Authorization: Bearer <key>`.

### Tramite l’agente (consigliato)

Attiva il relay dell’agente: le applicazioni puntano al loopback, l’agente aggiunge la chiave e ritenta se il server è irraggiungibile.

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

### Direttamente

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Cosa conserva HYPHA

- `service.name` indica il servizio; `host.name` collega la traccia all’host con lo stesso nome.
- La risorsa di uno span deriva da `http.route`, altrimenti da `url.path`, altrimenti da `db.statement` (200 caratteri).
- Uno span con lo stato OTLP «error» è un errore.
- Metriche OTLP: i gauge e le somme diventano punti (una somma cumulativa diventa un tasso); un histogram dà `.count`, `.sum`, `.avg` e quantili approssimati `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Servizi**: throughput, tasso di errore, latenza p50, p95 e p99 di ogni servizio.
- **Pagina del servizio**: operazioni, risorse, grafici, deployment sovrapposti, log e monitor collegati.
- **Tracce**: filtra per servizio, operazione, stato e durata minima; una traccia viene mostrata come waterfall con i suoi span, attributi, eventi e log collegati.
- **Mappa dei servizi**: dipendenze disegnate dagli span (un servizio che ne chiama un altro, un database, un servizio esterno), colorate in base allo stato.
- **Catalogo dei servizi**: team, tier, link (runbook, repository, documentazione, chat), monitor, SLO ed errori di ogni servizio. Il link al runbook compare nelle notifiche dei suoi monitor.

Modelli di monitor: errori HTTP 5xx di un servizio, latenza p95, nuovo errore applicativo.

## Tracciamento degli errori

La pagina **Errori** raggruppa gli errori simili in issue:

- span di errore che contengono un evento `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- righe di log di errore che contengono uno stack trace (Python, Java, Go, Node) o `error.kind` ed `error.stack`;
- errori JavaScript segnalati dal RUM.

L’impronta di un’issue tiene conto dell’origine, del servizio, del tipo e dei primi cinque frame dello stack, senza numeri di riga né valori. Ogni issue mostra il suo stack, il suo istogramma e le sue ultime occorrenze con la traccia o la riga corrispondente. Un’issue risolta che ritorna si riapre e viene marcata «regressed». Pulsanti **Risolvi**, **Ignora** e **Spiega**.

## RUM: real user monitoring

Crea un’applicazione nella pagina **RUM**, poi aggiungi il suo script alle tue pagine:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Attributi facoltativi: `data-env`, `data-version`, `data-sample` (quota di sessioni seguite, da 0 a 1), `data-full-url` (`true` per conservare l’indirizzo completo, query inclusa).

Lo script, privo di dipendenze, raccoglie le visualizzazioni di pagina e il loro tempo di caricamento, le web vitals LCP, CLS e INP, gli errori JavaScript e le risorse più lente di un secondo. Non imposta alcun cookie: la sessione vive nella scheda (`sessionStorage`) e scade dopo 30 minuti di inattività. La pagina RUM mostra visualizzazioni, sessioni, errori, il 75º percentile delle web vitals e le pagine più lente.

Il client token apre solo l’invio degli eventi RUM: può comparire in una pagina pubblica.
