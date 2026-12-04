---
id: metrics
path: /nb/docs/metrics/
title: Metrikker og dashbord
nav: Metrikker og dashbord
section: Observer
order: 30
updated: 2026-11-20
description: Spørrespråket for metrikker i HYPHA, formlene og funksjonene, utforskeren, dashbordene, widgetene deres og offentlig skrivebeskyttet deling.
lead: En kort spørring, formler, funksjoner og et rutenett av widgeter hele teamet deler.
---
## Spørrespråket

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregeringer** på tvers av serier: `avg`, `sum`, `min`, `max`, `count`.
- **Filtre**: `key:value`, `!key:value` for å utelukke, `key:prefix*`, `*` for alt.
- **Gruppering**: `by {host}`, `by {host,mount}`.
- **Tidsaggregering** (valgfri): `.rollup(avg|sum|min|max|last, <seconds>)`.

Eksempler:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA leser rådatapunkter opptil to dager, 5-minuttersaggregater opptil 60 dager, deretter timesaggregater.

### Formler og funksjoner

Hver spørring har en identifikator (`a`, `b`…); en formel kombinerer dem: `a / b * 100`. Funksjoner, på en spørring eller en formel:

| Familie | Funksjoner |
|---|---|
| Aritmetikk | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Utjevning | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Sammenligning | `timeshift(x, -86400)` (samme kurve en dag tidligere) |
| Utvalg | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analyse | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Utforskeren

Siden **Metrikker** finner en metrikk, foreslår taggene dens, tegner spørringen og formelen og lagrer visningen. Hver metrikk kan ha en enhet og en beskrivelse (katalog levert for `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Dashbord

To dashbord følger med: **Vue système** (system) og **Vue réseau** (nettverk), opprettet med franske titler du kan gi nytt navn. Dine egne legges ut på et rutenett med 12 kolonner.

Widgeter: tidsserie, spørringsverdi, rangering, loggstrøm, sammendrag av overvåkere, notat, vertskart, kontrollenes status, varmekart, fordeling, tabell, endring, spredningsdiagram, sektordiagram, hendelsestidslinje, overvåkergraf med terskelene, overvåkerverdi, tjenestekart, nettverkskart, problemer, SLO-liste, bilde, innebygd ramme (samme opprinnelse), gruppe.

Funksjoner i dashbordene:

- malvariabler, med flere verdier (`$host`, `$env`);
- hendelser lagt over, for eksempel utrullinger (`source:deploy`);
- sammenligning med forrige periode, logaritmisk akse, fargeterskler;
- kloning, mapper, automatisk oppdatering, fullskjermmodus for TV;
- eksport og import av JSON.

### Katalog med ferdige dashbord

**Dashbord › Katalog**: rundt tretti ferdige dashbord, sortert etter familie, installert med ett klikk i arbeidsområdet; et installert dashbord blir et vanlig dashbord (kan redigeres, klones og eksporteres), og å installere to ganger gir to dashbord. Spørringene deres peker på metrikkene agenten publiserer: et dashbord forblir tomt til integrasjonen er aktiv. Titlene på dashbordene er på fransk foreløpig; alle dashbord kan gis nytt navn.

| Familie | Dashbord |
|---|---|
| System | systemvisning, nettverksvisning, system i detalj, maskinvare (SMART, sensorer), Windows (IIS, SQL Server) |
| Databaser, søk, køer | PostgreSQL, MySQL og MariaDB, Redis og Valkey, Memcached, MongoDB, OpenSearch og Elasticsearch, RabbitMQ |
| Web, e-post, nettverk, sikkerhet | nginx og Apache, HAProxy, e-post (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP-enheter, sertifikater og tilgang |
| Containere, virtualisering, sky | Docker, Kubernetes, KVM og VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, skyer (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Generisk innsamling | OpenMetrics-mål, node_exporter, Prometheus-server, plugins, logger mottatt via syslog (se [Generisk innsamling](/nb/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Offentlig skrivebeskyttet deling

En administrator kan publisere et dashbord gjennom en hemmelig lenke (`/share/?t=…`). Lenken kjører bare spørringene til widgetene i dashbordet, skrivebeskyttet. Den kan trekkes tilbake når som helst.

## Send metrikkene dine

- StatsD: se [Integrasjoner](/nb/docs/integrations/#your-own-metrics).
- `/metrics`-sider i Prometheus- eller OpenMetrics-format: se [Generisk innsamling](/nb/docs/generic-collection/).
- OpenTelemetry: OTLP-metrikker på `/v1/metrics`, se [Sporinger](/nb/docs/traces/).
- Utrullingshendelser: se [API](/nb/docs/api/#events).
