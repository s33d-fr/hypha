---
id: prometheus-software
path: /hu/docs/prometheus-software/
title: "Prometheus-metrikákat publikáló szoftverek: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Prometheus-szoftverek
section: Integrációk
order: 27
updated: 2026-11-20
description: Figyeld a HYPHA-val a Prometheus-metrikákat publikáló szoftvereket (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA), valamint a Java-szoftvereket a Prometheus JMX exporteren át (Tomcat, Kafka, ActiveMQ, Cassandra).
lead: Huszonkilenc kész profil az ügynök OpenMetrics-olvasójához, termékenként egyetlen konfigurációs sorral, tiszta metrikanevekkel, monitorsablonokkal és egy katalógus-irányítópulttal.
---
## Áttekintés

Minden terméket az ügynök [OpenMetrics-olvasója](/hu/docs/generic-collection/) olvas be egy **profillal**, amely megadja a portot, az útvonalat, a megtartott családokat, azok HYPHA-beli nevét és a megtartott címkéket. A profilokat a valódi termékek kimenetére írtuk, amelyeket az S33D tesztkörnyezetében konténerekben futtattunk (a verziók az utolsó oszlopban vannak).

| Termék | Profil | Alapértelmezett cím | Névtér | Tesztelve ezen |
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
| Celery (Flowerön át) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 és 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (vezérlő) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (tárolók) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

A „tesztelve” azt jelenti, hogy a termék konténerben futott, az ügynök beolvasta, és az itt leírt neveket állította elő. Néhány család, amelyet a gyártó dokumentál, de a teszt alatt nem jelent meg (csak az eseményük után tűnnek fel), megmaradt, és lent jelezzük őket.

## Termék megadása

Termékenként egy bejegyzés az `integrations.openmetrics` alatt:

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

- Az `instance_name` a profil neve, vagy a `name`; minden adatsor az `endpoint` címkét is viseli.
- Az `openmetrics.can_connect` ellenőrzés kritikus lesz, ha a célpont nem válaszol többé; a **Software unreachable (OpenMetrics profile)** sablon egy adott `instance_name`-et figyel.
- A számlálókból másodpercenkénti ráták lesznek, a hisztogramok és az összegzések `.count`, `.sum`, `.avg` értéket és percentiliseket adnak (`.p50`, `.p95`, `.p99`…).
- A bejegyzés `metrics`, `rename`, `labels` és `tags` kulcsa kiegészíti a profilt; a `max_series` (2000) korlátozza egy célpont adatsorainak számát.

## Infrastruktúra

### HashiCorp Consul

