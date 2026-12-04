---
id: metrics
path: /nl/docs/metrics/
title: Metrieken en dashboards
nav: Metrieken en dashboards
section: Observeren
order: 30
updated: 2026-11-20
description: De querytaal voor metrieken van HYPHA, haar formules en functies, de explorer, dashboards, hun widgets en openbaar alleen-lezen delen.
lead: Een korte query, formules, functies en een raster van widgets dat het hele team deelt.
---
## De querytaal

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregaties** over reeksen: `avg`, `sum`, `min`, `max`, `count`.
- **Filters**: `key:value`, `!key:value` om uit te sluiten, `key:prefix*`, `*` voor alles.
- **Groeperen**: `by {host}`, `by {host,mount}`.
- **Tijdsaggregatie** (optioneel): `.rollup(avg|sum|min|max|last, <seconds>)`.

Voorbeelden:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA leest ruwe punten tot twee dagen, aggregaten van 5 minuten tot 60 dagen, daarna aggregaten per uur.

### Formules en functies

Elke query heeft een identificatie (`a`, `b`…); een formule combineert ze: `a / b * 100`. Functies, op een query of een formule:

| Familie | Functies |
|---|---|
| Rekenkunde | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Afvlakking | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Vergelijking | `timeshift(x, -86400)` (dezelfde curve een dag eerder) |
| Selectie | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analyse | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## De explorer

De pagina **Metrieken** vindt een metriek, stelt haar tags voor, tekent de query en de formule en bewaart de weergave. Elke metriek kan een eenheid en een beschrijving dragen (catalogus geleverd voor `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Dashboards

Twee dashboards zijn ingebouwd: **Vue système** (systeem) en **Vue réseau** (netwerk), aangemaakt met Franse titels die je kunt hernoemen. Je eigen dashboards zijn ingedeeld op een raster van 12 kolommen.

Widgets: tijdreeks, querywaarde, toplijst, logstroom, monitoroverzicht, notitie, hostkaart, controlestatus, heatmap, verdeling, tabel, verandering, spreidingsdiagram, cirkeldiagram, gebeurtenistijdlijn, monitorgrafiek met zijn drempels, monitorwaarde, servicekaart, netwerkkaart, problemen, SLO-lijst, afbeelding, ingesloten frame (zelfde oorsprong), groep.

Functies van dashboards:

- sjabloonvariabelen, met meerdere waarden (`$host`, `$env`);
- overlays van gebeurtenissen, bijvoorbeeld deployments (`source:deploy`);
- vergelijking met de vorige periode, logaritmische as, gekleurde drempels;
- klonen, mappen, automatisch vernieuwen, tv-modus op volledig scherm;
- export en import als JSON.

### Catalogus van kant-en-klare dashboards

**Dashboards › Catalogus**: ongeveer dertig kant-en-klare dashboards, gesorteerd per familie, met één klik geïnstalleerd in de omgeving; een geïnstalleerd dashboard wordt een gewoon dashboard (bewerkbaar, kloonbaar, exporteerbaar) en twee keer installeren geeft twee dashboards. Hun queries richten zich op de metrieken die de agent publiceert: een dashboard blijft leeg tot de integratie actief is. De titels van de dashboards zijn voorlopig in het Frans; elk dashboard kan worden hernoemd.

| Familie | Dashboards |
|---|---|
| Systeem | systeemweergave, netwerkweergave, systeem in detail, hardware (SMART, sensoren), Windows (IIS, SQL Server) |
| Databases, zoeken, wachtrijen | PostgreSQL, MySQL en MariaDB, Redis en Valkey, Memcached, MongoDB, OpenSearch en Elasticsearch, RabbitMQ |
| Web, mail, netwerk, beveiliging | nginx en Apache, HAProxy, mail (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP-apparaten, certificaten en toegang |
| Containers, virtualisatie, cloud | Docker, Kubernetes, KVM en VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, clouds (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Generieke verzameling | OpenMetrics-doelen, node_exporter, Prometheus-server, plug-ins, logboeken ontvangen via syslog (zie [Generieke verzameling](/nl/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Openbaar alleen-lezen delen

Een beheerder kan een dashboard publiceren via een geheime link (`/share/?t=…`). De link voert alleen de queries van de widgets van het dashboard uit, alleen-lezen. Hij kan op elk moment worden ingetrokken.

## Je metrieken sturen

- StatsD: zie [Integraties](/nl/docs/integrations/#your-own-metrics).
- Pagina’s `/metrics` in Prometheus- of OpenMetrics-formaat: zie [Generieke verzameling](/nl/docs/generic-collection/).
- OpenTelemetry: OTLP-metrieken op `/v1/metrics`, zie [Traces](/nl/docs/traces/).
- Deployment-gebeurtenissen: zie [API](/nl/docs/api/#events).
