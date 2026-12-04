---
id: prometheus-software
path: /ro/docs/prometheus-software/
title: "Software care expune Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Software Prometheus
section: Integrări
order: 27
updated: 2026-11-20
description: Monitorizează cu HYPHA software-ul care publică metrici Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) și software Java prin exporterul Prometheus JMX (Tomcat, Kafka, ActiveMQ, Cassandra).
lead: Douăzeci și nouă de profiluri gata făcute pentru cititorul OpenMetrics al agentului, cu o singură linie de configurare per produs, nume de metrici curate, șabloane de monitor și un panou de control din catalog pentru fiecare.
---
## Pe scurt

Fiecare produs este citit de [cititorul OpenMetrics](/ro/docs/generic-collection/) al agentului cu un **profil** care stabilește portul, calea, familiile păstrate, numele lor în HYPHA și etichetele păstrate. Profilurile au fost scrise pe baza expunerilor produselor reale, rulate în containere într-un mediu de test S33D (versiunile sunt în ultima coloană).

| Produs | Profil | Adresă implicită | Spațiu de nume | Testat pe |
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
| Celery (prin Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 și 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (controler) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (depozite) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Testat” înseamnă că produsul a rulat într-un container, agentul l-a citit și a produs numele descrise aici. Câteva familii documentate de producător, dar absente în timpul testului (apar abia după evenimentul lor), sunt păstrate și indicate mai jos.

## Declararea unui produs

O intrare per produs în `integrations.openmetrics`:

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

- `instance_name` este numele profilului sau `name`; fiecare serie poartă și `endpoint`.
- Verificarea `openmetrics.can_connect` devine critică atunci când ținta nu mai răspunde; șablonul **Software unreachable (OpenMetrics profile)** o urmărește pentru un `instance_name` dat.
- Contoarele devin rate pe secundă, histogramele și rezumatele dau `.count`, `.sum`, `.avg` și percentilele lor (`.p50`, `.p95`, `.p99`…).
- `metrics`, `rename`, `labels` și `tags` ale intrării completează profilul; `max_series` (2.000) plafonează seriile unei ținte.

## Infrastructură

### HashiCorp Consul

În configurația agentului Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (fără durată de retenție, răspunsul este gol). Cu ACL-uri, un token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Catalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (pe s), `consul.raft.commit_time` și `consul.raft.leader.last_contact` (rezumate în ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` și `.state.leader` (alegeri).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, etichetele `method` și `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul nu publică starea verificărilor sale de sănătate în format Prometheus.

### HashiCorp Vault

În configurația Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Nu este nevoie de token dacă listener-ul are `telemetry { unauthenticated_metrics_access = true }`; altfel, un token a cărui politică citește `sys/metrics` (`bearer_token_file`). Profilul țintește HTTPS, ca un Vault de producție.

- `vault.core.unsealed` (0 = sigilat), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Durate în ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Păstrate fără să fi fost văzute în timpul testului (mod dev): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (cu un dispozitiv de audit), `vault.raft.leader.last_contact` (stocare integrată).

### etcd

Portul clientului 2379 sau adresa `--listen-metrics-urls` (`http://127.0.0.1:2381` cu kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Baza de date: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disc (histograme, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Rețea: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (eticheta `to`, clustere cu mai mulți membri), `etcd.grpc.handled` după `grpc_code`.

## Rețea

### CoreDNS

Pluginul `prometheus :9153` în Corefile.

- `coredns.requests` (etichetele `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Cache: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Redirecționare: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) sau `coredns.forward.*` (versiuni anterioare).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; punctul de intrare `traefik` (8080) servește metricile, sau cel stabilit prin `--metrics.prometheus.entryPoint`. Etichetele de router și de serviciu se obțin cu `addRoutersLabels` și `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = verificare de sănătate eșuată), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (marcaj de timp, eticheta `cn`).

### Envoy Proxy

Interfața de administrare (`admin`, 9901), calea `/stats/prometheus`. Duratele sunt în milisecunde.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` și `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Pluginul `prometheus` activat (global sau per serviciu; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` setate pe `true`), citit pe listener-ul de stare (`status_listen = 0.0.0.0:8100`) sau pe Admin API. Latențele sunt în milisecunde.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` și `.total`.

## Baze de date

### CockroachDB

`/_status/vars` pe portul HTTP (8080), prin HTTPS cu excepția cazului în care se folosește `--insecure` (`ca_file` indicând CA-ul clusterului), fără autentificare. Expunerea este mare (≈ 1,8 MB): `interval: 30s` este suficient. Latențele sunt în nanosecunde.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Etichetele `node_id` și `store`.

### ScyllaDB

`/metrics` pe portul 9180. Seriile sunt însumate pe toate nucleele (eticheta `shard` este eliminată); latențele coordonatorului sunt în microsecunde.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normal), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` și `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Cozi de mesaje

### Apache Pulsar

`/metrics/` al broker-ului (port HTTP 8080). Agregate pe broker și pe spațiu de nume Pulsar: eticheta `topic` este eliminată, așa că un topic în plus nu înseamnă o serie în plus.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (mesaje/s), `.throughput_in`, `.throughput_out` (octeți/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Pe spațiu de nume (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (prin Flower)

Flower publică metricile workerilor pe `/metrics` (5555). Workerii trebuie să-și trimită evenimentele (`celery worker -E` sau `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` după `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) și `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplicații

### n8n

`N8N_METRICS=true`. Execuțiile de workflow cu `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, pe workflow cu `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (pe s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Modul cu coadă (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (păstrate, netestate: testul a rulat în modul obișnuit).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

`global.metrics.prometheus.listenAddress` al serverului (9090 în chart-ul Helm, 8000 în exemplele Docker: ajustează `url`). Duratele sunt în secunde.

- `temporal.service.requests` și `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Cozi de sarcini (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Rezultatele workflow-urilor (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. În timpul testului a fost văzut doar `terminate`; celelalte apar odată cu evenimentul lor.

### GitLab

Trei profiluri pentru o instalare Omnibus, citite de agent pe mașina GitLab:

- `gitlab`: Rails și Puma, `/-/metrics` pe Puma (`127.0.0.1:8080`) sau în spatele nginx; adresa agentului trebuie să fie în `gitlab_rails['monitoring_whitelist']` (implicit 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrici:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Testul a rulat cu setări reduse (Puma în mod single, 5 fire Sidekiq, Prometheus inclus dezactivat); profilul se aplică și configurației implicite.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 și ulterioare), citit cu antetul codului de acces al sistemului (`sonar.web.systemPasscode`) sau cu un token de administrator:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = funcționează).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Exporterul Prometheus JMX

Tomcat, Kafka, ActiveMQ și Cassandra nu publică metrici Prometheus: MBean-urile lor JMX sunt citite de **exporterul Prometheus JMX** oficial, încărcat ca javaagent în JVM. Descarcă `jmx_prometheus_javaagent-1.7.0.jar` din versiunile proiectului `prometheus/jmx_exporter` de pe GitHub (suma SHA-256 este publicată alături; Maven Central se oprește la 1.0.1), pune alături fișierul de reguli al produsului (mai jos), apoi adaugă în JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` înaintea portului ține exporterul pe loopback. Fiecare profil păstrează și metricile JVM publicate de exporter: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = MBean-uri ilizibile), `.jmx.scrape_duration`.

Regulile restrâng MBean-urile citite (`includeObjectNames`): o citire completă a Kafka sau a Cassandra este costisitoare pentru JVM și produce mii de serii.

### Apache Tomcat

În `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Pe conector (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms pe s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Pe aplicație (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` înainte de pornirea broker-ului. Uneltele Kafka (`kafka-*.sh`) citesc și ele `KAFKA_OPTS`: rulează-le cu un `KAFKA_OPTS=` gol, altfel ocupă portul exporterului.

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

- Broker (toate topicurile): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replicare: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controller: `kafka.controller.active` (1 pe controller-ul activ), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Solicitări (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` și `.p99` (ms). Inactivitate: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (fracție, 1 = inactiv). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Întârzierea consumatorilor se citește la consumatori, nu în broker.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (în `bin/setenv` sau în mediu): valoarea înlocuiește pe cea a scriptului, așa că păstrează setările de memorie și de autentificare, de exemplu `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Comenzile `activemq producer`, `consumer`… citesc și ele `ACTIVEMQ_OPTS`: dă-le o valoare fără javaagent.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% din limite; la 100 % producătorii sunt blocați), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Cozi și topicuri (`destination`, `destination_type`), fără destinațiile consultative `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (citit de `cassandra-env.sh`). Latențele solicitărilor clienților sunt în microsecunde.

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

- Solicitări ale clienților (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (metrici native)

Solr 9 și 10 își publică metricile în format Prometheus la `/solr/admin/metrics?wt=prometheus`, fără exporter (Solr 10 nu mai are MBean-uri JMX de citit). Solr 10 folosește nume OpenTelemetry, Solr 9 nume `solr_metrics_*`: ambele seturi sunt păstrate.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, rezumat), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (metrici native)

WildFly își publică metricile pe `/metrics` al interfeței de management (9990, subsistemul `metrics`), fără exporter. Statisticile Undertow, ale datasource-urilor și ale tranzacțiilor cu `-Dwildfly.statistics-enabled=true` (sau `statistics-enabled` pe subsistem). Exporterul JMX ca javaagent nu pornește pe WildFly 42 (conflict cu JBoss LogManager): endpoint-ul nativ este calea de urmat.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasource-uri (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Tranzacții: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Aceste produse rulează în interiorul clusterului: declară-le în agentul care citește deja clusterul (vezi [Kubernetes](/ro/docs/kubernetes/)), cu adresa serviciului lor, de exemplu:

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

Au fost testate într-un cluster k3s 1.35 de unică folosință (k3d), citite prin redirecționare de port.

### cert-manager

Chart Helm cu `prometheus.enabled=true` (serviciu pe 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` și `.renewal_timestamp`: marcaje de timp Unix (secunde), `cert_manager.clock_time` (ceasul cert-manager), `cert_manager.controller.sync_calls` (`controller`).

Expirarea este publicată ca marcaj de timp: HYPHA o afișează ca atare, iar șablonul **cert-manager certificate not ready** alertează când emiterea sau reînnoirea eșuează.

### Velero

Serverul Velero, `/metrics` pe 8085 (`metrics.enabled` în chart).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (pe s), `velero.backup.last_status` (`schedule`; 1 = reușit, 0 = eșuat), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = stocare inaccesibilă), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (marcajul de timp al ultimei copii de rezervă reușite): păstrată, nevăzută în timpul testului, în care copia a eșuat din lipsă de stocare.

### Argo CD

- `argocd`: controlerul de aplicații, 8082 (serviciul `argocd-metrics`). `argocd.app.info` este 1 pe aplicație, iar etichetele sale poartă starea: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: serverul de depozite, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Proxy-ul fiecărui pod inclus în mesh publică metricile pe `:4191/metrics`. Pentru întregul mesh, mai bine țintește Prometheus-ul `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), care returnează aceleași nume cu etichetele `namespace` și `deployment` (netestat: testul a citit un singur proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` și `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operatorul KEDA, `/metrics` pe 8080 (`prometheus.operator.enabled=true` în chart).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Șabloane de monitor

În **Monitoare › Monitor nou › Dintr-un șablon**:

- **Colectare generică**: software inaccesibil (după `instance_name`), citire JMX eșuată.
- **Infrastructură**: cluster Consul nesănătos, Vault sigilat, etcd fără lider, disc etcd prea lent.
- **Rețea**: răspunsuri SERVFAIL CoreDNS, server upstream Traefik căzut, erori 5xx upstream Envoy, Kong nu își poate atinge baza de date, țintă upstream Kong nesănătoasă.
- **Baze de date**: intervale CockroachDB indisponibile sau subreplicate, expirări de timp și replici indisponibile Cassandra, compactări Cassandra rămase în urmă, ScyllaDB saturat, scrieri ScyllaDB eșuate.
- **Cozi de mesaje**: partiții Kafka subreplicate sau offline, memorie sau stocare saturată a broker-ului ActiveMQ, coadă ActiveMQ care se aglomerează, backlog Pulsar, worker Celery offline, sarcini Celery eșuate.
- **Aplicații**: coadă de sarcini Temporal îmbătrânită, erori de persistență Temporal, workflow-uri n8n eșuate, erori 5xx GitLab, solicitări în așteptare în Puma, joburi Sidekiq eșuate, componentă SonarQube căzută, disc Elasticsearch al SonarQube.
- **Web**: erori Tomcat, erori WildFly și tranzacții cu depășire de timp; **Căutare**: erori de solicitări Solr.
- **Kubernetes**: certificat cert-manager nepregătit, ultima copie Velero eșuată, stocare Velero inaccesibilă, aplicație Argo CD degradată sau desincronizată, răspunsuri eșuate în mesh-ul Linkerd, scalere KEDA în eroare.

## Panouri de control gata făcute

**Panouri de control › Catalog**: un panou de control per produs (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), instalat dintr-un clic, apoi editabil ca orice panou de control.
