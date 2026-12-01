---
id: prometheus-software
path: /zh/docs/prometheus-software/
title: "暴露 Prometheus 指标的软件：Consul、Vault、Traefik、Kafka、GitLab、Argo CD……"
nav: Prometheus 软件
section: 集成
order: 27
updated: 2026-11-20
description: 用 HYPHA 监控发布 Prometheus 指标的软件（Consul、Vault、etcd、CoreDNS、Traefik、Envoy、Kong、CockroachDB、ScyllaDB、Pulsar、Celery、n8n、Temporal、GitLab、SonarQube、Solr、WildFly、cert-manager、Velero、Argo CD、Linkerd、KEDA），以及通过 Prometheus JMX exporter 监控 Java 软件（Tomcat、Kafka、ActiveMQ、Cassandra）。
lead: 为 Agent 的 OpenMetrics 读取器准备的二十九个现成配置文件：每个产品一行配置，指标名称清晰，每个都有监控器模板和目录仪表板。
---
## 概览

每个产品都由 Agent 的 [OpenMetrics 读取器](/zh/docs/generic-collection/)通过一个**配置文件**读取，该配置文件设定端口、路径、保留的指标族、它们的 HYPHA 名称以及保留的标签。这些配置文件是根据真实产品的暴露内容编写的，产品在 S33D 测试环境的容器中运行（版本见最后一列）。

| 产品 | 配置文件 | 默认地址 | 命名空间 | 测试版本 |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1（standalone） |
| Celery（通过 Flower） | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0、Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab（Rails、Puma） | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab（Sidekiq） | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab（Gitaly） | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 和 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics`（JMX exporter） | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics`（JMX exporter） | `kafka.*` | Kafka 4.3.1（KRaft） |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics`（JMX exporter） | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics`（JMX exporter） | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3（k3s 1.35） |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2（k3s 1.35） |
| Argo CD（controller） | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2（k3s 1.35） |
| Argo CD（仓库） | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2（k3s 1.35） |
| Linkerd（proxy） | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2（k3s 1.35） |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1（k3s 1.35） |

“已测试”指产品在容器中运行，Agent 读取了它，并生成了此处所述的名称。少数厂商文档中记载但测试期间未出现的指标族（它们只在相应事件发生后才会出现）予以保留，并在下文中指出。

## 声明产品

在 `integrations.openmetrics` 中为每个产品添加一个条目：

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

- `instance_name` 是配置文件名称，或 `name`；每个序列还带有 `endpoint`。
- 当目标停止响应时，`openmetrics.can_connect` 检查变为严重；**软件不可达（OpenMetrics 配置文件）**模板会针对给定的 `instance_name` 监视它。
- 计数器变为每秒速率，直方图和摘要给出 `.count`、`.sum`、`.avg` 及其百分位数（`.p50`、`.p95`、`.p99` 等）。
- 条目中的 `metrics`、`rename`、`labels` 和 `tags` 用于扩展配置文件；`max_series`（2 000）限制目标的序列数。

## 基础设施

### HashiCorp Consul

在 Consul Agent 配置中：`telemetry { prometheus_retention_time = "60s" disable_hostname = true }`（没有保留时间时响应为空）。启用 ACL 时，需要 `agent:read` 令牌（`bearer_token_file`）。

- `consul.server.is_leader`、`consul.autopilot.healthy`、`consul.autopilot.failure_tolerance`、`consul.members.servers`、`consul.members.clients`。
- 目录：`consul.catalog.nodes`、`.catalog.services`、`.catalog.service_instances`、`consul.kv.entries`。
- Raft：`consul.raft.apply`（每秒）、`consul.raft.commit_time` 和 `consul.raft.leader.last_contact`（以毫秒为单位的摘要：`.p50`、`.p90`、`.p99`）、`consul.raft.state.candidate` 和 `.state.leader`（选举）。
- `consul.rpc.request`、`consul.rpc.request_error`、`consul.http.request`（毫秒，标签 `method` 和 `path`）、`consul.kvs.apply`、`consul.runtime.alloc`、`consul.runtime.goroutines`、`consul.agent.tls_cert_expiry`。

Consul 不以 Prometheus 格式发布其健康检查的状态。

### HashiCorp Vault

