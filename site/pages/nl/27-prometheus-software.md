---
id: prometheus-software
path: /nl/docs/prometheus-software/
title: "Software die Prometheus aanbiedt: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Prometheus-software
section: Integraties
order: 27
updated: 2026-11-20
description: Monitor met HYPHA de software die Prometheus-metrieken publiceert (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) en Java-software via de Prometheus JMX exporter (Tomcat, Kafka, ActiveMQ, Cassandra).
lead: Negenentwintig kant-en-klare profielen voor de OpenMetrics-lezer van de agent: één configuratieregel per product, nette metriekennamen, monitorsjablonen en een catalogusdashboard voor elk.
---
## In een oogopslag

Elk product wordt gelezen door de [OpenMetrics-lezer](/nl/docs/generic-collection/) van de agent met een **profiel** dat de poort, het pad, de bewaarde families, hun HYPHA-namen en de bewaarde labels vastlegt. De profielen zijn geschreven op basis van de uitvoer van de echte producten, die in containers draaiden in een S33D-testomgeving (versies in de laatste kolom).

| Product | Profiel | Standaardadres | Naamruimte | Getest op |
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
| Celery (via Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 en 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (controller) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repositories) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

“Getest” betekent dat het product in een container draaide, de agent het las en de hier beschreven namen opleverde. Enkele families die de leverancier documenteert maar die tijdens de test ontbraken (ze verschijnen pas na hun gebeurtenis) zijn bewaard en worden hieronder aangewezen.

## Een product declareren

Eén item per product in `integrations.openmetrics`:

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

- `instance_name` is de profielnaam, of `name`; elke reeks draagt ook `endpoint`.
- De controle `openmetrics.can_connect` wordt kritiek zodra het doel niet meer antwoordt; het sjabloon **Software onbereikbaar (OpenMetrics-profiel)** houdt haar in de gaten voor een gegeven `instance_name`.
- Tellers worden snelheden per seconde; histogrammen en samenvattingen leveren `.count`, `.sum`, `.avg` en hun percentielen (`.p50`, `.p95`, `.p99`…).
- De `metrics`, `rename`, `labels` en `tags` van het item breiden het profiel uit; `max_series` (2.000) begrenst de reeksen van een doel.

## Infrastructuur

### HashiCorp Consul

In de configuratie van de Consul-agent: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (zonder bewaartijd is het antwoord leeg). Met ACL's een token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Catalogus: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (per s), `consul.raft.commit_time` en `consul.raft.leader.last_contact` (samenvattingen in ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` en `.state.leader` (verkiezingen).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, labels `method` en `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul publiceert de status van zijn gezondheidscontroles niet in het Prometheus-formaat.

### HashiCorp Vault

In de configuratie van Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Geen token nodig als de listener `telemetry { unauthenticated_metrics_access = true }` heeft, anders een token waarvan het beleid `sys/metrics` leest (`bearer_token_file`). Het profiel richt zich op HTTPS, zoals een Vault in productie.

- `vault.core.unsealed` (0 = verzegeld), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Duur in ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Bewaard maar tijdens de test niet gezien (dev-modus): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (met een auditapparaat), `vault.raft.leader.last_contact` (geïntegreerde opslag).

### etcd

