---
id: prometheus-software
path: /ko/docs/prometheus-software/
title: "Prometheus를 공개하는 소프트웨어: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Prometheus 지원 소프트웨어
section: 통합
order: 27
updated: 2026-11-20
description: "Prometheus 메트릭을 공개하는 소프트웨어(Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA)와 Prometheus JMX 익스포터를 통한 Java 소프트웨어(Tomcat, Kafka, ActiveMQ, Cassandra)를 HYPHA로 모니터링해요."
lead: 에이전트의 OpenMetrics 리더용으로 바로 쓸 수 있는 프로필을 29가지 준비했어요. 제품마다 설정은 한 줄이고, 정리된 메트릭 이름, 모니터 템플릿, 카탈로그 대시보드가 함께 제공돼요.
---
## 한눈에 보기

각 제품은 에이전트의 [OpenMetrics 리더](/ko/docs/generic-collection/)가 **프로필**을 사용해 읽어요. 프로필은 포트, 경로, 남길 패밀리, HYPHA에서의 이름, 남길 레이블을 정해 줘요. 프로필은 S33D 테스트 환경에서 컨테이너로 실행한 실제 제품의 출력을 기준으로 작성했어요(버전은 마지막 열).

| 제품 | 프로필 | 기본 주소 | 네임스페이스 | 검증 대상 |
|---|---|---|---|---|
| HashiCorp Consul | `consul` | `http://127.0.0.1:8500/v1/agent/metrics?format=prometheus` | `consul.*` | Consul 2.1.0 버전 |
| HashiCorp Vault | `vault` | `https://127.0.0.1:8200/v1/sys/metrics?format=prometheus` | `vault.*` | Vault 2.2.2 버전 |
| etcd | `etcd` | `http://127.0.0.1:2379/metrics` | `etcd.*` | etcd 3.6.5 버전 |
| CoreDNS | `coredns` | `http://127.0.0.1:9153/metrics` | `coredns.*` | CoreDNS 1.12.4 버전 |
| Traefik Proxy | `traefik` | `http://127.0.0.1:8080/metrics` | `traefik.*` | Traefik 3.7.19 버전 |
| Envoy Proxy | `envoy` | `http://127.0.0.1:9901/stats/prometheus` | `envoy.*` | Envoy 1.36.13 버전 |
| Kong Gateway | `kong` | `http://127.0.0.1:8100/metrics` | `kong.*` | Kong 3.9.4 버전 |
| CockroachDB | `cockroachdb` | `https://127.0.0.1:8080/_status/vars` | `cockroachdb.*` | CockroachDB 26.4.1 버전 |
| ScyllaDB | `scylla` | `http://127.0.0.1:9180/metrics` | `scylla.*` | ScyllaDB 2026.3.6 버전 |
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (단독 실행) 버전 |
| Celery (Flower 경유) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 버전 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 버전 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 버전 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 버전 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 버전 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 버전 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 버전 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 및 9.11.0 버전 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 버전 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX 익스포터) | `tomcat.*` | Tomcat 11.0.29 버전 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX 익스포터) | `kafka.*` | Kafka 4.3.1 (KRaft) 버전 |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX 익스포터) | `activemq.*` | ActiveMQ 6.2.0 버전 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX 익스포터) | `cassandra.*` | Cassandra 5.0.9 버전 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) 버전 |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) 버전 |
| Argo CD (컨트롤러) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) 버전 |
| Argo CD (리포지토리) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) 버전 |
| Linkerd (프록시) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) 버전 |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) 버전 |

"검증됨"은 제품을 컨테이너로 실행했고, 에이전트가 읽어서 여기에 적은 이름이 만들어졌다는 뜻이에요. 벤더가 문서화했지만 테스트 중에는 나타나지 않은 패밀리(해당 이벤트가 일어난 뒤에야 나타나는 것)는 남겨 두었고, 아래에서 따로 짚어요.

## 제품 선언하기

제품마다 `integrations.openmetrics`에 항목을 하나씩 써요.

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

