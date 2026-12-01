---
id: databases
path: /zh/docs/databases/
title: 数据库、缓存、消息队列与搜索引擎
nav: 数据库
section: 集成
order: 21
updated: 2026-11-20
description: "PostgreSQL 及其开销最大的查询（DBM）、MySQL 和 MariaDB、Redis 和 Valkey、Memcached、MongoDB、RabbitMQ、OpenSearch 和 Elasticsearch、PgBouncer、ProxySQL、ClickHouse、CouchDB、Couchbase、SQL Server：设置、权限与指标。"
lead: 每个集成都使用只读监控账号读取相应软件，条件允许时则通过本地套接字。
---
## PostgreSQL

如果存在套接字 `/var/run/postgresql/.s.PGSQL.5432`，则默认启用。Agent 通过该套接字以系统用户 `postgres` 连接（`peer` 认证，无需密码），使用只读会话。

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

指标：连接数及其占最大值的比例、已提交和已回滚的事务、读写的行数、数据库大小、缓存命中率、锁、等待中的查询、最长的查询、事务中空闲的会话、后台写入进程、主库或从库角色、复制延迟（`postgresql.replication_delay`、`postgresql.replication.wal_lag_bytes`）。

### 开销最大的查询（DBM）

如果 `postgres` 数据库中存在 `pg_stat_statements` 扩展，Agent 每 5 分钟发送一次开销最大（按总耗时）的 50 条查询，附带 PostgreSQL 返回的规范化文本。**数据库**页面按总耗时、调用次数或平均耗时对它们排序，并显示缓存命中率和每条查询的趋势。

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Agent 每小时重新检查一次该扩展是否存在：创建扩展后，重启 `hypha-agent` 即可立即看到。

## MySQL 和 MariaDB

在没有任何设置时，Agent 通过本地套接字 `/run/mysqld/mysqld.sock` 以 `root` 身份连接（Debian 和 Ubuntu 软件包的套接字认证）。否则请使用监控账号：

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

指标：连接（当前、最大、已用比例、被拒绝、被中止）、查询和慢查询、按类型统计的命令、运行中的线程、磁盘上的临时表、InnoDB 缓冲池、行锁等待、数据库大小、复制延迟和状态（`mysql.replication`）。

## Redis 和 Valkey

使用 `INFO` 命令，默认地址为 `127.0.0.1:6379`，或使用 Unix 套接字。

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

指标：已连接和被阻塞的客户端、已用内存、上限、碎片率、缓存命中率、键数、过期和被逐出的键、命令数、网络吞吐量、复制和副本、持久化到磁盘（`redis.persistence`）。

## Memcached

在 `127.0.0.1:11211` 上执行 `stats` 命令：字节数和上限、get 命中率、逐出、连接和被拒绝的连接、条目、线程。

## MongoDB

使用连接 URI，默认为 `mongodb://127.0.0.1:27017`。启用认证时，使用拥有 `clusterMonitor` 角色的账号：

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

指标：当前连接数和可用连接数、操作、读写队列、WiredTiger 缓存、常驻内存、数据库大小、副本集状态和延迟。

## RabbitMQ

管理 API（`http://127.0.0.1:15672`），使用带有 `monitoring` 标签的账号（没有账号时使用 `guest`，RabbitMQ 只接受它来自本机）。

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

指标：连接、通道、消费者、队列、就绪和未确认的消息、发布、投递和确认速率、通过 `rabbitmq.node` 检查得到的节点告警（内存、磁盘、描述符）、每个队列的消息数。

## OpenSearch 和 Elasticsearch

本地节点的 REST API：Agent 会找到 9200 端口所监听的地址，或使用 `url`。

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

指标：集群健康状态（`opensearch.cluster_health`）、节点、活动、初始化中和未分配的分片、待处理任务、JVM 堆和垃圾回收、磁盘使用率、文档、索引和搜索（速率、延迟）、被拒绝的写入和搜索、已触发的断路器。

