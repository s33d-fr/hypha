---
id: prometheus-software
path: /ja/docs/prometheus-software/
title: "Prometheus を公開するソフトウェア：Consul、Vault、Traefik、Kafka、GitLab、Argo CD…"
nav: Prometheus 対応ソフトウェア
section: インテグレーション
order: 27
updated: 2026-11-20
description: "Prometheus メトリクスを公開するソフトウェア（Consul、Vault、etcd、CoreDNS、Traefik、Envoy、Kong、CockroachDB、ScyllaDB、Pulsar、Celery、n8n、Temporal、GitLab、SonarQube、Solr、WildFly、cert-manager、Velero、Argo CD、Linkerd、KEDA）と、Prometheus JMX エクスポーター経由の Java ソフトウェア（Tomcat、Kafka、ActiveMQ、Cassandra）を、HYPHA で監視します。"
lead: エージェントの OpenMetrics リーダー向けに、すぐに使えるプロファイルを 29 種類用意しました。製品ごとに設定は 1 行で、整理されたメトリクス名、モニターテンプレート、カタログのダッシュボードが付きます。
---
## 一覧

各製品は、エージェントの [OpenMetrics リーダー](/ja/docs/generic-collection/)が**プロファイル**を使って読み取ります。プロファイルは、ポート、パス、残すファミリー、HYPHA での名前、残すラベルを定めています。プロファイルは、S33D のテスト環境でコンテナとして動かした実際の製品の出力に基づいて書きました（バージョンは最後の列）。

| 製品 | プロファイル | 既定のアドレス | 名前空間 | 検証したバージョン |
|---|---|---|---|---|
| HashiCorp Consul | `consul` | `http://127.0.0.1:8500/v1/agent/metrics?format=prometheus` | `consul.*` | Consul 2.1.0 |
| HashiCorp Vault | `vault` | `https://127.0.0.1:8200/v1/sys/metrics?format=prometheus` | `vault.*` | Vault 2.2.2 |
| etcd | `etcd` | `http://127.0.0.1:2379/metrics` | `etcd.*` | etcd 3.6.5 |
| CoreDNS | `coredns` | `http://127.0.0.1:9153/metrics` | `coredns.*` | CoreDNS 1.12.4 |
| Traefik Proxy | `traefik` | `http://127.0.0.1:8080/metrics` | `traefik.*` | Traefik 3.7.19 |
| Envoy Proxy | `envoy` | `http://127.0.0.1:9901/stats/prometheus` | `envoy.*` | Envoy 1.36.13 |
| Kong Gateway | `kong` | `http://127.0.0.1:8100/metrics` | `kong.*` | Kong 3.9.4 |
| CockroachDB | `cockroachdb` | `https://127.0.0.1:8080/_status/vars` | `cockroachdb.*` | CockroachDB 26.4.1 |
| ScyllaDB | `scylla` | `http://127.0.0.1:9180/metrics` | `scylla.*` | ScyllaDB 2026.3.6 |
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 （スタンドアロン） |
| Celery （Flower 経由） | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 と 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` （JMX エクスポーター） | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` （JMX エクスポーター） | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` （JMX エクスポーター） | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` （JMX エクスポーター） | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD （コントローラー） | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD （リポジトリ） | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd （プロキシ） | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

「検証済み」とは、製品をコンテナで動かし、エージェントが読み取って、ここに記載した名前が生成されたことを意味します。ベンダーが文書化しているものの、テスト中には現れなかったファミリー（イベントが起きて初めて現れるもの）は残してあり、下で明記しています。

## 製品を宣言する

製品ごとに、`integrations.openmetrics` にエントリを 1 つ書きます。

```yaml
integrations:
  openmetrics:
    - profile: consul                       # default address from the table above
    - profile: traefik
      url: http://127.0.0.1:8082            # no path: the profile's path is added
    - profile: vault
      url: https://vault.lan:8200           # ?format=prometheus is added too
      ca_file: /etc/hypha/vault-ca.pem
      bearer_token_file: /etc/hypha/vault-metrics.token
    - profile: kafka
      name: kafka-1                         # two brokers on one machine: one name each
    - profile: kafka
      name: kafka-2
      url: http://127.0.0.1:9415
```

- `instance_name` はプロファイル名、または `name` です。どの系列にも `endpoint` も付きます。
- `openmetrics.can_connect` チェックは、対象が応答しなくなると重大になります。**応答しないソフトウェア（OpenMetrics プロファイル）**テンプレートが、指定した `instance_name` について監視します。
- カウンターは毎秒のレートになり、ヒストグラムとサマリーは `.count`、`.sum`、`.avg` とパーセンタイル（`.p50`、`.p95`、`.p99` など）を生成します。
- エントリの `metrics`、`rename`、`labels`、`tags` でプロファイルを拡張できます。`max_series`（2,000）は、1 つの対象の系列数の上限です。

## インフラ

### HashiCorp Consul

Consul エージェントの設定に `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` を書きます（保持時間がないと、レスポンスが空になります）。ACL を使う場合は、`agent:read` のトークンを使います（`bearer_token_file`）。

- `consul.server.is_leader`、`consul.autopilot.healthy`、`consul.autopilot.failure_tolerance`、`consul.members.servers`、`consul.members.clients`。
- カタログ：`consul.catalog.nodes`、`.catalog.services`、`.catalog.service_instances`、`consul.kv.entries`。
- Raft：`consul.raft.apply`（毎秒）、`consul.raft.commit_time` と `consul.raft.leader.last_contact`（ミリ秒のサマリー：`.p50`、`.p90`、`.p99`）、`consul.raft.state.candidate` と `.state.leader`（選出）。
- `consul.rpc.request`、`consul.rpc.request_error`、`consul.http.request`（ミリ秒、ラベル `method` と `path`）、`consul.kvs.apply`、`consul.runtime.alloc`、`consul.runtime.goroutines`、`consul.agent.tls_cert_expiry`。

