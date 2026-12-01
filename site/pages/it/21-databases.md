---
id: databases
path: /it/docs/databases/
title: Database, cache, code e motori di ricerca
nav: Database
section: Integrazioni
order: 21
updated: 2026-11-20
description: PostgreSQL e le sue query più costose (DBM), MySQL e MariaDB, Redis e Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch ed Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: impostazioni, permessi e metriche.
lead: Ogni integrazione legge il software con un account di monitoraggio in sola lettura, o tramite il socket locale quando possibile.
---
## PostgreSQL

Attiva per impostazione predefinita se esiste il socket `/var/run/postgresql/.s.PGSQL.5432`. L’agente si connette tramite quel socket come utente di sistema `postgres` (autenticazione `peer`, nessuna password), in una sessione in sola lettura.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metriche: connessioni e loro quota rispetto al massimo, transazioni confermate e annullate, righe lette e scritte, dimensioni dei database, cache hit ratio, lock, query in attesa, query più lunga, sessioni idle in transaction, background writer, ruolo primario o replica, ritardo di replica (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Le query più costose (DBM)

Se l’estensione `pg_stat_statements` esiste nel database `postgres`, l’agente invia ogni 5 minuti le 50 query più costose (tempo totale), con il testo normalizzato restituito da PostgreSQL. La pagina **Database** le classifica per tempo totale, chiamate o tempo medio, con il cache hit ratio e l’andamento di ogni query.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

L’agente ricontrolla l’estensione una volta all’ora: dopo averla creata, riavvia `hypha-agent` per vederla subito.

## MySQL e MariaDB

Senza impostazioni, l’agente si connette come `root` tramite il socket locale `/run/mysqld/mysqld.sock` (autenticazione via socket dei pacchetti Debian e Ubuntu). Altrimenti, un account di monitoraggio:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metriche: connessioni (correnti, massime, quota usata, rifiutate, interrotte), query e query lente, comandi per tipo, thread in esecuzione, tabelle temporanee su disco, buffer pool InnoDB, attese di lock di riga, dimensioni dei database, ritardo e stato della replica (`mysql.replication`).

## Redis e Valkey

Il comando `INFO`, su `127.0.0.1:6379` per impostazione predefinita, oppure un socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metriche: client connessi e bloccati, memoria usata, limite, frammentazione, cache hit rate, chiavi, chiavi scadute ed eliminate (evicted), comandi, throughput di rete, replica e repliche, persistenza su disco (`redis.persistence`).

## Memcached

Il comando `stats` su `127.0.0.1:11211`: byte e limite, get hit rate, eviction, connessioni e connessioni rifiutate, elementi, thread.

## MongoDB

Un URI di connessione, `mongodb://127.0.0.1:27017` per impostazione predefinita. Con l’autenticazione attiva, un account con il ruolo `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metriche: connessioni correnti e disponibili, operazioni, code di lettura e scrittura, cache WiredTiger, memoria residente, dimensioni dei database, stato e ritardo del replica set.

## RabbitMQ

L’API di gestione (`http://127.0.0.1:15672`), con un account che ha il tag `monitoring` (senza account: `guest`, che RabbitMQ accetta solo dalla macchina stessa).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metriche: connessioni, canali, consumer, code, messaggi ready e unacknowledged, tassi di publish, deliver e ack, allarmi del nodo (memoria, disco, descrittori) tramite il controllo `rabbitmq.node`, messaggi per coda.

## OpenSearch ed Elasticsearch

L’API REST del nodo locale: l’agente trova l’indirizzo su cui è in ascolto la porta 9200, oppure usa `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metriche: salute del cluster (`opensearch.cluster_health`), nodi, shard attivi, in inizializzazione e non assegnati, task in sospeso, heap JVM e garbage collection, uso del disco, documenti, indicizzazione e ricerca (tasso, latenza), scritture e ricerche rifiutate, circuit breaker scattati.

## SQL Server

Su Windows, tramite i contatori delle prestazioni, quando SQL Server è presente: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Console di amministrazione (database `pgbouncer`), con un account elencato in `stats_users` di `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metriche: client attivi e in attesa, connessioni server attive, idle, usate, in test e in login, attesa più lunga (`pgbouncer.pools.maxwait`) per database e utente; query, transazioni, byte ricevuti e inviati, tempi medi di query e transazione per database; connessioni e dimensione del pool per database. Controlli `pgbouncer.can_connect` e `pgbouncer.database` (avvertimento per un database in pausa o disabilitato).

## ProxySQL

Interfaccia di amministrazione (porta 6032), con l’account `admin-stats_credentials` (legge solo le tabelle `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metriche: transazioni attive, connessioni client e server (aperte, create, interrotte), query e query lente, tempo di elaborazione, memoria dei buffer, query cache (hit rate), accessi negati; per ogni server MySQL dietro ProxySQL (tag `hostgroup`, `backend`): connessioni usate e libere, connessioni riuscite e fallite, query, byte, latenza. Un controllo `proxysql.backend.status` per server: ONLINE OK, OFFLINE_SOFT avvertimento, SHUNNED e OFFLINE_HARD critico.

## ClickHouse

Interfaccia HTTP (`http://127.0.0.1:8123`), tabelle `system.metrics`, `system.events` e `system.asynchronous_metrics`. Basta un account in sola lettura (`readonly = 1`); senza account, l’utente `default`. L’identità viaggia negli header `X-ClickHouse-User` e `X-ClickHouse-Key`, mai nell’URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metriche: query in esecuzione, contate e fallite (SELECT e INSERT separate), durata media, righe e byte inseriti e letti, insert ritardati e rifiutati, merge e mutazioni, connessioni per protocollo, memoria tracciata e residente, parti per partizione (`clickhouse.part.max_per_partition`), repliche in sola lettura, ritardo e coda delle repliche, numero di database, tabelle e parti, uptime.

## CouchDB

API REST del nodo (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 limita queste pagine a un amministratore del server: la sonda attende quell’account.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metriche: richieste HTTP (comprese le richieste bulk e le letture di view), risposte per classe di stato, tempo di risposta (media, p95, p99, max), letture e scritture di documenti, database e file aperti, repliche in corso, in attesa e andate in crash (`couchdb.couch_replicator.jobs.crashed`), task attivi per tipo, memoria Erlang e run queue.

## Couchbase

API REST del cluster (porta 8091), con un account «Read-Only Admin»:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metriche: RAM e disco del cluster (totali, usati, quote), nodi attivi, bilanciamento; per nodo: CPU, memoria, operazioni, elementi; per bucket: operazioni al secondo, elementi, memoria, disco, quota RAM usata (`couchbase.by_bucket.quota_percent_used`). Un controllo `couchbase.node.health` per nodo: critico se fuori dal cluster o non in salute, avvertimento durante il warm-up.

## Modelli di monitor

Le famiglie **Database**, **Code di messaggi** e **Ricerca** del catalogo: irraggiungibile, replica ferma o in ritardo, connessioni quasi sature, memoria Redis quasi piena, persistenza Redis in errore, coda RabbitMQ in crescita, allarme del nodo RabbitMQ, cluster OpenSearch degradato, heap JVM saturo, disco al watermark, scritture rifiutate; client PgBouncer in attesa e attesa troppo lunga, server MySQL escluso da ProxySQL (shunned), troppe parti ClickHouse, replica ClickHouse in sola lettura, replica CouchDB in errore, nodo Couchbase fuori servizio, bucket Couchbase quasi pieno.
