---
id: metrics
path: /sl/docs/metrics/
title: Metrike in nadzorne plošče
nav: Metrike in nadzorne plošče
section: Opazovanje
order: 30
updated: 2026-11-20
description: Poizvedovalni jezik metrik HYPHA, njegove formule in funkcije, raziskovalnik, nadzorne plošče, njihovi gradniki in javna deljenja samo za branje.
lead: Kratka poizvedba, formule, funkcije in mreža gradnikov, ki jo deli vsa ekipa.
---
## Poizvedovalni jezik

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregacije** po serijah: `avg`, `sum`, `min`, `max`, `count`.
- **Filtri**: `key:value`, `!key:value` za izključitev, `key:prefix*`, `*` za vse.
- **Združevanje**: `by {host}`, `by {host,mount}`.
- **Časovna agregacija** (neobvezno): `.rollup(avg|sum|min|max|last, <seconds>)`.

Primeri:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA bere surove točke do dveh dni, 5-minutne agregate do 60 dni, nato urne agregate.

### Formule in funkcije

Vsaka poizvedba ima identifikator (`a`, `b`…); formula jih združi: `a / b * 100`. Funkcije, na poizvedbi ali formuli:

| Družina | Funkcije |
|---|---|
| Aritmetika | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Glajenje | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Primerjava | `timeshift(x, -86400)` (ista krivulja en dan prej) |
| Izbor | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analiza | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Raziskovalnik

Stran **Metrike** poišče metriko, predlaga njene oznake, izriše poizvedbo in formulo ter shrani pogled. Vsaka metrika lahko nosi enoto in opis (katalog je na voljo za `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Nadzorne plošče

Dve nadzorni plošči sta vgrajeni: **Vue système** (sistem) in **Vue réseau** (omrežje), ustvarjeni s francoskima naslovoma, ki ju lahko preimenujete. Vaše so razporejene na mreži z 12 stolpci.

Gradniki: časovna vrsta, vrednost poizvedbe, najboljši seznam, tok dnevnikov, povzetek monitorjev, opomba, zemljevid gostiteljev, stanje preverjanj, toplotni zemljevid, porazdelitev, tabela, sprememba, razsevni diagram, tortni diagram, časovnica dogodkov, graf monitorja z njegovimi pragovi, vrednost monitorja, zemljevid storitev, omrežni zemljevid, težave, seznam SLO, slika, vdelan okvir (isti izvor), skupina.

Funkcije nadzorne plošče:

- spremenljivke predloge z več vrednostmi (`$host`, `$env`);
- prekrivanje dogodkov, na primer uvedb (`source:deploy`);
- primerjava s prejšnjim obdobjem, logaritemska os, obarvani pragovi;
- kloniranje, mape, samodejno osveževanje, celozaslonski način TV;
- izvoz in uvoz JSON.

### Katalog že pripravljenih nadzornih plošč

**Nadzorne plošče › Katalog**: približno trideset že pripravljenih nadzornih plošč, razvrščenih po družinah, nameščenih z enim klikom v prostor; nameščena nadzorna plošča postane navadna (urejljiva, klonirljiva, izvozljiva), dvakratna namestitev pa da dve nadzorni plošči. Njihove poizvedbe ciljajo na metrike, ki jih objavlja agent: nadzorna plošča ostane prazna, dokler integracija ni dejavna. Naslovi nadzornih plošč so za zdaj v francoščini; vsako nadzorno ploščo je mogoče preimenovati.

| Družina | Nadzorne plošče |
|---|---|
| Sistem | sistemski pogled, omrežni pogled, sistem podrobno, strojna oprema (SMART, tipala), Windows (IIS, SQL Server) |
| Zbirke podatkov, iskanje, čakalne vrste | PostgreSQL, MySQL in MariaDB, Redis in Valkey, Memcached, MongoDB, OpenSearch in Elasticsearch, RabbitMQ |
| Splet, pošta, omrežje, varnost | nginx in Apache, HAProxy, pošta (Postfix, Dovecot, rspamd, Exchange), BIND DNS, naprave SNMP, certifikati in dostop |
| Vsebniki, virtualizacija, oblak | Docker, Kubernetes, KVM in VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, oblaki (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Splošno zbiranje | cilji OpenMetrics, node_exporter, strežnik Prometheus, vtičniki, dnevniki, prejeti prek syslog (glejte [Splošno zbiranje](/sl/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Javno deljenje samo za branje

Skrbnik lahko nadzorno ploščo objavi prek skrivne povezave (`/share/?t=…`). Povezava izvaja samo poizvedbe gradnikov nadzorne plošče, samo za branje. Umakniti jo je mogoče kadar koli.

## Pošljite svoje metrike

- StatsD: glejte [Integracije](/sl/docs/integrations/#your-own-metrics).
- Strani `/metrics` v obliki Prometheus ali OpenMetrics: glejte [Splošno zbiranje](/sl/docs/generic-collection/).
- OpenTelemetry: metrike OTLP na `/v1/metrics`, glejte [Sledi](/sl/docs/traces/).
- Dogodki uvedb: glejte [API](/sl/docs/api/#events).