A Consul-ügynök konfigurációjában: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (megőrzési idő nélkül a válasz üres). ACL-ek esetén `agent:read` jogú token (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalógus: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (másodpercenként), `consul.raft.commit_time` és `consul.raft.leader.last_contact` (összegzések ms-ban: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` és `.state.leader` (választások).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, `method` és `path` címke), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

A Consul nem publikálja az állapot-ellenőrzéseinek státuszát Prometheus-formátumban.

### HashiCorp Vault

A Vault konfigurációjában: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Nem kell token, ha a listener beállítása `telemetry { unauthenticated_metrics_access = true }`; különben olyan token kell, amelynek szabálya olvassa a `sys/metrics` útvonalat (`bearer_token_file`). A profil HTTPS-re céloz, mint egy éles Vault.

- `vault.core.unsealed` (0 = lezárt), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Időtartamok ms-ban (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Megtartva, bár a teszt alatt (fejlesztői módban) nem láttuk: `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (audit eszközzel), `vault.raft.leader.last_contact` (integrált tárolás).

### etcd

A 2379-es kliensport, vagy a `--listen-metrics-urls` címe (kubeadm esetén `http://127.0.0.1:2381`).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Adatbázis: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Lemez (hisztogramok, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Hálózat: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (`to` címke, több tagú fürtök), `etcd.grpc.handled` a `grpc_code` szerint.

## Hálózat

### CoreDNS

A `prometheus :9153` plugin a Corefile-ban.

- `coredns.requests` (`server`, `zone`, `type` címke), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Gyorsítótár: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Továbbítás: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) vagy `coredns.forward.*` (régebbi verziók).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; a metrikákat a `traefik` belépési pont (8080) szolgálja ki, vagy az, amelyet a `--metrics.prometheus.entryPoint` megad. A router- és szolgáltatáscímkék az `addRoutersLabels` és az `addServicesLabels` beállítással kapcsolhatók be.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = megbukott állapot-ellenőrzés), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (időbélyeg, `cn` címke).

### Envoy Proxy

Az admin felület (`admin`, 9901), útvonal: `/stats/prometheus`. Az időtartamok ezredmásodpercben vannak.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` és `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Bekapcsolt `prometheus` plugin (globálisan vagy szolgáltatásonként; a `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` értéke `true`), a státusz-listeneren (`status_listen = 0.0.0.0:8100`) vagy az Admin API-n olvasva. A késleltetések ezredmásodpercben vannak.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` és `.total`.

## Adatbázisok

### CockroachDB

A `/_status/vars` a HTTP-porton (8080), HTTPS-en, hacsak nincs `--insecure` (a `ca_file` a fürt CA-jára mutat), hitelesítés nélkül. A kimenet nagy (≈ 1,8 MB): elég az `interval: 30s`. A késleltetések nanomásodpercben vannak.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. A `node_id` és a `store` címke.

### ScyllaDB

A `/metrics` a 9180-as porton. Az adatsorokat az összes magra összegezzük (a `shard` címke elmarad); a koordinátor késleltetései mikroszekundumban vannak.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normál), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` és `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Üzenetsorok

### Apache Pulsar

A bróker `/metrics/` útvonala (8080-as HTTP-port). Bróker- és Pulsar-névtér szintű összesítések: a `topic` címke elmarad, így egy újabb topic nem jelent újabb adatsort.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (üzenet/s), `.throughput_in`, `.throughput_out` (bájt/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Névterenként (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (Flowerön át)

A Flower a workerek metrikáit a `/metrics` útvonalon publikálja (5555). A workereknek el kell küldeniük az eseményeiket (`celery worker -E`, vagy `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` `type` szerint (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) és `task` szerint, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Alkalmazások

### n8n

`N8N_METRICS=true`. A workflow-végrehajtások az `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true` beállítással, workflow-onként az `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true` beállítással.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (másodpercenként), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Sorkezelő mód (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (megtartva, nem tesztelve: a teszt normál módban futott).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

A szerver `global.metrics.prometheus.listenAddress` beállítása (9090 a Helm chartban, 8000 a Docker-példákban: igazítsd az `url` értékét). Az időtartamok másodpercben vannak.

- `temporal.service.requests` és `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Feladatsorok (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Workflow-kimenetek (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. A teszt alatt csak a `terminate` jelent meg; a többi az eseményével együtt tűnik fel.

### GitLab

Három profil egy Omnibus-telepítéshez, amelyet az ügynök a GitLab gépén olvas:

- `gitlab`: Rails és Puma, a `/-/metrics` a Pumán (`127.0.0.1:8080`) vagy az nginx mögött; az ügynök címének szerepelnie kell a `gitlab_rails['monitoring_whitelist']` listában (alapértelmezés szerint 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrikák:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

A teszt csökkentett beállításokkal futott (Puma egyedi módban, 5 Sidekiq-szál, a beépített Prometheus kikapcsolva); a profil az alapértelmezett konfigurációra is érvényes.

### SonarQube

Az `/api/monitoring/metrics` (SonarQube 9.3-tól), a rendszer-jelszó fejlécével (`sonar.web.systemPasscode`) vagy egy rendszergazdai tokennel olvasva:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = működik).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### A Prometheus JMX exporter

A Tomcat, a Kafka, az ActiveMQ és a Cassandra nem publikál Prometheus-metrikákat: a JMX MBean-jeiket a hivatalos **Prometheus JMX exporter** olvassa, amelyet javaagentként töltesz be a JVM-be. Töltsd le a `jmx_prometheus_javaagent-1.7.0.jar` fájlt a `prometheus/jmx_exporter` projekt GitHubon közzétett kiadásai közül (az SHA-256 összeg mellette található; a Maven Central az 1.0.1-nél megáll), tedd mellé a termék szabályfájlját (lent), majd add hozzá a JVM-hez:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

A port előtti `127.0.0.1:` a loopbackre korlátozza az exportert. Minden profil megtartja az exporter által publikált JVM-metrikákat is: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = olvashatatlan MBean-ek), `.jmx.scrape_duration`.

A szabályok korlátozzák a beolvasott MBean-eket (`includeObjectNames`): a Kafka vagy a Cassandra teljes beolvasása megterheli a JVM-et, és több ezer adatsort ad.

### Apache Tomcat

A `bin/setenv.sh` fájlban: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Csatlakozónként (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms másodpercenként), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Alkalmazásonként (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` a bróker indítása előtt. A Kafka eszközei (`kafka-*.sh`) szintén olvassák a `KAFKA_OPTS` változót: üres `KAFKA_OPTS=` értékkel futtasd őket, különben elfoglalják az exporter portját.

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

- Bróker (minden topic): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replikáció: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Kontroller: `kafka.controller.active` (1 az aktív kontrolleren), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Kérések (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` és `.p99` (ms). Tétlenség: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (tört, 1 = tétlen). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

A fogyasztói lemaradást a fogyasztóknál olvassuk, nem a bróker oldalán.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (a `bin/setenv` fájlban vagy a környezetben): az értéke felváltja a szkriptét, ezért tartsd meg a memória- és bejelentkezési beállításokat, például `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Az `activemq producer`, `consumer`… parancsok szintén olvassák az `ACTIVEMQ_OPTS` változót: adj nekik a javaagent nélküli értéket.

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

- Bróker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (a korlátok %-a; 100 %-nál a producerek blokkolódnak), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Sorok és topicok (`destination`, `destination_type`), az `ActiveMQ.Advisory.*` advisory célok nélkül: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (a `cassandra-env.sh` olvassa). A klienskérések késleltetései mikroszekundumban vannak.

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

- Klienskérések (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (natív metrikák)

A Solr 9 és 10 a metrikáit Prometheus-formátumban publikálja a `/solr/admin/metrics?wt=prometheus` címen, exporter nélkül (a Solr 10-ben már nincs olvasható JMX MBean). A Solr 10 OpenTelemetry-neveket használ, a Solr 9 `solr_metrics_*` neveket: mindkét készlet megmarad.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, összegzés), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (natív metrikák)

A WildFly a metrikáit a management felület `/metrics` útvonalán publikálja (9990, `metrics` alrendszer), exporter nélkül. Az Undertow-, datasource- és tranzakciós statisztikák a `-Dwildfly.statistics-enabled=true` beállítással (vagy alrendszerenként a `statistics-enabled` beállítással) érhetők el. A JMX exporter javaagentként nem indul el a WildFly 42-n (ütközés a JBoss LogManagerrel): a natív végpont a járható út.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasource-ok (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Tranzakciók: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Ezek a termékek a fürtön belül futnak: add meg őket abban az ügynökben, amely már a fürtöt olvassa (lásd [Kubernetes](/hu/docs/kubernetes/)), a szolgáltatásuk címével, például:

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

Ezeket egy eldobható k3s 1.35 fürtben (k3d) teszteltük, portátirányítással olvasva.

### cert-manager

A Helm chart `prometheus.enabled=true` beállítással (szolgáltatás a 9402-es porton).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` és `.renewal_timestamp`: Unix-időbélyegek (másodperc), `cert_manager.clock_time` (a cert-manager órája), `cert_manager.controller.sync_calls` (`controller`).

A lejáratot időbélyegként publikálják: a HYPHA ezt változtatás nélkül mutatja, a **cert-manager certificate not ready** sablon pedig riaszt, ha a kiállítás vagy a megújítás meghiúsul.

### Velero

A Velero szerver, `/metrics` a 8085-ös porton (a chartban `metrics.enabled`).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (másodpercenként), `velero.backup.last_status` (`schedule`; 1 = sikerült, 0 = meghiúsult), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = a tárhely nem érhető el), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (az utolsó sikeres mentés időbélyege): megtartva, a teszt alatt nem láttuk, mert a mentés tárhely hiányában meghiúsult.

### Argo CD

- `argocd`: az alkalmazásvezérlő, 8082 (`argocd-metrics` szolgáltatás). Az `argocd.app.info` alkalmazásonként 1, és a címkéi hordozzák az állapotot: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: a tárolókiszolgáló, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Minden meshbe vont pod proxyja a metrikáit a `:4191/metrics` címen publikálja. A teljes meshhez inkább a `linkerd-viz` Prometheusára célozz (`/federate?match[]={job="linkerd-proxy"}`), amely ugyanezeket a neveket adja a `namespace` és a `deployment` címkével (nem tesztelve: a teszt egyetlen proxyt olvasott).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` és `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

A KEDA operátor, `/metrics` a 8080-as porton (a chartban `prometheus.operator.enabled=true`).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Monitorsablonok

A **Monitorok › Új monitor › Sablonból** menüpontban:

- **Általános gyűjtés**: elérhetetlen szoftver (`instance_name` szerint), hibás JMX-beolvasás.
- **Infrastruktúra**: nem egészséges Consul-fürt, lezárt Vault, vezető nélküli etcd, túl lassú etcd-lemez.
- **Hálózat**: CoreDNS SERVFAIL-válaszok, leállt Traefik upstream szerver, Envoy upstream 5xx hibák, a Kong nem éri el az adatbázisát, nem egészséges Kong upstream célpont.
- **Adatbázisok**: elérhetetlen vagy alulreplikált CockroachDB-tartományok, Cassandra időtúllépések és elérhetetlen replikák, lemaradó Cassandra-tömörítések, telített ScyllaDB, hibás ScyllaDB-írások.
- **Üzenetsorok**: alulreplikált vagy offline Kafka-partíciók, telített ActiveMQ-bróker memória vagy tár, felgyülemlő ActiveMQ-sor, Pulsar-lemaradás, offline Celery worker, hibás Celery-feladatok.
- **Alkalmazások**: öregedő Temporal feladatsor, Temporal persistence hibák, hibás n8n workflow-k, GitLab 5xx hibák, a Pumában várakozó kérések, hibás Sidekiq-feladatok, leállt SonarQube-komponens, SonarQube Elasticsearch lemez.
- **Web**: Tomcat-hibák, WildFly-hibák és időtúllépett tranzakciók; **Keresés**: Solr-kérések hibái.
- **Kubernetes**: nem kész cert-manager tanúsítvány, meghiúsult utolsó Velero-mentés, elérhetetlen Velero-tárhely, leromlott vagy szinkronból kiesett Argo CD alkalmazás, hibás válaszok a Linkerd meshben, hibás KEDA scalerek.

## Kész irányítópultok

**Irányítópultok › Katalógus**: termékenként egy irányítópult (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), egy kattintással telepíthető, utána bármely irányítópulthoz hasonlóan szerkeszthető.
