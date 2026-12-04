---
id: databases
path: /hr/docs/databases/
title: Baze podataka, predmemorije, redovi poruka i tražilice
nav: Baze podataka
section: Integracije
order: 21
updated: 2026-11-20
description: "PostgreSQL i njegovi najskuplji upiti (DBM), MySQL i MariaDB, Redis i Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch i Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: postavke, dozvole i metrike."
lead: Svaka integracija čita softver nadzornim računom samo za čitanje ili, kad je moguće, preko lokalnog socketa.
---
## PostgreSQL

Uključeno prema zadanim postavkama ako postoji socket `/var/run/postgresql/.s.PGSQL.5432`. Agent se preko tog socketa spaja kao sistemski korisnik `postgres` (autentifikacija `peer`, bez lozinke), u sesiji samo za čitanje.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrike: veze i njihov udio u maksimumu, potvrđene i poništene transakcije, pročitani i zapisani reci, veličine baza podataka, udio pogodaka predmemorije, zaključavanja, upiti koji čekaju, najdulji upit, sesije u stanju idle-in-transaction, background writer, uloga primary ili replica, kašnjenje replikacije (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Najskuplji upiti (DBM)

Ako proširenje `pg_stat_statements` postoji u bazi `postgres`, agent svakih 5 minuta šalje 50 najskupljih upita (ukupno vrijeme) s normaliziranim tekstom koji vraća PostgreSQL. Stranica **Baze podataka** razvrstava ih po ukupnom vremenu, broju poziva ili prosječnom vremenu, s udjelom pogodaka predmemorije i trendom svakog upita.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent postojanje proširenja ponovno provjerava jednom na sat: nakon njegova stvaranja restartirajte `hypha-agent` da ga odmah vidite.

## MySQL i MariaDB

Bez postavki agent se spaja kao `root` preko lokalnog socketa `/run/mysqld/mysqld.sock` (socket autentifikacija paketa Debian i Ubuntu). Inače, nadzorni račun:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrike: veze (trenutne, maksimalne, iskorišteni udio, odbijene, prekinute), upiti i spori upiti, naredbe po vrsti, dretve u radu, privremene tablice na disku, InnoDB buffer pool, čekanja na zaključavanje redaka, veličine baza podataka, kašnjenje i stanje replikacije (`mysql.replication`).

## Redis i Valkey

Naredba `INFO`, prema zadanim postavkama na `127.0.0.1:6379`, ili Unix socket.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrike: spojeni i blokirani klijenti, iskorištena memorija, ograničenje, fragmentacija, udio pogodaka predmemorije, ključevi, istekli i istisnuti ključevi, naredbe, propusnost mreže, replikacija i replike, trajnost na disku (`redis.persistence`).

## Memcached

Naredba `stats` na `127.0.0.1:11211`: bajtovi i ograničenje, udio pogodaka get, istiskivanja, veze i odbijene veze, stavke, dretve.

## MongoDB

URI veze, prema zadanim postavkama `mongodb://127.0.0.1:27017`. Kad je autentifikacija uključena, račun s ulogom `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrike: trenutne i dostupne veze, operacije, redovi čitanja i pisanja, WiredTiger predmemorija, rezidentna memorija, veličine baza podataka, stanje i kašnjenje replica seta.

## RabbitMQ

Upravljački API (`http://127.0.0.1:15672`), s računom s oznakom `monitoring` (bez računa: `guest`, kojeg RabbitMQ prihvaća samo s samog računala).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrike: veze, kanali, potrošači, redovi, spremne i nepotvrđene poruke, stope objave, isporuke i potvrde, alarmi čvora (memorija, disk, deskriptori) preko provjere `rabbitmq.node`, poruke po redu.

## OpenSearch i Elasticsearch

REST API lokalnog čvora: agent pronalazi adresu na kojoj sluša port 9200 ili koristi `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrike: zdravlje klastera (`opensearch.cluster_health`), čvorovi, aktivni, inicijalizirani i nedodijeljeni shardovi, zadaci na čekanju, JVM heap i garbage collection, korištenje diska, dokumenti, indeksiranje i pretraživanje (stopa, latencija), odbijena pisanja i pretraživanja, aktivirani circuit breakeri.

## SQL Server

Na Windowsu, preko brojača performansi, kad je SQL Server prisutan: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Admin konzola (baza `pgbouncer`), s računom navedenim u `stats_users` datoteke `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrike: aktivni i klijenti na čekanju, aktivne, neaktivne, korištene, testirane i prijavljujuće veze poslužitelja, najdulje čekanje (`pgbouncer.pools.maxwait`) po bazi podataka i korisniku; upiti, transakcije, primljeni i poslani bajtovi, prosječna vremena upita i transakcija po bazi podataka; veze i veličina pool-a po bazi podataka. Provjere `pgbouncer.can_connect` i `pgbouncer.database` (upozorenje za pauziranu ili onemogućenu bazu podataka).

## ProxySQL

Admin sučelje (port 6032), s računom `admin-stats_credentials` (čita samo tablice `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrike: aktivne transakcije, klijentske i poslužiteljske veze (otvorene, stvorene, prekinute), upiti i spori upiti, vrijeme obrade, memorija međuspremnika, predmemorija upita (udio pogodaka), odbijeni pristupi; po MySQL poslužitelju iza ProxySQL-a (oznake `hostgroup`, `backend`): korištene i slobodne veze, uspješne i neuspješne veze, upiti, bajtovi, latencija. Jedna provjera `proxysql.backend.status` po poslužitelju: ONLINE u redu, OFFLINE_SOFT upozorenje, SHUNNED i OFFLINE_HARD kritično.

## ClickHouse

HTTP sučelje (`http://127.0.0.1:8123`), tablice `system.metrics`, `system.events` i `system.asynchronous_metrics`. Dovoljan je račun samo za čitanje (`readonly = 1`); bez računa korisnik `default`. Identitet putuje u zaglavljima `X-ClickHouse-User` i `X-ClickHouse-Key`, nikad u URL-u.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrike: upiti u tijeku, prebrojani i neuspjeli (SELECT i INSERT zasebno), prosječno trajanje, umetnuti i pročitani reci i bajtovi, odgođena i odbijena umetanja, spajanja i mutacije, veze po protokolu, praćena i rezidentna memorija, dijelovi po particiji (`clickhouse.part.max_per_partition`), replike samo za čitanje, kašnjenje i red replike, broj baza podataka, tablica i dijelova, vrijeme rada.

## CouchDB

REST API čvora (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 te stranice ograničava na administratora poslužitelja: sonda čeka taj račun.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrike: HTTP zahtjevi (uključujući skupne zahtjeve i čitanja pogleda), odgovori po klasi statusa, vrijeme odgovora (prosjek, p95, p99, maksimum), čitanja i pisanja dokumenata, otvorene baze podataka i datoteke, replikacije u tijeku, na čekanju i srušene (`couchdb.couch_replicator.jobs.crashed`), aktivni zadaci po vrsti, Erlang memorija i red izvođenja.

## Couchbase

REST API klastera (port 8091), s računom „Read-Only Admin“:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrike: RAM i disk klastera (ukupno, iskorišteno, kvote), aktivni čvorovi, uravnoteženost; po čvoru: CPU, memorija, operacije, stavke; po bucketu: operacije u sekundi, stavke, memorija, disk, iskorištena RAM kvota (`couchbase.by_bucket.quota_percent_used`). Jedna provjera `couchbase.node.health` po čvoru: kritično ako je izvan klastera ili nezdrav, upozorenje tijekom zagrijavanja.

## Predlošci monitora

Obitelji **Baze podataka**, **Redovi poruka** i **Pretraživanje** kataloga: nedostupno, replikacija zaustavljena ili kasni, veze gotovo zasićene, Redis memorija gotovo puna, Redis trajnost ne uspijeva, rastući RabbitMQ red, alarm RabbitMQ čvora, degradirani OpenSearch klaster, zasićen JVM heap, disk na vodenoj granici, odbijena pisanja; PgBouncer klijenti na čekanju i predugo čekanje, MySQL poslužitelj koji ProxySQL isključuje, previše ClickHouse dijelova, ClickHouse replika samo za čitanje, neuspješna CouchDB replikacija, Couchbase čvor ne radi, Couchbase bucket gotovo pun.
