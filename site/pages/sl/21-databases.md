---
id: databases
path: /sl/docs/databases/
title: Zbirke podatkov, predpomnilniki, čakalne vrste in iskalniki
nav: Zbirke podatkov
section: Integracije
order: 21
updated: 2026-11-20
description: "PostgreSQL in njegove najdražje poizvedbe (DBM), MySQL in MariaDB, Redis in Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch in Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: nastavitve, dovoljenja in metrike."
lead: Vsaka integracija bere programsko opremo z nadzornim računom samo za branje ali, kadar je mogoče, prek lokalnega vtiča.
---
## PostgreSQL

Privzeto vklopljeno, če obstaja vtič `/var/run/postgresql/.s.PGSQL.5432`. Agent se prek tega vtiča poveže kot sistemski uporabnik `postgres` (overitev `peer`, brez gesla), v seji samo za branje.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrike: povezave in njihov delež največjega števila, potrjene in razveljavljene transakcije, prebrane in zapisane vrstice, velikosti zbirk podatkov, delež zadetkov predpomnilnika, zaklepi, čakajoče poizvedbe, najdaljša poizvedba, seje v stanju idle-in-transaction, background writer, vloga primary ali replica, zakasnitev replikacije (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Najdražje poizvedbe (DBM)

Če razširitev `pg_stat_statements` obstaja v zbirki `postgres`, agent vsakih 5 minut pošlje 50 najdražjih poizvedb (skupni čas) z normaliziranim besedilom, ki ga vrne PostgreSQL. Stran **Zbirke podatkov** jih razvrsti po skupnem času, številu klicev ali povprečnem času, z deležem zadetkov predpomnilnika in trendom vsake poizvedbe.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent obstoj razširitve znova preveri enkrat na uro: po njeni ustvaritvi znova zaženite `hypha-agent`, da jo vidite takoj.

## MySQL in MariaDB

Brez nastavitev se agent poveže kot `root` prek lokalnega vtiča `/run/mysqld/mysqld.sock` (overitev prek vtiča paketov Debian in Ubuntu). Sicer nadzorni račun:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrike: povezave (trenutne, največje, uporabljeni delež, zavrnjene, prekinjene), poizvedbe in počasne poizvedbe, ukazi po vrsti, tekoče niti, začasne tabele na disku, InnoDB buffer pool, čakanja na zaklep vrstic, velikosti zbirk podatkov, zakasnitev in stanje replikacije (`mysql.replication`).

## Redis in Valkey

Ukaz `INFO`, privzeto na `127.0.0.1:6379`, ali vtič Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrike: povezani in blokirani odjemalci, uporabljeni pomnilnik, omejitev, fragmentacija, delež zadetkov predpomnilnika, ključi, potekli in izrinjeni ključi, ukazi, prepustnost omrežja, replikacija in replike, trajnost na disku (`redis.persistence`).

## Memcached

Ukaz `stats` na `127.0.0.1:11211`: bajti in omejitev, delež zadetkov get, izrivanja, povezave in zavrnjene povezave, elementi, niti.

## MongoDB

URI povezave, privzeto `mongodb://127.0.0.1:27017`. Pri vklopljeni overitvi račun z vlogo `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrike: trenutne in razpoložljive povezave, operacije, čakalne vrste branja in pisanja, predpomnilnik WiredTiger, rezidenčni pomnilnik, velikosti zbirk podatkov, stanje in zakasnitev nabora replik.

## RabbitMQ

Upravljalni API (`http://127.0.0.1:15672`), z računom z oznako `monitoring` (brez računa: `guest`, ki ga RabbitMQ sprejme le s samega stroja).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrike: povezave, kanali, porabniki, čakalne vrste, pripravljena in nepotrjena sporočila, stopnje objave, dostave in potrditve, alarmi vozlišča (pomnilnik, disk, deskriptorji) prek preverjanja `rabbitmq.node`, sporočila po čakalni vrsti.

## OpenSearch in Elasticsearch

API REST lokalnega vozlišča: agent najde naslov, na katerem poslušajo vrata 9200, ali uporabi `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrike: zdravje gruče (`opensearch.cluster_health`), vozlišča, aktivni, inicializirani in nedodeljeni drobci, čakajoče naloge, kopica JVM in zbiranje smeti, uporaba diska, dokumenti, indeksiranje in iskanje (stopnja, zakasnitev), zavrnjena pisanja in iskanja, sprožena varovala (circuit breakers).

## SQL Server

V Windows prek števcev zmogljivosti, kadar je SQL Server prisoten: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Skrbniška konzola (zbirka `pgbouncer`), z računom, navedenim v `stats_users` datoteke `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrike: aktivni in čakajoči odjemalci, aktivne, nedejavne, uporabljene, testirane in prijavljajoče se strežniške povezave, najdaljše čakanje (`pgbouncer.pools.maxwait`) po zbirki podatkov in uporabniku; poizvedbe, transakcije, prejeti in poslani bajti, povprečni časi poizvedb in transakcij po zbirki podatkov; povezave in velikost področja po zbirki podatkov. Preverjanji `pgbouncer.can_connect` in `pgbouncer.database` (opozorilo za zaustavljeno ali onemogočeno zbirko podatkov).

## ProxySQL

Skrbniški vmesnik (vrata 6032), z računom `admin-stats_credentials` (bere samo tabele `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrike: aktivne transakcije, odjemalske in strežniške povezave (odprte, ustvarjene, prekinjene), poizvedbe in počasne poizvedbe, čas obdelave, pomnilnik medpomnilnikov, predpomnilnik poizvedb (delež zadetkov), zavrnjeni dostopi; na vsak strežnik MySQL za ProxySQL (oznaki `hostgroup`, `backend`): uporabljene in proste povezave, uspešne in neuspešne povezave, poizvedbe, bajti, zakasnitev. Eno preverjanje `proxysql.backend.status` na strežnik: ONLINE v redu, OFFLINE_SOFT opozorilo, SHUNNED in OFFLINE_HARD kritično.

## ClickHouse

Vmesnik HTTP (`http://127.0.0.1:8123`), tabele `system.metrics`, `system.events` in `system.asynchronous_metrics`. Dovolj je račun samo za branje (`readonly = 1`); brez računa uporabnik `default`. Identiteta potuje v glavah `X-ClickHouse-User` in `X-ClickHouse-Key`, nikoli v naslovu URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrike: tekoče, šteti in neuspele poizvedbe (SELECT in INSERT ločeno), povprečno trajanje, vstavljene in prebrane vrstice in bajti, zakasnjena in zavrnjena vstavljanja, združevanja in mutacije, povezave po protokolu, sledeni in rezidenčni pomnilnik, deli na particijo (`clickhouse.part.max_per_partition`), replike samo za branje, zakasnitev in čakalna vrsta replike, število zbirk podatkov, tabel in delov, čas delovanja.

## CouchDB

API REST vozlišča (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 te strani omeji na skrbnika strežnika: sonda čaka na ta račun.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrike: zahteve HTTP (vključno z množičnimi zahtevami in branji pogledov), odgovori po razredu stanja, odzivni čas (povprečje, p95, p99, največ), branja in pisanja dokumentov, odprte zbirke podatkov in datoteke, tekoče, čakajoče in sesule se replikacije (`couchdb.couch_replicator.jobs.crashed`), aktivne naloge po vrsti, pomnilnik Erlang in izvajalna čakalna vrsta.

## Couchbase

API REST gruče (vrata 8091), z računom „Read-Only Admin“:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrike: RAM in disk gruče (skupno, uporabljeno, kvote), aktivna vozlišča, uravnoteženost; na vozlišče: CPU, pomnilnik, operacije, elementi; na vedro: operacije na sekundo, elementi, pomnilnik, disk, uporabljena kvota RAM (`couchbase.by_bucket.quota_percent_used`). Eno preverjanje `couchbase.node.health` na vozlišče: kritično, če je izven gruče ali v slabem stanju, opozorilo med ogrevanjem.

## Predloge monitorjev

Družine **Zbirke podatkov**, **Čakalne vrste sporočil** in **Iskanje** kataloga: nedosegljivo, replikacija ustavljena ali zaostaja, povezave skoraj nasičene, pomnilnik Redis skoraj poln, trajnost Redis spodleta, rastoča čakalna vrsta RabbitMQ, alarm vozlišča RabbitMQ, poslabšana gruča OpenSearch, nasičena kopica JVM, disk na vodnem žigu, zavrnjena pisanja; čakajoči odjemalci PgBouncer in predolgo čakanje, strežnik MySQL, ki ga ProxySQL zavrača, preveč delov ClickHouse, replika ClickHouse samo za branje, neuspešna replikacija CouchDB, vozlišče Couchbase izpadlo, vedro Couchbase skoraj polno.