Consul は、ヘルスチェックの状態を Prometheus 形式では公開しません。

### HashiCorp Vault

Vault の設定に `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` を書きます。リスナーに `telemetry { unauthenticated_metrics_access = true }` があればトークンは不要です。なければ、ポリシーで `sys/metrics` を読み取れるトークンを使います（`bearer_token_file`）。プロファイルは、本番の Vault と同じく HTTPS を対象にしています。

- `vault.core.unsealed`（0 = シール状態）、`vault.core.active`、`vault.core.performance_standby`、`vault.core.in_flight_requests`。
- ミリ秒の所要時間（`.count`、`.p50`、`.p90`、`.p99`）：`vault.core.handle_request`、`.core.handle_login_request`、`.core.check_token`、`vault.barrier.get`、`vault.barrier.put`。
- `vault.expire.num_leases`、`vault.expire.num_irrevocable_leases`、`vault.token.count_by_ttl`、`vault.identity.entity_count`、`vault.runtime.alloc`、`vault.runtime.goroutines`。
- テスト中（開発モード）には確認できなかったものの残してあるもの：`vault.audit.log_request_failure`、`vault.audit.log_response_failure`（監査デバイスがある場合）、`vault.raft.leader.last_contact`（統合ストレージ）。

### etcd

クライアントポート 2379、または `--listen-metrics-urls` のアドレス（kubeadm では `http://127.0.0.1:2381`）です。

- `etcd.server.has_leader`、`etcd.server.is_leader`、`etcd.server.leader_changes`、`etcd.server.proposals.failed`、`.proposals.pending`、`.proposals.committed`、`.proposals.applied`、`etcd.server.slow_apply`、`etcd.server.heartbeat_failures`。
- データベース：`etcd.db.size`、`etcd.db.size_in_use`、`etcd.server.quota_backend`、`etcd.mvcc.keys`、`etcd.mvcc.put`、`.range`、`.txn`、`.delete`。
- ディスク（ヒストグラム、秒）：`etcd.disk.wal_fsync.p99`、`etcd.disk.backend_commit.p99`。ネットワーク：`etcd.network.peer_round_trip`、`etcd.network.peer_sent_failures`（ラベル `to`、複数メンバーのクラスター）、`grpc_code` ごとの `etcd.grpc.handled`。

## ネットワーク

### CoreDNS

Corefile に `prometheus :9153` プラグインを書きます。

- `coredns.requests`（ラベル `server`、`zone`、`type`）、`coredns.responses`（`rcode`）、`coredns.request_duration`（秒、`.p95`）。
- キャッシュ：`coredns.cache.entries`、`.cache.hits`、`.cache.misses`。フォワーディング：`coredns.proxy.request_duration`（CoreDNS 1.11 以降）、または `coredns.forward.*`（それ以前のバージョン）。
- `coredns.panics`、`coredns.reload.failed`、`coredns.process.resident_memory`。

### Traefik Proxy

`--metrics.prometheus=true` を指定します。メトリクスは `traefik` エントリーポイント（8080）、または `--metrics.prometheus.entryPoint` で指定したエントリーポイントから提供されます。ルーターとサービスのラベルは、`addRoutersLabels` と `addServicesLabels` で付きます。

- `traefik.entrypoint.requests`（`code`、`entrypoint`）、`traefik.entrypoint.request_duration`（秒）、`.requests_bytes`、`.responses_bytes`、`traefik.open_connections`。
- `traefik.service.requests`、`traefik.service.request_duration`、`traefik.service.server_up`（`service`、`url`。0 = ヘルスチェックの失敗）、`traefik.router.requests`。
- `traefik.config.reloads`、`traefik.config.last_reload_success`、`traefik.tls.certs_not_after`（タイムスタンプ、ラベル `cn`）。

### Envoy Proxy

管理インターフェース（`admin`、9901）の、パス `/stats/prometheus` を読み取ります。所要時間はミリ秒です。

- `envoy.server.live`、`envoy.server.state`、`envoy.server.uptime`、`envoy.server.memory.allocated`、`envoy.server.total_connections`、`envoy.server.days_until_first_cert_expiring`。
- アップストリーム（`envoy_cluster_name`）：`envoy.cluster.upstream.rq_total`、`.rq_xx`（`envoy_response_code_class`：2、4、5 など）、`.rq_time.p99`、`.cx_active`、`.cx_connect_fail`、`.rq_timeout`、`.rq_retry`、`envoy.cluster.membership.healthy` と `.total`。
- ダウンストリーム（`envoy_http_conn_manager_prefix`）：`envoy.http.downstream.rq_total`、`.rq_xx`、`.rq_time`、`.cx_active`、`envoy.listener.downstream.cx_active`。

### Kong Gateway

`prometheus` プラグインを有効にします（グローバル、またはサービスごと。`status_code_metrics`、`latency_metrics`、`bandwidth_metrics`、`upstream_health_metrics` を `true` に設定）。ステータスリスナー（`status_listen = 0.0.0.0:8100`）または Admin API で読み取ります。レイテンシーはミリ秒です。

