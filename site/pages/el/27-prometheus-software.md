---
id: prometheus-software
path: /el/docs/prometheus-software/
title: "Λογισμικό που εκθέτει Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Λογισμικό Prometheus
section: Ενσωματώσεις
order: 27
updated: 2026-11-20
description: Παρακολουθήστε με το HYPHA το λογισμικό που δημοσιεύει μετρήσεις Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) και το λογισμικό Java μέσω του Prometheus JMX exporter (Tomcat, Kafka, ActiveMQ, Cassandra).
lead: Είκοσι εννέα έτοιμα προφίλ για τον αναγνώστη OpenMetrics του agent: μία γραμμή ρύθμισης ανά προϊόν, καθαρά ονόματα μετρήσεων, πρότυπα monitors και πίνακας ελέγχου καταλόγου για καθένα.
---
## Με μια ματιά

Κάθε προϊόν διαβάζεται από τον [αναγνώστη OpenMetrics](/el/docs/generic-collection/) του agent με ένα **προφίλ** που ορίζει τη θύρα, τη διαδρομή, τις οικογένειες που διατηρούνται, τα ονόματά τους στο HYPHA και τις ετικέτες που διατηρούνται. Τα προφίλ γράφτηκαν με βάση τις εκθέσεις των πραγματικών προϊόντων, που εκτελέστηκαν σε containers σε περιβάλλον δοκιμών της S33D (οι εκδόσεις στην τελευταία στήλη).

