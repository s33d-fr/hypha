---
id: databases
path: /de/docs/databases/
title: Datenbanken, Caches, Queues und Suchmaschinen
nav: Datenbanken
section: Integrationen
order: 21
updated: 2026-11-20
description: "PostgreSQL und seine teuersten Abfragen (DBM), MySQL und MariaDB, Redis und Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch und Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: Einstellungen, Berechtigungen und Metriken."
lead: Jede Integration liest die Software mit einem schreibgeschützten Monitoring-Konto aus, wenn möglich über den lokalen Socket.
---
## PostgreSQL

Standardmäßig an, wenn der Socket `/var/run/postgresql/.s.PGSQL.5432` existiert. Der Agent verbindet sich über diesen Socket als Systembenutzer `postgres` (Authentifizierung `peer`, kein Passwort) in einer schreibgeschützten Sitzung.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metriken: Verbindungen und ihr Anteil am Maximum, bestätigte und zurückgerollte Transaktionen, gelesene und geschriebene Zeilen, Datenbankgrößen, Cache-Trefferquote, Sperren, wartende Abfragen, längste Abfrage, Sitzungen im Zustand idle in transaction, Background Writer, Rolle Primary oder Replica, Replikationsverzug (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Teuerste Abfragen (DBM)

Existiert die Erweiterung `pg_stat_statements` in der Datenbank `postgres`, sendet der Agent alle 5 Minuten die 50 teuersten Abfragen (Gesamtzeit) mit dem normalisierten Text, den PostgreSQL liefert. Die Seite **Datenbanken** ordnet sie nach Gesamtzeit, Aufrufen oder mittlerer Zeit, mit der Cache-Trefferquote und dem Trend jeder Abfrage.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Der Agent prüft das Vorhandensein der Erweiterung einmal pro Stunde erneut: Starten Sie `hypha-agent` nach dem Anlegen neu, um sie sofort zu sehen.

## MySQL und MariaDB

Ohne Einstellungen verbindet sich der Agent als `root` über den lokalen Socket `/run/mysqld/mysqld.sock` (Socket-Authentifizierung der Debian- und Ubuntu-Pakete). Andernfalls verwenden Sie ein Monitoring-Konto:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metriken: Verbindungen (aktuell, Maximum, genutzter Anteil, abgelehnt, abgebrochen), Abfragen und langsame Abfragen, Befehle nach Typ, laufende Threads, temporäre Tabellen auf dem Datenträger, InnoDB-Buffer-Pool, Wartezeiten auf Zeilensperren, Datenbankgrößen, Replikationsverzug und -zustand (`mysql.replication`).

## Redis und Valkey

Der Befehl `INFO`, standardmäßig auf `127.0.0.1:6379`, oder ein Unix-Socket.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metriken: verbundene und blockierte Clients, belegter Speicher, Limit, Fragmentierung, Cache-Trefferquote, Schlüssel, abgelaufene und verdrängte Schlüssel, Befehle, Netzwerkdurchsatz, Replikation und Replikate, Persistenz auf dem Datenträger (`redis.persistence`).

## Memcached

Der Befehl `stats` auf `127.0.0.1:11211`: Bytes und Limit, get-Trefferquote, Verdrängungen, Verbindungen und abgelehnte Verbindungen, Items, Threads.

## MongoDB

Eine Verbindungs-URI, standardmäßig `mongodb://127.0.0.1:27017`. Bei aktivierter Authentifizierung ein Konto mit der Rolle `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metriken: aktuelle und verfügbare Verbindungen, Operationen, Lese- und Schreib-Queues, WiredTiger-Cache, resident belegter Speicher, Datenbankgrößen, Zustand und Verzug des Replica Sets.

## RabbitMQ

Die Management-API (`http://127.0.0.1:15672`) mit einem Konto, das den Tag `monitoring` besitzt (ohne Konto: `guest`, den RabbitMQ nur von der Maschine selbst akzeptiert).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metriken: Verbindungen, Kanäle, Consumer, Queues, bereite und unbestätigte Nachrichten, Raten für publish, deliver und ack, Node-Alarme (Speicher, Datenträger, Deskriptoren) über die Prüfung `rabbitmq.node`, Nachrichten pro Queue.

## OpenSearch und Elasticsearch

Die REST-API des lokalen Nodes: Der Agent findet die Adresse, auf der Port 9200 lauscht, oder verwendet `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metriken: Cluster-Gesundheit (`opensearch.cluster_health`), Nodes, aktive, initialisierende und nicht zugewiesene Shards, ausstehende Tasks, JVM-Heap und Garbage Collection, Datenträgerbelegung, Dokumente, Indexierung und Suche (Rate, Latenz), abgelehnte Schreib- und Suchvorgänge, ausgelöste Circuit Breaker.

## SQL Server

Unter Windows über Leistungsindikatoren, wenn SQL Server vorhanden ist: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Admin-Konsole (Datenbank `pgbouncer`) mit einem Konto, das in `stats_users` der Datei `pgbouncer.ini` aufgeführt ist:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metriken: aktive und wartende Clients, aktive, inaktive, genutzte, getestete und sich anmeldende Serververbindungen, längste Wartezeit (`pgbouncer.pools.maxwait`) pro Datenbank und Benutzer; Abfragen, Transaktionen, empfangene und gesendete Bytes, mittlere Abfrage- und Transaktionszeiten pro Datenbank; Verbindungen und Pool-Größe pro Datenbank. Prüfungen `pgbouncer.can_connect` und `pgbouncer.database` (Warnung bei einer pausierten oder deaktivierten Datenbank).

## ProxySQL

Admin-Schnittstelle (Port 6032) mit dem Konto `admin-stats_credentials` (liest nur die Tabellen `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metriken: aktive Transaktionen, Client- und Serververbindungen (offen, erstellt, abgebrochen), Abfragen und langsame Abfragen, Verarbeitungszeit, Pufferspeicher, Query-Cache (Trefferquote), verweigerte Zugriffe; pro MySQL-Server hinter ProxySQL (Tags `hostgroup`, `backend`): genutzte und freie Verbindungen, erfolgreiche und fehlgeschlagene Verbindungen, Abfragen, Bytes, Latenz. Eine Prüfung `proxysql.backend.status` pro Server: ONLINE OK, OFFLINE_SOFT Warnung, SHUNNED und OFFLINE_HARD kritisch.

## ClickHouse

HTTP-Schnittstelle (`http://127.0.0.1:8123`), Tabellen `system.metrics`, `system.events` und `system.asynchronous_metrics`. Ein schreibgeschütztes Konto genügt (`readonly = 1`); ohne Konto der Benutzer `default`. Die Identität reist in den Headern `X-ClickHouse-User` und `X-ClickHouse-Key`, nie in der URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metriken: laufende, gezählte und fehlgeschlagene Abfragen (SELECT und INSERT getrennt), mittlere Dauer, eingefügte und gelesene Zeilen und Bytes, verzögerte und abgelehnte Inserts, Merges und Mutationen, Verbindungen pro Protokoll, verfolgter und resident belegter Speicher, Parts pro Partition (`clickhouse.part.max_per_partition`), schreibgeschützte Replikate, Verzug und Queue der Replikate, Anzahl der Datenbanken, Tabellen und Parts, Betriebszeit.

## CouchDB

Node-REST-API (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 beschränkt diese Seiten auf einen Server-Administrator: Die Sonde erwartet dieses Konto.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metriken: HTTP-Anfragen (einschließlich Bulk-Anfragen und Lesezugriffen auf Views), Antworten pro Statusklasse, Antwortzeit (Mittel, p95, p99, Maximum), Lese- und Schreibzugriffe auf Dokumente, offene Datenbanken und Dateien, laufende, ausstehende und abgestürzte Replikationen (`couchdb.couch_replicator.jobs.crashed`), aktive Tasks pro Typ, Erlang-Speicher und Run Queue.

## Couchbase

Cluster-REST-API (Port 8091) mit einem Konto „Read-Only Admin“:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metriken: RAM und Datenträger des Clusters (Summen, belegt, Quoten), aktive Nodes, Balance; pro Node: CPU, Speicher, Operationen, Items; pro Bucket: Operationen pro Sekunde, Items, Speicher, Datenträger, genutzte RAM-Quote (`couchbase.by_bucket.quota_percent_used`). Eine Prüfung `couchbase.node.health` pro Node: kritisch, wenn außerhalb des Clusters oder fehlerhaft, Warnung während des Aufwärmens.

## Monitor-Vorlagen

Die Familien **Datenbanken**, **Message Queues** und **Suche** des Katalogs: nicht erreichbar, Replikation gestoppt oder verzögert, Verbindungen fast ausgelastet, Redis-Speicher fast voll, Redis-Persistenz schlägt fehl, wachsende RabbitMQ-Queue, RabbitMQ-Node-Alarm, beeinträchtigter OpenSearch-Cluster, ausgelasteter JVM-Heap, Datenträger am Watermark, abgelehnte Schreibvorgänge; wartende PgBouncer-Clients und zu lange Wartezeit, MySQL-Server von ProxySQL ausgeschlossen (shunned), zu viele ClickHouse-Parts, schreibgeschütztes ClickHouse-Replikat, fehlschlagende CouchDB-Replikation, Couchbase-Node ausgefallen, Couchbase-Bucket fast voll.
