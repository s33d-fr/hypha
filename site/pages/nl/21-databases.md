---
id: databases
path: /nl/docs/databases/
title: Databases, caches, wachtrijen en zoekmachines
nav: Databases
section: Integraties
order: 21
updated: 2026-11-20
description: "PostgreSQL en zijn duurste query’s (DBM), MySQL en MariaDB, Redis en Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch en Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: instellingen, rechten en metrieken."
lead: Elke integratie leest de software uit met een monitoringaccount met alleen leesrechten, of waar mogelijk via de lokale socket.
---
## PostgreSQL

Standaard ingeschakeld als de socket `/var/run/postgresql/.s.PGSQL.5432` bestaat. De agent maakt via die socket verbinding als systeemgebruiker `postgres` (authenticatie `peer`, zonder wachtwoord), in een sessie met alleen leesrechten.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrieken: verbindingen en hun aandeel van het maximum, gecommitte en teruggedraaide transacties, gelezen en geschreven rijen, grootte van databases, cache-hitratio, locks, wachtende query’s, langste query, sessies die idle in transaction zijn, background writer, rol primair of replica, replicatievertraging (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Duurste query’s (DBM)

Als de extensie `pg_stat_statements` in de database `postgres` bestaat, stuurt de agent elke 5 minuten de 50 duurste query’s (totale tijd), met de genormaliseerde tekst die PostgreSQL teruggeeft. De pagina **Databases** rangschikt ze op totale tijd, aantal aanroepen of gemiddelde tijd, met de cache-hitratio en de trend van elke query.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

De agent controleert één keer per uur opnieuw of de extensie bestaat: herstart na het aanmaken `hypha-agent` om haar meteen te zien.

## MySQL en MariaDB

Zonder instellingen maakt de agent als `root` verbinding via de lokale socket `/run/mysqld/mysqld.sock` (socketauthenticatie van de pakketten van Debian en Ubuntu). Anders gebruik je een monitoringaccount:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrieken: verbindingen (huidig, maximum, gebruikt aandeel, geweigerd, afgebroken), query’s en trage query’s, opdrachten per type, draaiende threads, tijdelijke tabellen op schijf, InnoDB-bufferpool, wachten op rijlocks, grootte van databases, replicatievertraging en -status (`mysql.replication`).

## Redis en Valkey

De opdracht `INFO`, standaard op `127.0.0.1:6379`, of een Unix-socket.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrieken: verbonden en geblokkeerde clients, gebruikt geheugen, limiet, fragmentatie, cache-hitratio, sleutels, verlopen en verwijderde sleutels, opdrachten, netwerkdoorvoer, replicatie en replica’s, persistentie op schijf (`redis.persistence`).

## Memcached

De opdracht `stats` op `127.0.0.1:11211`: bytes en limiet, get-hitratio, verwijderingen, verbindingen en geweigerde verbindingen, items, threads.

## MongoDB

Een verbindings-URI, standaard `mongodb://127.0.0.1:27017`. Met authenticatie ingeschakeld een account met de rol `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrieken: huidige en beschikbare verbindingen, bewerkingen, lees- en schrijfwachtrijen, WiredTiger-cache, resident geheugen, grootte van databases, status en vertraging van de replicaset.

## RabbitMQ

De beheer-API (`http://127.0.0.1:15672`), met een account met de tag `monitoring` (zonder account: `guest`, die RabbitMQ alleen vanaf de machine zelf accepteert).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrieken: verbindingen, kanalen, consumers, wachtrijen, klaarstaande en niet-bevestigde berichten, snelheden van publish, deliver en ack, nodealarmen (geheugen, schijf, descriptors) via de controle `rabbitmq.node`, berichten per wachtrij.

## OpenSearch en Elasticsearch

De REST-API van de lokale node: de agent vindt het adres waarop poort 9200 luistert, of gebruikt `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrieken: clustergezondheid (`opensearch.cluster_health`), nodes, actieve, initialiserende en niet-toegewezen shards, wachtende taken, JVM-heap en garbage collection, schijfgebruik, documenten, indexeren en zoeken (snelheid, latentie), geweigerde schrijfacties en zoekopdrachten, geactiveerde circuit breakers.

## SQL Server

Op Windows, via prestatiemeters, wanneer SQL Server aanwezig is: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Beheerconsole (database `pgbouncer`), met een account dat is vermeld in `stats_users` van `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrieken: actieve en wachtende clients, actieve, idle, gebruikte, geteste en inloggende serververbindingen, langste wachttijd (`pgbouncer.pools.maxwait`) per database en gebruiker; query’s, transacties, ontvangen en verzonden bytes, gemiddelde query- en transactietijden per database; verbindingen en poolgrootte per database. Controles `pgbouncer.can_connect` en `pgbouncer.database` (waarschuwing voor een gepauzeerde of uitgeschakelde database).

## ProxySQL

Beheerinterface (poort 6032), met het account `admin-stats_credentials` (leest alleen de tabellen `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrieken: actieve transacties, client- en serververbindingen (open, aangemaakt, afgebroken), query’s en trage query’s, verwerkingstijd, buffergeheugen, querycache (hitratio), geweigerde toegangen; per MySQL-server achter ProxySQL (tags `hostgroup`, `backend`): gebruikte en vrije verbindingen, geslaagde en mislukte verbindingen, query’s, bytes, latentie. Eén controle `proxysql.backend.status` per server: ONLINE OK, OFFLINE_SOFT waarschuwing, SHUNNED en OFFLINE_HARD kritiek.

## ClickHouse

HTTP-interface (`http://127.0.0.1:8123`), tabellen `system.metrics`, `system.events` en `system.asynchronous_metrics`. Een account met alleen leesrechten volstaat (`readonly = 1`); zonder account de gebruiker `default`. De identiteit reist mee in de headers `X-ClickHouse-User` en `X-ClickHouse-Key`, nooit in de URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrieken: lopende, getelde en mislukte query’s (SELECT en INSERT apart), gemiddelde duur, ingevoegde en gelezen rijen en bytes, vertraagde en geweigerde inserts, merges en mutaties, verbindingen per protocol, bijgehouden en resident geheugen, parts per partitie (`clickhouse.part.max_per_partition`), read-only replica’s, vertraging en wachtrij van replica’s, aantal databases, tabellen en parts, uptime.

## CouchDB

Node-REST-API (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 beperkt deze pagina’s tot een serverbeheerder: de probe wacht op dat account.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrieken: HTTP-verzoeken (inclusief bulkverzoeken en view-uitlezingen), antwoorden per statusklasse, antwoordtijd (gemiddelde, p95, p99, max), lees- en schrijfacties van documenten, open databases en bestanden, lopende, wachtende en gecrashte replicaties (`couchdb.couch_replicator.jobs.crashed`), actieve taken per type, Erlang-geheugen en run queue.

## Couchbase

Cluster-REST-API (poort 8091), met een account “Read-Only Admin”:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrieken: RAM en schijf van het cluster (totalen, gebruikt, quota), actieve nodes, balans; per node: CPU, geheugen, bewerkingen, items; per bucket: bewerkingen per seconde, items, geheugen, schijf, gebruikt RAM-quotum (`couchbase.by_bucket.quota_percent_used`). Eén controle `couchbase.node.health` per node: kritiek buiten het cluster of niet gezond, waarschuwing tijdens het opwarmen.

## Monitorsjablonen

De families **Databases**, **Berichtenwachtrijen** en **Zoeken** van de catalogus: onbereikbaar, replicatie gestopt of vertraagd, verbindingen bijna verzadigd, Redis-geheugen bijna vol, Redis-persistentie mislukt, groeiende RabbitMQ-wachtrij, RabbitMQ-nodealarm, gedegradeerd OpenSearch-cluster, verzadigde JVM-heap, schijf op de watermark, geweigerde schrijfacties; wachtende PgBouncer-clients en te lange wachttijd, MySQL-server buitengesloten door ProxySQL, te veel ClickHouse-parts, ClickHouse-replica alleen-lezen, mislukkende CouchDB-replicatie, Couchbase-node uitgevallen, Couchbase-bucket bijna vol.