在 Vault 配置中：`telemetry { prometheus_retention_time = "60s" disable_hostname = true }`。如果监听器设置了 `telemetry { unauthenticated_metrics_access = true }`，则无需令牌，否则需要一个其策略可读取 `sys/metrics` 的令牌（`bearer_token_file`）。该配置文件面向 HTTPS，与生产环境的 Vault 一致。

- `vault.core.unsealed`（0 = 已密封）、`vault.core.active`、`vault.core.performance_standby`、`vault.core.in_flight_requests`。
- 以毫秒为单位的耗时（`.count`、`.p50`、`.p90`、`.p99`）：`vault.core.handle_request`、`.core.handle_login_request`、`.core.check_token`、`vault.barrier.get`、`vault.barrier.put`。
- `vault.expire.num_leases`、`vault.expire.num_irrevocable_leases`、`vault.token.count_by_ttl`、`vault.identity.entity_count`、`vault.runtime.alloc`、`vault.runtime.goroutines`。
- 保留但测试期间（开发模式）未见到：`vault.audit.log_request_failure`、`vault.audit.log_response_failure`（需要审计设备）、`vault.raft.leader.last_contact`（集成存储）。

### etcd

客户端端口 2379，或 `--listen-metrics-urls` 指定的地址（kubeadm 为 `http://127.0.0.1:2381`）。

- `etcd.server.has_leader`、`etcd.server.is_leader`、`etcd.server.leader_changes`、`etcd.server.proposals.failed`、`.proposals.pending`、`.proposals.committed`、`.proposals.applied`、`etcd.server.slow_apply`、`etcd.server.heartbeat_failures`。
- 数据库：`etcd.db.size`、`etcd.db.size_in_use`、`etcd.server.quota_backend`、`etcd.mvcc.keys`、`etcd.mvcc.put`、`.range`、`.txn`、`.delete`。
- 磁盘（直方图，秒）：`etcd.disk.wal_fsync.p99`、`etcd.disk.backend_commit.p99`。网络：`etcd.network.peer_round_trip`、`etcd.network.peer_sent_failures`（标签 `to`，多成员集群）、按 `grpc_code` 统计的 `etcd.grpc.handled`。

## 网络

### CoreDNS

在 Corefile 中启用 `prometheus :9153` 插件。

- `coredns.requests`（标签 `server`、`zone`、`type`）、`coredns.responses`（`rcode`）、`coredns.request_duration`（秒，`.p95`）。
- 缓存：`coredns.cache.entries`、`.cache.hits`、`.cache.misses`。转发：`coredns.proxy.request_duration`（CoreDNS ≥ 1.11）或 `coredns.forward.*`（更早的版本）。
- `coredns.panics`、`coredns.reload.failed`、`coredns.process.resident_memory`。

### Traefik Proxy

`--metrics.prometheus=true`；`traefik` 入口点（8080）提供指标，或使用 `--metrics.prometheus.entryPoint` 指定的入口点。通过 `addRoutersLabels` 和 `addServicesLabels` 获得路由器和服务标签。

- `traefik.entrypoint.requests`（`code`、`entrypoint`）、`traefik.entrypoint.request_duration`（秒）、`.requests_bytes`、`.responses_bytes`、`traefik.open_connections`。
- `traefik.service.requests`、`traefik.service.request_duration`、`traefik.service.server_up`（`service`、`url`；0 = 健康检查失败）、`traefik.router.requests`。
- `traefik.config.reloads`、`traefik.config.last_reload_success`、`traefik.tls.certs_not_after`（时间戳，标签 `cn`）。

### Envoy Proxy

管理接口（`admin`，9901），路径 `/stats/prometheus`。耗时单位为毫秒。

- `envoy.server.live`、`envoy.server.state`、`envoy.server.uptime`、`envoy.server.memory.allocated`、`envoy.server.total_connections`、`envoy.server.days_until_first_cert_expiring`。
- 上游（`envoy_cluster_name`）：`envoy.cluster.upstream.rq_total`、`.rq_xx`（`envoy_response_code_class`：2、4、5……）、`.rq_time.p99`、`.cx_active`、`.cx_connect_fail`、`.rq_timeout`、`.rq_retry`、`envoy.cluster.membership.healthy` 和 `.total`。
- 下游（`envoy_http_conn_manager_prefix`）：`envoy.http.downstream.rq_total`、`.rq_xx`、`.rq_time`、`.cx_active`；`envoy.listener.downstream.cx_active`。

