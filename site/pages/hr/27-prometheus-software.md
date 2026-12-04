---
id: prometheus-software
path: /hr/docs/prometheus-software/
title: "Softver koji izlaže Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Prometheus softver
section: Integracije
order: 27
updated: 2026-11-20
description: "Pomoću HYPHA-e nadzirite softver koji objavljuje Prometheus metrike (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) i Java softver preko Prometheus JMX exportera (Tomcat, Kafka, ActiveMQ, Cassandra)."
lead: Dvadeset i devet gotovih profila za OpenMetrics čitač agenta: jedan redak konfiguracije po proizvodu, čisti nazivi metrika, predlošci monitora i nadzorna ploča u katalogu za svaki.
---
## Ukratko

Svaki proizvod čita [OpenMetrics čitač](/hr/docs/generic-collection/) agenta s **profilom** koji određuje port, putanju, zadržane obitelji, njihove HYPHA nazive i zadržane naljepnice. Profili su pisani prema izlazu pravih proizvoda, pokrenutih u spremnicima u S33D testnom okruženju (verzije u zadnjem stupcu).

| Proizvod | Profil | Zadana adresa | Imenski prostor | Testirano na |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (samostalno) |
| Celery (preko Flowera) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 i 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (kontroler) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repozitoriji) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

„Testirano” znači da je proizvod radio u spremniku, da ga je agent pročitao i proizveo ovdje opisane nazive. Nekoliko obitelji koje proizvođač dokumentira, a nedostajale su tijekom testa (pojavljuju se tek nakon svog događaja), zadržano je i označeno niže.

## Deklariranje proizvoda

Jedan unos po proizvodu u `integrations.openmetrics`:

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

- `instance_name` je naziv profila ili `name`; svaka serija nosi i `endpoint`.
- Provjera `openmetrics.can_connect` postaje kritična kad cilj prestane odgovarati; predložak **Softver nedostupan (OpenMetrics profil)** nadzire je za zadani `instance_name`.
- Brojači postaju stope po sekundi, histogrami i sažeci daju `.count`, `.sum`, `.avg` i svoje percentile (`.p50`, `.p95`, `.p99`…).
- `metrics`, `rename`, `labels` i `tags` unosa proširuju profil; `max_series` (2.000) ograničava serije cilja.

## Infrastruktura

### HashiCorp Consul

