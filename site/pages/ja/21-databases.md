---
id: databases
path: /ja/docs/databases/
title: データベース、キャッシュ、キュー、検索エンジン
nav: データベース
section: インテグレーション
order: 21
updated: 2026-11-20
description: "PostgreSQL とコストの高いクエリ（DBM）、MySQL と MariaDB、Redis と Valkey、Memcached、MongoDB、RabbitMQ、OpenSearch と Elasticsearch、PgBouncer、ProxySQL、ClickHouse、CouchDB、Couchbase、SQL Server の設定、権限、メトリクスです。"
lead: 各インテグレーションは、読み取り専用の監視用アカウントで、可能な場合はローカルソケット経由でソフトウェアを読み取ります。
---
## PostgreSQL

ソケット `/var/run/postgresql/.s.PGSQL.5432` が存在すれば、既定で有効になります。エージェントはそのソケットを通じて、システムユーザー `postgres` として（`peer` 認証、パスワードなし）、読み取り専用のセッションで接続します。

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

メトリクス：接続数と最大値に対する割合、コミットとロールバックされたトランザクション、読み書きされた行、データベースのサイズ、キャッシュヒット率、ロック、待機中のクエリ、最長のクエリ、トランザクション内でアイドルのセッション、バックグラウンドライター、プライマリかレプリカかのロール、レプリケーションの遅延（`postgresql.replication_delay`、`postgresql.replication.wal_lag_bytes`）。

### コストの高いクエリ（DBM）

`postgres` データベースに拡張機能 `pg_stat_statements` があれば、エージェントは 5 分ごとに、コストの高い（合計時間の長い）上位 50 件のクエリを、PostgreSQL が返す正規化されたテキストのまま送信します。**データベース**ページでは、合計時間、呼び出し回数、平均時間の順に並べ替えられ、キャッシュヒット率と各クエリの傾向も表示されます。

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

エージェントは 1 時間に一度、拡張機能の有無を再確認します。作成した直後にすぐ反映させるには、`hypha-agent` を再起動してください。

## MySQL と MariaDB

設定がなければ、エージェントはローカルソケット `/run/mysqld/mysqld.sock` を通じて `root` として接続します（Debian と Ubuntu のパッケージにおけるソケット認証）。それ以外の場合は、監視用アカウントを使います。

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

メトリクス：接続（現在、最大、使用割合、拒否、中断）、クエリとスロークエリ、種類別のコマンド、実行中のスレッド、ディスク上の一時テーブル、InnoDB バッファプール、行ロックの待機、データベースのサイズ、レプリケーションの遅延と状態（`mysql.replication`）。

## Redis と Valkey

`INFO` コマンドを、既定では `127.0.0.1:6379` または Unix ソケットに対して実行します。

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

メトリクス：接続中とブロック中のクライアント、使用メモリ、上限、断片化、キャッシュヒット率、キー、期限切れと追い出されたキー、コマンド、ネットワークスループット、レプリケーションとレプリカ、ディスクへの永続化（`redis.persistence`）。

## Memcached

`127.0.0.1:11211` に対する `stats` コマンド：バイト数と上限、get のヒット率、追い出し、接続と拒否された接続、アイテム、スレッド。

## MongoDB

接続 URI を使います。既定は `mongodb://127.0.0.1:27017` です。認証が有効な場合は、`clusterMonitor` ロールを持つアカウントを使います。

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

メトリクス：現在の接続数と利用可能な接続数、操作、読み取りと書き込みのキュー、WiredTiger キャッシュ、常駐メモリ、データベースのサイズ、レプリカセットの状態と遅延。

## RabbitMQ

管理 API（`http://127.0.0.1:15672`）を、`monitoring` タグを持つアカウントで読み取ります（アカウントがない場合は `guest` を使います。RabbitMQ は、マシン自身からの接続しか受け付けません）。

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

メトリクス：接続、チャネル、コンシューマー、キュー、準備完了と未確認のメッセージ、publish、deliver、ack のレート、`rabbitmq.node` チェックによるノードのアラーム（メモリ、ディスク、ディスクリプター）、キューごとのメッセージ数。

## OpenSearch と Elasticsearch

ローカルノードの REST API を使います。エージェントは、ポート 9200 が待ち受けているアドレスを自分で見つけるか、`url` を使います。

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

メトリクス：クラスターの健全性（`opensearch.cluster_health`）、ノード、アクティブ、初期化中、未割り当てのシャード、保留中のタスク、JVM ヒープとガベージコレクション、ディスク使用量、ドキュメント、インデックス作成と検索（レートとレイテンシー）、拒否された書き込みと検索、作動したサーキットブレーカー。