### Kong Gateway

启用 `prometheus` 插件（全局或按服务启用；`status_code_metrics`、`latency_metrics`、`bandwidth_metrics`、`upstream_health_metrics` 设为 `true`），在状态监听器（`status_listen = 0.0.0.0:8100`）或 Admin API 上读取。延迟单位为毫秒。

- `kong.http.requests`（`service`、`route`、`code`）、`kong.request_latency`、`kong.upstream_latency`、`kong.kong_latency`（`.p95`）、`kong.bandwidth`（`direction`）。
- `kong.datastore.reachable`、`kong.upstream.target_health`（`upstream`、`target`、`state`）、`kong.nginx.connections`（`state`）、`kong.memory.shared_dict.used` 和 `.total`。

## 数据库

### CockroachDB

HTTP 端口（8080）上的 `/_status/vars`，除非使用 `--insecure`，否则走 HTTPS（`ca_file` 指向集群 CA），无需认证。暴露内容很大（约 1.8 MB）：`interval: 30s` 即可。延迟单位为纳秒。

- `cockroachdb.liveness.live_nodes`、`cockroachdb.ranges.unavailable`、`.ranges.underreplicated`、`.ranges.overreplicated`、`cockroachdb.replicas.*`、`cockroachdb.capacity.total`、`.available`、`.used`。
- SQL：`cockroachdb.sql.conns`、`.select`、`.insert`、`.update`、`.delete`、`.failure`、`.txn.commit`、`.txn.abort`、`cockroachdb.sql.service_latency.p99`、`.exec_latency`、`.txn_latency`。
- `cockroachdb.sys.cpu.combined_normalized`、`cockroachdb.sys.rss`、`cockroachdb.clock_offset.mean_nanos`、`cockroachdb.requests.slow.*`、`cockroachdb.storage.l0_sublevels`、`cockroachdb.admission.io_overload`。标签 `node_id` 和 `store`。

### ScyllaDB

端口 9180 上的 `/metrics`。序列会在所有核心上求和（丢弃 `shard` 标签）；协调器延迟单位为微秒。

- `scylla.reactor.utilization`（%）、`scylla.node.operation_mode`（3 = 正常）、`scylla.gossip.live`。
- `scylla.coordinator.read_latency` 和 `.write_latency`（`.p99`）、`scylla.cql.requests_served`、`.connections`、`.reads`、`.inserts`、`.errors`（`type`）。
- `scylla.database.reads`、`.writes`、`.reads_failed`、`.writes_failed`、`.writes_timedout`、`scylla.cache.row_hits`、`.row_misses`、`scylla.compaction.running`、`.pending`、`scylla.memory.allocated`、`.free`。

## 消息队列

### Apache Pulsar

Broker 的 `/metrics/`（HTTP 端口 8080）。Broker 以及按 Pulsar 命名空间的聚合数据：`topic` 标签被丢弃，因此多一个主题不会多一个序列。

- `pulsar.broker.topics`、`.subscriptions`、`.producers`、`.consumers`、`.rate_in`、`.rate_out`（消息/秒）、`.throughput_in`、`.throughput_out`（字节/秒）、`.msg_backlog`、`.storage_size`、`.publish_latency`（毫秒，`.p99`）。
- 按命名空间（`namespace`）：`pulsar.namespace.topics`、`.msg_backlog`、`.rate_in`、`.rate_out`、`.storage_size`。JVM：`pulsar.jvm.memory.used`（`area`）、`pulsar.jvm.gc.collection`。

### Celery（通过 Flower）

Flower 在 `/metrics`（5555）上发布工作进程的指标。工作进程必须发送其事件（`celery worker -E`，或 `worker_send_task_events = True`）。

- `celery.worker.online`（`worker`）、`celery.worker.executing_tasks`、`celery.worker.prefetched_tasks`。
- 按 `type`（`task-received`、`task-started`、`task-succeeded`、`task-failed` 等）和 `task` 统计的 `celery.events`、`celery.task.runtime`（秒，`.p95`）、`celery.task.prefetch_time`。

## 应用

### n8n

`N8N_METRICS=true`。工作流执行情况需要 `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`，按工作流统计需要 `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`。