- `kong.http.requests`（`service`、`route`、`code`）、`kong.request_latency`、`kong.upstream_latency`、`kong.kong_latency`（`.p95`）、`kong.bandwidth`（`direction`）。
- `kong.datastore.reachable`、`kong.upstream.target_health`（`upstream`、`target`、`state`）、`kong.nginx.connections`（`state`）、`kong.memory.shared_dict.used` と `.total`。

## データベース

### CockroachDB

HTTP ポート（8080）の `/_status/vars` を読み取ります。`--insecure` を付けていなければ HTTPS で（`ca_file` にクラスターの CA を指定）、認証は不要です。出力は大きいため（約 1.8 MB）、`interval: 30s` で十分です。レイテンシーはナノ秒です。

- `cockroachdb.liveness.live_nodes`、`cockroachdb.ranges.unavailable`、`.ranges.underreplicated`、`.ranges.overreplicated`、`cockroachdb.replicas.*`、`cockroachdb.capacity.total`、`.available`、`.used`。
- SQL：`cockroachdb.sql.conns`、`.select`、`.insert`、`.update`、`.delete`、`.failure`、`.txn.commit`、`.txn.abort`、`cockroachdb.sql.service_latency.p99`、`.exec_latency`、`.txn_latency`。
- `cockroachdb.sys.cpu.combined_normalized`、`cockroachdb.sys.rss`、`cockroachdb.clock_offset.mean_nanos`、`cockroachdb.requests.slow.*`、`cockroachdb.storage.l0_sublevels`、`cockroachdb.admission.io_overload`。ラベルは `node_id` と `store` です。

### ScyllaDB

ポート 9180 の `/metrics` を読み取ります。系列はすべてのコアで合算され（`shard` ラベルは除かれます）、コーディネーターのレイテンシーはマイクロ秒です。

- `scylla.reactor.utilization`（%）、`scylla.node.operation_mode`（3 = 正常）、`scylla.gossip.live`。
- `scylla.coordinator.read_latency` と `.write_latency`（`.p99`）、`scylla.cql.requests_served`、`.connections`、`.reads`、`.inserts`、`.errors`（`type`）。
- `scylla.database.reads`、`.writes`、`.reads_failed`、`.writes_failed`、`.writes_timedout`、`scylla.cache.row_hits`、`.row_misses`、`scylla.compaction.running`、`.pending`、`scylla.memory.allocated`、`.free`。

## メッセージキュー

### Apache Pulsar

ブローカーの `/metrics/`（HTTP ポート 8080）を読み取ります。ブローカーと Pulsar の名前空間ごとの集計です。`topic` ラベルは除かれるため、トピックが 1 つ増えても系列は 1 つ増えません。

- `pulsar.broker.topics`、`.subscriptions`、`.producers`、`.consumers`、`.rate_in`、`.rate_out`（メッセージ/秒）、`.throughput_in`、`.throughput_out`（バイト/秒）、`.msg_backlog`、`.storage_size`、`.publish_latency`（ミリ秒、`.p99`）。
- 名前空間ごと（`namespace`）：`pulsar.namespace.topics`、`.msg_backlog`、`.rate_in`、`.rate_out`、`.storage_size`。JVM：`pulsar.jvm.memory.used`（`area`）、`pulsar.jvm.gc.collection`。

### Celery（Flower 経由）

Flower は、ワーカーのメトリクスを `/metrics`（5555）で公開します。ワーカーはイベントを送信する設定にする必要があります（`celery worker -E`、または `worker_send_task_events = True`）。

- `celery.worker.online`（`worker`）、`celery.worker.executing_tasks`、`celery.worker.prefetched_tasks`。
- `type`（`task-received`、`task-started`、`task-succeeded`、`task-failed` など）と `task` ごとの `celery.events`、`celery.task.runtime`（秒、`.p95`）、`celery.task.prefetch_time`。

## アプリケーション

### n8n

`N8N_METRICS=true` を設定します。ワークフローの実行は `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true` で、ワークフローごとの集計は `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true` で取得できます。

- `n8n.workflows.active`、`n8n.workflow.started`、`.success`、`.failed`（毎秒）、`n8n.workflow.execution_duration`（`status`、`.p95`）。
- キューモード（`EXECUTIONS_MODE=queue`）：`n8n.queue.jobs.waiting`、`.active`、`.completed`、`.failed`（残してありますが未検証です。テストは通常モードで行いました）。
- `n8n.nodejs.eventloop_lag_p99`、`n8n.nodejs.heap_used`、`n8n.process.resident_memory`、`n8n.process.cpu_seconds`。

### Temporal

サーバーの `global.metrics.prometheus.listenAddress` を使います（Helm チャートでは 9090、Docker の例では 8000。`url` を調整してください）。所要時間は秒です。

- `temporal.service.requests` と `.errors`（`service_name`、`namespace`、`error_type`）、`temporal.service.latency`（`.p95`）、`temporal.service.pending_requests`。
- `temporal.persistence.requests`、`.errors`、`.latency`。
- タスクキュー（`namespace`、`taskqueue`、`task_type`）：`temporal.task_queue.backlog`、`.backlog_age`（秒）、`.poll_timeouts`。
- ワークフローの結果（`workflowtype`）：`temporal.workflow.success`、`.failed`、`.timeout`、`.terminate`、`.cancel`、`.continued_as_new`、`.schedule_to_close_latency`。テスト中に確認できたのは `terminate` だけで、ほかはそれぞれのイベントが起きたときに現れます。

### GitLab

Omnibus インストール向けに、3 つのプロファイルがあります。GitLab のマシン上のエージェントが読み取ります。

