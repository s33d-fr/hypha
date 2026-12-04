---
id: metrics
path: /hu/docs/metrics/
title: Metrikák és irányítópultok
nav: Metrikák és irányítópultok
section: Megfigyelés
order: 30
updated: 2026-11-20
description: A HYPHA metrikalekérdező nyelve, képletei és függvényei, a felfedező, az irányítópultok, widgetjeik és a nyilvános, csak olvasható megosztás.
lead: Egy rövid lekérdezés, képletek, függvények, és widgetek rácsa, amelyet az egész csapat megoszt.
---
## A lekérdezőnyelv

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Aggregációk** az adatsorok között: `avg`, `sum`, `min`, `max`, `count`.
- **Szűrők**: `key:value`, `!key:value` a kizáráshoz, `key:prefix*`, `*` mindenre.
- **Csoportosítás**: `by {host}`, `by {host,mount}`.
- **Időbeli aggregáció** (opcionális): `.rollup(avg|sum|min|max|last, <seconds>)`.

Példák:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

A HYPHA a nyers pontokat két napig, az 5 perces aggregátumokat 60 napig, azután az óránkénti aggregátumokat olvassa.

### Képletek és függvények

Minden lekérdezésnek van azonosítója (`a`, `b`…); egy képlet összekapcsolja őket: `a / b * 100`. A függvények egy lekérdezésen vagy egy képleten alkalmazhatók:

| Család | Függvények |
|---|---|
| Aritmetika | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Simítás | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Összehasonlítás | `timeshift(x, -86400)` (ugyanaz a görbe egy nappal korábbról) |
| Kiválasztás | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Elemzés | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## A felfedező

A **Metrikák** oldal megkeresi a metrikát, javasolja a címkéit, kirajzolja a lekérdezést és a képletet, és elmenti a nézetet. Minden metrika hordozhat mértékegységet és leírást (a `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*` metrikákhoz katalógus van mellékelve).

## Irányítópultok

Két irányítópult beépítve érkezik: a **Vue système** (rendszer) és a **Vue réseau** (hálózat), francia címmel létrehozva, amelyet átnevezhetsz. A tieid 12 oszlopos rácson helyezkednek el.

Widgetek: idősor, lekérdezett érték, toplista, naplófolyam, monitorösszegzés, jegyzet, gazdagéptérkép, ellenőrzés állapota, hőtérkép, eloszlás, táblázat, változás, pontdiagram, kördiagram, eseményidővonal, monitorgrafikon a küszöbeivel, monitorérték, szolgáltatástérkép, hálózati térkép, problémák, SLO-lista, kép, beágyazott keret (azonos eredet), csoport.

Az irányítópultok funkciói:

- sablonváltozók, több értékkel (`$host`, `$env`);
- eseményrávetítések, például telepítések (`source:deploy`);
- összehasonlítás az előző időszakkal, logaritmikus tengely, színezett küszöbök;
- klónozás, mappák, automatikus frissítés, teljes képernyős TV-mód;
- JSON-exportálás és -importálás.

### Kész irányítópultok katalógusa

**Irányítópultok › Katalógus**: mintegy harminc kész irányítópult, család szerint rendezve, egy kattintással telepíthető a munkaterületre; a telepített irányítópult szokásos irányítópulttá válik (szerkeszthető, klónozható, exportálható), és a kétszeri telepítés két irányítópultot ad. A lekérdezéseik az ügynök által közzétett metrikákat célozzák: az irányítópult üres marad, amíg az integráció nem aktív. Az irányítópultok címei egyelőre franciák; bármelyik irányítópult átnevezhető.

| Család | Irányítópultok |
|---|---|
| Rendszer | rendszernézet, hálózati nézet, a rendszer részletesen, hardver (SMART, szenzorok), Windows (IIS, SQL Server) |
| Adatbázisok, keresés, sorok | PostgreSQL, MySQL és MariaDB, Redis és Valkey, Memcached, MongoDB, OpenSearch és Elasticsearch, RabbitMQ |
| Web, levelezés, hálózat, biztonság | nginx és Apache, HAProxy, levelezés (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP-eszközök, tanúsítványok és hozzáférés |
| Konténerek, virtualizáció, felhő | Docker, Kubernetes, KVM és VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, felhők (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Általános gyűjtés | OpenMetrics-célpontok, node_exporter, Prometheus-szerver, bővítmények, syslogon fogadott naplók (lásd: [Általános gyűjtés](/hu/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Nyilvános, csak olvasható megosztás

Egy rendszergazda közzétehet egy irányítópultot egy titkos hivatkozáson keresztül (`/share/?t=…`). A hivatkozás csak az irányítópult widgetjeinek lekérdezéseit futtatja, csak olvasható módon. Bármikor visszavonható.

## Küldd el a metrikáidat

- StatsD: lásd: [Integrációk](/hu/docs/integrations/#your-own-metrics).
- `/metrics` oldalak Prometheus- vagy OpenMetrics-formátumban: lásd: [Általános gyűjtés](/hu/docs/generic-collection/).
- OpenTelemetry: OTLP-metrikák a `/v1/metrics` címen, lásd: [Nyomkövetések](/hu/docs/traces/).
- Telepítési események: lásd: [API](/hu/docs/api/#events).
