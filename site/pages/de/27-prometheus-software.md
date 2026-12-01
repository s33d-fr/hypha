---
id: prometheus-software
path: /de/docs/prometheus-software/
title: "Software mit Prometheus-Schnittstelle: Consul, Vault, Traefik, Kafka, GitLab, Argo CD …"
nav: Prometheus-Software
section: Integrationen
order: 27
updated: 2026-11-20
description: Software, die Prometheus-Metriken veröffentlicht (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA), und Java-Software über den Prometheus-JMX-Exporter (Tomcat, Kafka, ActiveMQ, Cassandra) mit HYPHA überwachen.
lead: Neunundzwanzig fertige Profile für den OpenMetrics-Reader des Agents, je Produkt eine Konfigurationszeile, saubere Metriknamen, Monitor-Vorlagen und ein Katalog-Dashboard für jedes.
---
## Auf einen Blick

Jedes Produkt wird vom [OpenMetrics-Reader](/de/docs/generic-collection/) des Agents mit einem **Profil** gelesen, das Port, Pfad, behaltene Familien, ihre HYPHA-Namen und die behaltenen Labels festlegt. Die Profile wurden gegen die Expositionen der echten Produkte geschrieben, die in Containern in einer Testumgebung von S33D liefen (Versionen in der letzten Spalte).