- `gitlab`：Rails と Puma。Puma（`127.0.0.1:8080`）または nginx の背後の `/-/metrics`。エージェントのアドレスを `gitlab_rails['monitoring_whitelist']` に含める必要があります（既定は 127.0.0.0/8）。
- `gitlab_sidekiq`：`sidekiq['metrics_enabled'] = true`（`127.0.0.1:8082`）。
- `gitaly`：`gitaly['configuration'][:prometheus_listen_addr]`（`127.0.0.1:9236`）。

メトリクス：

- `gitlab.http.requests`（`method`、`status`：2xx から 5xx）、`gitlab.http.request_duration`、`gitlab.transaction.duration`、`gitlab.sql.duration`、`gitlab.rails.queue_duration`（秒）。
- `gitlab.db.pool.busy`、`.waiting`、`.size`、`.dead`（`db_config_name`）、`gitlab.redis.requests`、`.exceptions`（`storage`）、`gitlab.sli.rails.requests`、`.errors`、`.apdex_total`、`.apdex_success`。
- `gitlab.puma.running`、`.queued_connections`、`.workers`、`gitlab.ruby.resident_memory`。
- `gitlab_sidekiq.jobs.completion`（`job_status`：`done`、`fail`）、`gitlab_sidekiq.jobs.queue_duration`、`.jobs.running`、`.concurrency`。
- `gitaly.grpc.handled`（`grpc_code`）、`gitaly.pack_objects.in_progress`、`.queued`、`gitaly.concurrency_limiting.queued`、`gitaly.commands.running`。

テストは縮小した設定（Puma はシングルモード、Sidekiq は 5 スレッド、同梱の Prometheus はオフ）で行いましたが、プロファイルは既定の構成にも適用できます。

### SonarQube

`/api/monitoring/metrics`（SonarQube 9.3 以降）を、システムパスコードのヘッダー（`sonar.web.systemPasscode`）または管理者トークンを付けて読み取ります。

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`、`.health.compute_engine`、`.health.elasticsearch`（1 = 稼働中）。
- `sonarqube.compute_engine.pending_tasks`、`.compute_engine.task_duration`、`sonarqube.elasticsearch.disk_usage`（%）、`.disk_free`、`.read_only_indices`、`sonarqube.db.latency`（秒）、`sonarqube.web.api_v1.request_duration`、`.api_v2.request_duration`、`sonarqube.web.uptime_minutes`。

## Java

### Prometheus JMX エクスポーター

Tomcat、Kafka、ActiveMQ、Cassandra は Prometheus メトリクスを公開しません。JMX MBean は、JVM に javaagent としてロードした公式の **Prometheus JMX エクスポーター**で読み取ります。GitHub の `prometheus/jmx_exporter` プロジェクトのリリースから `jmx_prometheus_javaagent-1.7.0.jar` をダウンロードし（SHA-256 の合計値が隣に公開されています。Maven Central は 1.0.1 で止まっています）、製品のルールファイル（後述）を隣に置いて、JVM に次を追加します。

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

ポートの前の `127.0.0.1:` は、エクスポーターをループバックに限定します。各プロファイルは、エクスポーターが公開する JVM メトリクスも残します。`<namespace>.jvm.memory.used`、`.memory.committed`、`.memory.max`（`area`：`heap`、`nonheap`）、`<namespace>.jvm.gc.collection`（`.count`、`.sum`）、`.jvm.threads.current`、`.jvm.threads.deadlocked`、`.jvm.classes.loaded`、`<namespace>.process.cpu_seconds`、`.process.open_fds`、`<namespace>.jmx.scrape_error`（1 = 読み取れない MBean がある）、`.jmx.scrape_duration` です。

ルールは、読み取る MBean を絞り込みます（`includeObjectNames`）。Kafka や Cassandra を丸ごとスクレイプすると JVM の負荷が大きく、数千の系列が生成されます。

### Apache Tomcat

`bin/setenv.sh` に次を書きます：`CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`。

```yaml
# HYPHA rules for Apache Tomcat (Prometheus JMX exporter, javaagent 1.x).
lowercaseOutputName: true
lowercaseOutputLabelNames: true
includeObjectNames:
  - "Catalina:type=GlobalRequestProcessor,*"
  - "Catalina:type=ThreadPool,*"
  - "Catalina:type=Manager,*"
rules:
  - pattern: 'Catalina<type=GlobalRequestProcessor, name="?([^",>]+)"?><>(requestCount|errorCount|bytesReceived|bytesSent|processingTime):'
    name: tomcat_requestprocessor_$2_total
    labels:
      connector: "$1"
    type: COUNTER
  - pattern: 'Catalina<type=GlobalRequestProcessor, name="?([^",>]+)"?><>maxTime:'
    name: tomcat_requestprocessor_maxtime
    labels:
      connector: "$1"
    type: GAUGE
  - pattern: 'Catalina<type=ThreadPool, name="?([^",>]+)"?><>(currentThreadCount|currentThreadsBusy|maxThreads|connectionCount|maxConnections):'
    name: tomcat_threadpool_$2
    labels:
      connector: "$1"
    type: GAUGE
  - pattern: 'Catalina<type=Manager, host=([^,>]+), context=([^,>]+)><>(activeSessions|maxActiveSessions):'
    name: tomcat_session_$3
    labels:
      vhost: "$1"
      context: "$2"
    type: GAUGE
  - pattern: 'Catalina<type=Manager, host=([^,>]+), context=([^,>]+)><>(rejectedSessions|expiredSessions|sessionCounter):'
    name: tomcat_session_$3_total
    labels:
      vhost: "$1"
      context: "$2"
    type: COUNTER