## SQL Server

Windows では、SQL Server がある場合にパフォーマンスカウンターを通じて収集します：`mssql.buffer_cache_hit_ratio`、`mssql.batch_requests_per_s`、`mssql.user_connections`。

## PgBouncer

管理コンソール（`pgbouncer` データベース）を、`pgbouncer.ini` の `stats_users` に登録したアカウントで読み取ります。

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

メトリクス：アクティブなクライアントと待機中のクライアント、アクティブ、アイドル、使用済み、テスト中、ログイン中のサーバー接続、データベースとユーザーごとの最長待機時間（`pgbouncer.pools.maxwait`）、クエリ、トランザクション、受信と送信のバイト数、データベースごとの平均クエリ時間と平均トランザクション時間、データベースごとの接続数とプールサイズ。チェック `pgbouncer.can_connect` と `pgbouncer.database`（一時停止または無効のデータベースは警告）。

## ProxySQL

管理インターフェース（ポート 6032）を、`admin-stats_credentials` のアカウントで読み取ります（読み取るのは `stats` テーブルだけです）。

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

メトリクス：アクティブなトランザクション、クライアントとサーバーの接続（オープン、作成、中断）、クエリとスロークエリ、処理時間、バッファメモリ、クエリキャッシュ（ヒット率）、拒否されたアクセス。ProxySQL の背後にある MySQL サーバーごと（タグ `hostgroup`、`backend`）：使用中と空きの接続、成功と失敗した接続、クエリ、バイト数、レイテンシー。サーバーごとに `proxysql.backend.status` チェックが 1 つあります。ONLINE は OK、OFFLINE_SOFT は警告、SHUNNED と OFFLINE_HARD は重大です。

## ClickHouse

HTTP インターフェース（`http://127.0.0.1:8123`）と、テーブル `system.metrics`、`system.events`、`system.asynchronous_metrics` を使います。読み取り専用のアカウントで十分です（`readonly = 1`）。アカウントがない場合は `default` ユーザーを使います。認証情報は URL ではなく、ヘッダー `X-ClickHouse-User` と `X-ClickHouse-Key` で送られます。

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

メトリクス：実行中、集計、失敗したクエリ（SELECT と INSERT は別集計）、平均実行時間、挿入と読み取りの行数とバイト数、遅延および拒否された挿入、マージとミューテーション、プロトコルごとの接続数、追跡中と常駐のメモリ、パーティションごとのパーツ数（`clickhouse.part.max_per_partition`）、読み取り専用のレプリカ、レプリカの遅延とキュー、データベース、テーブル、パーツの数、稼働時間。

## CouchDB

ノードの REST API（`/_node/_local/_stats`、`/_system`、`/_active_tasks`）を使います。CouchDB 3 では、これらのページはサーバー管理者に限られます。プローブはそのアカウントを必要とします。

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

メトリクス：HTTP リクエスト（一括リクエストとビューの読み取りを含む）、ステータスクラスごとのレスポンス、レスポンス時間（平均、p95、p99、最大）、ドキュメントの読み書き、開いているデータベースとファイル、実行中、保留中、クラッシュしたレプリケーション（`couchdb.couch_replicator.jobs.crashed`）、種類ごとのアクティブなタスク、Erlang のメモリと実行キュー。

## Couchbase

クラスターの REST API（ポート 8091）を、「Read-Only Admin」アカウントで読み取ります。

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

メトリクス：クラスターの RAM とディスク（合計、使用量、クォータ）、アクティブなノード、バランス。ノードごと：CPU、メモリ、操作、アイテム。バケットごと：1 秒あたりの操作、アイテム、メモリ、ディスク、使用済みの RAM クォータ（`couchbase.by_bucket.quota_percent_used`）。ノードごとに `couchbase.node.health` チェックが 1 つあります。クラスターから外れている、または異常な場合は重大、ウォームアップ中は警告です。

## モニターテンプレート

カタログの**データベース**、**メッセージキュー**、**検索**ファミリー：到達不能、レプリケーションの停止または遅延、接続がほぼ飽和、Redis のメモリがほぼ満杯、Redis の永続化の失敗、RabbitMQ のキューの増加、RabbitMQ のノードアラーム、OpenSearch クラスターの劣化、JVM ヒープの飽和、ディスクのウォーターマーク到達、書き込みの拒否。さらに、PgBouncer の待機クライアントと待機時間の超過、ProxySQL による MySQL サーバーの遮断、ClickHouse のパーツ過多、ClickHouse の読み取り専用レプリカ、CouchDB のレプリケーション失敗、Couchbase ノードのダウン、Couchbase バケットがほぼ満杯。
