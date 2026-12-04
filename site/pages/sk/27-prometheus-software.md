---
id: prometheus-software
path: /sk/docs/prometheus-software/
title: "Softvér publikujúci metriky Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Softvér s Prometheus
section: Integrácie
order: 27
updated: 2026-11-20
description: Sledujte pomocou HYPHA softvér, ktorý publikuje metriky Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA), a softvér v Jave cez exportér JMX pre Prometheus (Tomcat, Kafka, ActiveMQ, Cassandra).
lead: "Dvadsaťdeväť hotových profilov pre čítačku OpenMetrics agenta: jeden riadok konfigurácie na produkt, čisté názvy metrík, šablóny monitorov a katalógový prístrojový panel pre každý z nich."
---
## Prehľad

Každý produkt číta [čítačka OpenMetrics](/sk/docs/generic-collection/) agenta pomocou **profilu**, ktorý určuje port, cestu, ponechané rodiny metrík, ich názvy v HYPHA a ponechané popisky. Profily vznikli podľa výstupov skutočných produktov, spustených v kontajneroch v testovacom prostredí S33D (verzie v poslednom stĺpci).

| Produkt | Profil | Predvolená adresa | Menný priestor | Testované na |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (samostatne) |
| Celery (cez Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 a 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (exportér JMX) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (exportér JMX) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (exportér JMX) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (exportér JMX) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (kontrolér) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repozitáre) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Testované“ znamená, že produkt bežal v kontajneri, agent ho prečítal a vytvoril tu popísané názvy. Niekoľko rodín metrík, ktoré výrobca dokumentuje, ale počas testu chýbali (objavia sa až po svojej udalosti), je ponechaných a nižšie na ne upozorňujeme.

## Deklarácia produktu

Jeden záznam na produkt v `integrations.openmetrics`:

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

- `instance_name` je názov profilu alebo `name`. Každý rad nesie aj `endpoint`.
- Kontrola `openmetrics.can_connect` prejde do kritického stavu, keď cieľ prestane odpovedať. Šablóna **Softvér nedostupný (profil OpenMetrics)** ju sleduje pre daný `instance_name`.
- Počítadlá sa stávajú rýchlosťami za sekundu, histogramy a súhrny (summary) dávajú `.count`, `.sum`, `.avg` a svoje percentily (`.p50`, `.p95`, `.p99`…).
- Položky `metrics`, `rename`, `labels` a `tags` záznamu profil rozširujú. `max_series` (2 000) obmedzuje počet radov cieľa.

## Infraštruktúra

### HashiCorp Consul