- `n8n.workflows.active`、`n8n.workflow.started`、`.success`、`.failed`（每秒）、`n8n.workflow.execution_duration`（`status`、`.p95`）。
- 队列模式（`EXECUTIONS_MODE=queue`）：`n8n.queue.jobs.waiting`、`.active`、`.completed`、`.failed`（保留但未测试：测试在常规模式下运行）。
- `n8n.nodejs.eventloop_lag_p99`、`n8n.nodejs.heap_used`、`n8n.process.resident_memory`、`n8n.process.cpu_seconds`。

### Temporal

服务器的 `global.metrics.prometheus.listenAddress`（Helm chart 中为 9090，Docker 示例中为 8000：请相应调整 `url`）。耗时单位为秒。

- `temporal.service.requests` 和 `.errors`（`service_name`、`namespace`、`error_type`）、`temporal.service.latency`（`.p95`）、`temporal.service.pending_requests`。
- `temporal.persistence.requests`、`.errors`、`.latency`。
- 任务队列（`namespace`、`taskqueue`、`task_type`）：`temporal.task_queue.backlog`、`.backlog_age`（秒）、`.poll_timeouts`。
- 工作流结果（`workflowtype`）：`temporal.workflow.success`、`.failed`、`.timeout`、`.terminate`、`.cancel`、`.continued_as_new`、`.schedule_to_close_latency`。测试期间只见到了 `terminate`；其他的会随相应事件出现。

### GitLab

针对 Omnibus 安装的三个配置文件，由 GitLab 机器上的 Agent 读取：

- `gitlab`：Rails 和 Puma，Puma 上的 `/-/metrics`（`127.0.0.1:8080`）或位于 nginx 之后；Agent 的地址必须在 `gitlab_rails['monitoring_whitelist']` 中（默认为 127.0.0.0/8）。
- `gitlab_sidekiq`：`sidekiq['metrics_enabled'] = true`（`127.0.0.1:8082`）。
- `gitaly`：`gitaly['configuration'][:prometheus_listen_addr]`（`127.0.0.1:9236`）。

指标：

- `gitlab.http.requests`（`method`、`status`：2xx……5xx）、`gitlab.http.request_duration`、`gitlab.transaction.duration`、`gitlab.sql.duration`、`gitlab.rails.queue_duration`（秒）。
- `gitlab.db.pool.busy`、`.waiting`、`.size`、`.dead`（`db_config_name`）、`gitlab.redis.requests`、`.exceptions`（`storage`）、`gitlab.sli.rails.requests`、`.errors`、`.apdex_total`、`.apdex_success`。
- `gitlab.puma.running`、`.queued_connections`、`.workers`、`gitlab.ruby.resident_memory`。
- `gitlab_sidekiq.jobs.completion`（`job_status`：`done`、`fail`）、`gitlab_sidekiq.jobs.queue_duration`、`.jobs.running`、`.concurrency`。
- `gitaly.grpc.handled`（`grpc_code`）、`gitaly.pack_objects.in_progress`、`.queued`、`gitaly.concurrency_limiting.queued`、`gitaly.commands.running`。

测试使用了精简的设置（Puma 单进程模式、5 个 Sidekiq 线程、内置 Prometheus 关闭）；该配置文件同样适用于默认配置。

### SonarQube