## SQL Server

在 Windows 上，当存在 SQL Server 时通过性能计数器读取：`mssql.buffer_cache_hit_ratio`、`mssql.batch_requests_per_s`、`mssql.user_connections`。

## PgBouncer

管理控制台（`pgbouncer` 数据库），使用列在 `pgbouncer.ini` 的 `stats_users` 中的账号：

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

指标：按数据库和用户统计的活动和等待中的客户端、活动、空闲、已使用、测试中和登录中的服务端连接、最长等待时间（`pgbouncer.pools.maxwait`）；每个数据库的查询、事务、收发字节数、平均查询和事务耗时；每个数据库的连接数和连接池大小。检查 `pgbouncer.can_connect` 和 `pgbouncer.database`（数据库被暂停或禁用时为警告）。

## ProxySQL

管理接口（端口 6032），使用 `admin-stats_credentials` 账号（仅读取 `stats` 表）：

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

指标：活动事务、客户端和服务端连接（打开、已创建、被中止）、查询和慢查询、处理时间、缓冲区内存、查询缓存（命中率）、被拒绝的访问；对于 ProxySQL 后面的每台 MySQL 服务器（`hostgroup`、`backend` 标签）：已用和空闲连接、成功和失败的连接、查询、字节数、延迟。每台服务器一个 `proxysql.backend.status` 检查：ONLINE 为正常，OFFLINE_SOFT 为警告，SHUNNED 和 OFFLINE_HARD 为严重。

## ClickHouse

HTTP 接口（`http://127.0.0.1:8123`），表 `system.metrics`、`system.events` 和 `system.asynchronous_metrics`。只读账号即可（`readonly = 1`）；没有账号时使用 `default` 用户。身份信息通过 `X-ClickHouse-User` 和 `X-ClickHouse-Key` 请求头传递，绝不放在 URL 中。

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

指标：运行中、已计数和失败的查询（SELECT 和 INSERT 分开统计）、平均耗时、插入和读取的行数与字节数、被延迟和被拒绝的插入、合并和变更、按协议统计的连接、已跟踪和常驻的内存、每个分区的数据分片数（`clickhouse.part.max_per_partition`）、只读副本、副本延迟和队列、数据库、表和数据分片的数量、运行时间。

## CouchDB

节点 REST API（`/_node/_local/_stats`、`/_system`、`/_active_tasks`）。CouchDB 3 将这些页面限制为服务器管理员可访问：探针需要该账号。

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

指标：HTTP 请求（包括批量请求和视图读取）、按状态类别统计的响应、响应时间（平均值、p95、p99、最大值）、文档读写、打开的数据库和文件、运行中、待处理和已崩溃的复制（`couchdb.couch_replicator.jobs.crashed`）、按类型统计的活动任务、Erlang 内存和运行队列。

## Couchbase

集群 REST API（端口 8091），使用“Read-Only Admin”账号：

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

指标：集群的内存和磁盘（总量、已用、配额）、活动节点、均衡状态；每个节点：CPU、内存、操作、条目；每个存储桶：每秒操作数、条目、内存、磁盘、已用内存配额（`couchbase.by_bucket.quota_percent_used`）。每个节点一个 `couchbase.node.health` 检查：脱离集群或不健康时为严重，预热期间为警告。

## 监控器模板

目录中的**数据库**、**消息队列**和**搜索**系列：不可达、复制停止或延迟、连接即将饱和、Redis 内存即将占满、Redis 持久化失败、RabbitMQ 队列持续增长、RabbitMQ 节点告警、OpenSearch 集群降级、JVM 堆饱和、磁盘达到水位线、写入被拒绝；PgBouncer 客户端等待且等待过久、MySQL 服务器被 ProxySQL 隔离、ClickHouse 数据分片过多、ClickHouse 只读副本、CouchDB 复制失败、Couchbase 节点宕机、Couchbase 存储桶即将占满。
