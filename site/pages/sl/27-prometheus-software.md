---
id: prometheus-software
path: /sl/docs/prometheus-software/
title: "Programska oprema, ki izpostavlja Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Programska oprema Prometheus
section: Integracije
order: 27
updated: 2026-11-20
description: "S HYPHA nadzorujte programsko opremo, ki objavlja metrike Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA), in programsko opremo Java prek izvoznika Prometheus JMX (Tomcat, Kafka, ActiveMQ, Cassandra)."
lead: Devetindvajset že pripravljenih profilov za bralnik OpenMetrics agenta: ena vrstica konfiguracije na izdelek, čista imena metrik, predloge monitorjev in nadzorna plošča v katalogu za vsakega.
---
## Na kratko

Vsak izdelek bere [bralnik OpenMetrics](/sl/docs/generic-collection/) agenta s **profilom**, ki določa vrata, pot, ohranjene družine, njihova imena HYPHA in ohranjene nalepke. Profili so bili napisani glede na izpise pravih izdelkov, zagnanih v vsebnikih v preizkusnem okolju S33D (različice v zadnjem stolpcu).

| Izdelek | Profil | Privzeti naslov | Imenski prostor | Preizkušeno na |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (samostojno) |
| Celery (prek Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 in 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (krmilnik) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repozitoriji) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Preizkušeno“ pomeni, da je izdelek tekel v vsebniku, agent ga je prebral in ustvaril tu opisana imena. Nekaj družin, ki jih dokumentira proizvajalec, a so med preizkusom manjkale (pojavijo se šele po svojem dogodku), je ohranjenih in spodaj označenih.

## Deklariranje izdelka

En vnos na izdelek v `integrations.openmetrics`:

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

- `instance_name` je ime profila ali `name`; vsaka serija nosi tudi `endpoint`.
- Preverjanje `openmetrics.can_connect` postane kritično, ko cilj preneha odgovarjati; predloga **Programska oprema nedosegljiva (profil OpenMetrics)** ga spremlja za dani `instance_name`.
- Števci postanejo stopnje na sekundo, histogrami in povzetki dajo `.count`, `.sum`, `.avg` in svoje percentile (`.p50`, `.p95`, `.p99`…).
- `metrics`, `rename`, `labels` in `tags` vnosa razširijo profil; `max_series` (2.000) omejuje serije cilja.

## Infrastruktura

### HashiCorp Consul

V konfiguraciji agenta Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (brez časa hrambe je odgovor prazen). Z ACL žeton `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (na s), `consul.raft.commit_time` in `consul.raft.leader.last_contact` (povzetka v ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` in `.state.leader` (volitve).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, nalepki `method` in `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul stanja svojih preverjanj zdravja ne objavlja v obliki Prometheus.

### HashiCorp Vault

V konfiguraciji Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Žeton ni potreben, če ima poslušalec `telemetry { unauthenticated_metrics_access = true }`, sicer žeton, katerega pravilnik bere `sys/metrics` (`bearer_token_file`). Profil cilja HTTPS, kot produkcijski Vault.

- `vault.core.unsealed` (0 = zapečaten), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Trajanja v ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Ohranjeno, a med preizkusom (način dev) neopaženo: `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (z napravo za revizijo), `vault.raft.leader.last_contact` (integrirana shramba).

### etcd

