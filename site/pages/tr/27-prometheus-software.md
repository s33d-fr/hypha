---
id: prometheus-software
path: /tr/docs/prometheus-software/
title: "Prometheus sunan yazılımlar: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Prometheus yazılımları
section: Entegrasyonlar
order: 27
updated: 2026-11-20
description: Prometheus metrikleri yayımlayan yazılımları (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) ve Prometheus JMX exporter üzerinden Java yazılımlarını (Tomcat, Kafka, ActiveMQ, Cassandra) HYPHA ile izleyin.
lead: "Ajanın OpenMetrics okuyucusu için hazır yirmi dokuz profil: ürün başına tek yapılandırma satırı, temiz metrik adları, her biri için izleyici şablonları ve bir katalog panosu."
---
## Bir bakışta

Her ürün, ajanın [OpenMetrics okuyucusu](/tr/docs/generic-collection/) tarafından bir **profil** ile okunur; profil portu, yolu, tutulan aileleri, HYPHA adlarını ve tutulan etiketleri belirler. Profiller, bir S33D test ortamında kapsayıcılarda çalıştırılan gerçek ürünlerin çıktılarına göre yazıldı (sürümler son sütunda).

| Ürün | Profil | Varsayılan adres | Ad alanı | Test edilen sürüm |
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
| Apache Pulsar | `pulsar` | `http://127.0.0.1:8080/metrics/` | `pulsar.*` | Pulsar 5.0.1 (bağımsız) |
| Celery (Flower üzerinden) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 ve 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (JMX exporter) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (JMX exporter) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (JMX exporter) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (JMX exporter) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (denetleyici) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (depolar) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

“Test edildi”, ürünün bir kapsayıcıda çalıştığı, ajanın onu okuduğu ve burada anlatılan adları ürettiği anlamına gelir. Üreticinin belgelediği ancak test sırasında bulunmayan (yalnızca olayları gerçekleştikten sonra görünen) birkaç aile korunmuştur ve aşağıda belirtilmiştir.

## Bir ürünü tanımlama

`integrations.openmetrics` altında ürün başına bir girdi:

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

- `instance_name` profil adıdır veya `name` değeridir; her seri ayrıca `endpoint` taşır.
- Hedef yanıt vermeyi bıraktığında `openmetrics.can_connect` kontrolü kritik olur; **Yazılıma ulaşılamıyor (OpenMetrics profili)** şablonu bunu belirli bir `instance_name` için izler.
- Sayaçlar saniye başına oranlara dönüşür; histogramlar ve summary'ler `.count`, `.sum`, `.avg` ve yüzdelik değerlerini (`.p50`, `.p95`, `.p99`…) verir.
- Girdinin `metrics`, `rename`, `labels` ve `tags` alanları profili genişletir; `max_series` (2.000) bir hedefin serilerini sınırlar.

## Altyapı

### HashiCorp Consul

Consul ajanının yapılandırmasında: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (saklama süresi olmadan yanıt boştur). ACL'lerle bir `agent:read` belirteci gerekir (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Katalog: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (saniye başına), `consul.raft.commit_time` ve `consul.raft.leader.last_contact` (ms cinsinden summary'ler: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` ve `.state.leader` (seçimler).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, `method` ve `path` etiketleri), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul, sağlık kontrollerinin durumunu Prometheus biçiminde yayımlamaz.

### HashiCorp Vault

Vault yapılandırmasında: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. Dinleyicide `telemetry { unauthenticated_metrics_access = true }` varsa belirteç gerekmez; yoksa ilkesi `sys/metrics` yolunu okuyabilen bir belirteç gerekir (`bearer_token_file`). Profil, üretimdeki bir Vault gibi HTTPS'i hedefler.

- `vault.core.unsealed` (0 = mühürlü), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- ms cinsinden süreler (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Testte görülmeden korunanlar (dev modu): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (bir denetim cihazıyla), `vault.raft.leader.last_contact` (tümleşik depolama).

### etcd

2379 istemci portu veya `--listen-metrics-urls` adresi (kubeadm ile `http://127.0.0.1:2381`).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Veritabanı: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disk (histogramlar, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Ağ: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (`to` etiketi, çok üyeli kümeler), `grpc_code` başına `etcd.grpc.handled`.

