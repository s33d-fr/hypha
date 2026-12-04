---
id: metrics
path: /sk/docs/metrics/
title: Metriky a prístrojové panely
nav: Metriky a prístrojové panely
section: Sledovanie
order: 30
updated: 2026-11-20
description: Dopytovací jazyk metrík HYPHA, jeho vzorce a funkcie, prieskumník, prístrojové panely, ich widgety a verejné zdieľanie iba na čítanie.
lead: Krátky dopyt, vzorce, funkcie a mriežka widgetov, ktorú zdieľa celý tím.
---
## Dopytovací jazyk

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregácie** naprieč radmi: `avg`, `sum`, `min`, `max`, `count`.
- **Filtre**: `key:value`, `!key:value` na vylúčenie, `key:prefix*`, `*` pre všetko.
- **Zoskupenie**: `by {host}`, `by {host,mount}`.
- **Časová agregácia** (voliteľná): `.rollup(avg|sum|min|max|last, <seconds>)`.

Príklady:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA číta surové body až dva dni dozadu, 5-minútové agregáty až 60 dní dozadu a potom hodinové agregáty.

### Vzorce a funkcie

Každý dopyt má identifikátor (`a`, `b`…); vzorec ich kombinuje: `a / b * 100`. Funkcie, na dopyt alebo na vzorec:

| Rodina | Funkcie |
|---|---|
| Aritmetika | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Vyhladzovanie | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Porovnanie | `timeshift(x, -86400)` (rovnaká krivka o deň skôr) |
| Výber | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analýza | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Prieskumník

Stránka **Metriky** nájde metriku, navrhne jej štítky, vykreslí dopyt aj vzorec a uloží zobrazenie. Každá metrika môže niesť jednotku a popis (katalóg je k dispozícii pre `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Prístrojové panely

Dva prístrojové panely sú vstavané: **Vue système** (systém) a **Vue réseau** (sieť), vytvorené s francúzskymi názvami, ktoré môžete premenovať. Vaše vlastné sú rozložené na mriežke s 12 stĺpcami.

Widgety: časový rad, hodnota dopytu, rebríček, prúd záznamov, súhrn monitorov, poznámka, mapa hostiteľov, stav kontroly, teplotná mapa, rozdelenie, tabuľka, zmena, bodový graf, koláčový graf, časová os udalostí, graf monitora s jeho prahovými hodnotami, hodnota monitora, mapa služieb, mapa siete, problémy, zoznam SLO, obrázok, vložený rámec (rovnaký pôvod), skupina.

Funkcie prístrojového panela:

- premenné šablóny s viacerými hodnotami (`$host`, `$env`);
- prekrytia udalostí, napríklad nasadenia (`source:deploy`);
- porovnanie s predchádzajúcim obdobím, logaritmická os, farebné prahové hodnoty;
- klonovanie, priečinky, automatické obnovovanie, celoobrazovkový režim TV;
- export a import vo formáte JSON.

### Katalóg hotových prístrojových panelov

**Prístrojové panely › Katalóg**: asi tridsať hotových prístrojových panelov zoradených podľa rodín, nainštalovaných jedným kliknutím do priestoru; nainštalovaný panel sa stane bežným (upraviteľným, klonovateľným, exportovateľným) a dvojitá inštalácia dá dva panely. Ich dopyty mieria na metriky, ktoré agent publikuje: panel zostane prázdny, kým nie je integrácia aktívna. Názvy panelov sú zatiaľ vo francúzštine; ktorýkoľvek panel možno premenovať.

| Rodina | Prístrojové panely |
|---|---|
| Systém | systémový pohľad, sieťový pohľad, systém podrobne, hardvér (SMART, senzory), Windows (IIS, SQL Server) |
| Databázy, vyhľadávanie, fronty | PostgreSQL, MySQL a MariaDB, Redis a Valkey, Memcached, MongoDB, OpenSearch a Elasticsearch, RabbitMQ |
| Web, pošta, sieť, zabezpečenie | nginx a Apache, HAProxy, pošta (Postfix, Dovecot, rspamd, Exchange), BIND DNS, zariadenia SNMP, certifikáty a prístupy |
| Kontajnery, virtualizácia, cloud | Docker, Kubernetes, KVM a VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, cloudy (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Všeobecný zber | ciele OpenMetrics, node_exporter, server Prometheus, pluginy, záznamy prijaté cez syslog (pozrite [Všeobecný zber](/sk/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Verejné zdieľanie iba na čítanie

Správca môže publikovať prístrojový panel cez tajný odkaz (`/share/?t=…`). Odkaz spúšťa iba dopyty widgetov panela, iba na čítanie. Možno ho kedykoľvek odvolať.

## Posielajte svoje metriky

- StatsD: pozrite [Integrácie](/sk/docs/integrations/#your-own-metrics).
- Stránky `/metrics` vo formáte Prometheus alebo OpenMetrics: pozrite [Všeobecný zber](/sk/docs/generic-collection/).
- OpenTelemetry: metriky OTLP na `/v1/metrics`, pozrite [Trasy](/sk/docs/traces/).
- Udalosti nasadenia: pozrite [API](/sk/docs/api/#events).
