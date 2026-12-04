---
id: databases
path: /nb/docs/databases/
title: Databaser, cacher, køer og søkemotorer
nav: Databaser
section: Integrasjoner
order: 21
updated: 2026-11-20
description: PostgreSQL og de dyreste spørringene (DBM), MySQL og MariaDB, Redis og Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch og Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: innstillinger, tillatelser og metrikker.
lead: Hver integrasjon leser programvaren med en skrivebeskyttet overvåkingskonto, eller via den lokale socketen når det er mulig.
---
## PostgreSQL

På som standard hvis socketen `/var/run/postgresql/.s.PGSQL.5432` finnes. Agenten kobler til via den socketen som systembrukeren `postgres` (`peer`-autentisering, uten passord), i en skrivebeskyttet økt.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrikker: tilkoblinger og andelen av maksimum, bekreftede og tilbakerullede transaksjoner, rader lest og skrevet, databasestørrelser, treffrate i cachen, låser, ventende spørringer, lengste spørring, økter som er inaktive i en transaksjon, background writer, rollen som primær eller replika, replikeringsforsinkelse (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### De dyreste spørringene (DBM)

Hvis utvidelsen `pg_stat_statements` finnes i databasen `postgres`, sender agenten de 50 dyreste spørringene (total tid) hvert 5. minutt, med den normaliserte teksten PostgreSQL returnerer. Siden **Databaser** rangerer dem etter total tid, antall kall eller gjennomsnittlig tid, med treffraten i cachen og trenden for hver spørring.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agenten sjekker etter utvidelsen på nytt én gang i timen: etter at du har opprettet den, start `hypha-agent` på nytt for å se den med en gang.

## MySQL og MariaDB

Uten innstillinger kobler agenten til som `root` via den lokale socketen `/run/mysqld/mysqld.sock` (socket-autentisering i Debian- og Ubuntu-pakkene). Ellers en overvåkingskonto:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrikker: tilkoblinger (nåværende, maksimum, andel brukt, avslåtte, avbrutte), spørringer og trege spørringer, kommandoer etter type, kjørende tråder, midlertidige tabeller på disk, InnoDB buffer pool, ventetid på radlåser, databasestørrelser, replikeringsforsinkelse og tilstand (`mysql.replication`).

## Redis og Valkey

Kommandoen `INFO`, på `127.0.0.1:6379` som standard, eller en Unix-socket.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrikker: tilkoblede og blokkerte klienter, brukt minne, grense, fragmentering, treffrate i cachen, nøkler, utløpte og fjernede nøkler, kommandoer, nettverksgjennomstrømning, replikering og replikaer, lagring til disk (`redis.persistence`).

## Memcached

Kommandoen `stats` på `127.0.0.1:11211`: byte og grense, treffrate for get, fjerninger, tilkoblinger og avslåtte tilkoblinger, elementer, tråder.

## MongoDB

En tilkoblings-URI, `mongodb://127.0.0.1:27017` som standard. Med autentisering på kreves en konto med rollen `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrikker: nåværende og tilgjengelige tilkoblinger, operasjoner, lese- og skrivekøer, WiredTiger-cache, resident minne, databasestørrelser, tilstand og forsinkelse for replikasettet.

## RabbitMQ

Administrasjons-API-et (`http://127.0.0.1:15672`), med en konto som har taggen `monitoring` (uten konto: `guest`, som RabbitMQ bare godtar fra selve maskinen).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrikker: tilkoblinger, kanaler, forbrukere, køer, klare og ubekreftede meldinger, rater for publisering, levering og ack, nodealarmer (minne, disk, deskriptorer) via kontrollen `rabbitmq.node`, meldinger per kø.

## OpenSearch og Elasticsearch

REST-API-et til den lokale noden: agenten finner adressen port 9200 lytter på, eller bruker `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrikker: klyngehelse (`opensearch.cluster_health`), noder, aktive, initialiserende og ikke-tildelte shards, ventende oppgaver, JVM-heap og søppelrydding, diskbruk, dokumenter, indeksering og søk (rate, ventetid), avviste skrivinger og søk, utløste sikringer (circuit breakers).

## SQL Server

På Windows, via ytelsestellere, når SQL Server er til stede: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Administrasjonskonsoll (databasen `pgbouncer`), med en konto oppført i `stats_users` i `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrikker: aktive og ventende klienter, aktive, inaktive, brukte, testede og påloggende servertilkoblinger, lengste ventetid (`pgbouncer.pools.maxwait`) per database og bruker; spørringer, transaksjoner, byte mottatt og sendt, gjennomsnittlig spørrings- og transaksjonstid per database; tilkoblinger og bassengstørrelse per database. Kontrollene `pgbouncer.can_connect` og `pgbouncer.database` (advarsel for en pauset eller deaktivert database).

## ProxySQL

Administrasjonsgrensesnitt (port 6032), med kontoen `admin-stats_credentials` (leser bare tabellene `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrikker: aktive transaksjoner, klient- og servertilkoblinger (åpne, opprettede, avbrutte), spørringer og trege spørringer, behandlingstid, bufferminne, spørringscache (treffrate), nektede tilganger; per MySQL-server bak ProxySQL (taggene `hostgroup`, `backend`): brukte og ledige tilkoblinger, vellykkede og mislykkede tilkoblinger, spørringer, byte, ventetid. Én kontroll `proxysql.backend.status` per server: ONLINE OK, OFFLINE_SOFT advarsel, SHUNNED og OFFLINE_HARD kritisk.

## ClickHouse

HTTP-grensesnitt (`http://127.0.0.1:8123`), tabellene `system.metrics`, `system.events` og `system.asynchronous_metrics`. En skrivebeskyttet konto er nok (`readonly = 1`); uten konto brukes brukeren `default`. Identiteten sendes i hodene `X-ClickHouse-User` og `X-ClickHouse-Key`, aldri i URL-en.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrikker: kjørende, telte og mislykkede spørringer (SELECT og INSERT hver for seg), gjennomsnittlig varighet, rader og byte satt inn og lest, forsinkede og avviste innsettinger, sammenslåinger og mutasjoner, tilkoblinger per protokoll, sporet og resident minne, deler per partisjon (`clickhouse.part.max_per_partition`), skrivebeskyttede replikaer, replikaforsinkelse og -kø, antall databaser, tabeller og deler, oppetid.

## CouchDB

REST-API-et til noden (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 begrenser disse sidene til en serveradministrator: proben venter på den kontoen.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrikker: HTTP-forespørsler (inkludert bulk-forespørsler og visningslesinger), svar per statusklasse, responstid (gjennomsnitt, p95, p99, maks), dokumentlesinger og -skrivinger, åpne databaser og filer, kjørende, ventende og krasjede replikeringer (`couchdb.couch_replicator.jobs.crashed`), aktive oppgaver per type, Erlang-minne og kjørekø.

## Couchbase

Klyngens REST-API (port 8091), med en «Read-Only Admin»-konto:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrikker: klyngens RAM og disk (totaler, brukt, kvoter), aktive noder, balanse; per node: CPU, minne, operasjoner, elementer; per bucket: operasjoner per sekund, elementer, minne, disk, brukt RAM-kvote (`couchbase.by_bucket.quota_percent_used`). Én kontroll `couchbase.node.health` per node: kritisk hvis den er utenfor klyngen eller usunn, advarsel mens den varmer opp.

## Overvåkermaler

Familiene **Databaser**, **Meldingskøer** og **Søk** i katalogen: utilgjengelig, replikering stoppet eller forsinket, tilkoblinger nesten mettet, Redis-minne nesten fullt, Redis-lagring som feiler, voksende RabbitMQ-kø, RabbitMQ-nodealarm, degradert OpenSearch-klynge, mettet JVM-heap, disk ved vannstandsgrensen, avviste skrivinger; PgBouncer-klienter som venter og ventetid som er for lang, MySQL-server utestengt av ProxySQL, for mange ClickHouse-deler, skrivebeskyttet ClickHouse-replika, CouchDB-replikering som feiler, Couchbase-node nede, Couchbase-bucket nesten full.