`/api/monitoring/metrics`（SonarQube 9.3 及更高版本），使用系统口令请求头（`sonar.web.systemPasscode`）或管理员令牌读取：

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`、`.health.compute_engine`、`.health.elasticsearch`（1 = 正常）。
- `sonarqube.compute_engine.pending_tasks`、`.compute_engine.task_duration`、`sonarqube.elasticsearch.disk_usage`（%）、`.disk_free`、`.read_only_indices`、`sonarqube.db.latency`（秒）、`sonarqube.web.api_v1.request_duration`、`.api_v2.request_duration`、`sonarqube.web.uptime_minutes`。

## Java

### Prometheus JMX exporter

Tomcat、Kafka、ActiveMQ 和 Cassandra 不发布 Prometheus 指标：它们的 JMX MBean 由官方的 **Prometheus JMX exporter** 读取，该 exporter 作为 javaagent 加载到 JVM 中。请从 GitHub 上 `prometheus/jmx_exporter` 项目的发布页下载 `jmx_prometheus_javaagent-1.7.0.jar`（SHA-256 校验和与之一并发布；Maven Central 仅更新到 1.0.1），把对应产品的规则文件（见下文）放在它旁边，然后向 JVM 添加：

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

端口前面的 `127.0.0.1:` 使 exporter 仅监听回环地址。每个配置文件还会保留 exporter 发布的 JVM 指标：`<namespace>.jvm.memory.used`、`.memory.committed`、`.memory.max`（`area`：`heap`、`nonheap`）、`<namespace>.jvm.gc.collection`（`.count`、`.sum`）、`.jvm.threads.current`、`.jvm.threads.deadlocked`、`.jvm.classes.loaded`、`<namespace>.process.cpu_seconds`、`.process.open_fds`、`<namespace>.jmx.scrape_error`（1 = MBean 不可读）、`.jmx.scrape_duration`。

这些规则限定了所读取的 MBean（`includeObjectNames`）：对 Kafka 或 Cassandra 做完整抓取对 JVM 开销很大，并会产生数千个序列。

### Apache Tomcat

在 `bin/setenv.sh` 中：`CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`。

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

- 按连接器（`connector`）：`tomcat.requests`、`tomcat.errors`、`tomcat.bytes_received`、`.bytes_sent`、`tomcat.processing_time`（每秒毫秒数）、`tomcat.max_time`、`tomcat.threads.current`、`.busy`、`.max`、`tomcat.connections.current`、`.max`。
- 按应用（`context`）：`tomcat.sessions.active`、`.max_active`、`.created`、`.expired`、`.rejected`。

### Apache Kafka

启动 broker 之前设置 `KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"`。Kafka 的工具（`kafka-*.sh`）也会读取 `KAFKA_OPTS`：运行它们时请将 `KAFKA_OPTS=` 置空，否则它们会抢占 exporter 的端口。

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

- Broker（所有主题）：`kafka.broker.messages_in`、`.bytes_in`、`.bytes_out`、`.bytes_rejected`、`.produce.requests`、`.produce.failed`、`.fetch.requests`、`.fetch.failed`。
- 复制：`kafka.replication.under_replicated_partitions`、`.under_min_isr_partitions`、`.offline_replicas`、`.partitions`、`.leaders`、`.isr_shrinks`、`.isr_expands`。
- 控制器：`kafka.controller.active`（活动控制器上为 1）、`.offline_partitions`、`.topics`、`.partitions`、`.active_brokers`、`.fenced_brokers`、`.unclean_leader_elections`。
- 请求（`request`：Produce、FetchConsumer、FetchFollower、Metadata、OffsetCommit）：`kafka.request.count`、`kafka.request.total_time.mean` 和 `.p99`（毫秒）。空闲度：`kafka.network.processor_avg_idle`、`kafka.request_handler.avg_idle`（小数，1 = 空闲）。`kafka.log.flushes`、`kafka.log.flush_time.p99`。

消费者滞后需要在消费者端读取，而不是在 broker 中。

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS`（在 `bin/setenv` 或环境变量中）：该值会替换脚本中的默认值，因此请保留内存和登录设置，例如 `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`。`activemq producer`、`consumer` 等命令也会读取 `ACTIVEMQ_OPTS`：请给它们一个不含 javaagent 的值。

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

- Broker（`broker`）：`activemq.broker.memory_usage`、`.store_usage`、`.temp_usage`（占上限的百分比；达到 100 % 时生产者会被阻塞）、`.connections`、`.consumers`、`.producers`、`.messages`、`.enqueued`、`.dequeued`。
- 队列和主题（`destination`、`destination_type`），不含 `ActiveMQ.Advisory.*` 通告目的地：`activemq.destination.size`、`.consumers`、`.producers`、`.in_flight`、`.memory_usage`、`.average_enqueue_time`、`.enqueued`、`.dequeued`、`.dispatched`、`.expired`。

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"`（由 `cassandra-env.sh` 读取）。客户端请求延迟单位为微秒。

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

