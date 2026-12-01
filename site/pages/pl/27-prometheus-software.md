---
id: prometheus-software
path: /pl/docs/prometheus-software/
title: "Oprogramowanie udostępniające Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Oprogramowanie Prometheus
section: Integracje
order: 27
updated: 2026-11-20
description: "Monitoruj z HYPHA oprogramowanie publikujące metryki Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) oraz oprogramowanie Java przez eksporter Prometheus JMX (Tomcat, Kafka, ActiveMQ, Cassandra)."
lead: "Dwadzieścia dziewięć gotowych profili dla czytnika OpenMetrics agenta: jeden wiersz konfiguracji na produkt, czytelne nazwy metryk, szablony monitorów i pulpit w katalogu dla każdego z nich."
---
## W skrócie

Każdy produkt jest czytany przez [czytnik OpenMetrics](/pl/docs/generic-collection/) agenta z **profilem**, który ustala port, ścieżkę, zachowywane rodziny metryk, ich nazwy w HYPHA i zachowywane etykiety. Profile napisano na podstawie ekspozycji prawdziwych produktów, uruchamianych w kontenerach w środowisku testowym S33D (wersje w ostatniej kolumnie).

| Produkt | Profil | Adres domyślny | Przestrzeń nazw | Przetestowano na |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (standalone) |
| Celery (przez Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 i 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (eksporter JMX) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (eksporter JMX) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (eksporter JMX) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (eksporter JMX) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (kontroler) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repozytoria) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Przetestowano” oznacza, że produkt działał w kontenerze, agent go odczytał i wytworzył opisane tu nazwy. Kilka rodzin metryk udokumentowanych przez producenta, lecz nieobecnych podczas testu (pojawiają się dopiero po swoim zdarzeniu), zachowano i wskazano poniżej.

## Deklarowanie produktu

Jeden wpis na produkt w `integrations.openmetrics`:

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

- `instance_name` to nazwa profilu lub `name`; każda seria niesie także `endpoint`.
- Kontrola `openmetrics.can_connect` przechodzi w stan krytyczny, gdy cel przestaje odpowiadać; szablon **Oprogramowanie nieosiągalne (profil OpenMetrics)** pilnuje jej dla danego `instance_name`.
- Liczniki stają się tempami na sekundę, histogramy i summary dają `.count`, `.sum`, `.avg` i swoje percentyle (`.p50`, `.p95`, `.p99`…).
- Pola `metrics`, `rename`, `labels` i `tags` wpisu rozszerzają profil; `max_series` (2000) ogranicza serie celu.

## Infrastruktura

### HashiCorp Consul