## Ağ

### CoreDNS

Corefile içinde `prometheus :9153` eklentisi.

- `coredns.requests` (`server`, `zone`, `type` etiketleri), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Önbellek: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Yönlendirme: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) veya `coredns.forward.*` (önceki sürümler).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; metrikleri `traefik` giriş noktası (8080) veya `--metrics.prometheus.entryPoint` ile belirlenen giriş noktası sunar. Yönlendirici ve hizmet etiketleri `addRoutersLabels` ve `addServicesLabels` ile.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = sağlık kontrolü başarısız), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (zaman damgası, `cn` etiketi).

### Envoy Proxy

Yönetim arayüzü (`admin`, 9901), `/stats/prometheus` yolu. Süreler milisaniye cinsindendir.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` ve `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

`prometheus` eklentisi etkin (genel olarak veya hizmet başına; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` değerleri `true`), durum dinleyicisinden (`status_listen = 0.0.0.0:8100`) veya Admin API'den okunur. Gecikmeler milisaniye cinsindendir.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` ve `.total`.

## Veritabanları

### CockroachDB

HTTP portunda (8080) `/_status/vars`; `--insecure` verilmediyse HTTPS üzerinden (`ca_file` küme CA'sını göstermeli), kimlik doğrulamasız. Çıktı büyüktür (≈ 1,8 MB): `interval: 30s` yeterlidir. Gecikmeler nanosaniye cinsindendir.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. `node_id` ve `store` etiketleri.

### ScyllaDB

9180 portunda `/metrics`. Seriler tüm çekirdekler üzerinden toplanır (`shard` etiketi atılır); koordinatör gecikmeleri mikrosaniye cinsindendir.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normal), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` ve `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## İleti kuyrukları

### Apache Pulsar

Broker'ın `/metrics/` adresi (HTTP portu 8080). Broker ve Pulsar namespace başına toplamlar: `topic` etiketi atılır, dolayısıyla bir topic daha eklenmesi bir seri daha anlamına gelmez.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (ileti/s), `.throughput_in`, `.throughput_out` (bayt/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Namespace başına (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (Flower üzerinden)

Flower, çalışanların metriklerini `/metrics` adresinde (5555) yayımlar. Çalışanlar olaylarını göndermelidir (`celery worker -E` veya `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) ve `task` başına `celery.events`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Uygulamalar

### n8n

`N8N_METRICS=true`. İş akışı çalıştırmaları `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true` ile, iş akışı başına `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true` ile.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (saniye başına), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Kuyruk modu (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (korundu, test edilmedi: test normal modda çalıştı).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

Sunucunun `global.metrics.prometheus.listenAddress` ayarı (Helm chart'ında 9090, Docker örneklerinde 8000: `url` değerini uyarlayın). Süreler saniye cinsindendir.

- `temporal.service.requests` ve `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Görev kuyrukları (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- İş akışı sonuçları (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Testte yalnızca `terminate` görüldü; diğerleri olayları gerçekleştiğinde görünür.

### GitLab

Bir Omnibus kurulumu için üç profil, GitLab makinesindeki ajan tarafından okunur:

- `gitlab`: Rails ve Puma, Puma üzerinde (`127.0.0.1:8080`) veya nginx'in arkasında `/-/metrics`; ajanın adresi `gitlab_rails['monitoring_whitelist']` içinde olmalıdır (varsayılan olarak 127.0.0.0/8).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Metrikler:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

Test azaltılmış ayarlarla çalıştı (Puma tek modda, 5 Sidekiq iş parçacığı, pakete dahil Prometheus kapalı); profil varsayılan yapılandırma için de geçerlidir.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 ve sonrası), sistem passcode başlığıyla (`sonar.web.systemPasscode`) veya bir yönetici belirteciyle okunur:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = çalışıyor).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### Prometheus JMX exporter

Tomcat, Kafka, ActiveMQ ve Cassandra Prometheus metrikleri yayımlamaz: JMX MBean'leri, JVM'ye javaagent olarak yüklenen resmî **Prometheus JMX exporter** tarafından okunur. `jmx_prometheus_javaagent-1.7.0.jar` dosyasını GitHub'daki `prometheus/jmx_exporter` projesinin sürümlerinden indirin (SHA-256 toplamı yanında yayımlanır; Maven Central 1.0.1'de durur), ürünün kural dosyasını (aşağıda) yanına koyun, ardından JVM'ye ekleyin:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

Porttan önceki `127.0.0.1:`, exporter'ı loopback üzerinde tutar. Her profil ayrıca exporter'ın yayımladığı JVM metriklerini de tutar: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = okunamayan MBean'ler), `.jmx.scrape_duration`.

Kurallar okunan MBean'leri sınırlar (`includeObjectNames`): Kafka veya Cassandra'nın tam taraması JVM için maliyetlidir ve binlerce seri üretir.

### Apache Tomcat

`bin/setenv.sh` içinde: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Bağlayıcı başına (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (saniye başına ms), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Uygulama başına (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

Broker başlatılmadan önce `KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"`. Kafka'nın araçları (`kafka-*.sh`) da `KAFKA_OPTS` değerini okur: onları boş bir `KAFKA_OPTS=` ile çalıştırın, aksi halde exporter'ın portunu kapar.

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

- Broker (tüm topic'ler): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Çoğaltma: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controller: `kafka.controller.active` (etkin controller'da 1), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- İstekler (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` ve `.p99` (ms). Boşta kalma: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (kesir, 1 = boşta). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

Consumer lag, broker'da değil consumer'larda okunur.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (`bin/setenv` içinde veya ortamda): değer betiğin kendi değerinin yerine geçer, bu yüzden bellek ve oturum açma ayarlarını koruyun, örneğin `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. `activemq producer`, `consumer`… komutları da `ACTIVEMQ_OPTS` değerini okur: onlara javaagent içermeyen bir değer verin.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (sınırların %'si; %100'de üreticiler engellenir), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Kuyruklar ve topic'ler (`destination`, `destination_type`), `ActiveMQ.Advisory.*` advisory hedefleri hariç: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (`cassandra-env.sh` tarafından okunur). İstemci isteği gecikmeleri mikrosaniye cinsindendir.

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

- İstemci istekleri (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (yerel metrikler)

Solr 9 ve 10 metriklerini exporter olmadan `/solr/admin/metrics?wt=prometheus` adresinde Prometheus biçiminde yayımlar (Solr 10'da okunacak JMX MBean'i kalmadı). Solr 10 OpenTelemetry adlarını, Solr 9 `solr_metrics_*` adlarını kullanır: iki küme de korunur.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, summary), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (yerel metrikler)

WildFly metriklerini exporter olmadan yönetim arayüzünün `/metrics` adresinde (9990, `metrics` alt sistemi) yayımlar. Undertow, veri kaynağı ve işlem istatistikleri `-Dwildfly.statistics-enabled=true` ile (veya alt sistem başına `statistics-enabled` ile). JMX exporter'ın javaagent olarak çalışması WildFly 42'de başlamaz (JBoss LogManager ile çakışma): doğru yol yerel uç noktadır.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Veri kaynakları (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- İşlemler: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Bu ürünler küme içinde çalışır: onları kümeyi zaten okuyan ajanda, hizmetlerinin adresiyle tanımlayın ([Kubernetes](/tr/docs/kubernetes/) sayfasına bakın), örneğin:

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

Tek kullanımlık bir k3s 1.35 kümesinde (k3d) test edildiler, bağlantı noktası yönlendirmesiyle okundular.

### cert-manager

`prometheus.enabled=true` ile Helm chart'ı (9402 portunda hizmet).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` ve `.renewal_timestamp`: Unix zaman damgaları (saniye), `cert_manager.clock_time` (cert-manager'ın saati), `cert_manager.controller.sync_calls` (`controller`).

Sona erme zamanı bir zaman damgası olarak yayımlanır: HYPHA onu olduğu gibi gösterir; **cert-manager sertifikası hazır değil** şablonu, verilmesi veya yenilenmesi başarısız olduğunda alarm verir.

### Velero

Velero sunucusu, 8085 portunda `/metrics` (chart'ta `metrics.enabled`).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (saniye başına), `velero.backup.last_status` (`schedule`; 1 = başarılı, 0 = başarısız), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = depolamaya ulaşılamıyor), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (son başarılı yedeğin zaman damgası): korundu, testte görülmedi; testteki yedek depolama yetersizliğinden başarısız oldu.

### Argo CD

- `argocd`: uygulama denetleyicisi, 8082 (`argocd-metrics` hizmeti). `argocd.app.info` uygulama başına 1'dir ve durumu etiketleri taşır: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: depo sunucusu, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

Mesh'e dahil her pod'un proxy'si metriklerini `:4191/metrics` adresinde yayımlar. Mesh'in tamamı için bunun yerine `linkerd-viz` Prometheus'unu hedefleyin (`/federate?match[]={job="linkerd-proxy"}`); aynı adları `namespace` ve `deployment` etiketleriyle döndürür (test edilmedi: test tek bir proxy'yi okudu).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` ve `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

KEDA operatörü, 8080 portunda `/metrics` (chart'ta `prometheus.operator.enabled=true`).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## İzleyici şablonları

**İzleyiciler › Yeni izleyici › Şablondan** altında:

- **Genel toplama**: yazılıma ulaşılamıyor (`instance_name` başına), JMX taraması başarısız.
- **Altyapı**: sağlıksız Consul kümesi, mühürlü Vault, lideri olmayan etcd, çok yavaş etcd diski.
- **Ağ**: CoreDNS SERVFAIL yanıtları, Traefik upstream sunucusu kapalı, Envoy upstream 5xx hataları, Kong veritabanına ulaşamıyor, sağlıksız Kong upstream hedefi.
- **Veritabanları**: erişilemeyen veya yeterince çoğaltılmamış CockroachDB range'leri, Cassandra zaman aşımları ve erişilemeyen yinelemeler, geride kalan Cassandra compaction'ları, doygun ScyllaDB, başarısız ScyllaDB yazmaları.
- **İleti kuyrukları**: yeterince çoğaltılmamış veya çevrimdışı Kafka bölümleri, belleği veya deposu doygun ActiveMQ broker'ı, birikmekte olan ActiveMQ kuyruğu, Pulsar backlog'u, çevrimdışı Celery çalışanı, başarısız Celery görevleri.
- **Uygulamalar**: eskiyen Temporal görev kuyruğu, Temporal kalıcılık hataları, başarısız n8n iş akışları, GitLab 5xx hataları, Puma'da bekleyen istekler, başarısız Sidekiq işleri, çalışmayan SonarQube bileşeni, SonarQube Elasticsearch diski.
- **Web**: Tomcat hataları, WildFly hataları ve zaman aşımına uğrayan işlemler; **Arama**: Solr istek hataları.
- **Kubernetes**: cert-manager sertifikası hazır değil, son Velero yedeği başarısız, Velero depolamasına ulaşılamıyor, Argo CD uygulaması bozulmuş veya eşitsiz, Linkerd mesh'inde başarısız yanıtlar, hata veren KEDA scaler'ları.

## Hazır panolar

**Panolar › Katalog**: ürün başına bir pano (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), tek tıkla kurulur, ardından her pano gibi düzenlenebilir.
