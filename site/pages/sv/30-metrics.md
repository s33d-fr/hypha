---
id: metrics
path: /sv/docs/metrics/
title: Mätvärden och instrumentpaneler
nav: Mätvärden och instrumentpaneler
section: Observera
order: 30
updated: 2026-11-20
description: HYPHA:s frågespråk för mätvärden, dess formler och funktioner, utforskaren, instrumentpaneler, deras widgetar och offentlig skrivskyddad delning.
lead: En kort fråga, formler, funktioner och ett rutnät av widgetar som hela teamet delar.
---
## Frågespråket

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregeringar** över serier: `avg`, `sum`, `min`, `max`, `count`.
- **Filter**: `key:value`, `!key:value` för att utesluta, `key:prefix*`, `*` för allt.
- **Gruppering**: `by {host}`, `by {host,mount}`.
- **Tidsaggregering** (valfri): `.rollup(avg|sum|min|max|last, <seconds>)`.

Exempel:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA läser råa punkter upp till två dagar, aggregat på 5 minuter upp till 60 dagar, därefter aggregat per timme.

### Formler och funktioner

Varje fråga har en identifierare (`a`, `b`…); en formel kombinerar dem: `a / b * 100`. Funktioner, på en fråga eller en formel:

| Familj | Funktioner |
|---|---|
| Aritmetik | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Utjämning | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Jämförelse | `timeshift(x, -86400)` (samma kurva en dag tidigare) |
| Urval | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analys | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Utforskaren

Sidan **Mätvärden** hittar ett mätvärde, föreslår dess taggar, ritar frågan och formeln och sparar vyn. Varje mätvärde kan ha en enhet och en beskrivning (katalog medföljer för `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Instrumentpaneler

Två instrumentpaneler är inbyggda: **Vue système** (system) och **Vue réseau** (nätverk), skapade med franska titlar som du kan byta namn på. Dina egna läggs ut på ett rutnät med 12 kolumner.

Widgetar: tidsserie, frågevärde, topplista, loggström, övervakarsammanfattning, anteckning, värdkarta, kontrollstatus, värmekarta, fördelning, tabell, förändring, spridningsdiagram, cirkeldiagram, händelsetidslinje, övervakardiagram med sina trösklar, övervakarvärde, tjänstekarta, nätverkskarta, problem, SLO-lista, bild, inbäddad ram (samma ursprung), grupp.

Funktioner i instrumentpaneler:

- mallvariabler, med flera värden (`$host`, `$env`);
- händelseöverlägg, till exempel driftsättningar (`source:deploy`);
- jämförelse med föregående period, logaritmisk axel, färgade trösklar;
- kloning, mappar, automatisk uppdatering, tv-läge i helskärm;
- export och import som JSON.

### Katalog med färdiga instrumentpaneler

**Instrumentpaneler › Katalog**: ungefär trettio färdiga instrumentpaneler, sorterade efter familj, installeras med ett klick i miljön; en installerad instrumentpanel blir en vanlig (redigerbar, kloningsbar, exporterbar), och att installera två gånger ger två instrumentpaneler. Deras frågor riktar sig mot de mätvärden agenten publicerar: en instrumentpanel förblir tom tills integrationen är aktiv. Instrumentpanelernas titlar är på franska tills vidare; vilken instrumentpanel som helst kan döpas om.

| Familj | Instrumentpaneler |
|---|---|
| System | systemvy, nätverksvy, system i detalj, hårdvara (SMART, sensorer), Windows (IIS, SQL Server) |
| Databaser, sök, köer | PostgreSQL, MySQL och MariaDB, Redis och Valkey, Memcached, MongoDB, OpenSearch och Elasticsearch, RabbitMQ |
| Webb, e-post, nätverk, säkerhet | nginx och Apache, HAProxy, e-post (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP-enheter, certifikat och åtkomst |
| Containrar, virtualisering, moln | Docker, Kubernetes, KVM och VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, moln (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Generisk insamling | OpenMetrics-mål, node_exporter, Prometheus-server, insticksmoduler, loggar som tas emot via syslog (se [Generisk insamling](/sv/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Offentlig skrivskyddad delning

En administratör kan publicera en instrumentpanel via en hemlig länk (`/share/?t=…`). Länken kör bara frågorna i instrumentpanelens widgetar, skrivskyddat. Den kan dras tillbaka när som helst.

## Skicka dina mätvärden

- StatsD: se [Integrationer](/sv/docs/integrations/#your-own-metrics).
- Sidor `/metrics` i Prometheus- eller OpenMetrics-format: se [Generisk insamling](/sv/docs/generic-collection/).
- OpenTelemetry: OTLP-mätvärden på `/v1/metrics`, se [Spårningar](/sv/docs/traces/).
- Driftsättningshändelser: se [API](/sv/docs/api/#events).