- 客户端请求（`scope`：Read、Write、CASRead、CASWrite、RangeSlice）：`cassandra.client_request.count`、`.latency.mean`、`.latency.p99`、`.timeouts`、`.unavailables`、`.failures`。
- `cassandra.storage.load`、`.exceptions`、`.hints`、`cassandra.compaction.pending_tasks`、`.completed_tasks`、`.bytes_compacted`、`cassandra.thread_pools.pending_tasks`、`.active_tasks`、`.blocked_tasks`（`pool`）、`cassandra.dropped_messages`、`cassandra.client.connected_native_clients`、`cassandra.cache.hit_rate`（`cache`）、`cassandra.commitlog.pending_tasks`。

### Apache Solr（原生指标）

Solr 9 和 10 在 `/solr/admin/metrics?wt=prometheus` 上以 Prometheus 格式发布其指标，无需 exporter（Solr 10 已没有可读取的 JMX MBean）。Solr 10 使用 OpenTelemetry 名称，Solr 9 使用 `solr_metrics_*` 名称：两套都予以保留。

- Solr 10（`core`、`category`）：`solr.core.requests`、`solr.core.request_errors`、`solr.core.request_time`（毫秒，`.p95`）、`solr.core.num_docs`、`solr.core.index_size_mb`、`solr.core.segments`、`solr.core.cache.lookups`（`result`：hit、miss）、`solr.core.update.docs_pending`、`solr.cores`、`solr.disk_space_mb`、`solr.jvm.memory.used`（`jvm_memory_type`）、`solr.jvm.gc.duration`、`solr.jvm.threads`。
- Solr 9：`solr.metrics.core.requests`（`type`：requests、errors、timeouts 等）、`solr.metrics.core.request_time`（毫秒，摘要）、`solr.metrics.core.index_size`、`solr.metrics.core.searcher_documents`、`solr.metrics.jetty.responses`（`status`）、`solr.metrics.node.cores`。

### WildFly（原生指标）

WildFly 在管理接口（9990，`metrics` 子系统）的 `/metrics` 上发布其指标，无需 exporter。Undertow、数据源和事务统计需要 `-Dwildfly.statistics-enabled=true`（或在各子系统上设置 `statistics-enabled`）。作为 javaagent 的 JMX exporter 无法在 WildFly 42 上启动（与 JBoss LogManager 冲突）：请使用原生端点。

- Undertow（`http_listener`、`https_listener`）：`wildfly.undertow.requests`、`.errors`、`.max_processing_time`（秒）。
- 数据源（`data_source`）：`wildfly.datasource.pool.active`、`.available`、`.in_use`、`.idle`、`.max_used`、`.wait_count`、`.timed_out`、`.average_get_time`（毫秒）。
- 事务：`wildfly.transactions.started`、`.committed`、`.aborted`、`.timed_out`、`.application_rollbacks`、`.resource_rollbacks`、`.inflight`。
- `wildfly.jvm.memory.heap_used`、`.heap_max`、`.nonheap_used`、`wildfly.jvm.threads`、`wildfly.jvm.gc.collections`、`wildfly.process.cpu_load`、`wildfly.ee.hung_threads`。

## Kubernetes

这些产品运行在集群内部：请在已经读取该集群的 Agent 中声明它们（参见 [Kubernetes](/zh/docs/kubernetes/)），并使用其服务的地址，例如：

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

它们是在一个一次性的 k3s 1.35 集群（k3d）中测试的，通过端口转发读取。

### cert-manager

使用 Helm chart 并设置 `prometheus.enabled=true`（服务位于 9402）。

- `cert_manager.certificate.ready`（`condition`：True、False、Unknown；`namespace`、`name`、`issuer_name`）、`cert_manager.clusterissuer.ready`、`cert_manager.issuer.ready`。
- `cert_manager.certificate.expiration_timestamp` 和 `.renewal_timestamp`：Unix 时间戳（秒）、`cert_manager.clock_time`（cert-manager 的时钟）、`cert_manager.controller.sync_calls`（`controller`）。

到期时间以时间戳形式发布：HYPHA 按原样显示，当签发或续期失败时，**cert-manager 证书未就绪**模板会告警。

### Velero

Velero 服务器，8085 上的 `/metrics`（chart 中的 `metrics.enabled`）。

- `velero.backup.attempts`、`.success`、`.failure`、`.partial_failure`、`.validation_failure`（每秒）、`velero.backup.last_status`（`schedule`；1 = 成功，0 = 失败）、`velero.backups`、`velero.backup.items_errors`。
- `velero.backup_location.available`（`backup_location_name`；0 = 存储不可达）、`velero.restore.success`、`.failed`、`.partial_failure`。
- `velero.backup.last_successful_timestamp`（最近一次成功备份的时间戳）：保留但测试期间未见到，因为测试中的备份因缺少存储而失败。