| Προϊόν | Προφίλ | Προεπιλεγμένη διεύθυνση | Namespace | Δοκιμάστηκε σε |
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
| Celery (μέσω Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 και 9.11.0 |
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

«Δοκιμάστηκε» σημαίνει ότι το προϊόν εκτελέστηκε σε container, ο agent το διάβασε και παρήγαγε τα ονόματα που περιγράφονται εδώ. Μερικές οικογένειες που τεκμηριώνει ο κατασκευαστής αλλά απουσίαζαν κατά τη δοκιμή (εμφανίζονται μόνο μετά το συμβάν τους) διατηρούνται και επισημαίνονται παρακάτω.

## Δήλωση ενός προϊόντος

Μία καταχώριση ανά προϊόν στο `integrations.openmetrics`:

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

- Το `instance_name` είναι το όνομα του προφίλ ή το `name`· κάθε σειρά φέρει επίσης το `endpoint`.
- Ο έλεγχος `openmetrics.can_connect` γίνεται κρίσιμος όταν ο στόχος σταματά να απαντά· το πρότυπο **Λογισμικό μη προσβάσιμο (προφίλ OpenMetrics)** τον παρακολουθεί για ένα δεδομένο `instance_name`.
- Οι μετρητές γίνονται ρυθμοί ανά δευτερόλεπτο, τα ιστογράμματα και τα summaries δίνουν `.count`, `.sum`, `.avg` και τα εκατοστημόριά τους (`.p50`, `.p95`, `.p99`…).
- Τα `metrics`, `rename`, `labels` και `tags` της καταχώρισης επεκτείνουν το προφίλ· το `max_series` (2.000) περιορίζει τις σειρές ενός στόχου.

## Υποδομή

### HashiCorp Consul

Στη ρύθμιση του agent Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (χωρίς χρόνο διατήρησης η απάντηση είναι κενή). Με ACLs, ένα token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Κατάλογος: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (ανά s), `consul.raft.commit_time` και `consul.raft.leader.last_contact` (summaries σε ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` και `.state.leader` (εκλογές).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, ετικέτες `method` και `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Το Consul δεν δημοσιεύει την κατάσταση των ελέγχων υγείας του σε μορφή Prometheus.

### HashiCorp Vault

Στη ρύθμιση του Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Δεν χρειάζεται token αν ο listener έχει `telemetry { unauthenticated_metrics_access = true }`, διαφορετικά ένα token του οποίου η πολιτική διαβάζει το `sys/metrics` (`bearer_token_file`). Το προφίλ στοχεύει HTTPS, όπως ένα Vault παραγωγής.

- `vault.core.unsealed` (0 = σφραγισμένο), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Διάρκειες σε ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Διατηρούνται χωρίς να έχουν φανεί κατά τη δοκιμή (λειτουργία dev): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (με συσκευή audit), `vault.raft.leader.last_contact` (ενσωματωμένη αποθήκευση).

### etcd

Θύρα πελατών 2379, ή η διεύθυνση του `--listen-metrics-urls` (`http://127.0.0.1:2381` με kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Βάση δεδομένων: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Δίσκος (ιστογράμματα, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Δίκτυο: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (ετικέτα `to`, clusters πολλών μελών), `etcd.grpc.handled` ανά `grpc_code`.

## Δίκτυο

### CoreDNS

Plugin `prometheus :9153` στο Corefile.

- `coredns.requests` (ετικέτες `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Cache: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Προώθηση: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) ή `coredns.forward.*` (παλαιότερες εκδόσεις).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`· το σημείο εισόδου `traefik` (8080) εξυπηρετεί τις μετρήσεις, ή εκείνο που ορίζεται από το `--metrics.prometheus.entryPoint`. Ετικέτες router και service με `addRoutersLabels` και `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`· 0 = αποτυχημένος έλεγχος υγείας), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (χρονοσφραγίδα, ετικέτα `cn`).

### Envoy Proxy

Διεπαφή διαχείρισης (`admin`, 9901), διαδρομή `/stats/prometheus`. Διάρκειες σε χιλιοστά του δευτερολέπτου.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` και `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`· `envoy.listener.downstream.cx_active`.

### Kong Gateway

Plugin `prometheus` ενεργοποιημένο (καθολικά ή ανά service· τα `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` ορισμένα σε `true`), που διαβάζεται στον listener κατάστασης (`status_listen = 0.0.0.0:8100`) ή στο Admin API. Καθυστερήσεις σε χιλιοστά του δευτερολέπτου.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` και `.total`.

## Βάσεις δεδομένων

### CockroachDB

`/_status/vars` στη θύρα HTTP (8080), μέσω HTTPS εκτός αν `--insecure` (`ca_file` που δείχνει την CA του cluster), χωρίς ταυτοποίηση. Η έκθεση είναι μεγάλη (≈ 1,8 MB): αρκεί `interval: 30s`. Καθυστερήσεις σε νανοδευτερόλεπτα.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Ετικέτες `node_id` και `store`.

### ScyllaDB

`/metrics` στη θύρα 9180. Οι σειρές αθροίζονται σε όλους τους πυρήνες (η ετικέτα `shard` απορρίπτεται)· καθυστερήσεις coordinator σε μικροδευτερόλεπτα.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = κανονική), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` και `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Ουρές μηνυμάτων

### Apache Pulsar

Το `/metrics/` του broker (θύρα HTTP 8080). Συγκεντρωτικά ανά broker και ανά namespace Pulsar: η ετικέτα `topic` απορρίπτεται, οπότε ένα επιπλέον topic δεν σημαίνει μία επιπλέον σειρά.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (μηνύματα/s), `.throughput_in`, `.throughput_out` (byte/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Ανά namespace (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (μέσω Flower)

Το Flower δημοσιεύει τις μετρήσεις των workers στο `/metrics` (5555). Οι workers πρέπει να στέλνουν τα συμβάντα τους (`celery worker -E` ή `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` ανά `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) και `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Εφαρμογές

### n8n

`N8N_METRICS=true`. Εκτελέσεις workflow με `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, ανά workflow με `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (ανά s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Λειτουργία ουράς (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (διατηρούνται, δεν δοκιμάστηκαν: η δοκιμή εκτελέστηκε σε κανονική λειτουργία).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

Το `global.metrics.prometheus.listenAddress` του διακομιστή (9090 στο chart Helm, 8000 στα παραδείγματα Docker: προσαρμόστε το `url`). Διάρκειες σε δευτερόλεπτα.

- `temporal.service.requests` και `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Task queues (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Αποτελέσματα workflow (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Μόνο το `terminate` φάνηκε κατά τη δοκιμή· τα υπόλοιπα εμφανίζονται με το συμβάν τους.

### GitLab

Τρία προφίλ για εγκατάσταση Omnibus, που διαβάζονται από τον agent στο μηχάνημα του GitLab:

- `gitlab`: Rails και Puma, `/-/metrics` στο Puma (`127.0.0.1:8080`) ή πίσω από nginx· η διεύθυνση του agent πρέπει να βρίσκεται στο `gitlab_rails['monitoring_whitelist']` (127.0.0.0/8 από προεπιλογή).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Μετρήσεις:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Η δοκιμή εκτελέστηκε με μειωμένες ρυθμίσεις (Puma σε λειτουργία single, 5 νήματα Sidekiq, ενσωματωμένο Prometheus απενεργοποιημένο)· το προφίλ ισχύει και για την προεπιλεγμένη ρύθμιση.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 και νεότερο), που διαβάζεται με την κεφαλίδα του κωδικού συστήματος (`sonar.web.systemPasscode`) ή με token διαχειριστή:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = λειτουργεί).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Ο Prometheus JMX exporter

Τα Tomcat, Kafka, ActiveMQ και Cassandra δεν δημοσιεύουν μετρήσεις Prometheus: τα JMX MBeans τους διαβάζονται από τον επίσημο **Prometheus JMX exporter**, που φορτώνεται ως javaagent στην JVM. Κατεβάστε το `jmx_prometheus_javaagent-1.7.0.jar` από τις εκδόσεις του έργου `prometheus/jmx_exporter` στο GitHub (το άθροισμα SHA-256 δημοσιεύεται δίπλα του· το Maven Central σταματά στο 1.0.1), τοποθετήστε δίπλα του το αρχείο κανόνων του προϊόντος (παρακάτω) και μετά προσθέστε στην JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

Το `127.0.0.1:` πριν από τη θύρα κρατά τον exporter στο loopback. Κάθε προφίλ διατηρεί επίσης τις μετρήσεις JVM που δημοσιεύει ο exporter: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = μη αναγνώσιμα MBeans), `.jmx.scrape_duration`.

Οι κανόνες περιορίζουν τα MBeans που διαβάζονται (`includeObjectNames`): μια πλήρης συλλογή του Kafka ή του Cassandra είναι δαπανηρή για την JVM και αποδίδει χιλιάδες σειρές.

### Apache Tomcat

Στο `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Ανά connector (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms ανά s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Ανά εφαρμογή (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` πριν από την εκκίνηση του broker. Τα εργαλεία του Kafka (`kafka-*.sh`) διαβάζουν επίσης το `KAFKA_OPTS`: εκτελέστε τα με κενό `KAFKA_OPTS=`, διαφορετικά καταλαμβάνουν τη θύρα του exporter.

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

- Broker (όλα τα topics): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Αναπαραγωγή: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controller: `kafka.controller.active` (1 στον ενεργό controller), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Αιτήματα (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` και `.p99` (ms). Αδράνεια: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (κλάσμα, 1 = αδρανής). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Η καθυστέρηση των καταναλωτών (consumer lag) διαβάζεται στους καταναλωτές, όχι στον broker.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (στο `bin/setenv` ή στο περιβάλλον): η τιμή αντικαθιστά εκείνη του script, οπότε διατηρήστε τις ρυθμίσεις μνήμης και σύνδεσης, για παράδειγμα `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Οι εντολές `activemq producer`, `consumer`… διαβάζουν επίσης το `ACTIVEMQ_OPTS`: δώστε τους μια τιμή χωρίς το javaagent.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% των ορίων· στο 100 % οι producers μπλοκάρονται), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Ουρές και topics (`destination`, `destination_type`), χωρίς τους προορισμούς `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (διαβάζεται από το `cassandra-env.sh`). Καθυστερήσεις αιτημάτων πελατών σε μικροδευτερόλεπτα.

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

- Αιτήματα πελατών (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (εγγενείς μετρήσεις)

Τα Solr 9 και 10 δημοσιεύουν τις μετρήσεις τους σε μορφή Prometheus στο `/solr/admin/metrics?wt=prometheus`, χωρίς exporter (το Solr 10 δεν έχει πια JMX MBeans για ανάγνωση). Το Solr 10 χρησιμοποιεί ονόματα OpenTelemetry, το Solr 9 ονόματα `solr_metrics_*`: διατηρούνται και τα δύο σύνολα.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, summary), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (εγγενείς μετρήσεις)

Το WildFly δημοσιεύει τις μετρήσεις του στο `/metrics` της διεπαφής διαχείρισης (9990, υποσύστημα `metrics`), χωρίς exporter. Στατιστικά Undertow, datasource και συναλλαγών με `-Dwildfly.statistics-enabled=true` (ή `statistics-enabled` ανά υποσύστημα). Ο JMX exporter ως javaagent δεν ξεκινά στο WildFly 42 (σύγκρουση με το JBoss LogManager): το εγγενές endpoint είναι ο δρόμος.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasources (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Συναλλαγές: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Αυτά τα προϊόντα εκτελούνται μέσα στο cluster: δηλώστε τα στον agent που ήδη διαβάζει το cluster (δείτε [Kubernetes](/el/docs/kubernetes/)), με τη διεύθυνση του service τους, για παράδειγμα:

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

Δοκιμάστηκαν σε ένα πρόχειρο cluster k3s 1.35 (k3d), που διαβάστηκε μέσω port forwarding.

### cert-manager

Chart Helm με `prometheus.enabled=true` (service στο 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown· `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` και `.renewal_timestamp`: χρονοσφραγίδες Unix (δευτερόλεπτα), `cert_manager.clock_time` (το ρολόι του cert-manager), `cert_manager.controller.sync_calls` (`controller`).

Η λήξη δημοσιεύεται ως χρονοσφραγίδα: το HYPHA την εμφανίζει ως έχει και το πρότυπο **cert-manager certificate not ready** ειδοποιεί όταν η έκδοση ή η ανανέωση αποτυγχάνει.

### Velero

Διακομιστής Velero, `/metrics` στο 8085 (`metrics.enabled` στο chart).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (ανά s), `velero.backup.last_status` (`schedule`· 1 = επιτυχία, 0 = αποτυχία), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`· 0 = αποθήκευση μη προσβάσιμη), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (χρονοσφραγίδα του τελευταίου επιτυχούς αντιγράφου): διατηρείται, δεν φάνηκε κατά τη δοκιμή, στην οποία το αντίγραφο απέτυχε λόγω έλλειψης αποθήκευσης.

### Argo CD

- `argocd`: controller εφαρμογών, 8082 (service `argocd-metrics`). Το `argocd.app.info` είναι 1 ανά εφαρμογή και οι ετικέτες του φέρουν την κατάσταση: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: διακομιστής αποθετηρίων, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Το proxy κάθε pod στο mesh δημοσιεύει τις μετρήσεις του στο `:4191/metrics`. Για ολόκληρο το mesh, στοχεύστε καλύτερα το Prometheus του `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), που επιστρέφει τα ίδια ονόματα με τις ετικέτες `namespace` και `deployment` (δεν δοκιμάστηκε: η δοκιμή διάβασε ένα proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure· `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` και `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operator KEDA, `/metrics` στο 8080 (`prometheus.operator.enabled=true` στο chart).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Πρότυπα monitors

Στο **Monitors › Νέο › Από πρότυπο**:

- **Γενική συλλογή**: λογισμικό μη προσβάσιμο (ανά `instance_name`), αποτυχία συλλογής JMX.
- **Υποδομή**: μη υγιές cluster Consul, σφραγισμένο Vault, etcd χωρίς leader, δίσκος etcd πολύ αργός.
- **Δίκτυο**: απαντήσεις SERVFAIL του CoreDNS, διακομιστής upstream του Traefik εκτός λειτουργίας, σφάλματα 5xx upstream του Envoy, το Kong δεν φτάνει στη βάση του, μη υγιής στόχος upstream του Kong.
- **Βάσεις δεδομένων**: μη διαθέσιμα ή υποαντιγραμμένα ranges του CockroachDB, λήξεις χρόνου και μη διαθέσιμα replicas του Cassandra, συμπιέσεις (compactions) του Cassandra που καθυστερούν, ScyllaDB κορεσμένο, εγγραφές ScyllaDB που αποτυγχάνουν.
- **Ουρές μηνυμάτων**: υποαντιγραμμένα ή εκτός σύνδεσης partitions του Kafka, μνήμη ή αποθήκη του broker ActiveMQ κορεσμένη, ουρά ActiveMQ που συσσωρεύεται, backlog του Pulsar, worker Celery εκτός σύνδεσης, εργασίες Celery που αποτυγχάνουν.
- **Εφαρμογές**: task queue του Temporal που γερνά, σφάλματα persistence του Temporal, workflows n8n που αποτυγχάνουν, σφάλματα 5xx του GitLab, αιτήματα σε αναμονή στο Puma, εργασίες Sidekiq που αποτυγχάνουν, συνιστώσα SonarQube εκτός λειτουργίας, δίσκος Elasticsearch του SonarQube.
- **Web**: σφάλματα Tomcat, σφάλματα και συναλλαγές με λήξη χρόνου του WildFly· **Αναζήτηση**: σφάλματα αιτημάτων του Solr.
- **Kubernetes**: πιστοποιητικό cert-manager όχι έτοιμο, το τελευταίο αντίγραφο του Velero απέτυχε, αποθήκευση Velero μη προσβάσιμη, εφαρμογή Argo CD υποβαθμισμένη ή εκτός συγχρονισμού, απαντήσεις που αποτυγχάνουν στο mesh Linkerd, scalers KEDA σε σφάλμα.

## Έτοιμοι πίνακες ελέγχου

**Πίνακες ελέγχου › Κατάλογος**: ένας πίνακας ελέγχου ανά προϊόν (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), που εγκαθίσταται με ένα κλικ και μετά επεξεργάζεται όπως κάθε πίνακας ελέγχου.