V konfigurácii agenta Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (bez doby uchovania je odpoveď prázdna). S ACL token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalóg: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (za s), `consul.raft.commit_time` a `consul.raft.leader.last_contact` (súhrny v ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` a `.state.leader` (voľby).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, popisky `method` a `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul nepublikuje stav svojich kontrol zdravia vo formáte Prometheus.

### HashiCorp Vault

V konfigurácii Vaultu: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Token nie je potrebný, ak má listener `telemetry { unauthenticated_metrics_access = true }`, inak token, ktorého politika číta `sys/metrics` (`bearer_token_file`). Profil mieri na HTTPS, ako produkčný Vault.

- `vault.core.unsealed` (0 = zapečatený), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Trvania v ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Ponechané bez toho, aby boli počas testu (režim dev) zaznamenané: `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (so zariadením auditu), `vault.raft.leader.last_contact` (integrované úložisko).

### etcd

Klientský port 2379 alebo adresa `--listen-metrics-urls` (`http://127.0.0.1:2381` s kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Databáza: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disk (histogramy, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Sieť: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (popisok `to`, clustre s viacerými členmi), `etcd.grpc.handled` podľa `grpc_code`.

## Sieť

### CoreDNS

Plugin `prometheus :9153` v Corefile.

- `coredns.requests` (popisky `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Vyrovnávacia pamäť: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Preposielanie: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) alebo `coredns.forward.*` (staršie verzie).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`. Metriky poskytuje vstupný bod `traefik` (8080) alebo ten, ktorý určuje `--metrics.prometheus.entryPoint`. Popisky routerov a služieb cez `addRoutersLabels` a `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = zlyháva kontrola zdravia), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (časová pečiatka, popisok `cn`).

### Envoy Proxy

Administrátorské rozhranie (`admin`, 9901), cesta `/stats/prometheus`. Trvania v milisekundách.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` a `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`. `envoy.listener.downstream.cx_active`.

### Kong Gateway

Zapnutý plugin `prometheus` (globálne alebo pre službu; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` nastavené na `true`), čítaný na listeneri stavu (`status_listen = 0.0.0.0:8100`) alebo cez Admin API. Latencie v milisekundách.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` a `.total`.

## Databázy

### CockroachDB

`/_status/vars` na porte HTTP (8080), cez HTTPS, ak nie je `--insecure` (`ca_file` ukazujúci na CA clustra), bez overenia. Výstup je rozsiahly (≈ 1,8 MB), stačí `interval: 30s`. Latencie v nanosekundách.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Popisky `node_id` a `store`.

### ScyllaDB

`/metrics` na porte 9180. Rady sa sčítavajú cez všetky jadrá (popisok `shard` sa zahadzuje), latencie koordinátora v mikrosekundách.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normálny), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` a `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Fronty správ

### Apache Pulsar

Adresa `/metrics/` brokera (port HTTP 8080). Agregácie za broker a za menný priestor Pulsaru: popisok `topic` sa zahadzuje, takže ďalšia téma neznamená ďalší rad.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (správy/s), `.throughput_in`, `.throughput_out` (bajty/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Za menný priestor (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (cez Flower)

Flower publikuje metriky workerov na `/metrics` (5555). Workery musia odosielať svoje udalosti (`celery worker -E` alebo `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` podľa `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) a `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplikácie

### n8n

`N8N_METRICS=true`. Vykonávanie workflow s `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, za workflow s `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (za s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Režim fronty (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (ponechané, netestované: test bežal v bežnom režime).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

Adresa `global.metrics.prometheus.listenAddress` servera (9090 v grafe Helm, 8000 v príkladoch Dockeru: upravte `url`). Trvania v sekundách.

- `temporal.service.requests` a `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Fronty úloh (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Výsledky workflow (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Počas testu bola zaznamenaná len `terminate`, ostatné sa objavia so svojou udalosťou.

### GitLab

Tri profily pre inštaláciu Omnibus, čítané agentom na stroji s GitLabom:

- `gitlab`: Rails a Puma, `/-/metrics` na Pume (`127.0.0.1:8080`) alebo za nginxom. Adresa agenta musí byť v `gitlab_rails['monitoring_whitelist']` (v predvolenom stave 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metriky:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Test bežal so zníženým nastavením (Puma v režime single, 5 vlákien Sidekiqu, priložený Prometheus vypnutý). Profil platí aj pre predvolenú konfiguráciu.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 a novší), čítaný s hlavičkou systémového hesla (`sonar.web.systemPasscode`) alebo s tokenom správcu:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = beží).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Exportér JMX pre Prometheus

Tomcat, Kafka, ActiveMQ a Cassandra metriky Prometheus nepublikujú. Ich MBeany JMX číta oficiálny **exportér JMX pre Prometheus** (Prometheus JMX exporter), načítaný ako javaagent v JVM. Stiahnite `jmx_prometheus_javaagent-1.7.0.jar` z vydaní projektu `prometheus/jmx_exporter` na GitHube (súčet SHA-256 je zverejnený vedľa neho, Maven Central končí pri 1.0.1), vedľa neho umiestnite súbor pravidiel produktu (pozri nižšie) a potom pridajte do JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` pred portom drží exportér na loopbacku. Každý profil ponecháva aj metriky JVM publikované exportérom: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = nečitateľné MBeany), `.jmx.scrape_duration`.

Pravidlá obmedzujú čítané MBeany (`includeObjectNames`). Úplné načítanie Kafky alebo Cassandry je pre JVM náročné a vytvára tisíce radov.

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

- Za konektor (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms za s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Za aplikáciu (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` pred spustením brokera. Nástroje Kafky (`kafka-*.sh`) čítajú aj `KAFKA_OPTS`: spúšťajte ich s prázdnym `KAFKA_OPTS=`, inak zaberú port exportéra.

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

- Broker (všetky témy): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikácia: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Kontrolér: `kafka.controller.active` (1 na aktívnom kontroléri), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Požiadavky (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` a `.p99` (ms). Nečinnosť: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (zlomok, 1 = nečinný). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Oneskorenie konzumentov (consumer lag) sa číta u konzumentov, nie v brokeri.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (v `bin/setenv` alebo v prostredí): hodnota nahrádza hodnotu skriptu, preto ponechajte nastavenia pamäte a prihlásenia, napríklad `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Príkazy `activemq producer`, `consumer`… čítajú aj `ACTIVEMQ_OPTS`: dajte im hodnotu bez javaagenta.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% limitov, pri 100 % sú producenti blokovaní), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Fronty a témy (`destination`, `destination_type`), bez interných poradných destinácií `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (číta `cassandra-env.sh`). Latencie klientskych požiadaviek v mikrosekundách.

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

- Klientske požiadavky (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (natívne metriky)

Solr 9 a 10 publikujú svoje metriky vo formáte Prometheus na `/solr/admin/metrics?wt=prometheus`, bez exportéra (Solr 10 už nemá žiadne MBeany JMX na čítanie). Solr 10 používa názvy OpenTelemetry, Solr 9 názvy `solr_metrics_*`: ponechané sú obe sady.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, súhrn), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (natívne metriky)

WildFly publikuje svoje metriky na `/metrics` správneho rozhrania (9990, subsystém `metrics`), bez exportéra. Štatistiky Undertow, dátových zdrojov a transakcií s `-Dwildfly.statistics-enabled=true` (alebo `statistics-enabled` v jednotlivých subsystémoch). Exportér JMX ako javaagent sa na WildFly 42 nespustí (konflikt s JBoss LogManager): správna cesta je natívny endpoint.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Dátové zdroje (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transakcie: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Tieto produkty bežia vnútri clustra: deklarujte ich v agentovi, ktorý cluster už číta (pozri [Kubernetes](/sk/docs/kubernetes/)), s adresou ich služby, napríklad:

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

Boli testované v zahadzovanom clustri k3s 1.35 (k3d), čítané cez presmerovanie portov.

### cert-manager

Graf Helm s `prometheus.enabled=true` (služba na 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` a `.renewal_timestamp`: časové pečiatky Unix (sekundy), `cert_manager.clock_time` (hodiny cert-managera), `cert_manager.controller.sync_calls` (`controller`).

Vypršanie sa publikuje ako časová pečiatka: HYPHA ho zobrazuje tak, ako je, a šablóna **Certifikát cert-manager nie je pripravený** vyvolá výstrahu, keď vydanie alebo obnovenie zlyhá.

### Velero

Server Velero, `/metrics` na 8085 (`metrics.enabled` v grafe).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (za s), `velero.backup.last_status` (`schedule`; 1 = uspela, 0 = zlyhala), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = úložisko nedostupné), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (časová pečiatka poslednej úspešnej zálohy): ponechané, počas testu nezaznamenané, pretože záloha zlyhala pre nedostatok úložiska.

### Argo CD

- `argocd`: kontrolér aplikácií, 8082 (služba `argocd-metrics`). `argocd.app.info` je 1 pre každú aplikáciu a jej popisky nesú stav: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: server repozitárov, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Proxy každého podu v meshi publikuje svoje metriky na `:4191/metrics`. Pre celý mesh radšej zamierte na Prometheus z `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), ktorý vracia rovnaké názvy s popiskami `namespace` a `deployment` (netestované: test čítal jeden proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` a `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operátor KEDA, `/metrics` na 8080 (`prometheus.operator.enabled=true` v grafe).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Šablóny monitorov

V **Monitory › Nový monitor › Zo šablóny**:

- **Všeobecný zber**: softvér nedostupný (podľa `instance_name`), zlyhávajúce načítanie JMX.
- **Infraštruktúra**: nezdravý cluster Consul, zapečatený Vault, etcd bez leadera, príliš pomalý disk etcd.
- **Sieť**: odpovede SERVFAIL CoreDNS, upstream server Traefiku nedostupný, chyby 5xx upstreamu Envoy, Kong nedosiahne na svoju databázu, nezdravý cieľ upstreamu Kongu.
- **Databázy**: nedostupné alebo nedostatočne replikované rozsahy (ranges) CockroachDB, vypršania časového limitu a nedostupné repliky Cassandry, zaostávajúca compaction Cassandry, nasýtený ScyllaDB, zlyhávajúce zápisy ScyllaDB.
- **Fronty správ**: nedostatočne replikované alebo offline partitions Kafky, nasýtená pamäť alebo úložisko brokera ActiveMQ, narastajúca fronta ActiveMQ, backlog Pulsaru, offline worker Celery, zlyhávajúce úlohy Celery.
- **Aplikácie**: starnúca fronta úloh Temporalu, chyby perzistencie Temporalu, zlyhávajúce workflow n8n, chyby 5xx GitLabu, požiadavky čakajúce v Pume, zlyhávajúce úlohy Sidekiqu, nedostupný komponent SonarQube, disk Elasticsearch v SonarQube.
- **Web**: chyby Tomcatu, chyby WildFly a transakcie s vypršaným časovým limitom. **Vyhľadávanie**: chyby požiadaviek Solr.
- **Kubernetes**: certifikát cert-manager nie je pripravený, posledná záloha Velero zlyhala, úložisko Velero nedostupné, aplikácia Argo CD v degradovanom stave alebo nesynchronizovaná, zlyhávajúce odpovede v meshi Linkerd, scalery KEDA v chybe.

## Hotové prístrojové panely

**Prístrojové panely › Katalóg**: jeden prístrojový panel na produkt (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), nainštalovaný jedným kliknutím a potom upraviteľný ako každý prístrojový panel.
