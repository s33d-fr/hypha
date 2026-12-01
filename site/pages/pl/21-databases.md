---
id: databases
path: /pl/docs/databases/
title: Bazy danych, pamięci podręczne, kolejki i wyszukiwarki
nav: Bazy danych
section: Integracje
order: 21
updated: 2026-11-20
description: "PostgreSQL i jego najdroższe zapytania (DBM), MySQL i MariaDB, Redis i Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch i Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: ustawienia, uprawnienia i metryki."
lead: Każda integracja czyta oprogramowanie kontem monitorującym tylko do odczytu lub, gdy to możliwe, przez gniazdo lokalne.
---
## PostgreSQL

Domyślnie włączona, jeśli istnieje gniazdo `/var/run/postgresql/.s.PGSQL.5432`. Agent łączy się przez to gniazdo jako użytkownik systemowy `postgres` (uwierzytelnianie `peer`, bez hasła), w sesji tylko do odczytu.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metryki: połączenia i ich udział w maksimum, transakcje zatwierdzone i wycofane, wiersze odczytane i zapisane, rozmiary baz, współczynnik trafień w pamięci podręcznej, blokady, zapytania oczekujące, najdłuższe zapytanie, sesje idle-in-transaction, background writer, rola primary lub replika, opóźnienie replikacji (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Najdroższe zapytania (DBM)

Jeśli rozszerzenie `pg_stat_statements` istnieje w bazie `postgres`, agent wysyła co 5 minut 50 najdroższych zapytań (według łącznego czasu), z znormalizowanym tekstem, który zwraca PostgreSQL. Strona **Bazy danych** szereguje je według łącznego czasu, liczby wywołań lub średniego czasu, ze współczynnikiem trafień w pamięci podręcznej i trendem każdego zapytania.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent sprawdza obecność rozszerzenia ponownie raz na godzinę: po jego utworzeniu zrestartuj `hypha-agent`, aby zobaczyć je od razu.

## MySQL i MariaDB

Bez ustawień agent łączy się jako `root` przez lokalne gniazdo `/run/mysqld/mysqld.sock` (uwierzytelnianie gniazdem w pakietach Debiana i Ubuntu). W przeciwnym razie użyj konta monitorującego:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metryki: połączenia (bieżące, maksymalne, wykorzystany udział, odrzucone, przerwane), zapytania i zapytania wolne, polecenia według typu, działające wątki, tabele tymczasowe na dysku, pula buforów InnoDB, oczekiwania na blokady wierszy, rozmiary baz, opóźnienie i stan replikacji (`mysql.replication`).

## Redis i Valkey

Polecenie `INFO`, domyślnie na `127.0.0.1:6379`, lub gniazdo Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metryki: klienci połączeni i zablokowani, zajęta pamięć, limit, fragmentacja, współczynnik trafień w pamięci podręcznej, klucze, klucze wygasłe i wyeksmitowane, polecenia, przepustowość sieci, replikacja i repliki, trwałość na dysku (`redis.persistence`).

## Memcached

Polecenie `stats` na `127.0.0.1:11211`: bajty i limit, współczynnik trafień get, eksmisje, połączenia i połączenia odrzucone, elementy, wątki.

## MongoDB

URI połączenia, domyślnie `mongodb://127.0.0.1:27017`. Przy włączonym uwierzytelnianiu użyj konta z rolą `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metryki: połączenia bieżące i dostępne, operacje, kolejki odczytu i zapisu, pamięć podręczna WiredTiger, pamięć rezydentna, rozmiary baz, stan i opóźnienie zestawu replik.

## RabbitMQ

API zarządzania (`http://127.0.0.1:15672`), z kontem o tagu `monitoring` (bez konta: `guest`, którego RabbitMQ akceptuje tylko z samej maszyny).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metryki: połączenia, kanały, konsumenci, kolejki, wiadomości gotowe i niepotwierdzone, tempo publikacji, dostarczania i ack, alarmy węzła (pamięć, dysk, deskryptory) przez kontrolę `rabbitmq.node`, wiadomości na kolejkę.

## OpenSearch i Elasticsearch

REST API lokalnego węzła: agent znajduje adres, na którym nasłuchuje port 9200, lub używa `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metryki: kondycja klastra (`opensearch.cluster_health`), węzły, shardy aktywne, inicjalizowane i nieprzypisane, zadania oczekujące, sterta JVM i odśmiecanie pamięci, użycie dysku, dokumenty, indeksowanie i wyszukiwanie (tempo, opóźnienie), odrzucone zapisy i wyszukiwania, uruchomione circuit breakery.

## SQL Server

W Windows, przez liczniki wydajności, gdy SQL Server jest obecny: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Konsola administracyjna (baza `pgbouncer`), z kontem wymienionym w `stats_users` pliku `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metryki: klienci aktywni i oczekujący, połączenia serwerowe aktywne, bezczynne, używane, testowane i w trakcie logowania, najdłuższe oczekiwanie (`pgbouncer.pools.maxwait`) dla każdej bazy i użytkownika; zapytania, transakcje, bajty odebrane i wysłane, średnie czasy zapytań i transakcji dla każdej bazy; połączenia i rozmiar puli dla każdej bazy. Kontrole `pgbouncer.can_connect` i `pgbouncer.database` (ostrzeżenie dla bazy wstrzymanej lub wyłączonej).

## ProxySQL

Interfejs administracyjny (port 6032), z kontem `admin-stats_credentials` (czyta wyłącznie tabele `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metryki: transakcje aktywne, połączenia klientów i serwerów (otwarte, utworzone, przerwane), zapytania i zapytania wolne, czas przetwarzania, pamięć buforów, pamięć podręczna zapytań (współczynnik trafień), odmowy dostępu; dla każdego serwera MySQL za ProxySQL (tagi `hostgroup`, `backend`): połączenia używane i wolne, połączenia udane i nieudane, zapytania, bajty, opóźnienie. Jedna kontrola `proxysql.backend.status` na serwer: ONLINE OK, OFFLINE_SOFT ostrzeżenie, SHUNNED i OFFLINE_HARD stan krytyczny.

## ClickHouse

Interfejs HTTP (`http://127.0.0.1:8123`), tabele `system.metrics`, `system.events` i `system.asynchronous_metrics`. Wystarczy konto tylko do odczytu (`readonly = 1`); bez konta używany jest użytkownik `default`. Tożsamość podróżuje w nagłówkach `X-ClickHouse-User` i `X-ClickHouse-Key`, nigdy w adresie URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metryki: zapytania uruchomione, policzone i nieudane (SELECT i INSERT osobno), średni czas trwania, wiersze i bajty wstawione i odczytane, wstawienia opóźnione i odrzucone, scalania i mutacje, połączenia według protokołu, pamięć śledzona i rezydentna, części na partycję (`clickhouse.part.max_per_partition`), repliki tylko do odczytu, opóźnienie i kolejka repliki, liczba baz, tabel i części, czas działania.

## CouchDB

REST API węzła (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 ogranicza te strony do administratora serwera: sonda oczekuje takiego konta.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metryki: żądania HTTP (w tym żądania zbiorcze i odczyty widoków), odpowiedzi według klasy statusu, czas odpowiedzi (średni, p95, p99, maks.), odczyty i zapisy dokumentów, otwarte bazy i pliki, replikacje działające, oczekujące i zakończone awarią (`couchdb.couch_replicator.jobs.crashed`), zadania aktywne według typu, pamięć Erlanga i kolejka uruchomień.

## Couchbase

REST API klastra (port 8091), z kontem „Read-Only Admin”:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metryki: RAM i dysk klastra (sumy, użycie, limity), węzły aktywne, zrównoważenie; dla każdego węzła: CPU, pamięć, operacje, elementy; dla każdego bucketu: operacje na sekundę, elementy, pamięć, dysk, wykorzystany limit RAM (`couchbase.by_bucket.quota_percent_used`). Jedna kontrola `couchbase.node.health` na węzeł: krytyczna, gdy węzeł jest poza klastrem lub niezdrowy, ostrzeżenie podczas rozgrzewania.

## Szablony monitorów

Rodziny **Bazy danych**, **Kolejki wiadomości** i **Wyszukiwanie** katalogu: nieosiągalność, replikacja zatrzymana lub opóźniona, połączenia prawie nasycone, pamięć Redis prawie pełna, trwałość Redis w błędzie, rosnąca kolejka RabbitMQ, alarm węzła RabbitMQ, klaster OpenSearch w stanie degradacji, nasycona sterta JVM, dysk na poziomie watermark, odrzucone zapisy; oczekujący klienci PgBouncer i zbyt długie oczekiwanie, serwer MySQL odizolowany przez ProxySQL (shunned), zbyt wiele części ClickHouse, replika ClickHouse tylko do odczytu, replikacja CouchDB w błędzie, węzeł Couchbase niedostępny, bucket Couchbase prawie pełny.