U konfiguraciji Consul agenta: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (bez vremena zadržavanja odgovor je prazan). S ACL-ovima token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (po s), `consul.raft.commit_time` i `consul.raft.leader.last_contact` (sažeci u ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` i `.state.leader` (izbori).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, naljepnice `method` i `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul status svojih provjera zdravlja ne objavljuje u formatu Prometheus.

### HashiCorp Vault

U konfiguraciji Vaulta: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Token nije potreban ako listener ima `telemetry { unauthenticated_metrics_access = true }`, inače token čija politika čita `sys/metrics` (`bearer_token_file`). Profil cilja HTTPS, kao produkcijski Vault.

- `vault.core.unsealed` (0 = zapečaćen), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Trajanja u ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Zadržano, a nevideno tijekom testa (dev način): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (s uređajem za reviziju), `vault.raft.leader.last_contact` (integrirana pohrana).

### etcd

Klijentski port 2379 ili adresa `--listen-metrics-urls` (`http://127.0.0.1:2381` s kubeadmom).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Baza: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disk (histogrami, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Mreža: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (naljepnica `to`, klasteri s više članova), `etcd.grpc.handled` po `grpc_code`.

## Mreža

### CoreDNS

Dodatak `prometheus :9153` u Corefileu.

- `coredns.requests` (naljepnice `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Predmemorija: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Prosljeđivanje: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) ili `coredns.forward.*` (starije verzije).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; ulazna točka `traefik` (8080) poslužuje metrike, ili ona zadana s `--metrics.prometheus.entryPoint`. Naljepnice routera i servisa s `addRoutersLabels` i `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = provjera zdravlja ne prolazi), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (vremenska oznaka, naljepnica `cn`).

### Envoy Proxy

Administracijsko sučelje (`admin`, 9901), putanja `/stats/prometheus`. Trajanja u milisekundama.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` i `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Dodatak `prometheus` uključen (globalno ili po servisu; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` postavljeni na `true`), čita se na status listeneru (`status_listen = 0.0.0.0:8100`) ili u Admin API-ju. Latencije u milisekundama.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` i `.total`.

## Baze podataka

### CockroachDB

`/_status/vars` na HTTP portu (8080), preko HTTPS-a osim uz `--insecure` (`ca_file` pokazuje na CA klastera), bez autentifikacije. Izlaz je velik (≈ 1,8 MB): dovoljan je `interval: 30s`. Latencije u nanosekundama.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Naljepnice `node_id` i `store`.

### ScyllaDB

`/metrics` na portu 9180. Serije se zbrajaju po svim jezgrama (naljepnica `shard` se izostavlja); latencije koordinatora u mikrosekundama.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normalno), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` i `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Redovi poruka

### Apache Pulsar

`/metrics/` brokera (HTTP port 8080). Agregati brokera i po Pulsar imenskom prostoru: naljepnica `topic` se izostavlja, pa jedan dodatni topic ne znači jednu dodatnu seriju.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (poruke/s), `.throughput_in`, `.throughput_out` (bajtovi/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Po imenskom prostoru (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (preko Flowera)

Flower objavljuje metrike workera na `/metrics` (5555). Workeri moraju slati svoje događaje (`celery worker -E` ili `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` po `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) i `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplikacije

### n8n

`N8N_METRICS=true`. Izvršavanja workflowa s `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, po workflowu s `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (po s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Način reda (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (zadržano, netestirano: test je radio u običnom načinu).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

`global.metrics.prometheus.listenAddress` poslužitelja (9090 u Helm chartu, 8000 u Docker primjerima: prilagodite `url`). Trajanja u sekundama.

- `temporal.service.requests` i `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Redovi zadataka (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Ishodi workflowa (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Tijekom testa viđen je samo `terminate`; ostali se pojavljuju sa svojim događajem.

### GitLab

Tri profila za Omnibus instalaciju, koje agent čita na GitLab stroju:

- `gitlab`: Rails i Puma, `/-/metrics` na Pumi (`127.0.0.1:8080`) ili iza nginxa; adresa agenta mora biti u `gitlab_rails['monitoring_whitelist']` (prema zadanim postavkama 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrike:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Test je radio sa smanjenim postavkama (Puma u single načinu, 5 Sidekiq niti, ugrađeni Prometheus isključen); profil vrijedi i za zadanu konfiguraciju.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 i noviji), čita se sa zaglavljem sistemske zaporke (`sonar.web.systemPasscode`) ili administratorskim tokenom:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = radi).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Prometheus JMX exporter

Tomcat, Kafka, ActiveMQ i Cassandra ne objavljuju Prometheus metrike: njihove JMX MBeanove čita službeni **Prometheus JMX exporter**, učitan kao javaagent u JVM. Preuzmite `jmx_prometheus_javaagent-1.7.0.jar` iz izdanja projekta `prometheus/jmx_exporter` na GitHubu (SHA-256 zbroj objavljen je uz njega; Maven Central staje na 1.0.1), uz njega stavite datoteku pravila proizvoda (niže), zatim JVM-u dodajte:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` ispred porta drži exporter na loopbacku. Svaki profil zadržava i JVM metrike koje exporter objavljuje: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = nečitljivi MBeanovi), `.jmx.scrape_duration`.

Pravila ograničavaju čitane MBeanove (`includeObjectNames`): potpuno čitanje Kafke ili Cassandre skupo je za JVM i daje tisuće serija.

### Apache Tomcat

U `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Po konektoru (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms po s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Po aplikaciji (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` prije pokretanja brokera. Kafkini alati (`kafka-*.sh`) također čitaju `KAFKA_OPTS`: pokrećite ih s praznim `KAFKA_OPTS=`, inače zauzmu port exportera.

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

- Broker (sve teme): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikacija: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Kontroler: `kafka.controller.active` (1 na aktivnom kontroleru), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Zahtjevi (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` i `.p99` (ms). Mirovanje: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (razlomak, 1 = u mirovanju). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Zaostajanje potrošača čita se kod potrošača, ne u brokeru.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (u `bin/setenv` ili okruženju): vrijednost zamjenjuje vrijednost skripte, pa zadržite postavke memorije i prijave, na primjer `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Naredbe `activemq producer`, `consumer`… također čitaju `ACTIVEMQ_OPTS`: dajte im vrijednost bez javaagenta.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% ograničenja; pri 100 % producenti su blokirani), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Redovi i teme (`destination`, `destination_type`), bez savjetodavnih odredišta `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (čita ga `cassandra-env.sh`). Latencije klijentskih zahtjeva u mikrosekundama.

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

- Klijentski zahtjevi (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (izvorne metrike)

Solr 9 i 10 objavljuju svoje metrike u formatu Prometheus na `/solr/admin/metrics?wt=prometheus`, bez exportera (Solr 10 nema više JMX MBeanova za čitanje). Solr 10 koristi OpenTelemetry nazive, Solr 9 nazive `solr_metrics_*`: zadržana su oba skupa.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, sažetak), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (izvorne metrike)

WildFly objavljuje svoje metrike na `/metrics` upravljačkog sučelja (9990, podsustav `metrics`), bez exportera. Statistika Undertowa, datasourcea i transakcija s `-Dwildfly.statistics-enabled=true` (ili `statistics-enabled` po podsustavu). JMX exporter kao javaagent ne pokreće se na WildFlyju 42 (sukob s JBoss LogManagerom): izvorna krajnja točka je pravi put.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasourceovi (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transakcije: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Ti proizvodi rade unutar klastera: deklarirajte ih u agentu koji već čita klaster (vidi [Kubernetes](/hr/docs/kubernetes/)), s adresom njihova servisa, na primjer:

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

Testirani su u jednokratnom k3s 1.35 klasteru (k3d), čitani preko port forwardinga.

### cert-manager

Helm chart s `prometheus.enabled=true` (servis na 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` i `.renewal_timestamp`: Unix vremenske oznake (sekunde), `cert_manager.clock_time` (sat cert-managera), `cert_manager.controller.sync_calls` (`controller`).

Istek se objavljuje kao vremenska oznaka: HYPHA ga prikazuje onakvim kakav jest, a predložak **Certifikat cert-managera nije spreman** javlja alarm kad izdavanje ili obnova ne uspije.

### Velero

Velero poslužitelj, `/metrics` na 8085 (`metrics.enabled` u chartu).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (po s), `velero.backup.last_status` (`schedule`; 1 = uspjelo, 0 = nije uspjelo), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = pohrana nedostupna), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (vremenska oznaka zadnje uspješne sigurnosne kopije): zadržano, nevideno tijekom testa, u kojem sigurnosna kopija nije uspjela zbog nedostatka pohrane.

### Argo CD

- `argocd`: kontroler aplikacija, 8082 (servis `argocd-metrics`). `argocd.app.info` je 1 po aplikaciji, a njezine naljepnice nose stanje: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: poslužitelj repozitorija, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Proxy svakog poda u meshu objavljuje svoje metrike na `:4191/metrics`. Za cijeli mesh radije ciljajte Prometheus iz `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), koji vraća ista imena s naljepnicama `namespace` i `deployment` (netestirano: test je čitao jedan proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` i `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

KEDA operator, `/metrics` na 8080 (`prometheus.operator.enabled=true` u chartu).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Predlošci monitora

U **Monitori › Novi monitor › Iz predloška**:

- **Generičko prikupljanje**: softver nedostupan (po `instance_name`), JMX čitanje ne uspijeva.
- **Infrastruktura**: Consul klaster neispravan, Vault zapečaćen, etcd bez lidera, etcd disk presporo.
- **Mreža**: SERVFAIL odgovori CoreDNS-a, Traefik upstream poslužitelj ne radi, 5xx pogreške Envoy upstreama, Kong ne može doseći svoju bazu, neispravan Kong upstream cilj.
- **Baze podataka**: nedostupni ili nedovoljno replicirani CockroachDB rasponi, Cassandra istek vremena i nedostupne replike, Cassandra kompakcije kasne, ScyllaDB zasićen, ScyllaDB pisanja ne uspijevaju.
- **Redovi poruka**: nedovoljno replicirane ili offline Kafka particije, memorija ili pohrana ActiveMQ brokera zasićena, ActiveMQ red se nakuplja, Pulsar backlog, Celery worker offline, Celery zadaci ne uspijevaju.
- **Aplikacije**: Temporal red zadataka stari, Temporal pogreške perzistencije, n8n workflowi ne uspijevaju, GitLab 5xx pogreške, zahtjevi na čekanju u Pumi, Sidekiq poslovi ne uspijevaju, SonarQube komponenta ne radi, SonarQube Elasticsearch disk.
- **Web**: Tomcat pogreške, WildFly pogreške i transakcije s isteklim vremenom; **Pretraživanje**: Solr pogreške zahtjeva.
- **Kubernetes**: certifikat cert-managera nije spreman, zadnja Velero sigurnosna kopija nije uspjela, Velero pohrana nedostupna, Argo CD aplikacija degradirana ili nesinkronizirana, neuspjeli odgovori u Linkerd meshu, KEDA scaleri u pogrešci.

## Gotove nadzorne ploče

**Nadzorne ploče › Katalog**: jedna nadzorna ploča po proizvodu (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), instalirana jednim klikom, zatim uređiva kao svaka nadzorna ploča.
