---
id: databases
path: /ro/docs/databases/
title: Baze de date, cache-uri, cozi de mesaje și motoare de căutare
nav: Baze de date
section: Integrări
order: 21
updated: 2026-11-20
description: PostgreSQL și cele mai costisitoare interogări ale lui (DBM), MySQL și MariaDB, Redis și Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch și Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: setări, permisiuni și metrici.
lead: Fiecare integrare citește software-ul cu un cont de monitorizare doar în citire sau, când se poate, prin socketul local.
---
## PostgreSQL

Activă implicit dacă există socketul `/var/run/postgresql/.s.PGSQL.5432`. Agentul se conectează prin acest socket ca utilizator de sistem `postgres` (autentificare `peer`, fără parolă), într-o sesiune doar în citire.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrici: conexiuni și ponderea lor din maxim, tranzacții confirmate și anulate, rânduri citite și scrise, dimensiunile bazelor de date, rata de nimerire a cache-ului, blocări, interogări în așteptare, cea mai lungă interogare, sesiuni inactive în tranzacție, background writer, rol primar sau replică, întârziere de replicare (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Cele mai costisitoare interogări (DBM)

Dacă extensia `pg_stat_statements` există în baza de date `postgres`, agentul trimite la fiecare 5 minute cele mai costisitoare 50 de interogări (după timpul total), cu textul normalizat returnat de PostgreSQL. Pagina **Baze de date** le ordonează după timp total, număr de apeluri sau timp mediu, cu rata de nimerire a cache-ului și tendința fiecărei interogări.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agentul verifică din nou existența extensiei o dată pe oră: după ce o creezi, repornește `hypha-agent` ca să o vezi imediat.

## MySQL și MariaDB

Fără setări, agentul se conectează ca `root` prin socketul local `/run/mysqld/mysqld.sock` (autentificarea prin socket a pachetelor Debian și Ubuntu). Altfel, cu un cont de monitorizare:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrici: conexiuni (curente, maxim, pondere folosită, refuzate, întrerupte), interogări și interogări lente, comenzi pe tip, fire în execuție, tabele temporare pe disc, buffer pool InnoDB, așteptări de blocări pe rânduri, dimensiunile bazelor de date, întârziere și stare de replicare (`mysql.replication`).

## Redis și Valkey

Comanda `INFO`, implicit pe `127.0.0.1:6379`, sau un socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrici: clienți conectați și blocați, memorie folosită, limită, fragmentare, rata de nimerire a cache-ului, chei, chei expirate și evacuate, comenzi, debit de rețea, replicare și replici, persistență pe disc (`redis.persistence`).

## Memcached

Comanda `stats` pe `127.0.0.1:11211`: octeți și limită, rata de nimerire la get, evacuări, conexiuni și conexiuni refuzate, elemente, fire.

## MongoDB

Un URI de conexiune, implicit `mongodb://127.0.0.1:27017`. Cu autentificarea activă, un cont cu rolul `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrici: conexiuni curente și disponibile, operații, cozi de citire și de scriere, cache WiredTiger, memorie rezidentă, dimensiunile bazelor de date, starea și întârzierea setului de replici.

## RabbitMQ

API-ul de administrare (`http://127.0.0.1:15672`), cu un cont care deține eticheta `monitoring` (fără cont: `guest`, pe care RabbitMQ îl acceptă doar de pe mașina însăși).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrici: conexiuni, canale, consumatori, cozi, mesaje gata de livrare și neconfirmate, rate de publicare, livrare și confirmare, alarme de nod (memorie, disc, descriptori) prin verificarea `rabbitmq.node`, mesaje pe coadă.

## OpenSearch și Elasticsearch

API-ul REST al nodului local: agentul găsește adresa pe care ascultă portul 9200 sau folosește `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrici: starea clusterului (`opensearch.cluster_health`), noduri, shard-uri active, în inițializare și neatribuite, sarcini în așteptare, heap JVM și garbage collection, utilizarea discului, documente, indexare și căutare (rată, latență), scrieri și căutări respinse, întrerupătoare de circuit declanșate.

## SQL Server

Pe Windows, prin contoare de performanță, când SQL Server este prezent: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Consola de administrare (baza de date `pgbouncer`), cu un cont listat în `stats_users` din `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrici: clienți activi și în așteptare, conexiuni de server active, inactive, folosite, testate și în curs de autentificare, cea mai lungă așteptare (`pgbouncer.pools.maxwait`) pe bază de date și pe utilizator; interogări, tranzacții, octeți primiți și trimiși, timpi medii de interogare și de tranzacție pe bază de date; conexiuni și dimensiunea pool-ului pe bază de date. Verificări `pgbouncer.can_connect` și `pgbouncer.database` (avertisment pentru o bază de date în pauză sau dezactivată).

## ProxySQL

Interfața de administrare (portul 6032), cu contul `admin-stats_credentials` (citește doar tabelele `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrici: tranzacții active, conexiuni client și server (deschise, create, întrerupte), interogări și interogări lente, timp de procesare, memorie tampon, cache de interogări (rată de nimerire), accesuri refuzate; pe server MySQL din spatele ProxySQL (etichetele `hostgroup`, `backend`): conexiuni folosite și libere, conexiuni reușite și eșuate, interogări, octeți, latență. O verificare `proxysql.backend.status` pe server: ONLINE OK, OFFLINE_SOFT avertisment, SHUNNED și OFFLINE_HARD critic.

## ClickHouse

Interfața HTTP (`http://127.0.0.1:8123`), tabelele `system.metrics`, `system.events` și `system.asynchronous_metrics`. Un cont doar în citire este suficient (`readonly = 1`); fără cont, utilizatorul `default`. Identitatea circulă în antetele `X-ClickHouse-User` și `X-ClickHouse-Key`, niciodată în URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrici: interogări în execuție, numărate și eșuate (SELECT și INSERT separat), durata medie, rânduri și octeți inserați și citiți, inserări întârziate și respinse, îmbinări și mutații, conexiuni pe protocol, memorie urmărită și rezidentă, părți pe partiție (`clickhouse.part.max_per_partition`), replici doar în citire, întârzierea și coada replicilor, numărul de baze de date, tabele și părți, timp de funcționare.

## CouchDB

API-ul REST al nodului (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 restrânge aceste pagini la un administrator al serverului: sonda așteaptă acest cont.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrici: cereri HTTP (inclusiv cereri în bloc și citiri de view-uri), răspunsuri pe clasă de stare, timp de răspuns (medie, p95, p99, maxim), citiri și scrieri de documente, baze de date și fișiere deschise, replicări în execuție, în așteptare și prăbușite (`couchdb.couch_replicator.jobs.crashed`), sarcini active pe tip, memorie Erlang și coada de execuție.

## Couchbase

API-ul REST al clusterului (portul 8091), cu un cont „Read-Only Admin”:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrici: RAM și disc ale clusterului (totaluri, folosite, cote), noduri active, echilibru; pe nod: CPU, memorie, operații, elemente; pe bucket: operații pe secundă, elemente, memorie, disc, cota de RAM folosită (`couchbase.by_bucket.quota_percent_used`). O verificare `couchbase.node.health` pe nod: critică dacă este în afara clusterului sau nesănătos, avertisment cât timp se încălzește.

## Șabloane de monitoare

Familiile **Baze de date**, **Cozi de mesaje** și **Căutare** din catalog: inaccesibil, replicare oprită sau în întârziere, conexiuni aproape saturate, memorie Redis aproape plină, persistență Redis eșuată, coadă RabbitMQ în creștere, alarmă de nod RabbitMQ, cluster OpenSearch degradat, heap JVM saturat, disc la watermark, scrieri respinse; clienți PgBouncer în așteptare și așteptare prea lungă, server MySQL exclus de ProxySQL, prea multe părți ClickHouse, replică ClickHouse doar în citire, replicare CouchDB eșuată, nod Couchbase căzut, bucket Couchbase aproape plin.