Clientpoort 2379, of het adres van `--listen-metrics-urls` (`http://127.0.0.1:2381` met kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Database: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Schijf (histogrammen, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Netwerk: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (label `to`, clusters met meerdere leden), `etcd.grpc.handled` per `grpc_code`.

## Netwerk

### CoreDNS

Plugin `prometheus :9153` in de Corefile.

- `coredns.requests` (labels `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Cache: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Doorsturen: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) of `coredns.forward.*` (eerdere versies).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; het entrypoint `traefik` (8080) serveert de metrieken, of het entrypoint dat is ingesteld met `--metrics.prometheus.entryPoint`. Labels voor routers en services met `addRoutersLabels` en `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = mislukte gezondheidscontrole), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (tijdstempel, label `cn`).

### Envoy Proxy

Beheerinterface (`admin`, 9901), pad `/stats/prometheus`. Duur in milliseconden.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` en `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Plugin `prometheus` ingeschakeld (globaal of per service; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` op `true`), gelezen op de statuslistener (`status_listen = 0.0.0.0:8100`) of de Admin API. Latenties in milliseconden.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` en `.total`.

## Databases

### CockroachDB

`/_status/vars` op de HTTP-poort (8080), via HTTPS tenzij `--insecure` (`ca_file` wijst naar de cluster-CA), zonder authenticatie. De uitvoer is groot (≈ 1,8 MB): `interval: 30s` volstaat. Latenties in nanoseconden.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Labels `node_id` en `store`.

### ScyllaDB

`/metrics` op poort 9180. De reeksen worden over alle cores opgeteld (het label `shard` valt weg); coordinatorlatenties in microseconden.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normaal), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` en `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Berichtenwachtrijen

### Apache Pulsar

De `/metrics/` van de broker (HTTP-poort 8080). Aggregaten van de broker en per Pulsar-namespace: het label `topic` valt weg, dus een extra topic betekent geen extra reeks.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (berichten/s), `.throughput_in`, `.throughput_out` (bytes/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Per namespace (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (via Flower)

Flower publiceert de metrieken van de workers op `/metrics` (5555). De workers moeten hun gebeurtenissen verzenden (`celery worker -E`, of `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` per `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) en `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Applicaties

### n8n

`N8N_METRICS=true`. Workflowuitvoeringen met `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, per workflow met `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (per s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Wachtrijmodus (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (bewaard, niet getest: de test draaide in de gewone modus).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

Het `global.metrics.prometheus.listenAddress` van de server (9090 in de Helm-chart, 8000 in de Docker-voorbeelden: pas `url` aan). Duur in seconden.

- `temporal.service.requests` en `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Taakwachtrijen (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Workflowresultaten (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Alleen `terminate` is tijdens de test gezien; de andere verschijnen bij hun gebeurtenis.

### GitLab

Drie profielen voor een Omnibus-installatie, gelezen door de agent op de GitLab-machine:

- `gitlab`: Rails en Puma, `/-/metrics` op Puma (`127.0.0.1:8080`) of achter nginx; het adres van de agent moet in `gitlab_rails['monitoring_whitelist']` staan (standaard 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrieken:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

De test draaide met beperkte instellingen (Puma in single-modus, 5 Sidekiq-threads, meegeleverde Prometheus uit); het profiel geldt ook voor de standaardconfiguratie.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 en later), gelezen met de systeempasscode-header (`sonar.web.systemPasscode`) of een beheerderstoken:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = up).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### De Prometheus JMX exporter

Tomcat, Kafka, ActiveMQ en Cassandra publiceren geen Prometheus-metrieken: hun JMX-MBeans worden gelezen door de officiële **Prometheus JMX exporter**, die als javaagent in de JVM wordt geladen. Download `jmx_prometheus_javaagent-1.7.0.jar` van de releases van het project `prometheus/jmx_exporter` op GitHub (de SHA-256-som staat ernaast; Maven Central stopt bij 1.0.1), zet het regelbestand van het product (hieronder) ernaast en voeg dan aan de JVM toe:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` vóór de poort houdt de exporter op de loopback. Elk profiel bewaart ook de JVM-metrieken die de exporter publiceert: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = onleesbare MBeans), `.jmx.scrape_duration`.

De regels beperken de gelezen MBeans (`includeObjectNames`): een volledige scrape van Kafka of Cassandra is zwaar voor de JVM en levert duizenden reeksen op.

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

- Per connector (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms per s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Per applicatie (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` vóór het starten van de broker. De tools van Kafka (`kafka-*.sh`) lezen ook `KAFKA_OPTS`: start ze met een lege `KAFKA_OPTS=`, anders pakken ze de poort van de exporter in beslag.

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

- Broker (alle topics): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replicatie: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controller: `kafka.controller.active` (1 op de actieve controller), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Verzoeken (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` en `.p99` (ms). Inactiviteit: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (fractie, 1 = inactief). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

De consumer lag wordt bij de consumers gelezen, niet in de broker.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (in `bin/setenv` of de omgeving): de waarde vervangt die van het script, dus behoud de instellingen voor geheugen en aanmelding, bijvoorbeeld `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. De opdrachten `activemq producer`, `consumer`… lezen ook `ACTIVEMQ_OPTS`: geef ze een waarde zonder de javaagent.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% van de limieten; bij 100 % worden producers geblokkeerd), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Wachtrijen en topics (`destination`, `destination_type`), zonder de adviesbestemmingen `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (gelezen door `cassandra-env.sh`). Latenties van clientverzoeken in microseconden.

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

- Clientverzoeken (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (eigen metrieken)

Solr 9 en 10 publiceren hun metrieken in het Prometheus-formaat op `/solr/admin/metrics?wt=prometheus`, zonder exporter (Solr 10 heeft geen JMX-MBeans meer om te lezen). Solr 10 gebruikt OpenTelemetry-namen, Solr 9 `solr_metrics_*`-namen: beide reeksen worden bewaard.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, samenvatting), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (eigen metrieken)

WildFly publiceert zijn metrieken op `/metrics` van de beheerinterface (9990, subsysteem `metrics`), zonder exporter. Statistieken van Undertow, datasources en transacties met `-Dwildfly.statistics-enabled=true` (of `statistics-enabled` per subsysteem). De JMX exporter als javaagent start niet op WildFly 42 (conflict met de JBoss LogManager): het eigen endpoint is de aangewezen weg.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasources (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transacties: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Deze producten draaien in het cluster: declareer ze in de agent die het cluster al leest (zie [Kubernetes](/nl/docs/kubernetes/)), met het adres van hun service, bijvoorbeeld:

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

Ze zijn getest in een wegwerpcluster k3s 1.35 (k3d), gelezen via port forwarding.

### cert-manager

Helm-chart met `prometheus.enabled=true` (service op 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` en `.renewal_timestamp`: Unix-tijdstempels (seconden), `cert_manager.clock_time` (de klok van cert-manager), `cert_manager.controller.sync_calls` (`controller`).

De vervaldatum wordt als tijdstempel gepubliceerd: HYPHA toont hem zoals hij is, en het sjabloon **cert-manager-certificaat niet gereed** waarschuwt wanneer uitgifte of verlenging mislukt.

### Velero

Velero-server, `/metrics` op 8085 (`metrics.enabled` in de chart).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (per s), `velero.backup.last_status` (`schedule`; 1 = geslaagd, 0 = mislukt), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = opslag onbereikbaar), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (tijdstempel van de laatste geslaagde back-up): bewaard, niet gezien tijdens de test, waarin de back-up mislukte door gebrek aan opslag.

### Argo CD

- `argocd`: applicatiecontroller, 8082 (service `argocd-metrics`). `argocd.app.info` is 1 per applicatie en de labels ervan dragen de status: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: repositoryserver, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

De proxy van elke gemeshte pod publiceert zijn metrieken op `:4191/metrics`. Richt je voor de hele mesh liever op de Prometheus van `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), die dezelfde namen teruggeeft met de labels `namespace` en `deployment` (niet getest: de test las één proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` en `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

KEDA-operator, `/metrics` op 8080 (`prometheus.operator.enabled=true` in de chart).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Monitorsjablonen

Bij **Monitoren › Nieuwe monitor › Vanuit een sjabloon**:

- **Generieke verzameling**: software onbereikbaar (per `instance_name`), JMX-scrape mislukt.
- **Infrastructuur**: Consul-cluster niet gezond, Vault verzegeld, etcd zonder leader, etcd-schijf te traag.
- **Netwerk**: SERVFAIL-antwoorden van CoreDNS, upstreamserver van Traefik down, 5xx-fouten van Envoy-upstreams, Kong kan zijn database niet bereiken, upstreamtarget van Kong niet gezond.
- **Databases**: niet-beschikbare of onder-gerepliceerde ranges van CockroachDB, time-outs en niet-beschikbare replica's van Cassandra, achterlopende compacties van Cassandra, verzadigde ScyllaDB, mislukte schrijfacties van ScyllaDB.
- **Berichtenwachtrijen**: onder-gerepliceerde of offline Kafka-partities, verzadigd geheugen of verzadigde opslag van de ActiveMQ-broker, oplopende ActiveMQ-wachtrij, Pulsar-backlog, Celery-worker offline, mislukte Celery-taken.
- **Applicaties**: verouderende taakwachtrij van Temporal, persistentiefouten van Temporal, mislukte n8n-workflows, 5xx-fouten van GitLab, wachtende verzoeken in Puma, mislukte Sidekiq-jobs, SonarQube-component down, Elasticsearch-schijf van SonarQube.
- **Web**: Tomcat-fouten, WildFly-fouten en transacties met time-out; **Zoeken**: verzoekfouten van Solr.
- **Kubernetes**: cert-manager-certificaat niet gereed, laatste Velero-back-up mislukt, Velero-opslag onbereikbaar, Argo CD-applicatie gedegradeerd of niet gesynchroniseerd, mislukte antwoorden in de Linkerd-mesh, KEDA-scalers in fout.

## Kant-en-klare dashboards

**Dashboards › Catalogus**: één dashboard per product (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), met één klik geïnstalleerd en daarna bewerkbaar zoals elk dashboard.