| Produkt | Profil | Standardadresse | Namespace | Getestet auf |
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
| Celery (über Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 und 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX-Exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX-Exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX-Exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX-Exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (Controller) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (Repositories) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (Proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Getestet“ heißt: Das Produkt lief in einem Container, der Agent las es aus und erzeugte die hier beschriebenen Namen. Einige vom Hersteller dokumentierte Familien, die beim Test fehlten (sie erscheinen erst nach ihrem Ereignis), wurden beibehalten und sind unten kenntlich gemacht.

## Ein Produkt deklarieren

Ein Eintrag pro Produkt in `integrations.openmetrics`:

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

- `instance_name` ist der Profilname oder `name`; jede Serie trägt außerdem `endpoint`.
- Die Prüfung `openmetrics.can_connect` wird kritisch, wenn das Ziel nicht mehr antwortet; die Vorlage **Software nicht erreichbar (OpenMetrics-Profil)** überwacht sie für einen gegebenen `instance_name`.
- Counter werden zu Raten pro Sekunde, Histogramme und Summaries ergeben `.count`, `.sum`, `.avg` und ihre Perzentile (`.p50`, `.p95`, `.p99` …).
- `metrics`, `rename`, `labels` und `tags` des Eintrags erweitern das Profil; `max_series` (2.000) begrenzt die Serien eines Ziels.

## Infrastruktur

### HashiCorp Consul

In der Konfiguration des Consul-Agents: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (ohne Aufbewahrungszeit ist die Antwort leer). Mit ACLs ein Token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (pro s), `consul.raft.commit_time` und `consul.raft.leader.last_contact` (Summaries in ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` und `.state.leader` (Wahlen).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, Labels `method` und `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul veröffentlicht den Status seiner Health Checks nicht im Prometheus-Format.

### HashiCorp Vault

In der Vault-Konfiguration: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Kein Token nötig, wenn der Listener `telemetry { unauthenticated_metrics_access = true }` hat, sonst ein Token, dessen Policy `sys/metrics` liest (`bearer_token_file`). Das Profil zielt wie ein Vault in Produktion auf HTTPS.

- `vault.core.unsealed` (0 = versiegelt), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Dauern in ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Beibehalten, beim Test (Dev-Modus) aber nicht gesehen: `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (mit einem Audit-Gerät), `vault.raft.leader.last_contact` (integrierter Speicher).

### etcd

Client-Port 2379 oder die Adresse aus `--listen-metrics-urls` (`http://127.0.0.1:2381` bei kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Datenbank: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Datenträger (Histogramme, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Netzwerk: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (Label `to`, Cluster mit mehreren Mitgliedern), `etcd.grpc.handled` nach `grpc_code`.

## Netzwerk

### CoreDNS

Plugin `prometheus :9153` im Corefile.

- `coredns.requests` (Labels `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Cache: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Weiterleitung: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) oder `coredns.forward.*` (frühere Versionen).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; der Entrypoint `traefik` (8080) liefert die Metriken, oder der mit `--metrics.prometheus.entryPoint` festgelegte. Router- und Service-Labels mit `addRoutersLabels` und `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = fehlschlagende Health Check), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (Zeitstempel, Label `cn`).

### Envoy Proxy

Admin-Schnittstelle (`admin`, 9901), Pfad `/stats/prometheus`. Dauern in Millisekunden.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5 …), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` und `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Plugin `prometheus` aktiviert (global oder pro Service; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` auf `true`), gelesen am Status-Listener (`status_listen = 0.0.0.0:8100`) oder an der Admin-API. Latenzen in Millisekunden.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` und `.total`.

## Datenbanken

### CockroachDB

`/_status/vars` am HTTP-Port (8080), über HTTPS, sofern nicht `--insecure` (`ca_file` zeigt auf die CA des Clusters), keine Authentifizierung. Die Exposition ist groß (≈ 1,8 MB): `interval: 30s` genügt. Latenzen in Nanosekunden.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Labels `node_id` und `store`.

### ScyllaDB

`/metrics` auf Port 9180. Die Serien werden über alle Kerne summiert (das Label `shard` entfällt); Coordinator-Latenzen in Mikrosekunden.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normal), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` und `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Message Queues

### Apache Pulsar

Das `/metrics/` des Brokers (HTTP-Port 8080). Aggregate pro Broker und pro Pulsar-Namespace: Das Label `topic` entfällt, ein weiteres Topic bedeutet also keine weitere Serie.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (Nachrichten/s), `.throughput_in`, `.throughput_out` (Bytes/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Pro Namespace (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (über Flower)

Flower veröffentlicht die Metriken der Worker unter `/metrics` (5555). Die Worker müssen ihre Ereignisse senden (`celery worker -E` oder `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` nach `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed` …) und `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Anwendungen

### n8n

`N8N_METRICS=true`. Workflow-Ausführungen mit `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, pro Workflow mit `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (pro s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Queue-Modus (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (beibehalten, nicht getestet: Der Test lief im regulären Modus).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

Die `global.metrics.prometheus.listenAddress` des Servers (9090 im Helm-Chart, 8000 in den Docker-Beispielen: passen Sie `url` an). Dauern in Sekunden.

- `temporal.service.requests` und `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Task Queues (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Workflow-Ergebnisse (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Beim Test wurde nur `terminate` gesehen; die anderen erscheinen mit ihrem Ereignis.

### GitLab

Drei Profile für eine Omnibus-Installation, vom Agent auf der GitLab-Maschine gelesen:

- `gitlab`: Rails und Puma, `/-/metrics` auf Puma (`127.0.0.1:8080`) oder hinter nginx; die Adresse des Agents muss in `gitlab_rails['monitoring_whitelist']` stehen (standardmäßig 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metriken:

- `gitlab.http.requests` (`method`, `status`: 2xx … 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Der Test lief mit reduzierten Einstellungen (Puma im Single-Modus, 5 Sidekiq-Threads, mitgeliefertes Prometheus aus); das Profil gilt ebenso für die Standardkonfiguration.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 und neuer), gelesen mit dem Header des System-Passcodes (`sonar.web.systemPasscode`) oder einem Administrator-Token:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = up).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Der Prometheus-JMX-Exporter

Tomcat, Kafka, ActiveMQ und Cassandra veröffentlichen keine Prometheus-Metriken: Ihre JMX-MBeans werden vom offiziellen **Prometheus-JMX-Exporter** gelesen, der als Javaagent in die JVM geladen wird. Laden Sie `jmx_prometheus_javaagent-1.7.0.jar` aus den Releases des Projekts `prometheus/jmx_exporter` auf GitHub herunter (die SHA-256-Summe steht daneben; Maven Central endet bei 1.0.1), legen Sie die Regeldatei des Produkts (unten) daneben und ergänzen Sie dann die JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` vor dem Port hält den Exporter auf dem Loopback. Jedes Profil behält außerdem die vom Exporter veröffentlichten JVM-Metriken: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = MBeans unlesbar), `.jmx.scrape_duration`.

Die Regeln beschränken die gelesenen MBeans (`includeObjectNames`): Ein vollständiger Scrape von Kafka oder Cassandra ist für die JVM teuer und liefert Tausende Serien.

### Apache Tomcat

In `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Pro Connector (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms pro s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Pro Anwendung (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` vor dem Start des Brokers. Die Werkzeuge von Kafka (`kafka-*.sh`) lesen ebenfalls `KAFKA_OPTS`: Führen Sie sie mit leerem `KAFKA_OPTS=` aus, sonst belegen sie den Port des Exporters.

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

- Broker (alle Topics): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikation: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controller: `kafka.controller.active` (1 auf dem aktiven Controller), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Anfragen (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` und `.p99` (ms). Leerlauf: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (Bruchteil, 1 = Leerlauf). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Der Consumer-Lag wird bei den Consumern gelesen, nicht im Broker.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (in `bin/setenv` oder in der Umgebung): Der Wert ersetzt den des Skripts, behalten Sie also die Speicher- und Login-Einstellungen bei, zum Beispiel `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Die Befehle `activemq producer`, `consumer` … lesen ebenfalls `ACTIVEMQ_OPTS`: Geben Sie ihnen einen Wert ohne das Javaagent.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% der Limits; bei 100 % werden Producer blockiert), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Queues und Topics (`destination`, `destination_type`), ohne die Advisory-Ziele `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (von `cassandra-env.sh` gelesen). Latenzen der Client-Anfragen in Mikrosekunden.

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

- Client-Anfragen (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (native Metriken)

Solr 9 und 10 veröffentlichen ihre Metriken im Prometheus-Format unter `/solr/admin/metrics?wt=prometheus`, ohne Exporter (Solr 10 hat keine JMX-MBeans mehr zum Auslesen). Solr 10 verwendet OpenTelemetry-Namen, Solr 9 `solr_metrics_*`-Namen: Beide Sätze werden beibehalten.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts …), `solr.metrics.core.request_time` (ms, Summary), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (native Metriken)

WildFly veröffentlicht seine Metriken unter `/metrics` der Management-Schnittstelle (9990, Subsystem `metrics`), ohne Exporter. Statistiken zu Undertow, Datasources und Transaktionen mit `-Dwildfly.statistics-enabled=true` (oder `statistics-enabled` pro Subsystem). Der JMX-Exporter als Javaagent startet unter WildFly 42 nicht (Konflikt mit dem JBoss LogManager): Der native Endpunkt ist der richtige Weg.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasources (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transaktionen: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Diese Produkte laufen im Cluster: Deklarieren Sie sie in dem Agent, der den Cluster bereits ausliest (siehe [Kubernetes](/de/docs/kubernetes/)), mit der Adresse ihres Services, zum Beispiel:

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

Sie wurden in einem Wegwerf-Cluster mit k3s 1.35 (k3d) getestet und über Port-Forwarding gelesen.

### cert-manager

Helm-Chart mit `prometheus.enabled=true` (Service auf 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` und `.renewal_timestamp`: Unix-Zeitstempel (Sekunden), `cert_manager.clock_time` (die Uhr von cert-manager), `cert_manager.controller.sync_calls` (`controller`).

Der Ablauf wird als Zeitstempel veröffentlicht: HYPHA zeigt ihn unverändert an, und die Vorlage **cert-manager-Zertifikat nicht bereit** alarmiert, wenn Ausstellung oder Erneuerung fehlschlägt.

### Velero

Velero-Server, `/metrics` auf 8085 (`metrics.enabled` im Chart).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (pro s), `velero.backup.last_status` (`schedule`; 1 = erfolgreich, 0 = fehlgeschlagen), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = Speicher nicht erreichbar), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (Zeitstempel des letzten erfolgreichen Backups): beibehalten, beim Test nicht gesehen, da das Backup mangels Speicher fehlschlug.

### Argo CD

- `argocd`: Application Controller, 8082 (Service `argocd-metrics`). `argocd.app.info` ist 1 pro Anwendung, und ihre Labels tragen den Zustand: `name`, `health_status` (Healthy, Progressing, Degraded, Missing …), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: Repository-Server, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Der Proxy jedes Pods im Mesh veröffentlicht seine Metriken unter `:4191/metrics`. Für das gesamte Mesh zeigen Sie besser auf das Prometheus von `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), das dieselben Namen mit den Labels `namespace` und `deployment` liefert (nicht getestet: Der Test las einen einzelnen Proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` und `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

KEDA-Operator, `/metrics` auf 8080 (`prometheus.operator.enabled=true` im Chart).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Monitor-Vorlagen

Unter **Monitore › Neu › Aus einer Vorlage**:

- **Generische Erfassung**: Software nicht erreichbar (nach `instance_name`), JMX-Scrape fehlerhaft.
- **Infrastruktur**: fehlerhafter Consul-Cluster, versiegeltes Vault, etcd ohne Leader, etcd-Datenträger zu langsam.
- **Netzwerk**: SERVFAIL-Antworten von CoreDNS, Traefik-Upstream-Server ausgefallen, 5xx-Fehler von Envoy-Upstreams, Kong erreicht seine Datenbank nicht, fehlerhaftes Kong-Upstream-Target.
- **Datenbanken**: nicht verfügbare oder unterreplizierte CockroachDB-Ranges, Cassandra-Timeouts und nicht verfügbare Replikate, Cassandra-Compactions im Rückstand, ausgelastetes ScyllaDB, fehlschlagende ScyllaDB-Schreibvorgänge.
- **Message Queues**: unterreplizierte oder Offline-Partitionen bei Kafka, ActiveMQ-Broker-Speicher oder -Store ausgelastet, ActiveMQ-Queue staut sich, Pulsar-Backlog, Celery-Worker offline, fehlschlagende Celery-Tasks.
- **Anwendungen**: alternde Temporal-Task-Queue, Persistenzfehler bei Temporal, fehlschlagende n8n-Workflows, GitLab-5xx-Fehler, wartende Anfragen in Puma, fehlschlagende Sidekiq-Jobs, SonarQube-Komponente ausgefallen, SonarQube-Elasticsearch-Datenträger.
- **Web**: Tomcat-Fehler, WildFly-Fehler und Transaktions-Timeouts; **Suche**: Solr-Anfragefehler.
- **Kubernetes**: cert-manager-Zertifikat nicht bereit, letztes Velero-Backup fehlgeschlagen, Velero-Speicher nicht erreichbar, Argo-CD-Anwendung beeinträchtigt oder nicht synchron, fehlschlagende Antworten im Linkerd-Mesh, KEDA-Scaler im Fehlerzustand.

## Fertige Dashboards

**Dashboards › Katalog**: ein Dashboard pro Produkt (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), mit einem Klick installiert und danach wie jedes Dashboard bearbeitbar.
