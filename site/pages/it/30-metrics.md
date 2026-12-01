---
id: metrics
path: /it/docs/metrics/
title: Metriche e dashboard
nav: Metriche e dashboard
section: Osservare
order: 30
updated: 2026-11-20
description: Il linguaggio di query delle metriche di HYPHA, le sue formule e funzioni, l’explorer, le dashboard, i loro widget e la condivisione pubblica in sola lettura.
lead: Una query breve, formule, funzioni e una griglia di widget che tutto il team condivide.
---
## Il linguaggio di query

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregazioni** tra serie: `avg`, `sum`, `min`, `max`, `count`.
- **Filtri**: `key:value`, `!key:value` per escludere, `key:prefix*`, `*` per tutto.
- **Raggruppamento**: `by {host}`, `by {host,mount}`.
- **Aggregazione temporale** (facoltativa): `.rollup(avg|sum|min|max|last, <seconds>)`.

Esempi:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA legge i punti grezzi fino a due giorni, gli aggregati a 5 minuti fino a 60 giorni, poi gli aggregati orari.

### Formule e funzioni

Ogni query ha un identificatore (`a`, `b`…); una formula le combina: `a / b * 100`. Funzioni, su una query o una formula:

| Famiglia | Funzioni |
|---|---|
| Aritmetica | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Smoothing | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Confronto | `timeshift(x, -86400)` (la stessa curva di un giorno prima) |
| Selezione | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analisi | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## L’explorer

La pagina **Metriche** trova una metrica, suggerisce i suoi tag, traccia la query e la formula e salva la vista. Ogni metrica può avere un’unità e una descrizione (catalogo fornito per `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Dashboard

Due dashboard sono integrate: **Vue système** (sistema) e **Vue réseau** (rete), create con titoli in francese che puoi rinominare. Le tue sono disposte su una griglia a 12 colonne.

Widget: serie temporale, valore di una query, top list, flusso di log, riepilogo dei monitor, nota, mappa degli host, stato dei controlli, heatmap, distribuzione, tabella, variazione, scatter plot, grafico a torta, timeline degli eventi, grafico di un monitor con le sue soglie, valore di un monitor, mappa dei servizi, mappa di rete, problemi, elenco di SLO, immagine, frame incorporato (stessa origine), gruppo.

Funzionalità delle dashboard:

- variabili di template, anche a valori multipli (`$host`, `$env`);
- sovrapposizione di eventi, per esempio i deployment (`source:deploy`);
- confronto con il periodo precedente, asse logaritmico, soglie colorate;
- clonazione, cartelle, aggiornamento automatico, modalità TV a schermo intero;
- esportazione e importazione JSON.

### Catalogo di dashboard pronte

**Dashboard › Catalogo**: una trentina di dashboard pronte, ordinate per famiglia, installate con un clic nel workspace; una dashboard installata diventa una dashboard normale (modificabile, clonabile, esportabile) e installarla due volte ne produce due. Le loro query puntano alle metriche pubblicate dall’agente: una dashboard resta vuota finché l’integrazione non è attiva. Per ora i titoli delle dashboard sono in francese; qualsiasi dashboard può essere rinominata.

| Famiglia | Dashboard |
|---|---|
| Sistema | vista di sistema, vista di rete, sistema in dettaglio, hardware (SMART, sensori), Windows (IIS, SQL Server) |
| Database, ricerca, code | PostgreSQL, MySQL e MariaDB, Redis e Valkey, Memcached, MongoDB, OpenSearch ed Elasticsearch, RabbitMQ |
| Web, posta, rete, sicurezza | nginx e Apache, HAProxy, posta (Postfix, Dovecot, rspamd, Exchange), DNS BIND, dispositivi SNMP, certificati e accessi |
| Container, virtualizzazione, cloud | Docker, Kubernetes, KVM e VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, cloud (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Raccolta generica | destinazioni OpenMetrics, node_exporter, server Prometheus, plugin, log ricevuti via syslog (vedi [Raccolta generica](/it/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Condivisione pubblica in sola lettura

Un amministratore può pubblicare una dashboard tramite un link segreto (`/share/?t=…`). Il link esegue solo le query dei widget della dashboard, in sola lettura. Può essere revocato in qualsiasi momento.

## Invia le tue metriche

- StatsD: vedi [Integrazioni](/it/docs/integrations/#le-tue-metriche).
- Pagine `/metrics` in formato Prometheus o OpenMetrics: vedi [Raccolta generica](/it/docs/generic-collection/).
- OpenTelemetry: metriche OTLP su `/v1/metrics`, vedi [Tracce](/it/docs/traces/).
- Eventi di deployment: vedi [API](/it/docs/api/#eventi).