```

- コネクターごと（`connector`）：`tomcat.requests`、`tomcat.errors`、`tomcat.bytes_received`、`.bytes_sent`、`tomcat.processing_time`（毎秒あたりのミリ秒）、`tomcat.max_time`、`tomcat.threads.current`、`.busy`、`.max`、`tomcat.connections.current`、`.max`。
- アプリケーションごと（`context`）：`tomcat.sessions.active`、`.max_active`、`.created`、`.expired`、`.rejected`。

### Apache Kafka

ブローカーを起動する前に `KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` を設定します。Kafka のツール（`kafka-*.sh`）も `KAFKA_OPTS` を読み取ります。空の `KAFKA_OPTS=` を付けて実行してください。そうしないと、エクスポーターのポートを奪ってしまいます。

```yaml
# HYPHA rules for Apache Kafka 3.x/4.x (KRaft or ZooKeeper), Prometheus JMX exporter 1.x.
lowercaseOutputName: true
lowercaseOutputLabelNames: true
includeObjectNames:
  - "kafka.server:type=BrokerTopicMetrics,*"
  - "kafka.server:type=ReplicaManager,*"
  - "kafka.server:type=KafkaRequestHandlerPool,*"
  - "kafka.controller:type=KafkaController,*"
  - "kafka.controller:type=ControllerStats,*"
  - "kafka.network:type=RequestMetrics,name=TotalTimeMs,*"
  - "kafka.network:type=RequestMetrics,name=RequestsPerSec,*"
  - "kafka.network:type=SocketServer,*"
  - "kafka.log:type=LogFlushStats,*"
rules:
  - pattern: 'kafka.server<type=BrokerTopicMetrics, name=(MessagesInPerSec|BytesInPerSec|BytesOutPerSec|BytesRejectedPerSec|FailedProduceRequestsPerSec|FailedFetchRequestsPerSec|TotalProduceRequestsPerSec|TotalFetchRequestsPerSec)><>Count:'
    name: kafka_server_brokertopicmetrics_$1_total
    type: COUNTER
  - pattern: 'kafka.server<type=ReplicaManager, name=(UnderReplicatedPartitions|UnderMinIsrPartitionCount|AtMinIsrPartitionCount|OfflineReplicaCount|PartitionCount|LeaderCount)><>Value:'
    name: kafka_server_replicamanager_$1
    type: GAUGE
  - pattern: 'kafka.server<type=ReplicaManager, name=(IsrShrinksPerSec|IsrExpandsPerSec)><>Count:'
    name: kafka_server_replicamanager_$1_total
    type: COUNTER
  - pattern: 'kafka.server<type=KafkaRequestHandlerPool, name=RequestHandlerAvgIdlePercent><>OneMinuteRate:'
    name: kafka_server_requesthandler_avg_idle_percent
    type: GAUGE
  - pattern: 'kafka.controller<type=KafkaController, name=(ActiveControllerCount|OfflinePartitionsCount|GlobalTopicCount|GlobalPartitionCount|PreferredReplicaImbalanceCount|ActiveBrokerCount|FencedBrokerCount)><>Value:'
    name: kafka_controller_$1
    type: GAUGE
  - pattern: 'kafka.controller<type=ControllerStats, name=(UncleanLeaderElectionsPerSec|LeaderElectionRateAndTimeMs)><>Count:'
    name: kafka_controller_stats_$1_total
    type: COUNTER
  - pattern: 'kafka.network<type=RequestMetrics, name=TotalTimeMs, request=(Produce|FetchConsumer|FetchFollower|Metadata|OffsetCommit)><>(Mean|99thPercentile):'
    name: kafka_network_request_totaltimems_$2
    labels:
      request: "$1"
    type: GAUGE
  - pattern: 'kafka.network<type=RequestMetrics, name=RequestsPerSec, request=(Produce|FetchConsumer|FetchFollower|Metadata|OffsetCommit), version=(\d+)><>Count:'
    name: kafka_network_requests_total
    labels:
      request: "$1"
      version: "$2"
    type: COUNTER
  - pattern: 'kafka.network<type=SocketServer, name=NetworkProcessorAvgIdlePercent><>Value:'
    name: kafka_network_processor_avg_idle_percent
    type: GAUGE
  - pattern: 'kafka.log<type=LogFlushStats, name=LogFlushRateAndTimeMs><>Count:'
    name: kafka_log_flushes_total
    type: COUNTER
  - pattern: 'kafka.log<type=LogFlushStats, name=LogFlushRateAndTimeMs><>99thPercentile:'
    name: kafka_log_flush_time_ms_p99
    type: GAUGE
```

- ブローカー（全トピック）：`kafka.broker.messages_in`、`.bytes_in`、`.bytes_out`、`.bytes_rejected`、`.produce.requests`、`.produce.failed`、`.fetch.requests`、`.fetch.failed`。
- レプリケーション：`kafka.replication.under_replicated_partitions`、`.under_min_isr_partitions`、`.offline_replicas`、`.partitions`、`.leaders`、`.isr_shrinks`、`.isr_expands`。
- コントローラー：`kafka.controller.active`（アクティブなコントローラーで 1）、`.offline_partitions`、`.topics`、`.partitions`、`.active_brokers`、`.fenced_brokers`、`.unclean_leader_elections`。
- リクエスト（`request`：Produce、FetchConsumer、FetchFollower、Metadata、OffsetCommit）：`kafka.request.count`、`kafka.request.total_time.mean` と `.p99`（ミリ秒）。アイドル率：`kafka.network.processor_avg_idle`、`kafka.request_handler.avg_idle`（割合、1 = アイドル）。`kafka.log.flushes`、`kafka.log.flush_time.p99`。

コンシューマーのラグは、ブローカーではなくコンシューマー側で読み取ります。

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS`（`bin/setenv` または環境変数）：この値はスクリプトの値を置き換えるため、メモリとログインの設定は残してください。例：`-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`。`activemq producer`、`consumer` などのコマンドも `ACTIVEMQ_OPTS` を読み取ります。それらには、javaagent を含まない値を与えてください。

