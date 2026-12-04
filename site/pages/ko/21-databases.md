---
id: databases
path: /ko/docs/databases/
title: 데이터베이스, 캐시, 큐, 검색 엔진
nav: 데이터베이스
section: 통합
order: 21
updated: 2026-11-20
description: "PostgreSQL과 비용이 큰 쿼리(DBM), MySQL과 MariaDB, Redis와 Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch와 Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server의 설정, 권한, 메트릭이에요."
lead: 각 통합은 읽기 전용 모니터링 계정으로, 가능하면 로컬 소켓을 통해 소프트웨어를 읽어요.
---
## PostgreSQL

소켓 `/var/run/postgresql/.s.PGSQL.5432`가 있으면 기본으로 켜져요. 에이전트는 그 소켓을 통해 시스템 사용자 `postgres`로(`peer` 인증, 비밀번호 없음) 읽기 전용 세션으로 접속해요.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

메트릭: 연결 수와 최대치 대비 비율, 커밋되고 롤백된 트랜잭션, 읽고 쓴 행, 데이터베이스 크기, 캐시 적중률, 락, 대기 중인 쿼리, 가장 오래 걸리는 쿼리, 트랜잭션 안에서 유휴 상태인 세션, 백그라운드 라이터, 프라이머리 또는 레플리카 역할, 복제 지연(`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### 비용이 큰 쿼리(DBM)

`postgres` 데이터베이스에 `pg_stat_statements` 확장이 있으면 에이전트는 5분마다 비용이 큰(총 시간이 긴) 쿼리 상위 50개를 PostgreSQL이 돌려주는 정규화된 텍스트 그대로 보내요. **데이터베이스** 페이지에서는 총 시간, 호출 수, 평균 시간 순으로 정렬해 볼 수 있고, 캐시 적중률과 각 쿼리의 추세도 함께 보여 줘요.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

에이전트는 확장이 있는지 한 시간에 한 번 다시 확인해요. 만든 직후 바로 보려면 `hypha-agent`를 다시 시작하세요.

## MySQL과 MariaDB

설정이 없으면 에이전트는 로컬 소켓 `/run/mysqld/mysqld.sock`을 통해 `root`로 접속해요(Debian과 Ubuntu 패키지의 소켓 인증). 그렇지 않으면 모니터링 계정을 써요.

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

메트릭: 연결(현재, 최대, 사용 비율, 거부, 중단), 쿼리와 슬로 쿼리, 유형별 명령, 실행 중인 스레드, 디스크의 임시 테이블, InnoDB 버퍼 풀, 행 락 대기, 데이터베이스 크기, 복제 지연과 상태(`mysql.replication`).

## Redis와 Valkey

`INFO` 명령을 기본으로 `127.0.0.1:6379` 또는 Unix 소켓에 실행해요.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

메트릭: 연결된 클라이언트와 막힌 클라이언트, 사용 메모리, 한도, 단편화, 캐시 적중률, 키, 만료되고 축출된 키, 명령, 네트워크 처리량, 복제와 레플리카, 디스크에 대한 영속성(`redis.persistence`).

## Memcached

`127.0.0.1:11211`에 `stats` 명령을 실행해요. 바이트와 한도, get 적중률, 축출, 연결과 거부된 연결, 아이템, 스레드를 봐요.

## MongoDB

연결 URI를 써요. 기본값은 `mongodb://127.0.0.1:27017`이에요. 인증이 켜져 있으면 `clusterMonitor` 역할이 있는 계정을 써요.

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

메트릭: 현재 연결 수와 사용 가능한 연결 수, 작업, 읽기와 쓰기 큐, WiredTiger 캐시, 상주 메모리, 데이터베이스 크기, 레플리카 세트 상태와 지연.

## RabbitMQ

관리 API(`http://127.0.0.1:15672`)를 `monitoring` 태그가 있는 계정으로 읽어요(계정이 없으면 `guest`를 쓰는데, RabbitMQ는 머신 자신에서 온 접속만 받아요).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

메트릭: 연결, 채널, 컨슈머, 큐, 준비된 메시지와 확인되지 않은 메시지, publish, deliver, ack 비율, `rabbitmq.node` 점검을 통한 노드 알람(메모리, 디스크, 디스크립터), 큐별 메시지.

## OpenSearch와 Elasticsearch

로컬 노드의 REST API를 써요. 에이전트는 9200 포트가 수신 대기하는 주소를 스스로 찾거나 `url`을 써요.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

메트릭: 클러스터 상태(`opensearch.cluster_health`), 노드, 활성, 초기화 중, 할당되지 않은 샤드, 대기 중인 작업, JVM 힙과 가비지 컬렉션, 디스크 사용량, 문서, 인덱싱과 검색(비율과 지연 시간), 거부된 쓰기와 검색, 작동한 서킷 브레이커.

## SQL Server

Windows에서는 SQL Server가 있을 때 성능 카운터로 수집해요: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

관리 콘솔(`pgbouncer` 데이터베이스)을 `pgbouncer.ini`의 `stats_users`에 등록한 계정으로 읽어요.

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

메트릭: 활성 클라이언트와 대기 클라이언트, 활성, 유휴, 사용됨, 테스트 중, 로그인 중인 서버 연결, 데이터베이스와 사용자별 최장 대기 시간(`pgbouncer.pools.maxwait`), 쿼리, 트랜잭션, 받은 바이트와 보낸 바이트, 데이터베이스별 평균 쿼리 시간과 평균 트랜잭션 시간, 데이터베이스별 연결 수와 풀 크기. 점검 `pgbouncer.can_connect`와 `pgbouncer.database`(일시 중지되었거나 비활성화된 데이터베이스는 경고).

## ProxySQL

관리 인터페이스(포트 6032)를 `admin-stats_credentials` 계정으로 읽어요(`stats` 테이블만 읽어요).

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

메트릭: 활성 트랜잭션, 클라이언트와 서버 연결(열림, 생성, 중단), 쿼리와 슬로 쿼리, 처리 시간, 버퍼 메모리, 쿼리 캐시(적중률), 거부된 접근. ProxySQL 뒤에 있는 MySQL 서버별(태그 `hostgroup`, `backend`): 사용 중인 연결과 남은 연결, 성공하거나 실패한 연결, 쿼리, 바이트, 지연 시간. 서버마다 `proxysql.backend.status` 점검이 하나씩 있어요. ONLINE은 OK, OFFLINE_SOFT는 경고, SHUNNED와 OFFLINE_HARD는 심각이에요.

## ClickHouse

HTTP 인터페이스(`http://127.0.0.1:8123`)와 테이블 `system.metrics`, `system.events`, `system.asynchronous_metrics`를 써요. 읽기 전용 계정이면 충분해요(`readonly = 1`). 계정이 없으면 `default` 사용자를 써요. 인증 정보는 URL이 아니라 `X-ClickHouse-User`와 `X-ClickHouse-Key` 헤더로 전달돼요.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

메트릭: 실행 중이거나 집계되거나 실패한 쿼리(SELECT와 INSERT는 따로), 평균 소요 시간, 삽입하고 읽은 행과 바이트, 지연되거나 거부된 삽입, 머지와 뮤테이션, 프로토콜별 연결 수, 추적 중인 메모리와 상주 메모리, 파티션별 파트 수(`clickhouse.part.max_per_partition`), 읽기 전용 레플리카, 레플리카 지연과 큐, 데이터베이스, 테이블, 파트 수, 가동 시간.

## CouchDB

노드의 REST API(`/_node/_local/_stats`, `/_system`, `/_active_tasks`)를 써요. CouchDB 3에서는 이 페이지들이 서버 관리자에게만 허용돼요. 프로브는 그 계정을 기다려요.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

메트릭: HTTP 요청(대량 요청과 뷰 읽기 포함), 상태 클래스별 응답, 응답 시간(평균, p95, p99, 최대), 문서 읽기와 쓰기, 열린 데이터베이스와 파일, 실행 중, 대기 중, 충돌한 복제(`couchdb.couch_replicator.jobs.crashed`), 유형별 활성 작업, Erlang 메모리와 실행 큐.

## Couchbase

클러스터 REST API(포트 8091)를 “Read-Only Admin” 계정으로 읽어요.

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

메트릭: 클러스터 RAM과 디스크(합계, 사용량, 쿼터), 활성 노드, 균형. 노드별: CPU, 메모리, 작업, 아이템. 버킷별: 초당 작업, 아이템, 메모리, 디스크, 사용한 RAM 쿼터(`couchbase.by_bucket.quota_percent_used`). 노드마다 `couchbase.node.health` 점검이 하나씩 있어요. 클러스터에서 빠졌거나 비정상이면 심각, 워밍업 중이면 경고예요.

## 모니터 템플릿

카탈로그의 **데이터베이스**, **메시지 큐**, **검색** 계열: 접속 불가, 복제 중단 또는 지연, 연결 포화 임박, Redis 메모리 가득 참 임박, Redis 영속성 실패, RabbitMQ 큐 증가, RabbitMQ 노드 알람, OpenSearch 클러스터 성능 저하, JVM 힙 포화, 디스크 워터마크 도달, 쓰기 거부. 그리고 PgBouncer 대기 클라이언트와 대기 시간 초과, ProxySQL이 차단한 MySQL 서버, ClickHouse 파트 과다, ClickHouse 읽기 전용 레플리카, CouchDB 복제 실패, Couchbase 노드 다운, Couchbase 버킷 가득 참 임박.