### Argo CD

- `argocd`：应用控制器，8082（`argocd-metrics` 服务）。每个应用的 `argocd.app.info` 为 1，其标签携带状态：`name`、`health_status`（Healthy、Progressing、Degraded、Missing……）、`sync_status`（Synced、OutOfSync、Unknown）。`argocd.app.syncs`（`phase`）、`argocd.app.reconcile`（秒）、`argocd.app.orphaned_resources`、`argocd.cluster.connection_status`、`.api_resource_objects`、`.cache_age`。
- `argocd_repo_server`：仓库服务器，8084。`argocd_repo_server.git.requests`（`request_type`：fetch、ls-remote）、`.git.request_duration`、`.pending_requests`。

### Linkerd

每个已网格化的 Pod 的 proxy 在 `:4191/metrics` 上发布其指标。对于整个网格，建议改为指向 `linkerd-viz` 的 Prometheus（`/federate?match[]={job="linkerd-proxy"}`），它会返回相同的名称并带有 `namespace` 和 `deployment` 标签（未测试：测试读取的是单个 proxy）。

- `linkerd.requests`（`direction`：inbound、outbound）、`linkerd.responses`（`classification`：success、failure；`status_code`）、`linkerd.response_latency`（毫秒，`.p95`）。
- `linkerd.tcp.open_connections`、`.opens`、`.closes`、`linkerd.inbound.authz_allowed` 和 `.authz_denied`、`linkerd.identity.cert_expiration_timestamp`、`linkerd.identity.cert_refreshes`（`result`）。

### KEDA

KEDA operator，8080 上的 `/metrics`（chart 中的 `prometheus.operator.enabled=true`）。

- `keda.scaler.errors`（`namespace`、`scaledobject`、`scaler`）、`keda.scaled_object.errors`、`keda.scaler.active`、`keda.scaler.metrics_value`、`keda.scaler.metrics_latency`（秒）、`keda.scale_loop_latency`（秒）、`keda.scaled_object.paused`、`keda.resources.registered`、`keda.triggers.registered`。

## 监控器模板

在**监控器 › 新建 › 从模板创建**中：

- **通用采集**：软件不可达（按 `instance_name`）、JMX 抓取失败。
- **基础设施**：Consul 集群不健康、Vault 已密封、etcd 没有 leader、etcd 磁盘过慢。
- **网络**：CoreDNS SERVFAIL 响应、Traefik 上游服务器宕机、Envoy 上游 5xx 错误、Kong 无法连接其数据库、Kong 上游目标不健康。
- **数据库**：CockroachDB range 不可用或副本不足、Cassandra 超时和副本不可用、Cassandra 压缩滞后、ScyllaDB 饱和、ScyllaDB 写入失败。
- **消息队列**：Kafka 分区副本不足或离线、ActiveMQ broker 内存或存储饱和、ActiveMQ 队列积压、Pulsar 积压、Celery 工作进程离线、Celery 任务失败。
- **应用**：Temporal 任务队列老化、Temporal 持久化错误、n8n 工作流失败、GitLab 5xx 错误、Puma 中等待的请求、Sidekiq 任务失败、SonarQube 组件宕机、SonarQube Elasticsearch 磁盘。
- **Web**：Tomcat 错误、WildFly 错误和事务超时；**搜索**：Solr 请求错误。
- **Kubernetes**：cert-manager 证书未就绪、Velero 最近一次备份失败、Velero 存储不可达、Argo CD 应用降级或不同步、Linkerd 网格中的失败响应、KEDA scaler 出错。

## 现成的仪表板

**仪表板 › 目录**：每个产品一个仪表板（Consul、Vault、etcd、CoreDNS、Traefik、Envoy、Kong、CockroachDB、n8n、Temporal、Celery、Tomcat、Kafka、ActiveMQ、Cassandra、Solr、WildFly、Pulsar、ScyllaDB、SonarQube、GitLab、cert-manager、Velero、Argo CD、Linkerd、KEDA），一键安装，之后可像任何仪表板一样编辑。
