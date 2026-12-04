---
id: databases
path: /hu/docs/databases/
title: Adatbázisok, gyorsítótárak, üzenetsorok és keresőmotorok
nav: Adatbázisok
section: Integrációk
order: 21
updated: 2026-11-20
description: A PostgreSQL és a legdrágább lekérdezései (DBM), MySQL és MariaDB, Redis és Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch és Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: beállítások, jogosultságok és metrikák.
lead: Minden integráció csak olvasási jogú monitorozó fiókkal olvassa a szoftvert, vagy ha lehet, a helyi socketen keresztül.
---
## PostgreSQL

Alapértelmezés szerint be van kapcsolva, ha létezik a `/var/run/postgresql/.s.PGSQL.5432` socket. Az ügynök ezen a socketen keresztül, a `postgres` rendszerfelhasználóként kapcsolódik (`peer` hitelesítés, jelszó nélkül), csak olvasási munkamenetben.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrikák: kapcsolatok és a maximumhoz mért arányuk, véglegesített és visszagörgetett tranzakciók, olvasott és írt sorok, adatbázisméretek, gyorsítótár-találati arány, zárak, várakozó lekérdezések, a leghosszabb lekérdezés, tranzakcióban tétlen munkamenetek, háttérírő, elsődleges vagy replika szerep, replikációs késés (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### A legdrágább lekérdezések (DBM)

Ha a `pg_stat_statements` bővítmény létezik a `postgres` adatbázisban, az ügynök 5 percenként elküldi az 50 legdrágább lekérdezést (teljes idő szerint), a PostgreSQL által visszaadott normalizált szöveggel. Az **Adatbázisok** oldal teljes idő, hívásszám vagy átlagos idő szerint rangsorolja őket, a gyorsítótár-találati aránnyal és az egyes lekérdezések trendjével.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Az ügynök óránként újra ellenőrzi a bővítmény meglétét: létrehozása után indítsd újra a `hypha-agent` programot, hogy azonnal lásd.

## MySQL és MariaDB

Beállítások nélkül az ügynök `root` felhasználóként kapcsolódik a `/run/mysqld/mysqld.sock` helyi socketen keresztül (a Debian- és Ubuntu-csomagok socket-hitelesítése). Egyébként monitorozó fiókkal:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrikák: kapcsolatok (aktuális, maximum, felhasznált arány, elutasított, megszakított), lekérdezések és lassú lekérdezések, parancsok típusonként, futó szálak, lemezen lévő ideiglenes táblák, InnoDB-pufferkészlet, sorzárra várakozások, adatbázisméretek, replikációs késés és állapot (`mysql.replication`).

## Redis és Valkey

Az `INFO` parancs, alapértelmezés szerint a `127.0.0.1:6379` címen, vagy egy Unix socketen.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrikák: csatlakozott és blokkolt kliensek, használt memória, korlát, töredezettség, gyorsítótár-találati arány, kulcsok, lejárt és kiszorított kulcsok, parancsok, hálózati átbocsátás, replikáció és replikák, lemezre mentés (`redis.persistence`).

## Memcached

A `stats` parancs a `127.0.0.1:11211` címen: bájtok és korlát, get-találati arány, kiszorítások, kapcsolatok és elutasított kapcsolatok, elemek, szálak.

## MongoDB

Egy kapcsolati URI, alapértelmezés szerint `mongodb://127.0.0.1:27017`. Bekapcsolt hitelesítésnél egy `clusterMonitor` szerepű fiók:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrikák: aktuális és elérhető kapcsolatok, műveletek, olvasási és írási sorok, WiredTiger-gyorsítótár, rezidens memória, adatbázisméretek, replikahalmaz állapota és késése.

## RabbitMQ

A kezelési API (`http://127.0.0.1:15672`), egy `monitoring` címkéjű fiókkal (fiók nélkül: `guest`, amelyet a RabbitMQ csak magáról a gépről fogad el).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrikák: kapcsolatok, csatornák, fogyasztók, sorok, kézbesítésre váró és nyugtázatlan üzenetek, közzétételi, kézbesítési és nyugtázási ráta, csomópont-riasztások (memória, lemez, leírók) a `rabbitmq.node` ellenőrzésen keresztül, üzenetek soronként.

## OpenSearch és Elasticsearch

A helyi csomópont REST API-ja: az ügynök megkeresi azt a címet, amelyen a 9200-as port figyel, vagy az `url` értéket használja.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrikák: a fürt állapota (`opensearch.cluster_health`), csomópontok, aktív, inicializálódó és hozzá nem rendelt shardok, függő feladatok, JVM-heap és szemétgyűjtés, lemezhasználat, dokumentumok, indexelés és keresés (ráta, késleltetés), elutasított írások és keresések, kioldott megszakítók.

## SQL Server

Windowson, teljesítményszámlálókon keresztül, ha az SQL Server jelen van: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Admin konzol (`pgbouncer` adatbázis), a `pgbouncer.ini` `stats_users` listájában szereplő fiókkal:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrikák: aktív és várakozó kliensek, aktív, tétlen, használt, tesztelt és bejelentkező szerverkapcsolatok, a leghosszabb várakozás (`pgbouncer.pools.maxwait`) adatbázisonként és felhasználónként; lekérdezések, tranzakciók, fogadott és küldött bájtok, átlagos lekérdezési és tranzakciós idők adatbázisonként; kapcsolatok és poolméret adatbázisonként. Ellenőrzések: `pgbouncer.can_connect` és `pgbouncer.database` (figyelmeztetés felfüggesztett vagy letiltott adatbázisra).

## ProxySQL

Admin felület (6032-es port), az `admin-stats_credentials` fiókkal (csak a `stats` táblákat olvassa):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrikák: aktív tranzakciók, kliens- és szerverkapcsolatok (nyitott, létrehozott, megszakított), lekérdezések és lassú lekérdezések, feldolgozási idő, pufferemlékezet, lekérdezés-gyorsítótár (találati arány), megtagadott hozzáférések; a ProxySQL mögötti MySQL-szerverenként (`hostgroup`, `backend` címke): használt és szabad kapcsolatok, sikeres és sikertelen kapcsolatok, lekérdezések, bájtok, késleltetés. Szerverenként egy `proxysql.backend.status` ellenőrzés: ONLINE OK, OFFLINE_SOFT figyelmeztetés, SHUNNED és OFFLINE_HARD kritikus.

## ClickHouse

HTTP-felület (`http://127.0.0.1:8123`), a `system.metrics`, `system.events` és `system.asynchronous_metrics` táblák. Elég egy csak olvasási jogú fiók (`readonly = 1`); fiók nélkül a `default` felhasználó. Az azonosító az `X-ClickHouse-User` és az `X-ClickHouse-Key` fejlécben utazik, soha nem az URL-ben.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrikák: futó, számolt és sikertelen lekérdezések (a SELECT és az INSERT külön), átlagos időtartam, beszúrt és olvasott sorok és bájtok, késleltetett és elutasított beszúrások, összefésülések és mutációk, kapcsolatok protokollonként, követett és rezidens memória, partíciónkénti partok (`clickhouse.part.max_per_partition`), csak olvasható replikák, replikakésés és -sor, adatbázisok, táblák és partok száma, üzemidő.

## CouchDB

Csomópont-REST API (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). A CouchDB 3 ezeket az oldalakat a szerver rendszergazdájára korlátozza: a szonda erre a fiókra vár.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrikák: HTTP-kérések (a tömeges kérésekkel és a nézetolvasásokkal együtt), válaszok állapotosztályonként, válaszidő (átlag, p95, p99, maximum), dokumentumolvasások és -írások, nyitott adatbázisok és fájlok, futó, függő és összeomlott replikációk (`couchdb.couch_replicator.jobs.crashed`), aktív feladatok típusonként, Erlang-memória és futási sor.

## Couchbase

Fürt-REST API (8091-es port), „Read-Only Admin” fiókkal:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrikák: a fürt RAM-ja és lemeze (összes, használt, kvóták), aktív csomópontok, egyensúly; csomópontonként: CPU, memória, műveletek, elemek; bucketenként: műveletek másodpercenként, elemek, memória, lemez, felhasznált RAM-kvóta (`couchbase.by_bucket.quota_percent_used`). Csomópontonként egy `couchbase.node.health` ellenőrzés: kritikus, ha a csomópont kilépett a fürtből vagy nem egészséges, figyelmeztetés bemelegítés közben.

## Monitorsablonok

A katalógus **Adatbázisok**, **Üzenetsorok** és **Keresés** családja: elérhetetlen, leállt vagy késő replikáció, majdnem telített kapcsolatok, majdnem megtelt Redis-memória, hibázó Redis-mentés, növekvő RabbitMQ-sor, RabbitMQ-csomópont riasztása, leromlott OpenSearch-fürt, telített JVM-heap, lemez a watermarknál, elutasított írások; várakozó PgBouncer-kliensek és túl hosszú várakozás, a ProxySQL által kizárt MySQL-szerver, túl sok ClickHouse-part, csak olvasható ClickHouse-replika, hibázó CouchDB-replikáció, kiesett Couchbase-csomópont, majdnem megtelt Couchbase-bucket.
