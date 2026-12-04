---
id: databases
path: /cs/docs/databases/
title: Databáze, mezipaměti, fronty a vyhledávače
nav: Databáze
section: Integrace
order: 21
updated: 2026-11-20
description: "PostgreSQL a jeho nejnákladnější dotazy (DBM), MySQL a MariaDB, Redis a Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch a Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: nastavení, oprávnění a metriky."
lead: Každá integrace čte software pomocí monitorovacího účtu jen pro čtení nebo, je-li to možné, přes místní socket.
---
## PostgreSQL

Ve výchozím stavu zapnuto, pokud existuje socket `/var/run/postgresql/.s.PGSQL.5432`. Agent se přes tento socket připojí jako systémový uživatel `postgres` (ověření `peer`, bez hesla) v relaci jen pro čtení.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metriky: spojení a jejich podíl na maximu, potvrzené a vrácené transakce, přečtené a zapsané řádky, velikosti databází, poměr zásahů mezipaměti, zámky, čekající dotazy, nejdelší dotaz, relace nečinné v transakci, background writer, role primární nebo replika, zpoždění replikace (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Nejnákladnější dotazy (DBM)

Pokud v databázi `postgres` existuje rozšíření `pg_stat_statements`, agent každých 5 minut odešle 50 nejnákladnějších dotazů (podle celkové doby) s normalizovaným textem, který PostgreSQL vrací. Stránka **Databáze** je seřazuje podle celkové doby, počtu volání nebo průměrné doby, s poměrem zásahů mezipaměti a trendem každého dotazu.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent kontroluje existenci rozšíření znovu jednou za hodinu: po jeho vytvoření restartujte `hypha-agent`, abyste je viděli okamžitě.

## MySQL a MariaDB

Bez nastavení se agent připojí jako `root` přes místní socket `/run/mysqld/mysqld.sock` (ověření socketem balíčků Debianu a Ubuntu). Jinak použijte monitorovací účet:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metriky: spojení (aktuální, maximální, využitý podíl, odmítnutá, přerušená), dotazy a pomalé dotazy, příkazy podle typu, běžící vlákna, dočasné tabulky na disku, buffer pool InnoDB, čekání na zámky řádků, velikosti databází, zpoždění a stav replikace (`mysql.replication`).

## Redis a Valkey

Příkaz `INFO`, ve výchozím stavu na `127.0.0.1:6379`, nebo socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metriky: připojení a blokovaní klienti, použitá paměť, limit, fragmentace, podíl zásahů mezipaměti, klíče, expirované a vytlačené klíče, příkazy, síťová propustnost, replikace a repliky, ukládání na disk (`redis.persistence`).

## Memcached

Příkaz `stats` na `127.0.0.1:11211`: bajty a limit, podíl zásahů při čtení, vytlačování, spojení a odmítnutá spojení, položky, vlákna.

## MongoDB

URI připojení, ve výchozím stavu `mongodb://127.0.0.1:27017`. Při zapnutém ověřování účet s rolí `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metriky: aktuální a dostupná spojení, operace, fronty čtení a zápisu, mezipaměť WiredTiger, rezidentní paměť, velikosti databází, stav a zpoždění replica setu.

## RabbitMQ

Management API (`http://127.0.0.1:15672`) s účtem se štítkem `monitoring` (bez účtu: `guest`, kterého RabbitMQ přijímá jen z téhož počítače).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metriky: spojení, kanály, konzumenti, fronty, připravené a nepotvrzené zprávy, rychlosti publikování, doručování a potvrzování, alarmy uzlu (paměť, disk, deskriptory) přes kontrolu `rabbitmq.node`, zprávy podle fronty.

## OpenSearch a Elasticsearch

REST API místního uzlu: agent najde adresu, na níž naslouchá port 9200, nebo použije `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metriky: zdraví clusteru (`opensearch.cluster_health`), uzly, aktivní, inicializující se a nepřiřazené shardy, čekající úlohy, halda JVM a garbage collection, využití disku, dokumenty, indexování a vyhledávání (rychlost, latence), odmítnuté zápisy a vyhledávání, spuštěné jističe.

## SQL Server

Ve Windows přes čítače výkonu, je-li SQL Server přítomen: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Administrační konzole (databáze `pgbouncer`) s účtem uvedeným v `stats_users` v `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metriky: aktivní a čekající klienti, aktivní, nečinná, použitá, testovaná a přihlašující se serverová spojení, nejdelší čekání (`pgbouncer.pools.maxwait`) podle databáze a uživatele; dotazy, transakce, přijaté a odeslané bajty, průměrné doby dotazů a transakcí podle databáze; spojení a velikost poolu podle databáze. Kontroly `pgbouncer.can_connect` a `pgbouncer.database` (upozornění u pozastavené nebo vypnuté databáze).

## ProxySQL

Administrační rozhraní (port 6032) s účtem `admin-stats_credentials` (čte pouze tabulky `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metriky: aktivní transakce, spojení klientů a serverů (otevřená, vytvořená, přerušená), dotazy a pomalé dotazy, doba zpracování, paměť bufferů, mezipaměť dotazů (podíl zásahů), odepřené přístupy; pro každý server MySQL za ProxySQL (štítky `hostgroup`, `backend`): použitá a volná spojení, úspěšná a neúspěšná spojení, dotazy, bajty, latence. Jedna kontrola `proxysql.backend.status` na server: ONLINE OK, OFFLINE_SOFT upozornění, SHUNNED a OFFLINE_HARD kritické.

## ClickHouse

Rozhraní HTTP (`http://127.0.0.1:8123`), tabulky `system.metrics`, `system.events` a `system.asynchronous_metrics`. Stačí účet jen pro čtení (`readonly = 1`); bez účtu uživatel `default`. Identita se přenáší v hlavičkách `X-ClickHouse-User` a `X-ClickHouse-Key`, nikdy v URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metriky: běžící, započítané a neúspěšné dotazy (SELECT a INSERT zvlášť), průměrná doba trvání, vložené a přečtené řádky a bajty, zpožděné a odmítnuté vložení, merge a mutace, spojení podle protokolu, sledovaná a rezidentní paměť, části na oddíl (`clickhouse.part.max_per_partition`), repliky jen pro čtení, zpoždění a fronta replik, počet databází, tabulek a částí, doba běhu.

## CouchDB

REST API uzlu (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 omezuje tyto stránky na správce serveru: sonda čeká na tento účet.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metriky: požadavky HTTP (včetně hromadných požadavků a čtení pohledů), odpovědi podle třídy stavu, doba odezvy (průměr, p95, p99, maximum), čtení a zápisy dokumentů, otevřené databáze a soubory, běžící, čekající a zhroucené replikace (`couchdb.couch_replicator.jobs.crashed`), aktivní úlohy podle typu, paměť Erlangu a fronta běhu.

## Couchbase

REST API clusteru (port 8091) s účtem „Read-Only Admin“:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metriky: RAM a disk clusteru (celkem, použito, kvóty), aktivní uzly, vyvážení; pro každý uzel: CPU, paměť, operace, položky; pro každý bucket: operace za sekundu, položky, paměť, disk, využitá kvóta RAM (`couchbase.by_bucket.quota_percent_used`). Jedna kontrola `couchbase.node.health` na uzel: kritická mimo cluster nebo při nezdravém stavu, upozornění při zahřívání.

## Šablony monitorů

Rodiny **Databáze**, **Fronty zpráv** a **Vyhledávání** v katalogu: nedostupnost, zastavená nebo zpožděná replikace, téměř nasycená spojení, téměř plná paměť Redis, selhávající perzistence Redis, rostoucí fronta RabbitMQ, alarm uzlu RabbitMQ, zhoršený cluster OpenSearch, nasycená halda JVM, disk na hranici watermarku, odmítnuté zápisy; čekající klienti PgBouncer a příliš dlouhé čekání, server MySQL vyřazený ProxySQL, příliš mnoho částí ClickHouse, replika ClickHouse jen pro čtení, selhávající replikace CouchDB, uzel Couchbase nedostupný, bucket Couchbase téměř plný.