```yaml
# HYPHA rules for Apache ActiveMQ Classic 5.x/6.x (Prometheus JMX exporter 1.x). The internal
# advisory destinations (ActiveMQ.Advisory.*) are left out.
lowercaseOutputName: true
lowercaseOutputLabelNames: true
includeObjectNames:
  - "org.apache.activemq:type=Broker,brokerName=*"
  - "org.apache.activemq:type=Broker,brokerName=*,destinationType=*,destinationName=*"
rules:
  - pattern: 'org.apache.activemq<type=Broker, brokerName=([^,>]+), destinationType=(Queue|Topic), destinationName=((?!ActiveMQ\.Advisory)[^,>]+)><>(QueueSize|ConsumerCount|ProducerCount|InFlightCount|MemoryPercentUsage|AverageEnqueueTime):'
    name: activemq_destination_$4
    labels:
      broker: "$1"
      destination_type: "$2"
      destination: "$3"
    type: GAUGE
  - pattern: 'org.apache.activemq<type=Broker, brokerName=([^,>]+), destinationType=(Queue|Topic), destinationName=((?!ActiveMQ\.Advisory)[^,>]+)><>(EnqueueCount|DequeueCount|ExpiredCount|DispatchCount):'
    name: activemq_destination_$4_total
    labels:
      broker: "$1"
      destination_type: "$2"
      destination: "$3"
    type: COUNTER
  - pattern: 'org.apache.activemq<type=Broker, brokerName=([^,>]+)><>(MemoryPercentUsage|StorePercentUsage|TempPercentUsage|CurrentConnectionsCount|TotalConsumerCount|TotalProducerCount|TotalMessageCount):'
    name: activemq_broker_$2
    labels:
      broker: "$1"
    type: GAUGE
  - pattern: 'org.apache.activemq<type=Broker, brokerName=([^,>]+)><>(TotalEnqueueCount|TotalDequeueCount):'
    name: activemq_broker_$2_total
    labels:
      broker: "$1"
    type: COUNTER
```

- ブローカー（`broker`）：`activemq.broker.memory_usage`、`.store_usage`、`.temp_usage`（上限に対する %。100 % になるとプロデューサーはブロックされます）、`.connections`、`.consumers`、`.producers`、`.messages`、`.enqueued`、`.dequeued`。
- キューとトピック（`destination`、`destination_type`）。内部のアドバイザリー宛先 `ActiveMQ.Advisory.*` は除きます：`activemq.destination.size`、`.consumers`、`.producers`、`.in_flight`、`.memory_usage`、`.average_enqueue_time`、`.enqueued`、`.dequeued`、`.dispatched`、`.expired`。

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"`（`cassandra-env.sh` が読み取ります）。クライアントリクエストのレイテンシーはマイクロ秒です。

```yaml
# HYPHA rules for Apache Cassandra 4.x/5.x (Prometheus JMX exporter 1.x). Client request
# latencies in microseconds (Cassandra timers).
lowercaseOutputName: true
lowercaseOutputLabelNames: true
includeObjectNames:
  - "org.apache.cassandra.metrics:type=ClientRequest,*"
  - "org.apache.cassandra.metrics:type=Storage,*"
  - "org.apache.cassandra.metrics:type=Compaction,*"
  - "org.apache.cassandra.metrics:type=ThreadPools,*"
  - "org.apache.cassandra.metrics:type=DroppedMessage,*"
  - "org.apache.cassandra.metrics:type=Client,*"
  - "org.apache.cassandra.metrics:type=Cache,*"
  - "org.apache.cassandra.metrics:type=CommitLog,*"
rules:
  - pattern: 'org.apache.cassandra.metrics<type=ClientRequest, scope=(Read|Write|CASRead|CASWrite|RangeSlice), name=Latency><>Count:'
    name: cassandra_clientrequest_requests_total
    labels:
      scope: "$1"
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=ClientRequest, scope=(Read|Write|CASRead|CASWrite|RangeSlice), name=Latency><>(Mean|99thPercentile):'
    name: cassandra_clientrequest_latency_$2
    labels:
      scope: "$1"
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=ClientRequest, scope=(Read|Write|CASRead|CASWrite|RangeSlice), name=(Timeouts|Unavailables|Failures)><>Count:'
    name: cassandra_clientrequest_$2_total
    labels:
      scope: "$1"
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=Storage, name=(Load|TotalHintsInProgress)><>Count:'
    name: cassandra_storage_$1
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=Storage, name=(Exceptions|TotalHints)><>Count:'
    name: cassandra_storage_$1_total
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=Compaction, name=(PendingTasks)><>Value:'
    name: cassandra_compaction_$1
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=Compaction, name=(CompletedTasks)><>Value:'
    name: cassandra_compaction_$1_total
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=Compaction, name=(BytesCompacted)><>Count:'
    name: cassandra_compaction_$1_total
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=ThreadPools, path=(\w+), scope=(\w+), name=(ActiveTasks|PendingTasks)><>Value:'
    name: cassandra_threadpools_$3
    labels:
      path: "$1"
      pool: "$2"
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=ThreadPools, path=(\w+), scope=(\w+), name=(TotalBlockedTasks)><>Count:'
    name: cassandra_threadpools_$3_total
    labels:
      path: "$1"
      pool: "$2"
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=DroppedMessage, scope=(\w+), name=Dropped><>Count:'
    name: cassandra_droppedmessage_dropped_total
    labels:
      message_type: "$1"
    type: COUNTER
  - pattern: 'org.apache.cassandra.metrics<type=Client, name=(connectedNativeClients)><>Value:'
    name: cassandra_client_$1
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=Cache, scope=(KeyCache|RowCache|CounterCache), name=(HitRate|Size|Capacity)><>Value:'
    name: cassandra_cache_$2
    labels:
      cache: "$1"
    type: GAUGE
  - pattern: 'org.apache.cassandra.metrics<type=CommitLog, name=(PendingTasks|TotalCommitLogSize)><>Value:'
    name: cassandra_commitlog_$1
    type: GAUGE
```