- `instance_name`은 프로필 이름 또는 `name`이에요. 모든 시리즈에는 `endpoint`도 붙어요.
- `openmetrics.can_connect` 점검은 대상이 응답하지 않으면 심각 상태가 돼요. **응답하지 않는 소프트웨어(OpenMetrics 프로필)** 템플릿이 지정한 `instance_name`에 대해 이를 감시해요.
- 카운터는 초당 비율이 되고, 히스토그램과 서머리는 `.count`, `.sum`, `.avg`와 백분위수(`.p50`, `.p95`, `.p99` 등)를 만들어요.
- 항목의 `metrics`, `rename`, `labels`, `tags`로 프로필을 확장할 수 있어요. `max_series`(2,000)는 대상 하나의 시리즈 수 상한이에요.

## 인프라

### HashiCorp Consul

Consul 에이전트 설정에 `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`를 써요(보존 시간이 없으면 응답이 비어 있어요). ACL을 쓴다면 `agent:read` 토큰을 써요(`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- 카탈로그: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply`(초당), `consul.raft.commit_time`과 `consul.raft.leader.last_contact`(밀리초 서머리: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate`와 `.state.leader`(선출).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request`(밀리초, 레이블 `method`와 `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul은 상태 점검의 결과를 Prometheus 형식으로 공개하지 않아요.

### HashiCorp Vault

Vault 설정에 `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`를 써요. 리스너에 `telemetry { unauthenticated_metrics_access = true }`가 있으면 토큰이 필요 없고, 없으면 정책으로 `sys/metrics`를 읽을 수 있는 토큰을 써요(`bearer_token_file`). 프로필은 운영 환경의 Vault처럼 HTTPS를 대상으로 해요.

- `vault.core.unsealed`(0 = 봉인됨), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- 밀리초 단위 소요 시간(`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- 테스트 중(개발 모드)에는 확인하지 못했지만 남겨 둔 것: `vault.audit.log_request_failure`, `vault.audit.log_response_failure`(감사 장치가 있을 때), `vault.raft.leader.last_contact`(통합 스토리지).

### etcd

클라이언트 포트 2379 또는 `--listen-metrics-urls` 주소(kubeadm에서는 `http://127.0.0.1:2381`)를 써요.

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- 데이터베이스: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- 디스크(히스토그램, 초): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. 네트워크: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures`(레이블 `to`, 멤버가 여러 개인 클러스터), `grpc_code`별 `etcd.grpc.handled`.

## 네트워크

### CoreDNS

Corefile에 `prometheus :9153` 플러그인을 써요.

- `coredns.requests`(레이블 `server`, `zone`, `type`), `coredns.responses`(`rcode`), `coredns.request_duration`(초, `.p95`).
- 캐시: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. 포워딩: `coredns.proxy.request_duration`(CoreDNS 1.11 이상) 또는 `coredns.forward.*`(이전 버전).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`를 지정해요. 메트릭은 `traefik` 엔트리포인트(8080) 또는 `--metrics.prometheus.entryPoint`로 지정한 엔트리포인트에서 제공돼요. 라우터와 서비스 레이블은 `addRoutersLabels`와 `addServicesLabels`로 붙어요.

- `traefik.entrypoint.requests`(`code`, `entrypoint`), `traefik.entrypoint.request_duration`(초), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up`(`service`, `url`. 0 = 상태 점검 실패), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after`(타임스탬프, 레이블 `cn`).

### Envoy Proxy

관리 인터페이스(`admin`, 9901)의 `/stats/prometheus` 경로를 읽어요. 소요 시간은 밀리초예요.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- 업스트림(`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx`(`envoy_response_code_class`: 2, 4, 5 등), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy`와 `.total`.
- 다운스트림(`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`, `envoy.listener.downstream.cx_active`.

### Kong Gateway

`prometheus` 플러그인을 켜요(전역 또는 서비스별. `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics`를 `true`로 설정). 상태 리스너(`status_listen = 0.0.0.0:8100`) 또는 Admin API에서 읽어요. 지연 시간은 밀리초예요.

- `kong.http.requests`(`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency`(`.p95`), `kong.bandwidth`(`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health`(`upstream`, `target`, `state`), `kong.nginx.connections`(`state`), `kong.memory.shared_dict.used`와 `.total`.

## 데이터베이스

### CockroachDB

HTTP 포트(8080)의 `/_status/vars`를 읽어요. `--insecure`가 아니면 HTTPS로(`ca_file`에 클러스터 CA 지정), 인증은 필요 없어요. 출력이 커서(약 1.8 MB) `interval: 30s`면 충분해요. 지연 시간은 나노초예요.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. 레이블은 `node_id`와 `store`예요.

### ScyllaDB

9180번 포트의 `/metrics`를 읽어요. 시리즈는 모든 코어에 걸쳐 합산되고(`shard` 레이블은 제거돼요), 코디네이터 지연 시간은 마이크로초예요.

- `scylla.reactor.utilization`(%), `scylla.node.operation_mode`(3 = 정상), `scylla.gossip.live`.
- `scylla.coordinator.read_latency`와 `.write_latency`(`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors`(`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## 메시지 큐

### Apache Pulsar

브로커의 `/metrics/`(HTTP 포트 8080)를 읽어요. 브로커와 Pulsar 네임스페이스별 집계예요. `topic` 레이블은 제거되므로 토픽이 하나 늘어도 시리즈는 늘지 않아요.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out`(메시지/초), `.throughput_in`, `.throughput_out`(바이트/초), `.msg_backlog`, `.storage_size`, `.publish_latency`(밀리초, `.p99`).
- 네임스페이스별(`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used`(`area`), `pulsar.jvm.gc.collection`.

### Celery(Flower 사용)

Flower는 워커의 메트릭을 `/metrics`(5555)로 공개해요. 워커가 이벤트를 보내도록 설정해야 해요(`celery worker -E` 또는 `worker_send_task_events = True`).

- `celery.worker.online`(`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `type`(`task-received`, `task-started`, `task-succeeded`, `task-failed` 등)과 `task`별 `celery.events`, `celery.task.runtime`(초, `.p95`), `celery.task.prefetch_time`.

## 애플리케이션

### n8n

`N8N_METRICS=true`를 설정해요. 워크플로 실행은 `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`로, 워크플로별 집계는 `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`로 가져와요.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed`(초당), `n8n.workflow.execution_duration`(`status`, `.p95`).
- 큐 모드(`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed`(남겨 뒀지만 검증하지 않았어요. 테스트는 일반 모드로 했어요).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

서버의 `global.metrics.prometheus.listenAddress`를 써요(Helm 차트에서는 9090, Docker 예제에서는 8000. `url`을 맞춰 주세요). 소요 시간은 초예요.

- `temporal.service.requests`와 `.errors`(`service_name`, `namespace`, `error_type`), `temporal.service.latency`(`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- 태스크 큐(`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age`(초), `.poll_timeouts`.
- 워크플로 결과(`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. 테스트 중에는 `terminate`만 확인했고, 나머지는 해당 이벤트가 일어나면 나타나요.

### GitLab

Omnibus 설치용 프로필이 세 가지 있어요. GitLab 머신의 에이전트가 읽어요.

- `gitlab`: Rails와 Puma. Puma(`127.0.0.1:8080`) 또는 nginx 뒤의 `/-/metrics`. 에이전트의 주소가 `gitlab_rails['monitoring_whitelist']`에 있어야 해요(기본값은 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true`(`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]`(`127.0.0.1:9236`).

메트릭:

- `gitlab.http.requests`(`method`, `status`: 2xx에서 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration`(초).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead`(`db_config_name`), `gitlab.redis.requests`, `.exceptions`(`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion`(`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled`(`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

테스트는 줄인 설정(Puma는 싱글 모드, Sidekiq은 스레드 5개, 번들 Prometheus는 끔)으로 했지만, 프로필은 기본 구성에도 적용돼요.

### SonarQube

`/api/monitoring/metrics`(SonarQube 9.3 이상)를 시스템 패스코드 헤더(`sonar.web.systemPasscode`) 또는 관리자 토큰과 함께 읽어요.

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch`(1 = 정상 동작).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage`(%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency`(초), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Prometheus JMX 익스포터

Tomcat, Kafka, ActiveMQ, Cassandra는 Prometheus 메트릭을 공개하지 않아요. JMX MBean은 JVM에 javaagent로 로드한 공식 **Prometheus JMX 익스포터**가 읽어요. GitHub의 `prometheus/jmx_exporter` 프로젝트 릴리스에서 `jmx_prometheus_javaagent-1.7.0.jar`를 내려받고(SHA-256 합계가 옆에 공개돼 있어요. Maven Central은 1.0.1에서 멈춰 있어요), 제품의 규칙 파일(아래)을 그 옆에 둔 다음 JVM에 다음을 추가해요.

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

포트 앞의 `127.0.0.1:`는 익스포터를 루프백에만 열어 둬요. 각 프로필은 익스포터가 공개하는 JVM 메트릭도 남겨요. `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max`(`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection`(`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error`(1 = 읽을 수 없는 MBean이 있음), `.jmx.scrape_duration`이에요.

규칙은 읽을 MBean을 제한해요(`includeObjectNames`). Kafka나 Cassandra를 통째로 스크레이프하면 JVM에 부담이 크고 수천 개의 시리즈가 만들어져요.

### Apache Tomcat

`bin/setenv.sh`에 다음을 써요: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- 커넥터별(`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time`(초당 밀리초), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- 애플리케이션별(`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

브로커를 시작하기 전에 `KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"`를 설정해요. Kafka 도구(`kafka-*.sh`)도 `KAFKA_OPTS`를 읽어요. 빈 `KAFKA_OPTS=`를 붙여 실행하세요. 그렇지 않으면 익스포터의 포트를 가로채요.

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

- 브로커(모든 토픽): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- 복제: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- 컨트롤러: `kafka.controller.active`(활성 컨트롤러에서 1), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- 요청(`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean`과 `.p99`(밀리초). 유휴율: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle`(비율, 1 = 유휴). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

컨슈머 랙은 브로커가 아니라 컨슈머 쪽에서 읽어요.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS`(`bin/setenv` 또는 환경 변수): 이 값은 스크립트의 값을 대체하므로 메모리와 로그인 설정은 그대로 두세요. 예: `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. `activemq producer`, `consumer` 등의 명령도 `ACTIVEMQ_OPTS`를 읽어요. 이 명령들에는 javaagent가 없는 값을 주세요.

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

- 브로커(`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage`(한도 대비 %. 100 %가 되면 프로듀서가 차단돼요), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- 큐와 토픽(`destination`, `destination_type`). 내부 어드바이저리 대상 `ActiveMQ.Advisory.*`는 제외해요: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"`(`cassandra-env.sh`가 읽어요). 클라이언트 요청 지연 시간은 마이크로초예요.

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

- 클라이언트 요청(`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks`(`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate`(`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr(자체 메트릭)

Solr 9과 10은 익스포터 없이 `/solr/admin/metrics?wt=prometheus`에 Prometheus 형식으로 메트릭을 공개해요(Solr 10에는 읽을 JMX MBean이 남아 있지 않아요). Solr 10은 OpenTelemetry 이름을, Solr 9은 `solr_metrics_*` 이름을 써요. 둘 다 남겨 뒀어요.

- Solr 10(`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time`(밀리초, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups`(`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used`(`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests`(`type`: requests, errors, timeouts 등), `solr.metrics.core.request_time`(밀리초, 서머리), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses`(`status`), `solr.metrics.node.cores`.

### WildFly(자체 메트릭)

WildFly는 익스포터 없이 관리 인터페이스(9990, `metrics` 서브시스템)의 `/metrics`에 메트릭을 공개해요. Undertow, 데이터소스, 트랜잭션 통계는 `-Dwildfly.statistics-enabled=true`(또는 서브시스템별 `statistics-enabled`)로 가져와요. javaagent로 쓰는 JMX 익스포터는 WildFly 42에서 시작되지 않아요(JBoss LogManager와 충돌). 자체 엔드포인트를 쓰세요.

- Undertow(`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time`(초).
- 데이터소스(`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time`(밀리초).
- 트랜잭션: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

이 제품들은 클러스터 안에서 실행돼요. 이미 클러스터를 읽고 있는 에이전트([Kubernetes](/ko/docs/kubernetes/) 참고)에서 선언하고, 서비스 주소를 지정해요. 예:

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

일회용 k3s 1.35 클러스터(k3d)에서 테스트했고, 포트 포워딩으로 읽었어요.

### cert-manager

Helm 차트에서 `prometheus.enabled=true`를 지정해요(서비스는 9402).

- `cert_manager.certificate.ready`(`condition`은 True, False, Unknown 중 하나예요. `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp`와 `.renewal_timestamp`: Unix 타임스탬프(초), `cert_manager.clock_time`(cert-manager의 시계), `cert_manager.controller.sync_calls`(`controller`).

만료 시각은 타임스탬프로 공개돼요. HYPHA는 그대로 보여 주고, **cert-manager 인증서가 준비되지 않음** 템플릿이 발급이나 갱신에 실패하면 경보를 울려요.

### Velero

Velero 서버의 8085번 포트 `/metrics`를 읽어요(차트의 `metrics.enabled`).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure`(초당), `velero.backup.last_status`(`schedule`. 1 = 성공, 0 = 실패), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available`(`backup_location_name`. 0 = 스토리지에 도달할 수 없음), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp`(마지막으로 성공한 백업의 타임스탬프): 남겨 뒀지만, 스토리지가 없어서 백업이 실패한 테스트 중에는 확인하지 못했어요.

### Argo CD

- `argocd`: 애플리케이션 컨트롤러, 8082(`argocd-metrics` 서비스). `argocd.app.info`는 애플리케이션마다 1이고, 레이블이 상태를 나타내요. `name`, `health_status`(Healthy, Progressing, Degraded, Missing 등), `sync_status`(Synced, OutOfSync, Unknown). `argocd.app.syncs`(`phase`), `argocd.app.reconcile`(초), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: 리포지토리 서버, 8084. `argocd_repo_server.git.requests`(`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

메시에 포함된 각 파드의 프록시는 `:4191/metrics`로 메트릭을 공개해요. 메시 전체를 보려면 `linkerd-viz`의 Prometheus(`/federate?match[]={job="linkerd-proxy"}`)를 가리키는 편이 나아요. 같은 이름에 `namespace`와 `deployment` 레이블이 붙어서 돌아와요(검증하지 않았어요. 테스트에서는 프록시 하나를 읽었어요).

- `linkerd.requests`(`direction`: inbound, outbound), `linkerd.responses`(`classification`: success, failure. `status_code`), `linkerd.response_latency`(밀리초, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed`와 `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes`(`result`).

### KEDA

KEDA 오퍼레이터의 8080번 포트 `/metrics`를 읽어요(차트의 `prometheus.operator.enabled=true`).

- `keda.scaler.errors`(`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency`(초), `keda.scale_loop_latency`(초), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## 모니터 템플릿

**모니터 › 새 모니터 › 템플릿에서**를 열어요.

- **일반 수집**: 응답하지 않는 소프트웨어(`instance_name`별), JMX 스크레이프 실패.
- **인프라**: Consul 클러스터 이상, Vault 봉인, 리더가 없는 etcd, etcd 디스크가 너무 느림.
- **네트워크**: CoreDNS SERVFAIL 응답, Traefik 업스트림 서버 다운, Envoy 업스트림 5xx 오류, Kong이 데이터베이스에 연결할 수 없음, Kong 업스트림 타깃 이상.
- **데이터베이스**: CockroachDB 레인지 사용 불가 또는 복제본 부족, Cassandra 타임아웃과 사용 불가 복제본, Cassandra 컴팩션 지연, ScyllaDB 포화, ScyllaDB 쓰기 실패.
- **메시지 큐**: Kafka 파티션의 복제본 부족 또는 오프라인, ActiveMQ 브로커 메모리 또는 스토어 포화, ActiveMQ 큐 적체, Pulsar 백로그, Celery 워커 오프라인, Celery 작업 실패.
- **애플리케이션**: Temporal 태스크 큐 적체, Temporal 영속성 오류, n8n 워크플로 실패, GitLab 5xx 오류, Puma에서 대기 중인 요청, Sidekiq 작업 실패, SonarQube 구성 요소 다운, SonarQube Elasticsearch 디스크.
- **웹**: Tomcat 오류, WildFly 오류와 시간 초과된 트랜잭션. **검색**: Solr 요청 오류.
- **Kubernetes**: cert-manager 인증서가 준비되지 않음, 마지막 Velero 백업 실패, Velero 스토리지에 도달할 수 없음, Argo CD 애플리케이션 저하 또는 동기화 안 됨, Linkerd 메시의 실패 응답, KEDA 스케일러 오류.

## 바로 쓸 수 있는 대시보드

**대시보드 › 카탈로그**: 제품마다 대시보드가 하나씩 있어요(Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA). 한 번 클릭으로 설치하고, 이후에는 다른 대시보드처럼 편집할 수 있어요.