Odjemalska vrata 2379 ali naslov `--listen-metrics-urls` (`http://127.0.0.1:2381` s kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Zbirka podatkov: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disk (histogrami, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Omrežje: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (nalepka `to`, veččlanske gruče), `etcd.grpc.handled` po `grpc_code`.

## Omrežje

### CoreDNS

Vtičnik `prometheus :9153` v Corefile.

- `coredns.requests` (nalepke `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Predpomnilnik: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Posredovanje: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) ali `coredns.forward.*` (starejše različice).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; vstopna točka `traefik` (8080) streže metrike, ali tista, ki jo določa `--metrics.prometheus.entryPoint`. Nalepke usmerjevalnikov in storitev z `addRoutersLabels` in `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = preverjanje zdravja ne uspe), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (časovni žig, nalepka `cn`).

### Envoy Proxy

Skrbniški vmesnik (`admin`, 9901), pot `/stats/prometheus`. Trajanja v milisekundah.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` in `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Vtičnik `prometheus` vklopljen (globalno ali na storitev; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` nastavljeni na `true`), branje na poslušalcu stanja (`status_listen = 0.0.0.0:8100`) ali v API Admin. Zakasnitve v milisekundah.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` in `.total`.

## Zbirke podatkov

### CockroachDB

`/_status/vars` na vratih HTTP (8080), prek HTTPS, razen z `--insecure` (`ca_file` kaže na CA gruče), brez overjanja. Izpis je velik (≈ 1,8 MB): zadošča `interval: 30s`. Zakasnitve v nanosekundah.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Nalepki `node_id` in `store`.

### ScyllaDB

`/metrics` na vratih 9180. Serije so seštete čez vsa jedra (nalepka `shard` je izpuščena); zakasnitve koordinatorja v mikrosekundah.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = običajno), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` in `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Čakalne vrste sporočil

### Apache Pulsar

`/metrics/` posrednika (vrata HTTP 8080). Skupne vrednosti posrednika in po imenskem prostoru Pulsar: nalepka `topic` je izpuščena, zato en dodatni topic ne pomeni ene dodatne serije.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (sporočila/s), `.throughput_in`, `.throughput_out` (bajti/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Po imenskem prostoru (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (prek Flower)

Flower objavlja metrike delavcev na `/metrics` (5555). Delavci morajo pošiljati svoje dogodke (`celery worker -E` ali `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` po `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) in `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplikacije

### n8n

`N8N_METRICS=true`. Izvedbe poteka dela z `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, po poteku dela z `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (na s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Način čakalne vrste (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (ohranjeno, nepreizkušeno: preizkus je tekel v običajnem načinu).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

`global.metrics.prometheus.listenAddress` strežnika (9090 v grafikonu Helm, 8000 v primerih Docker: prilagodite `url`). Trajanja v sekundah.

- `temporal.service.requests` in `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Čakalne vrste nalog (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Izidi poteka dela (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Med preizkusom je bil viden samo `terminate`; drugi se pojavijo s svojim dogodkom.

### GitLab

Trije profili za namestitev Omnibus, ki jih agent bere na računalniku GitLab:

- `gitlab`: Rails in Puma, `/-/metrics` na Puma (`127.0.0.1:8080`) ali za nginx; naslov agenta mora biti v `gitlab_rails['monitoring_whitelist']` (privzeto 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrike:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Preizkus je tekel z zmanjšanimi nastavitvami (Puma v enojnem načinu, 5 niti Sidekiq, vgrajen Prometheus izklopljen); profil velja tudi za privzeto konfiguracijo.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 in novejši), prebran z glavo sistemskega gesla (`sonar.web.systemPasscode`) ali skrbniškim žetonom:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = deluje).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Izvoznik Prometheus JMX

Tomcat, Kafka, ActiveMQ in Cassandra ne objavljajo metrik Prometheus: njihove MBeane JMX bere uradni **izvoznik Prometheus JMX**, naložen kot javaagent v JVM. Prenesite `jmx_prometheus_javaagent-1.7.0.jar` iz izdaj projekta `prometheus/jmx_exporter` na GitHubu (vsota SHA-256 je objavljena ob njem; Maven Central se ustavi pri 1.0.1), poleg njega postavite datoteko pravil izdelka (spodaj), nato JVM dodajte:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` pred vrati drži izvoznik na povratni zanki. Vsak profil ohrani tudi metrike JVM, ki jih objavlja izvoznik: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = nebralni MBeani), `.jmx.scrape_duration`.

Pravila omejujejo brane MBeane (`includeObjectNames`): polno branje Kafka ali Cassandra je za JVM drago in da na tisoče serij.

### Apache Tomcat

V `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Na priključek (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms na s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Na aplikacijo (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` pred zagonom posrednika. Orodja Kafka (`kafka-*.sh`) prav tako berejo `KAFKA_OPTS`: zaženite jih s praznim `KAFKA_OPTS=`, sicer zasedejo vrata izvoznika.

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

- Posrednik (vse teme): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikacija: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Krmilnik: `kafka.controller.active` (1 na aktivnem krmilniku), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Zahteve (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` in `.p99` (ms). Prostoj: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (ulomek, 1 = prosto). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Zaostanek porabnikov se bere pri porabnikih, ne v posredniku.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (v `bin/setenv` ali okolju): vrednost nadomesti vrednost skripte, zato ohranite nastavitve pomnilnika in prijave, na primer `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Ukazi `activemq producer`, `consumer`… prav tako berejo `ACTIVEMQ_OPTS`: dajte jim vrednost brez javaagenta.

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

- Posrednik (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% omejitev; pri 100 % so proizvajalci blokirani), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Čakalne vrste in teme (`destination`, `destination_type`), brez svetovalnih destinacij `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (bere `cassandra-env.sh`). Zakasnitve odjemalskih zahtev v mikrosekundah.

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

- Odjemalske zahteve (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (izvorne metrike)

Solr 9 in 10 objavljata svoje metrike v obliki Prometheus na `/solr/admin/metrics?wt=prometheus`, brez izvoznika (Solr 10 nima več MBeanov JMX za branje). Solr 10 uporablja imena OpenTelemetry, Solr 9 imena `solr_metrics_*`: ohranjena sta oba nabora.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, povzetek), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (izvorne metrike)

WildFly objavlja svoje metrike na `/metrics` upravljalnega vmesnika (9990, podsistem `metrics`), brez izvoznika. Statistika Undertow, vira podatkov in transakcij z `-Dwildfly.statistics-enabled=true` (ali `statistics-enabled` na podsistem). Izvoznik JMX kot javaagent se na WildFly 42 ne zažene (spor z JBoss LogManager): izvorna končna točka je prava pot.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Viri podatkov (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transakcije: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Ti izdelki tečejo znotraj gruče: deklarirajte jih v agentu, ki gručo že bere (glejte [Kubernetes](/sl/docs/kubernetes/)), z naslovom njihove storitve, na primer:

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

Preizkušeni so bili v enkratni gruči k3s 1.35 (k3d), prebrani prek posredovanja vrat.

### cert-manager

Grafikon Helm s `prometheus.enabled=true` (storitev na 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` in `.renewal_timestamp`: časovni žigi Unix (sekunde), `cert_manager.clock_time` (ura cert-manager), `cert_manager.controller.sync_calls` (`controller`).

Potek veljavnosti je objavljen kot časovni žig: HYPHA ga prikaže tak, kot je, predloga **Potrdilo cert-manager ni pripravljeno** pa sproži alarm, ko izdaja ali obnova ne uspe.

### Velero

Strežnik Velero, `/metrics` na 8085 (`metrics.enabled` v grafikonu).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (na s), `velero.backup.last_status` (`schedule`; 1 = uspelo, 0 = ni uspelo), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = shramba nedosegljiva), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (časovni žig zadnje uspešne varnostne kopije): ohranjeno, neopaženo med preizkusom, v katerem varnostna kopija ni uspela zaradi pomanjkanja shrambe.

### Argo CD

- `argocd`: krmilnik aplikacij, 8082 (storitev `argocd-metrics`). `argocd.app.info` je 1 na aplikacijo, njene nalepke pa nosijo stanje: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: strežnik repozitorijev, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Proxy vsakega pod-a v mreži objavlja svoje metrike na `:4191/metrics`. Za celotno mrežo raje usmerite na Prometheus `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), ki vrne ista imena z nalepkama `namespace` in `deployment` (nepreizkušeno: preizkus je bral en proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` in `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operater KEDA, `/metrics` na 8080 (`prometheus.operator.enabled=true` v grafikonu).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Predloge monitorjev

V **Monitorji › Nov monitor › Iz predloge**:

- **Splošno zbiranje**: programska oprema nedosegljiva (po `instance_name`), branje JMX ne uspeva.
- **Infrastruktura**: Consul v slabem stanju, Vault zapečaten, etcd brez vodje, disk etcd prepočasen.
- **Omrežje**: odgovori SERVFAIL v CoreDNS, upstream strežnik Traefik ne deluje, napake 5xx upstream v Envoy, Kong ne doseže svoje zbirke podatkov, upstream cilj Kong v slabem stanju.
- **Zbirke podatkov**: nedosegljivi ali premalo replicirani obsegi CockroachDB, časovne omejitve in nedosegljive replike Cassandra, zaostajajoča zgoščevanja Cassandra, nasičen ScyllaDB, neuspešna pisanja ScyllaDB.
- **Čakalne vrste sporočil**: premalo replicirane ali nedosegljive particije Kafka, pomnilnik ali shramba posrednika ActiveMQ nasičena, čakalna vrsta ActiveMQ se kopiči, zaostanek Pulsar, delavec Celery brez povezave, neuspešne naloge Celery.
- **Aplikacije**: starajoča se čakalna vrsta nalog Temporal, napake obstojnosti Temporal, neuspešni poteki dela n8n, napake 5xx GitLab, zahteve v čakanju v Puma, neuspešna opravila Sidekiq, komponenta SonarQube izpadla, disk Elasticsearch v SonarQube.
- **Splet**: napake Tomcat, napake WildFly in transakcije s prekoračenim časom; **Iskanje**: napake zahtev Solr.
- **Kubernetes**: potrdilo cert-manager ni pripravljeno, zadnja varnostna kopija Velero ni uspela, shramba Velero nedosegljiva, aplikacija Argo CD degradirana ali nesinhronizirana, neuspešni odgovori v mreži Linkerd, skalerji KEDA z napako.

## Že pripravljene nadzorne plošče

**Nadzorne plošče › Katalog**: ena nadzorna plošča na izdelek (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), nameščena z enim klikom, nato urejljiva kot vsaka nadzorna plošča.