- クライアントリクエスト（`scope`：Read、Write、CASRead、CASWrite、RangeSlice）：`cassandra.client_request.count`、`.latency.mean`、`.latency.p99`、`.timeouts`、`.unavailables`、`.failures`。
- `cassandra.storage.load`、`.exceptions`、`.hints`、`cassandra.compaction.pending_tasks`、`.completed_tasks`、`.bytes_compacted`、`cassandra.thread_pools.pending_tasks`、`.active_tasks`、`.blocked_tasks`（`pool`）、`cassandra.dropped_messages`、`cassandra.client.connected_native_clients`、`cassandra.cache.hit_rate`（`cache`）、`cassandra.commitlog.pending_tasks`。

### Apache Solr（ネイティブメトリクス）

Solr 9 と 10 は、エクスポーターなしで、`/solr/admin/metrics?wt=prometheus` に Prometheus 形式でメトリクスを公開します（Solr 10 には読み取れる JMX MBean が残っていません）。Solr 10 は OpenTelemetry の名前、Solr 9 は `solr_metrics_*` の名前を使います。両方とも残してあります。

- Solr 10（`core`、`category`）：`solr.core.requests`、`solr.core.request_errors`、`solr.core.request_time`（ミリ秒、`.p95`）、`solr.core.num_docs`、`solr.core.index_size_mb`、`solr.core.segments`、`solr.core.cache.lookups`（`result`：hit、miss）、`solr.core.update.docs_pending`、`solr.cores`、`solr.disk_space_mb`、`solr.jvm.memory.used`（`jvm_memory_type`）、`solr.jvm.gc.duration`、`solr.jvm.threads`。
- Solr 9：`solr.metrics.core.requests`（`type`：requests、errors、timeouts など）、`solr.metrics.core.request_time`（ミリ秒、サマリー）、`solr.metrics.core.index_size`、`solr.metrics.core.searcher_documents`、`solr.metrics.jetty.responses`（`status`）、`solr.metrics.node.cores`。

### WildFly（ネイティブメトリクス）

WildFly は、エクスポーターなしで、管理インターフェース（9990、`metrics` サブシステム）の `/metrics` にメトリクスを公開します。Undertow、データソース、トランザクションの統計は、`-Dwildfly.statistics-enabled=true`（またはサブシステムごとの `statistics-enabled`）で取得できます。javaagent としての JMX エクスポーターは、WildFly 42 では起動しません（JBoss LogManager との競合）。ネイティブのエンドポイントを使ってください。

- Undertow（`http_listener`、`https_listener`）：`wildfly.undertow.requests`、`.errors`、`.max_processing_time`（秒）。
- データソース（`data_source`）：`wildfly.datasource.pool.active`、`.available`、`.in_use`、`.idle`、`.max_used`、`.wait_count`、`.timed_out`、`.average_get_time`（ミリ秒）。
- トランザクション：`wildfly.transactions.started`、`.committed`、`.aborted`、`.timed_out`、`.application_rollbacks`、`.resource_rollbacks`、`.inflight`。
- `wildfly.jvm.memory.heap_used`、`.heap_max`、`.nonheap_used`、`wildfly.jvm.threads`、`wildfly.jvm.gc.collections`、`wildfly.process.cpu_load`、`wildfly.ee.hung_threads`。

## Kubernetes

これらの製品はクラスターの内部で動作します。すでにクラスターを読み取っているエージェント（[Kubernetes](/ja/docs/kubernetes/)を参照）で宣言し、サービスのアドレスを指定します。例：

```yaml
integrations:
  openmetrics:
    - profile: cert_manager
      url: http://cert-manager.cert-manager.svc:9402
    - profile: velero
      url: http://velero.velero.svc:8085
    - profile: argocd
      url: http://argocd-metrics.argocd.svc:8082
    - profile: argocd_repo_server
      url: http://argocd-repo-server.argocd.svc:8084
    - profile: keda
      url: http://keda-operator.keda.svc:8080
```

使い捨ての k3s 1.35 クラスター（k3d）でテストし、ポートフォワード経由で読み取りました。

### cert-manager

Helm チャートで `prometheus.enabled=true` を指定します（サービスは 9402）。

- `cert_manager.certificate.ready`（`condition`：True、False、Unknown。`namespace`、`name`、`issuer_name`）、`cert_manager.clusterissuer.ready`、`cert_manager.issuer.ready`。
- `cert_manager.certificate.expiration_timestamp` と `.renewal_timestamp`：Unix タイムスタンプ（秒）、`cert_manager.clock_time`（cert-manager の時計）、`cert_manager.controller.sync_calls`（`controller`）。

