---
id: databases
path: /sk/docs/databases/
title: Databázy, vyrovnávacie pamäte, fronty a vyhľadávače
nav: Databázy
section: Integrácie
order: 21
updated: 2026-11-20
description: "PostgreSQL a jeho najnákladnejšie dopyty (DBM), MySQL a MariaDB, Redis a Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch a Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: nastavenia, oprávnenia a metriky."
lead: Každá integrácia číta softvér pomocou monitorovacieho účtu len na čítanie alebo, ak je to možné, cez miestny socket.
---
## PostgreSQL

Predvolene zapnuté, ak existuje socket `/var/run/postgresql/.s.PGSQL.5432`. Agent sa cez tento socket pripojí ako systémový používateľ `postgres` (overenie `peer`, bez hesla) v relácii len na čítanie.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metriky: spojenia a ich podiel na maxime, potvrdené a vrátené transakcie, prečítané a zapísané riadky, veľkosti databáz, pomer zásahov vyrovnávacej pamäte, zámky, čakajúce dopyty, najdlhší dopyt, relácie nečinné v transakcii, background writer, rola primárna alebo replika, oneskorenie replikácie (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Najnákladnejšie dopyty (DBM)

Ak v databáze `postgres` existuje rozšírenie `pg_stat_statements`, agent každých 5 minút odošle 50 najnákladnejších dopytov (podľa celkového času) s normalizovaným textom, ktorý PostgreSQL vracia. Stránka **Databázy** ich zoraďuje podľa celkového času, počtu volaní alebo priemerného času, s pomerom zásahov vyrovnávacej pamäte a trendom každého dopytu.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent kontroluje existenciu rozšírenia znova raz za hodinu: po jeho vytvorení reštartujte `hypha-agent`, aby ste ho videli okamžite.

## MySQL a MariaDB

Bez nastavení sa agent pripojí ako `root` cez miestny socket `/run/mysqld/mysqld.sock` (overenie socketom balíčkov Debianu a Ubuntu). Inak použite monitorovací účet:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metriky: spojenia (aktuálne, maximálne, využitý podiel, odmietnuté, prerušené), dopyty a pomalé dopyty, príkazy podľa typu, bežiace vlákna, dočasné tabuľky na disku, buffer pool InnoDB, čakania na zámky riadkov, veľkosti databáz, oneskorenie a stav replikácie (`mysql.replication`).

## Redis a Valkey

Príkaz `INFO`, predvolene na `127.0.0.1:6379`, alebo socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metriky: pripojení a blokovaní klienti, použitá pamäť, limit, fragmentácia, podiel zásahov vyrovnávacej pamäte, kľúče, exspirované a vytlačené kľúče, príkazy, sieťová priepustnosť, replikácia a repliky, ukladanie na disk (`redis.persistence`).

## Memcached

Príkaz `stats` na `127.0.0.1:11211`: bajty a limit, podiel zásahov pri čítaní, vytláčanie, spojenia a odmietnuté spojenia, položky, vlákna.

## MongoDB

URI pripojenia, predvolene `mongodb://127.0.0.1:27017`. Pri zapnutom overovaní účet s rolou `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metriky: aktuálne a dostupné spojenia, operácie, fronty čítania a zápisu, vyrovnávacia pamäť WiredTiger, rezidentná pamäť, veľkosti databáz, stav a oneskorenie replica setu.

## RabbitMQ

Management API (`http://127.0.0.1:15672`) s účtom so štítkom `monitoring` (bez účtu: `guest`, ktorého RabbitMQ prijíma len z toho istého počítača).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metriky: spojenia, kanály, konzumenti, fronty, pripravené a nepotvrdené správy, rýchlosti publikovania, doručovania a potvrdzovania, alarmy uzla (pamäť, disk, deskriptory) cez kontrolu `rabbitmq.node`, správy podľa fronty.

## OpenSearch a Elasticsearch

REST API miestneho uzla: agent nájde adresu, na ktorej počúva port 9200, alebo použije `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metriky: zdravie clustra (`opensearch.cluster_health`), uzly, aktívne, inicializujúce sa a nepriradené shardy, čakajúce úlohy, halda JVM a garbage collection, využitie disku, dokumenty, indexovanie a vyhľadávanie (rýchlosť, latencia), odmietnuté zápisy a vyhľadávania, spustené ističe.

## SQL Server

Vo Windowse cez počítadlá výkonu, ak je SQL Server prítomný: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Administračná konzola (databáza `pgbouncer`) s účtom uvedeným v `stats_users` v `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metriky: aktívni a čakajúci klienti, aktívne, nečinné, použité, testované a prihlasujúce sa serverové spojenia, najdlhšie čakanie (`pgbouncer.pools.maxwait`) podľa databázy a používateľa; dopyty, transakcie, prijaté a odoslané bajty, priemerné doby dopytov a transakcií podľa databázy; spojenia a veľkosť poolu podľa databázy. Kontroly `pgbouncer.can_connect` a `pgbouncer.database` (upozornenie pri pozastavenej alebo vypnutej databáze).

## ProxySQL

Administračné rozhranie (port 6032) s účtom `admin-stats_credentials` (číta iba tabuľky `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metriky: aktívne transakcie, spojenia klientov a serverov (otvorené, vytvorené, prerušené), dopyty a pomalé dopyty, čas spracovania, pamäť bufferov, vyrovnávacia pamäť dopytov (podiel zásahov), odopreté prístupy; pre každý server MySQL za ProxySQL (štítky `hostgroup`, `backend`): použité a voľné spojenia, úspešné a neúspešné spojenia, dopyty, bajty, latencia. Jedna kontrola `proxysql.backend.status` na server: ONLINE OK, OFFLINE_SOFT upozornenie, SHUNNED a OFFLINE_HARD kritické.

## ClickHouse

Rozhranie HTTP (`http://127.0.0.1:8123`), tabuľky `system.metrics`, `system.events` a `system.asynchronous_metrics`. Stačí účet len na čítanie (`readonly = 1`); bez účtu používateľ `default`. Identita sa prenáša v hlavičkách `X-ClickHouse-User` a `X-ClickHouse-Key`, nikdy v URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metriky: bežiace, započítané a neúspešné dopyty (SELECT a INSERT zvlášť), priemerné trvanie, vložené a prečítané riadky a bajty, oneskorené a odmietnuté vloženia, merge a mutácie, spojenia podľa protokolu, sledovaná a rezidentná pamäť, časti na oddiel (`clickhouse.part.max_per_partition`), repliky len na čítanie, oneskorenie a fronta replík, počet databáz, tabuliek a častí, doba behu.

## CouchDB

REST API uzla (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 obmedzuje tieto stránky na správcu servera: sonda čaká na tento účet.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metriky: požiadavky HTTP (vrátane hromadných požiadaviek a čítaní pohľadov), odpovede podľa triedy stavu, čas odozvy (priemer, p95, p99, maximum), čítania a zápisy dokumentov, otvorené databázy a súbory, bežiace, čakajúce a zrútené replikácie (`couchdb.couch_replicator.jobs.crashed`), aktívne úlohy podľa typu, pamäť Erlangu a fronta behu.

## Couchbase

REST API clustra (port 8091) s účtom „Read-Only Admin“:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metriky: RAM a disk clustra (celkom, použité, kvóty), aktívne uzly, vyváženie; pre každý uzol: CPU, pamäť, operácie, položky; pre každý bucket: operácie za sekundu, položky, pamäť, disk, využitá kvóta RAM (`couchbase.by_bucket.quota_percent_used`). Jedna kontrola `couchbase.node.health` na uzol: kritická mimo clustra alebo pri nezdravom stave, upozornenie pri zahrievaní.

## Šablóny monitorov

Rodiny **Databázy**, **Fronty správ** a **Vyhľadávanie** v katalógu: nedostupnosť, zastavená alebo oneskorená replikácia, takmer nasýtené spojenia, takmer plná pamäť Redis, zlyhávajúca perzistencia Redis, rastúca fronta RabbitMQ, alarm uzla RabbitMQ, zhoršený cluster OpenSearch, nasýtená halda JVM, disk na hranici watermarku, odmietnuté zápisy; čakajúci klienti PgBouncer a príliš dlhé čakanie, server MySQL vyradený ProxySQL, príliš veľa častí ClickHouse, replika ClickHouse len na čítanie, zlyhávajúca replikácia CouchDB, uzol Couchbase nedostupný, bucket Couchbase takmer plný.
