---
id: metrics
path: /ro/docs/metrics/
title: Metrici și panouri de control
nav: Metrici și panouri de control
section: Observare
order: 30
updated: 2026-11-20
description: Limbajul de interogare al metricilor HYPHA, formulele și funcțiile lui, exploratorul, panourile de control, widgeturile lor și partajarea publică în citire.
lead: O interogare scurtă, formule, funcții și o grilă de widgeturi pe care o împarte toată echipa.
---
## Limbajul de interogare

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregări** între serii: `avg`, `sum`, `min`, `max`, `count`.
- **Filtre**: `key:value`, `!key:value` pentru a exclude, `key:prefix*`, `*` pentru tot.
- **Grupare**: `by {host}`, `by {host,mount}`.
- **Agregare în timp** (opțională): `.rollup(avg|sum|min|max|last, <seconds>)`.

Exemple:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA citește punctele brute până la două zile, agregatele de 5 minute până la 60 de zile, apoi agregatele orare.

### Formule și funcții

Fiecare interogare are un identificator (`a`, `b`…); o formulă le combină: `a / b * 100`. Funcțiile se aplică pe o interogare sau pe o formulă:

| Familie | Funcții |
|---|---|
| Aritmetică | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Netezire | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Comparație | `timeshift(x, -86400)` (aceeași curbă cu o zi mai devreme) |
| Selecție | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analiză | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Exploratorul

Pagina **Metrici** găsește o metrică, îi sugerează etichetele, trasează interogarea și formula și salvează vizualizarea. Fiecare metrică poate purta o unitate și o descriere (catalog furnizat pentru `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Panouri de control

Două panouri de control vin încorporate: **Vue système** (sistem) și **Vue réseau** (rețea), create cu titluri în franceză pe care le poți redenumi. Ale tale sunt așezate pe o grilă cu 12 coloane.

Widgeturi: serie temporală, valoare de interogare, top, flux de jurnale, rezumat de monitoare, notă, hartă a gazdelor, starea verificării, hartă termică, distribuție, tabel, variație, grafic de dispersie, grafic circular, cronologie de evenimente, grafic de monitor cu pragurile sale, valoare de monitor, hartă a serviciilor, hartă a rețelei, probleme, listă de SLO-uri, imagine, cadru încorporat (aceeași origine), grup.

Funcții ale panourilor de control:

- variabile de șablon, cu valori multiple (`$host`, `$env`);
- suprapuneri de evenimente, de exemplu implementări (`source:deploy`);
- comparație cu perioada anterioară, axă logaritmică, praguri colorate;
- clonare, foldere, reîmprospătare automată, mod TV pe tot ecranul;
- export și import JSON.

### Catalogul de panouri de control gata făcute

**Panouri de control › Catalog**: aproximativ treizeci de panouri gata făcute, sortate pe familii, instalate dintr-un clic în spațiul de lucru; un panou instalat devine un panou obișnuit (editabil, clonabil, exportabil), iar instalarea de două ori dă două panouri. Interogările lor vizează metricile publicate de agent: un panou rămâne gol până când integrarea este activă. Titlurile panourilor sunt deocamdată în franceză; orice panou poate fi redenumit.

| Familie | Panouri de control |
|---|---|
| Sistem | vedere de sistem, vedere de rețea, sistemul în detaliu, hardware (SMART, senzori), Windows (IIS, SQL Server) |
| Baze de date, căutare, cozi | PostgreSQL, MySQL și MariaDB, Redis și Valkey, Memcached, MongoDB, OpenSearch și Elasticsearch, RabbitMQ |
| Web, e-mail, rețea, securitate | nginx și Apache, HAProxy, e-mail (Postfix, Dovecot, rspamd, Exchange), DNS BIND, dispozitive SNMP, certificate și acces |
| Containere, virtualizare, cloud | Docker, Kubernetes, KVM și VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, cloud-uri (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Colectare generică | ținte OpenMetrics, node_exporter, server Prometheus, pluginuri, jurnale primite prin syslog (vezi [Colectare generică](/ro/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Partajare publică în citire

Un administrator poate publica un panou de control printr-o legătură secretă (`/share/?t=…`). Legătura rulează doar interogările widgeturilor panoului, în citire. Poate fi retrasă oricând.

## Trimite-ți metricile

- StatsD: vezi [Integrări](/ro/docs/integrations/#your-own-metrics).
- Pagini `/metrics` în format Prometheus sau OpenMetrics: vezi [Colectare generică](/ro/docs/generic-collection/).
- OpenTelemetry: metrici OTLP pe `/v1/metrics`, vezi [Urme](/ro/docs/traces/).
- Evenimente de implementare: vezi [API](/ro/docs/api/#events).