有効期限はタイムスタンプとして公開されます。HYPHA はそのまま表示し、**cert-manager の証明書が準備できていない**テンプレートが、発行または更新に失敗したときにアラートを出します。

### Velero

Velero サーバーの、8085 の `/metrics` を読み取ります（チャートの `metrics.enabled`）。

- `velero.backup.attempts`、`.success`、`.failure`、`.partial_failure`、`.validation_failure`（毎秒）、`velero.backup.last_status`（`schedule`。1 = 成功、0 = 失敗）、`velero.backups`、`velero.backup.items_errors`。
- `velero.backup_location.available`（`backup_location_name`。0 = ストレージに到達できない）、`velero.restore.success`、`.failed`、`.partial_failure`。
- `velero.backup.last_successful_timestamp`（最後に成功したバックアップのタイムスタンプ）：残してありますが、ストレージ不足でバックアップが失敗したテスト中には確認できませんでした。

### Argo CD

- `argocd`：アプリケーションコントローラー、8082（`argocd-metrics` サービス）。`argocd.app.info` はアプリケーションごとに 1 で、ラベルが状態を表します。`name`、`health_status`（Healthy、Progressing、Degraded、Missing など）、`sync_status`（Synced、OutOfSync、Unknown）。`argocd.app.syncs`（`phase`）、`argocd.app.reconcile`（秒）、`argocd.app.orphaned_resources`、`argocd.cluster.connection_status`、`.api_resource_objects`、`.cache_age`。
- `argocd_repo_server`：リポジトリサーバー、8084。`argocd_repo_server.git.requests`（`request_type`：fetch、ls-remote）、`.git.request_duration`、`.pending_requests`。

### Linkerd

メッシュに参加している各 Pod のプロキシは、`:4191/metrics` でメトリクスを公開します。メッシュ全体を見るには、`linkerd-viz` の Prometheus（`/federate?match[]={job="linkerd-proxy"}`）を指定するほうが適しています。同じ名前で、`namespace` と `deployment` ラベルが付いて返されます（未検証です。テストでは 1 つのプロキシを読み取りました）。

- `linkerd.requests`（`direction`：inbound、outbound）、`linkerd.responses`（`classification`：success、failure。`status_code`）、`linkerd.response_latency`（ミリ秒、`.p95`）。
- `linkerd.tcp.open_connections`、`.opens`、`.closes`、`linkerd.inbound.authz_allowed` と `.authz_denied`、`linkerd.identity.cert_expiration_timestamp`、`linkerd.identity.cert_refreshes`（`result`）。

### KEDA

KEDA オペレーターの、8080 の `/metrics` を読み取ります（チャートの `prometheus.operator.enabled=true`）。

- `keda.scaler.errors`（`namespace`、`scaledobject`、`scaler`）、`keda.scaled_object.errors`、`keda.scaler.active`、`keda.scaler.metrics_value`、`keda.scaler.metrics_latency`（秒）、`keda.scale_loop_latency`（秒）、`keda.scaled_object.paused`、`keda.resources.registered`、`keda.triggers.registered`。

## モニターテンプレート

**モニター › 新しいモニター › テンプレートから**を開きます。

- **汎用収集**：応答しないソフトウェア（`instance_name` ごと）、JMX スクレイプの失敗。
- **インフラ**：Consul クラスターの異常、Vault のシール、リーダーのいない etcd、etcd のディスクが遅すぎる。
- **ネットワーク**：CoreDNS の SERVFAIL 応答、Traefik のアップストリームサーバーのダウン、Envoy のアップストリーム 5xx エラー、Kong がデータベースに到達できない、Kong のアップストリームターゲットの異常。
- **データベース**：CockroachDB のレンジの利用不能またはレプリカ不足、Cassandra のタイムアウトとレプリカの利用不能、Cassandra のコンパクションの遅れ、ScyllaDB の飽和、ScyllaDB の書き込み失敗。
- **メッセージキュー**：Kafka のパーティションのレプリカ不足またはオフライン、ActiveMQ ブローカーのメモリまたはストアの飽和、ActiveMQ のキューの滞留、Pulsar のバックログ、Celery ワーカーのオフライン、Celery タスクの失敗。
- **アプリケーション**：Temporal のタスクキューの滞留、Temporal の永続化エラー、n8n ワークフローの失敗、GitLab の 5xx エラー、Puma で待機しているリクエスト、Sidekiq ジョブの失敗、SonarQube コンポーネントのダウン、SonarQube の Elasticsearch のディスク。
- **Web**：Tomcat のエラー、WildFly のエラーとタイムアウトしたトランザクション。**検索**：Solr のリクエストエラー。
- **Kubernetes**：cert-manager の証明書が準備できていない、最後の Velero バックアップの失敗、Velero のストレージに到達できない、Argo CD アプリケーションの劣化または非同期、Linkerd メッシュでの失敗レスポンス、KEDA スケーラーのエラー。

## すぐに使えるダッシュボード

**ダッシュボード › カタログ**：製品ごとにダッシュボードが 1 つあります（Consul、Vault、etcd、CoreDNS、Traefik、Envoy、Kong、CockroachDB、n8n、Temporal、Celery、Tomcat、Kafka、ActiveMQ、Cassandra、Solr、WildFly、Pulsar、ScyllaDB、SonarQube、GitLab、cert-manager、Velero、Argo CD、Linkerd、KEDA）。ワンクリックでインストールでき、その後は他のダッシュボードと同じように編集できます。
