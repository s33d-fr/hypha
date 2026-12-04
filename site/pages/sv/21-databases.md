---
id: databases
path: /sv/docs/databases/
title: Databaser, cacher, köer och sökmotorer
nav: Databaser
section: Integrationer
order: 21
updated: 2026-11-20
description: "PostgreSQL och dess dyraste frågor (DBM), MySQL och MariaDB, Redis och Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch och Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: inställningar, behörigheter och mätvärden."
lead: Varje integration läser av programvaran med ett skrivskyddat övervakningskonto, eller via den lokala socketen när det går.
---
## PostgreSQL

På som standard om socketen `/var/run/postgresql/.s.PGSQL.5432` finns. Agenten ansluter via den socketen som systemanvändaren `postgres` (autentisering `peer`, utan lösenord), i en skrivskyddad session.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Mätvärden: anslutningar och deras andel av maxvärdet, committade och återställda transaktioner, lästa och skrivna rader, databasstorlekar, cacheträffandel, lås, väntande frågor, längsta fråga, sessioner som är idle in transaction, background writer, roll som primär eller replika, replikeringsfördröjning (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Dyraste frågor (DBM)

Om tillägget `pg_stat_statements` finns i databasen `postgres` skickar agenten de 50 dyraste frågorna (total tid) var 5:e minut, med den normaliserade text som PostgreSQL returnerar. Sidan **Databaser** rangordnar dem efter total tid, antal anrop eller medeltid, med cacheträffandel och trenden för varje fråga.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agenten kontrollerar om tillägget finns en gång i timmen: efter att du har skapat det startar du om `hypha-agent` för att se det direkt.

## MySQL och MariaDB

Utan inställningar ansluter agenten som `root` via den lokala socketen `/run/mysqld/mysqld.sock` (socketautentisering i paketen för Debian och Ubuntu). Annars använder du ett övervakningskonto:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Mätvärden: anslutningar (aktuella, maximala, använd andel, nekade, avbrutna), frågor och långsamma frågor, kommandon per typ, körande trådar, temporära tabeller på disk, InnoDB-buffertpool, väntan på radlås, databasstorlekar, replikeringsfördröjning och replikeringstillstånd (`mysql.replication`).

## Redis och Valkey

Kommandot `INFO`, som standard på `127.0.0.1:6379`, eller en Unix-socket.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Mätvärden: anslutna och blockerade klienter, använt minne, gräns, fragmentering, cacheträffandel, nycklar, utgångna och bortrensade nycklar, kommandon, nätverksgenomströmning, replikering och repliker, persistens till disk (`redis.persistence`).

## Memcached

Kommandot `stats` på `127.0.0.1:11211`: byte och gräns, träffandel för get, bortrensningar, anslutningar och nekade anslutningar, objekt, trådar.

## MongoDB

En anslutnings-URI, som standard `mongodb://127.0.0.1:27017`. Med autentisering påslagen ett konto med rollen `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Mätvärden: aktuella och tillgängliga anslutningar, operationer, läs- och skrivköer, WiredTiger-cache, resident minne, databasstorlekar, tillstånd och fördröjning för replikuppsättningen.

## RabbitMQ

Hanterings-API:et (`http://127.0.0.1:15672`), med ett konto som har taggen `monitoring` (utan konto: `guest`, som RabbitMQ bara accepterar från själva maskinen).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Mätvärden: anslutningar, kanaler, konsumenter, köer, färdiga och obekräftade meddelanden, takt för publish, deliver och ack, nodlarm (minne, disk, deskriptorer) via kontrollen `rabbitmq.node`, meddelanden per kö.

## OpenSearch och Elasticsearch

REST-API:et för den lokala noden: agenten hittar adressen som port 9200 lyssnar på, eller använder `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Mätvärden: klustrets hälsa (`opensearch.cluster_health`), noder, aktiva, initierande och otilldelade shards, väntande uppgifter, JVM-heap och skräpinsamling, diskanvändning, dokument, indexering och sökning (takt, latens), nekade skrivningar och sökningar, utlösta circuit breakers.

## SQL Server

På Windows, via prestandaräknare, när SQL Server finns: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Administrationskonsol (databasen `pgbouncer`), med ett konto som är listat i `stats_users` i `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Mätvärden: aktiva och väntande klienter, aktiva, lediga, använda, testade och inloggande serveranslutningar, längsta väntetid (`pgbouncer.pools.maxwait`) per databas och användare; frågor, transaktioner, mottagna och skickade byte, genomsnittliga fråge- och transaktionstider per databas; anslutningar och poolstorlek per databas. Kontrollerna `pgbouncer.can_connect` och `pgbouncer.database` (varning för en pausad eller avstängd databas).

## ProxySQL

Administrationsgränssnitt (port 6032), med kontot `admin-stats_credentials` (läser bara tabellerna `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Mätvärden: aktiva transaktioner, klient- och serveranslutningar (öppna, skapade, avbrutna), frågor och långsamma frågor, bearbetningstid, buffertminne, frågecache (träffandel), nekade åtkomster; per MySQL-server bakom ProxySQL (taggarna `hostgroup`, `backend`): använda och lediga anslutningar, lyckade och misslyckade anslutningar, frågor, byte, latens. En kontroll `proxysql.backend.status` per server: ONLINE OK, OFFLINE_SOFT varning, SHUNNED och OFFLINE_HARD kritisk.

## ClickHouse

HTTP-gränssnitt (`http://127.0.0.1:8123`), tabellerna `system.metrics`, `system.events` och `system.asynchronous_metrics`. Ett skrivskyddat konto räcker (`readonly = 1`); utan konto används användaren `default`. Identiteten färdas i rubrikerna `X-ClickHouse-User` och `X-ClickHouse-Key`, aldrig i URL:en.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Mätvärden: körande, räknade och misslyckade frågor (SELECT och INSERT för sig), genomsnittlig varaktighet, infogade och lästa rader och byte, fördröjda och nekade infogningar, sammanslagningar och mutationer, anslutningar per protokoll, spårat och resident minne, delar per partition (`clickhouse.part.max_per_partition`), skrivskyddade repliker, replikfördröjning och replikkö, antal databaser, tabeller och delar, drifttid.

## CouchDB

REST-API för noden (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 begränsar de här sidorna till en serveradministratör: sonden väntar på det kontot.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Mätvärden: HTTP-förfrågningar (inklusive bulkförfrågningar och läsningar av vyer), svar per statusklass, svarstid (medel, p95, p99, max), läsningar och skrivningar av dokument, öppna databaser och filer, körande, väntande och havererade replikeringar (`couchdb.couch_replicator.jobs.crashed`), aktiva uppgifter per typ, Erlang-minne och run queue.

## Couchbase

REST-API för klustret (port 8091), med ett konto av typen ”Read-Only Admin”:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Mätvärden: klustrets RAM och disk (totalt, använt, kvoter), aktiva noder, balans; per nod: CPU, minne, operationer, objekt; per bucket: operationer per sekund, objekt, minne, disk, använd RAM-kvot (`couchbase.by_bucket.quota_percent_used`). En kontroll `couchbase.node.health` per nod: kritisk utanför klustret eller ohälsosam, varning under uppvärmning.

## Övervakarmallar

Familjerna **Databaser**, **Meddelandeköer** och **Sökning** i katalogen: onåbar, replikering stoppad eller försenad, anslutningar nästan mättade, Redis-minnet nästan fullt, Redis-persistens misslyckas, växande RabbitMQ-kö, RabbitMQ-nodlarm, försämrat OpenSearch-kluster, mättad JVM-heap, disk vid watermark, nekade skrivningar; väntande PgBouncer-klienter och för lång väntetid, MySQL-server bortstängd av ProxySQL, för många ClickHouse-delar, skrivskyddad ClickHouse-replika, misslyckad CouchDB-replikering, Couchbase-nod nere, Couchbase-bucket nästan full.