W konfiguracji agenta Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (bez czasu retencji odpowiedź jest pusta). Przy ACL token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (na s), `consul.raft.commit_time` i `consul.raft.leader.last_contact` (summary w ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` i `.state.leader` (wybory).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, etykiety `method` i `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul nie publikuje stanu swoich kontroli kondycji w formacie Prometheus.

### HashiCorp Vault

W konfiguracji Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Token nie jest potrzebny, jeśli listener ma `telemetry { unauthenticated_metrics_access = true }`; w przeciwnym razie potrzebny jest token, którego polityka czyta `sys/metrics` (`bearer_token_file`). Profil celuje w HTTPS, jak produkcyjny Vault.

- `vault.core.unsealed` (0 = zapieczętowany), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Czasy trwania w ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Zachowane, choć niewidziane podczas testu (tryb dev): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (z urządzeniem audytu), `vault.raft.leader.last_contact` (magazyn zintegrowany).

### etcd

Port klienta 2379 lub adres z `--listen-metrics-urls` (`http://127.0.0.1:2381` w kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Baza danych: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Dysk (histogramy, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Sieć: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (etykieta `to`, klastry wieloczłonkowe), `etcd.grpc.handled` według `grpc_code`.

## Sieć

### CoreDNS

Wtyczka `prometheus :9153` w Corefile.

- `coredns.requests` (etykiety `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Pamięć podręczna: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Przekazywanie: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) lub `coredns.forward.*` (wersje wcześniejsze).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; punkt wejścia `traefik` (8080) serwuje metryki, albo ten ustawiony przez `--metrics.prometheus.entryPoint`. Etykiety routerów i usług z `addRoutersLabels` i `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = kontrola kondycji w błędzie), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (znacznik czasu, etykieta `cn`).

### Envoy Proxy

Interfejs administracyjny (`admin`, 9901), ścieżka `/stats/prometheus`. Czasy trwania w milisekundach.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` i `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Wtyczka `prometheus` włączona (globalnie lub dla usługi; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` ustawione na `true`), odczyt na listenerze statusu (`status_listen = 0.0.0.0:8100`) lub w Admin API. Opóźnienia w milisekundach.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` i `.total`.

## Bazy danych

### CockroachDB

`/_status/vars` na porcie HTTP (8080), przez HTTPS, chyba że `--insecure` (`ca_file` wskazujące CA klastra), bez uwierzytelniania. Ekspozycja jest duża (≈ 1,8 MB): wystarczy `interval: 30s`. Opóźnienia w nanosekundach.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Etykiety `node_id` i `store`.

### ScyllaDB

`/metrics` na porcie 9180. Serie są sumowane po wszystkich rdzeniach (etykieta `shard` jest odrzucana); opóźnienia koordynatora w mikrosekundach.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normalny), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` i `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Kolejki wiadomości

### Apache Pulsar

`/metrics/` brokera (port HTTP 8080). Agregaty brokera i każdej przestrzeni nazw Pulsara: etykieta `topic` jest odrzucana, więc kolejny temat nie oznacza kolejnej serii.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (wiadomości/s), `.throughput_in`, `.throughput_out` (bajty/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Dla każdej przestrzeni nazw (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (przez Flower)

Flower publikuje metryki workerów pod `/metrics` (5555). Workery muszą wysyłać swoje zdarzenia (`celery worker -E` lub `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` według `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) i `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplikacje

### n8n

`N8N_METRICS=true`. Wykonania workflow z `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, dla każdego workflow z `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (na s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Tryb kolejki (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (zachowane, nieprzetestowane: test działał w trybie zwykłym).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

`global.metrics.prometheus.listenAddress` serwera (9090 w chartcie Helm, 8000 w przykładach Docker: dostosuj `url`). Czasy trwania w sekundach.

- `temporal.service.requests` i `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Kolejki zadań (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Wyniki workflow (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Podczas testu widziano tylko `terminate`; pozostałe pojawiają się wraz ze swoim zdarzeniem.

### GitLab

Trzy profile dla instalacji Omnibus, czytane przez agenta na maszynie GitLab:

- `gitlab`: Rails i Puma, `/-/metrics` na Puma (`127.0.0.1:8080`) lub za nginx; adres agenta musi znajdować się w `gitlab_rails['monitoring_whitelist']` (domyślnie 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metryki:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Test działał z obniżonymi ustawieniami (Puma w trybie pojedynczym, 5 wątków Sidekiq, wbudowany Prometheus wyłączony); profil obowiązuje również dla konfiguracji domyślnej.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 i nowszy), czytane z nagłówkiem systemowego passcode (`sonar.web.systemPasscode`) lub tokenem administratora:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = działa).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Eksporter Prometheus JMX

Tomcat, Kafka, ActiveMQ i Cassandra nie publikują metryk Prometheus: ich MBeany JMX czyta oficjalny **eksporter Prometheus JMX**, ładowany jako javaagent w JVM. Pobierz `jmx_prometheus_javaagent-1.7.0.jar` z wydań projektu `prometheus/jmx_exporter` na GitHubie (suma SHA-256 jest publikowana obok; Maven Central kończy się na 1.0.1), umieść obok niego plik reguł produktu (poniżej), a następnie dodaj do JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` przed portem zatrzymuje eksporter na pętli zwrotnej (loopback). Każdy profil zachowuje także metryki JVM publikowane przez eksporter: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = MBeany nieczytelne), `.jmx.scrape_duration`.

Reguły ograniczają czytane MBeany (`includeObjectNames`): pełne skanowanie Kafki lub Cassandry jest kosztowne dla JVM i daje tysiące serii.

### Apache Tomcat

W `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Dla każdego konektora (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms na s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Dla każdej aplikacji (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` przed uruchomieniem brokera. Narzędzia Kafki (`kafka-*.sh`) również czytają `KAFKA_OPTS`: uruchamiaj je z pustym `KAFKA_OPTS=`, w przeciwnym razie zajmą port eksportera.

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

- Broker (wszystkie tematy): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikacja: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Kontroler: `kafka.controller.active` (1 na aktywnym kontrolerze), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Żądania (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` i `.p99` (ms). Bezczynność: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (ułamek, 1 = bezczynny). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Opóźnienie konsumentów (consumer lag) odczytuje się u konsumentów, a nie w brokerze.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (w `bin/setenv` lub w środowisku): wartość zastępuje wartość ze skryptu, więc zachowaj ustawienia pamięci i logowania, na przykład `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Polecenia `activemq producer`, `consumer`… również czytają `ACTIVEMQ_OPTS`: podaj im wartość bez javaagenta.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% limitów; przy 100 % producenci są blokowani), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Kolejki i tematy (`destination`, `destination_type`), bez miejsc docelowych `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (czytane przez `cassandra-env.sh`). Opóźnienia żądań klientów w mikrosekundach.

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

- Żądania klientów (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (metryki natywne)

Solr 9 i 10 publikują swoje metryki w formacie Prometheus pod `/solr/admin/metrics?wt=prometheus`, bez eksportera (Solr 10 nie ma już MBeanów JMX do odczytu). Solr 10 używa nazw OpenTelemetry, Solr 9 nazw `solr_metrics_*`: zachowano oba zestawy.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, summary), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (metryki natywne)

WildFly publikuje swoje metryki pod `/metrics` interfejsu zarządzania (9990, subsystem `metrics`), bez eksportera. Statystyki Undertow, datasource'ów i transakcji z `-Dwildfly.statistics-enabled=true` (lub `statistics-enabled` dla każdego subsystemu). Eksporter JMX jako javaagent nie startuje w WildFly 42 (konflikt z JBoss LogManager): właściwą drogą jest endpoint natywny.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasource'y (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transakcje: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Te produkty działają wewnątrz klastra: zadeklaruj je w agencie, który już czyta klaster (zobacz [Kubernetes](/pl/docs/kubernetes/)), z adresem ich usługi, na przykład:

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

Przetestowano je w jednorazowym klastrze k3s 1.35 (k3d), czytanym przez przekierowanie portów.

### cert-manager

Chart Helm z `prometheus.enabled=true` (usługa na 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` i `.renewal_timestamp`: znaczniki czasu Unix (sekundy), `cert_manager.clock_time` (zegar cert-manager), `cert_manager.controller.sync_calls` (`controller`).

Wygaśnięcie jest publikowane jako znacznik czasu: HYPHA pokazuje je bez zmian, a szablon **Certyfikat cert-manager niegotowy** alarmuje, gdy wystawienie lub odnowienie się nie powiedzie.

### Velero

Serwer Velero, `/metrics` na 8085 (`metrics.enabled` w chartcie).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (na s), `velero.backup.last_status` (`schedule`; 1 = udana, 0 = nieudana), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = magazyn nieosiągalny), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (znacznik czasu ostatniej udanej kopii zapasowej): zachowane, niewidziane podczas testu, w którym kopia zapasowa nie powiodła się z braku magazynu.

### Argo CD

- `argocd`: kontroler aplikacji, 8082 (usługa `argocd-metrics`). `argocd.app.info` wynosi 1 dla każdej aplikacji, a jego etykiety niosą stan: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: serwer repozytoriów, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Proxy każdego pod objętego siatką publikuje swoje metryki pod `:4191/metrics`. Dla całej siatki lepiej wskazać Prometheus `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), który zwraca te same nazwy z etykietami `namespace` i `deployment` (nieprzetestowane: test czytał jeden proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` i `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operator KEDA, `/metrics` na 8080 (`prometheus.operator.enabled=true` w chartcie).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Szablony monitorów

W **Monitory › Nowy › Z szablonu**:

- **Zbieranie ogólne**: oprogramowanie nieosiągalne (według `instance_name`), skanowanie JMX w błędzie.
- **Infrastruktura**: niezdrowy klaster Consul, zapieczętowany Vault, etcd bez lidera, zbyt wolny dysk etcd.
- **Sieć**: odpowiedzi SERVFAIL CoreDNS, serwer upstream Traefik niedostępny, błędy 5xx upstream Envoy, Kong nie może połączyć się ze swoją bazą danych, niezdrowy cel upstream Kong.
- **Bazy danych**: niedostępne lub niedostatecznie zreplikowane zakresy CockroachDB, przekroczenia czasu i niedostępne repliki Cassandra, opóźnione kompakcje Cassandra, nasycony ScyllaDB, nieudane zapisy ScyllaDB.
- **Kolejki wiadomości**: niedostatecznie zreplikowane lub offline partycje Kafka, nasycona pamięć lub magazyn brokera ActiveMQ, narastająca kolejka ActiveMQ, backlog Pulsar, worker Celery offline, nieudane zadania Celery.
- **Aplikacje**: starzejąca się kolejka zadań Temporal, błędy persystencji Temporal, nieudane workflow n8n, błędy 5xx GitLab, żądania oczekujące w Puma, nieudane zadania Sidekiq, komponent SonarQube niedostępny, dysk Elasticsearch SonarQube.
- **WWW**: błędy Tomcat, błędy WildFly i transakcje po przekroczeniu czasu; **Wyszukiwanie**: błędy żądań Solr.
- **Kubernetes**: certyfikat cert-manager niegotowy, ostatnia kopia zapasowa Velero nieudana, magazyn Velero nieosiągalny, aplikacja Argo CD w stanie degradacji lub niezsynchronizowana, odpowiedzi w błędzie w siatce Linkerd, scalery KEDA w błędzie.

## Gotowe pulpity

**Pulpity › Katalog**: jeden pulpit na produkt (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), instalowany jednym kliknięciem, a następnie edytowalny jak każdy pulpit.
