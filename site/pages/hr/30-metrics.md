---
id: metrics
path: /hr/docs/metrics/
title: Metrike i nadzorne ploče
nav: Metrike i nadzorne ploče
section: Promatranje
order: 30
updated: 2026-11-20
description: Upitni jezik metrika HYPHA-e, njegove formule i funkcije, istraživač, nadzorne ploče, njihovi widgeti i javno dijeljenje samo za čitanje.
lead: Kratak upit, formule, funkcije i mreža widgeta koju dijeli cijeli tim.
---
## Upitni jezik

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregacije** po serijama: `avg`, `sum`, `min`, `max`, `count`.
- **Filtri**: `key:value`, `!key:value` za isključivanje, `key:prefix*`, `*` za sve.
- **Grupiranje**: `by {host}`, `by {host,mount}`.
- **Vremenska agregacija** (neobavezno): `.rollup(avg|sum|min|max|last, <seconds>)`.

Primjeri:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA čita sirove točke do dva dana, 5-minutne agregate do 60 dana, a zatim satne agregate.

### Formule i funkcije

Svaki upit ima identifikator (`a`, `b`…); formula ih kombinira: `a / b * 100`. Funkcije, na upitu ili formuli:

| Obitelj | Funkcije |
|---|---|
| Aritmetika | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Zaglađivanje | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Usporedba | `timeshift(x, -86400)` (ista krivulja dan ranije) |
| Odabir | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analiza | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Istraživač

Stranica **Metrike** pronalazi metriku, predlaže njezine oznake, crta upit i formulu te sprema prikaz. Svaka metrika može nositi jedinicu i opis (katalog je dostupan za `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Nadzorne ploče

Dvije nadzorne ploče dolaze ugrađene: **Vue système** (sustav) i **Vue réseau** (mreža), stvorene s francuskim naslovima koje možete preimenovati. Vaše su raspoređene na mreži od 12 stupaca.

Widgeti: vremenska serija, vrijednost upita, top popis, tok dnevnika, sažetak monitora, bilješka, karta hostova, stanje provjera, toplinska karta, distribucija, tablica, promjena, raspršeni dijagram, tortni dijagram, vremenska crta događaja, graf monitora s njegovim pragovima, vrijednost monitora, karta servisa, mrežna karta, problemi, popis SLO-ova, slika, ugrađeni okvir (isto podrijetlo), grupa.

Značajke nadzorne ploče:

- varijable predloška, s više vrijednosti (`$host`, `$env`);
- preklapanje događaja, na primjer isporuka (`source:deploy`);
- usporedba s prethodnim razdobljem, logaritamska os, obojeni pragovi;
- kloniranje, mape, automatsko osvježavanje, TV način preko cijelog zaslona;
- izvoz i uvoz JSON-a.

### Katalog gotovih nadzornih ploča

**Nadzorne ploče › Katalog**: tridesetak gotovih nadzornih ploča, razvrstanih po obiteljima, instaliranih jednim klikom u prostor; instalirana nadzorna ploča postaje obična (uređiva, klonirljiva, izvoziva), a dvostruka instalacija daje dvije nadzorne ploče. Njihovi upiti ciljaju metrike koje agent objavljuje: nadzorna ploča ostaje prazna dok integracija nije aktivna. Naslovi nadzornih ploča za sada su na francuskom; svaka se nadzorna ploča može preimenovati.

| Obitelj | Nadzorne ploče |
|---|---|
| Sustav | prikaz sustava, prikaz mreže, sustav u detalje, hardver (SMART, senzori), Windows (IIS, SQL Server) |
| Baze podataka, pretraživanje, redovi | PostgreSQL, MySQL i MariaDB, Redis i Valkey, Memcached, MongoDB, OpenSearch i Elasticsearch, RabbitMQ |
| Web, pošta, mreža, sigurnost | nginx i Apache, HAProxy, pošta (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP uređaji, certifikati i pristup |
| Spremnici, virtualizacija, oblak | Docker, Kubernetes, KVM i VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, oblaci (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Generičko prikupljanje | OpenMetrics ciljevi, node_exporter, Prometheus poslužitelj, dodaci, dnevnici primljeni preko syslogga (vidi [Generičko prikupljanje](/hr/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Javno dijeljenje samo za čitanje

Administrator može objaviti nadzornu ploču preko tajne poveznice (`/share/?t=…`). Poveznica izvodi samo upite widgeta nadzorne ploče, samo za čitanje. Može se povući u bilo kojem trenutku.

## Pošaljite svoje metrike

- StatsD: vidi [Integracije](/hr/docs/integrations/#your-own-metrics).
- Stranice `/metrics` u formatu Prometheus ili OpenMetrics: vidi [Generičko prikupljanje](/hr/docs/generic-collection/).
- OpenTelemetry: OTLP metrike na `/v1/metrics`, vidi [Tragovi](/hr/docs/traces/).
- Događaji isporuke: vidi [API](/hr/docs/api/#events).
