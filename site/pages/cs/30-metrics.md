---
id: metrics
path: /cs/docs/metrics/
title: Metriky a řídicí panely
nav: Metriky a řídicí panely
section: Sledování
order: 30
updated: 2026-11-20
description: Dotazovací jazyk metrik HYPHA, jeho vzorce a funkce, průzkumník, řídicí panely, jejich widgety a veřejné sdílení pouze pro čtení.
lead: Krátký dotaz, vzorce, funkce a mřížka widgetů, kterou sdílí celý tým.
---
## Dotazovací jazyk

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregace** napříč řadami: `avg`, `sum`, `min`, `max`, `count`.
- **Filtry**: `key:value`, `!key:value` pro vyloučení, `key:prefix*`, `*` pro vše.
- **Seskupení**: `by {host}`, `by {host,mount}`.
- **Časová agregace** (volitelná): `.rollup(avg|sum|min|max|last, <seconds>)`.

Příklady:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA čte surové body až dva dny zpět, 5minutové agregáty až 60 dní zpět a poté hodinové agregáty.

### Vzorce a funkce

Každý dotaz má identifikátor (`a`, `b`…); vzorec je kombinuje: `a / b * 100`. Funkce, na dotaz nebo na vzorec:

| Rodina | Funkce |
|---|---|
| Aritmetika | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Vyhlazování | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Porovnání | `timeshift(x, -86400)` (stejná křivka o den dříve) |
| Výběr | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analýza | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Průzkumník

Stránka **Metriky** najde metriku, navrhne její štítky, vykreslí dotaz i vzorec a uloží zobrazení. Každá metrika může nést jednotku a popis (katalog je k dispozici pro `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Řídicí panely

Dva řídicí panely jsou vestavěné: **Vue système** (systém) a **Vue réseau** (síť), vytvořené s francouzskými názvy, které můžete přejmenovat. Vaše vlastní jsou rozloženy na mřížce o 12 sloupcích.

Widgety: časová řada, hodnota dotazu, žebříček, proud záznamů, souhrn monitorů, poznámka, mapa hostitelů, stav kontroly, teplotní mapa, rozdělení, tabulka, změna, bodový graf, koláčový graf, časová osa událostí, graf monitoru s jeho prahovými hodnotami, hodnota monitoru, mapa služeb, mapa sítě, problémy, seznam SLO, obrázek, vložený rámec (stejný původ), skupina.

Funkce řídicího panelu:

- proměnné šablony s více hodnotami (`$host`, `$env`);
- překryvy událostí, například nasazení (`source:deploy`);
- porovnání s předchozím obdobím, logaritmická osa, barevné prahové hodnoty;
- klonování, složky, automatické obnovování, celoobrazovkový režim TV;
- export a import ve formátu JSON.

### Katalog hotových řídicích panelů

**Řídicí panely › Katalog**: asi třicet hotových řídicích panelů seřazených podle rodin, nainstalovaných jedním kliknutím do prostoru; nainstalovaný panel se stane běžným (upravitelným, klonovatelným, exportovatelným) a dvojí instalace dá dva panely. Jejich dotazy míří na metriky, které agent publikuje: panel zůstane prázdný, dokud není integrace aktivní. Názvy panelů jsou zatím ve francouzštině; kterýkoli panel lze přejmenovat.

| Rodina | Řídicí panely |
|---|---|
| Systém | systémový pohled, síťový pohled, systém podrobně, hardware (SMART, senzory), Windows (IIS, SQL Server) |
| Databáze, vyhledávání, fronty | PostgreSQL, MySQL a MariaDB, Redis a Valkey, Memcached, MongoDB, OpenSearch a Elasticsearch, RabbitMQ |
| Web, pošta, síť, zabezpečení | nginx a Apache, HAProxy, pošta (Postfix, Dovecot, rspamd, Exchange), BIND DNS, zařízení SNMP, certifikáty a přístupy |
| Kontejnery, virtualizace, cloud | Docker, Kubernetes, KVM a VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, cloudy (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Obecný sběr | cíle OpenMetrics, node_exporter, server Prometheus, pluginy, záznamy přijaté přes syslog (viz [Obecný sběr](/cs/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Veřejné sdílení pouze pro čtení

Správce může publikovat řídicí panel přes tajný odkaz (`/share/?t=…`). Odkaz spouští pouze dotazy widgetů panelu, pouze pro čtení. Lze jej kdykoli odvolat.

## Posílejte své metriky

- StatsD: viz [Integrace](/cs/docs/integrations/#your-own-metrics).
- Stránky `/metrics` ve formátu Prometheus nebo OpenMetrics: viz [Obecný sběr](/cs/docs/generic-collection/).
- OpenTelemetry: metriky OTLP na `/v1/metrics`, viz [Trasy](/cs/docs/traces/).
- Události nasazení: viz [API](/cs/docs/api/#events).
