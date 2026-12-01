---
id: prometheus-software
path: /ar/docs/prometheus-software/
title: "البرامج التي تعرض Prometheus: Consul وVault وTraefik وKafka وGitLab وArgo CD…"
nav: برامج Prometheus
section: التكاملات
order: 27
updated: 2026-11-20
description: "راقب بواسطة HYPHA البرامج التي تنشر مقاييس Prometheus (Consul وVault وetcd وCoreDNS وTraefik وEnvoy وKong وCockroachDB وScyllaDB وPulsar وCelery وn8n وTemporal وGitLab وSonarQube وSolr وWildFly وcert-manager وVelero وArgo CD وLinkerd وKEDA) وبرامج Java عبر مُصدِّر Prometheus JMX (Tomcat وKafka وActiveMQ وCassandra)."
lead: تسعة وعشرون ملفًا تعريفيًا جاهزًا لقارئ OpenMetrics في الوكيل: سطر إعداد واحد لكل منتج، وأسماء مقاييس نظيفة، وقوالب مراقبين ولوحة معلومات في الفهرس لكل منها.
---
## في لمحة

يُقرأ كل منتج بواسطة [قارئ OpenMetrics](/ar/docs/generic-collection/) في الوكيل مع **ملف تعريفي** يحدد المنفذ والمسار والعائلات المحتفَظ بها وأسماءها في HYPHA والتسميات المحتفَظ بها. كُتبت الملفات التعريفية على عروض المنتجات الحقيقية، العاملة في حاويات في بيئة اختبار S33D (الإصدارات في العمود الأخير).

| المنتج | الملف التعريفي | العنوان الافتراضي | فضاء الأسماء | اختُبر على |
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
| Celery (عبر Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0، Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails وPuma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 و9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (مُصدِّر JMX) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (مُصدِّر JMX) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (مُصدِّر JMX) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (مُصدِّر JMX) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (المتحكم) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (المستودعات) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (الوكيل الوسيط) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

"اختُبر" يعني أن المنتج عمل في حاوية، وقرأه الوكيل وأنتج الأسماء الموصوفة هنا. وبعض العائلات التي يوثّقها المصنّع لكنها غابت أثناء الاختبار (فلا تظهر إلا بعد حدثها) محتفَظ بها ومشار إليها أدناه.

## التصريح بمنتج

إدخال واحد لكل منتج في `integrations.openmetrics`:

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

- `instance_name` هو اسم الملف التعريفي، أو `name`؛ وتحمل كل سلسلة أيضًا `endpoint`.
- يصبح فحص `openmetrics.can_connect` حرجًا عندما يتوقف الهدف عن الاستجابة؛ ويراقبه قالب **برنامج لا يمكن الوصول إليه (ملف OpenMetrics تعريفي)** لـ `instance_name` معين.
- تتحول العدّادات إلى معدلات في الثانية، وتعطي المخططات التكرارية والملخصات `.count` و`.sum` و`.avg` ومئيناتها (`.p50` و`.p95` و`.p99`…).
- تمدّد `metrics` و`rename` و`labels` و`tags` الخاصة بالإدخال الملف التعريفي؛ ويحدّد `max_series` (2000) سلاسل الهدف.

## البنية التحتية

### HashiCorp Consul

في إعدادات وكيل Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (دون مدة احتفاظ تكون الاستجابة فارغة). ومع ACL، رمز `agent:read` (`bearer_token_file`).

- `consul.server.is_leader` و`consul.autopilot.healthy` و`consul.autopilot.failure_tolerance` و`consul.members.servers` و`consul.members.clients`.
- الفهرس: `consul.catalog.nodes` و`.catalog.services` و`.catalog.service_instances` و`consul.kv.entries`.
- Raft: `consul.raft.apply` (في الثانية)، و`consul.raft.commit_time` و`consul.raft.leader.last_contact` (ملخصات بالميلي ثانية: `.p50` و`.p90` و`.p99`)، و`consul.raft.state.candidate` و`.state.leader` (الانتخابات).
- `consul.rpc.request` و`consul.rpc.request_error` و`consul.http.request` (ms، التسميتان `method` و`path`) و`consul.kvs.apply` و`consul.runtime.alloc` و`consul.runtime.goroutines` و`consul.agent.tls_cert_expiry`.

لا ينشر Consul حالة فحوص السلامة لديه بتنسيق Prometheus.

### HashiCorp Vault

في إعدادات Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. لا حاجة إلى رمز إذا كان للمستمع `telemetry { unauthenticated_metrics_access = true }`، وإلا رمز تقرأ سياسته `sys/metrics` (`bearer_token_file`). ويستهدف الملف التعريفي HTTPS، مثل Vault الإنتاجي.

- `vault.core.unsealed` (0 = مختوم) و`vault.core.active` و`vault.core.performance_standby` و`vault.core.in_flight_requests`.
- مدد بالميلي ثانية (`.count` و`.p50` و`.p90` و`.p99`): `vault.core.handle_request` و`.core.handle_login_request` و`.core.check_token` و`vault.barrier.get` و`vault.barrier.put`.
- `vault.expire.num_leases` و`vault.expire.num_irrevocable_leases` و`vault.token.count_by_ttl` و`vault.identity.entity_count` و`vault.runtime.alloc` و`vault.runtime.goroutines`.
- محتفَظ بها دون أن تُرى أثناء الاختبار (وضع dev): `vault.audit.log_request_failure` و`vault.audit.log_response_failure` (مع جهاز تدقيق) و`vault.raft.leader.last_contact` (التخزين المدمج).

### etcd

منفذ العميل 2379، أو العنوان `--listen-metrics-urls` (`http://127.0.0.1:2381` مع kubeadm).

- `etcd.server.has_leader` و`etcd.server.is_leader` و`etcd.server.leader_changes` و`etcd.server.proposals.failed` و`.proposals.pending` و`.proposals.committed` و`.proposals.applied` و`etcd.server.slow_apply` و`etcd.server.heartbeat_failures`.
- قاعدة البيانات: `etcd.db.size` و`etcd.db.size_in_use` و`etcd.server.quota_backend` و`etcd.mvcc.keys` و`etcd.mvcc.put` و`.range` و`.txn` و`.delete`.
- القرص (مخططات تكرارية، ثانية): `etcd.disk.wal_fsync.p99` و`etcd.disk.backend_commit.p99`. الشبكة: `etcd.network.peer_round_trip` و`etcd.network.peer_sent_failures` (التسمية `to`، عناقيد متعددة الأعضاء)، و`etcd.grpc.handled` حسب `grpc_code`.

## الشبكة

### CoreDNS

إضافة `prometheus :9153` في Corefile.

- `coredns.requests` (التسميات `server` و`zone` و`type`) و`coredns.responses` (`rcode`) و`coredns.request_duration` (ثانية، `.p95`).
- الذاكرة المؤقتة: `coredns.cache.entries` و`.cache.hits` و`.cache.misses`. التحويل: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) أو `coredns.forward.*` (الإصدارات الأقدم).
- `coredns.panics` و`coredns.reload.failed` و`coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`؛ وتقدّم نقطة الدخول `traefik` (8080) المقاييس، أو تلك المحددة بـ `--metrics.prometheus.entryPoint`. تسميات الموجّه والخدمة مع `addRoutersLabels` و`addServicesLabels`.

- `traefik.entrypoint.requests` (`code` و`entrypoint`) و`traefik.entrypoint.request_duration` (ثانية) و`.requests_bytes` و`.responses_bytes` و`traefik.open_connections`.
- `traefik.service.requests` و`traefik.service.request_duration` و`traefik.service.server_up` (`service` و`url`؛ 0 = فحص سلامة فاشل) و`traefik.router.requests`.
- `traefik.config.reloads` و`traefik.config.last_reload_success` و`traefik.tls.certs_not_after` (طابع زمني، التسمية `cn`).

### Envoy Proxy

واجهة الإدارة (`admin`، 9901)، والمسار `/stats/prometheus`. المدد بالميلي ثانية.

- `envoy.server.live` و`envoy.server.state` و`envoy.server.uptime` و`envoy.server.memory.allocated` و`envoy.server.total_connections` و`envoy.server.days_until_first_cert_expiring`.
- المنبع (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total` و`.rq_xx` (`envoy_response_code_class`: 2 و4 و5…) و`.rq_time.p99` و`.cx_active` و`.cx_connect_fail` و`.rq_timeout` و`.rq_retry` و`envoy.cluster.membership.healthy` و`.total`.
- المصب (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total` و`.rq_xx` و`.rq_time` و`.cx_active`؛ و`envoy.listener.downstream.cx_active`.

### Kong Gateway

إضافة `prometheus` مفعّلة (عامة أو لكل خدمة؛ مع ضبط `status_code_metrics` و`latency_metrics` و`bandwidth_metrics` و`upstream_health_metrics` على `true`)، وتُقرأ على مستمع الحالة (`status_listen = 0.0.0.0:8100`) أو واجهة Admin API. أزمنة الاستجابة بالميلي ثانية.

- `kong.http.requests` (`service` و`route` و`code`) و`kong.request_latency` و`kong.upstream_latency` و`kong.kong_latency` (`.p95`) و`kong.bandwidth` (`direction`).
- `kong.datastore.reachable` و`kong.upstream.target_health` (`upstream` و`target` و`state`) و`kong.nginx.connections` (`state`) و`kong.memory.shared_dict.used` و`.total`.

## قواعد البيانات

### CockroachDB

`/_status/vars` على منفذ HTTP (8080)، عبر HTTPS ما لم يكن `--insecure` (مع `ca_file` يشير إلى سلطة العنقود)، دون مصادقة. العرض كبير (≈ 1.8 ميغابايت): ويكفي `interval: 30s`. أزمنة الاستجابة بالنانو ثانية.

- `cockroachdb.liveness.live_nodes` و`cockroachdb.ranges.unavailable` و`.ranges.underreplicated` و`.ranges.overreplicated` و`cockroachdb.replicas.*` و`cockroachdb.capacity.total` و`.available` و`.used`.
- SQL: `cockroachdb.sql.conns` و`.select` و`.insert` و`.update` و`.delete` و`.failure` و`.txn.commit` و`.txn.abort` و`cockroachdb.sql.service_latency.p99` و`.exec_latency` و`.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized` و`cockroachdb.sys.rss` و`cockroachdb.clock_offset.mean_nanos` و`cockroachdb.requests.slow.*` و`cockroachdb.storage.l0_sublevels` و`cockroachdb.admission.io_overload`. التسميتان `node_id` و`store`.

### ScyllaDB

`/metrics` على المنفذ 9180. تُجمع السلاسل على كل الأنوية (تُسقط التسمية `shard`)؛ وأزمنة استجابة المنسّق بالميكرو ثانية.

- `scylla.reactor.utilization` (%) و`scylla.node.operation_mode` (3 = عادي) و`scylla.gossip.live`.
- `scylla.coordinator.read_latency` و`.write_latency` (`.p99`) و`scylla.cql.requests_served` و`.connections` و`.reads` و`.inserts` و`.errors` (`type`).
- `scylla.database.reads` و`.writes` و`.reads_failed` و`.writes_failed` و`.writes_timedout` و`scylla.cache.row_hits` و`.row_misses` و`scylla.compaction.running` و`.pending` و`scylla.memory.allocated` و`.free`.

## طوابير الرسائل

### Apache Pulsar

`/metrics/` الخاص بالوسيط (منفذ HTTP 8080). تجميعات للوسيط ولكل فضاء أسماء في Pulsar: تُسقط التسمية `topic`، فلا يعني موضوع إضافي سلسلة إضافية.

- `pulsar.broker.topics` و`.subscriptions` و`.producers` و`.consumers` و`.rate_in` و`.rate_out` (رسائل/ثانية) و`.throughput_in` و`.throughput_out` (بايت/ثانية) و`.msg_backlog` و`.storage_size` و`.publish_latency` (ms، `.p99`).
- لكل فضاء أسماء (`namespace`): `pulsar.namespace.topics` و`.msg_backlog` و`.rate_in` و`.rate_out` و`.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`) و`pulsar.jvm.gc.collection`.

### Celery (عبر Flower)

ينشر Flower مقاييس العمال على `/metrics` (5555). ويجب أن يرسل العمال أحداثهم (`celery worker -E`، أو `worker_send_task_events = True`).

- `celery.worker.online` (`worker`) و`celery.worker.executing_tasks` و`celery.worker.prefetched_tasks`.
- `celery.events` حسب `type` (`task-received` و`task-started` و`task-succeeded` و`task-failed`…) و`task`، و`celery.task.runtime` (ثانية، `.p95`) و`celery.task.prefetch_time`.

## التطبيقات

### n8n

`N8N_METRICS=true`. تنفيذات سير العمل مع `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`، ولكل سير عمل مع `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active` و`n8n.workflow.started` و`.success` و`.failed` (في الثانية) و`n8n.workflow.execution_duration` (`status`، `.p95`).
- وضع الطابور (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting` و`.active` و`.completed` و`.failed` (محتفَظ بها، دون اختبار: فقد عمل الاختبار في الوضع العادي).
- `n8n.nodejs.eventloop_lag_p99` و`n8n.nodejs.heap_used` و`n8n.process.resident_memory` و`n8n.process.cpu_seconds`.

### Temporal

`global.metrics.prometheus.listenAddress` للخادم (9090 في مخطط Helm، و8000 في أمثلة Docker: اضبط `url`). المدد بالثواني.

- `temporal.service.requests` و`.errors` (`service_name` و`namespace` و`error_type`) و`temporal.service.latency` (`.p95`) و`temporal.service.pending_requests`.
- `temporal.persistence.requests` و`.errors` و`.latency`.
- طوابير المهام (`namespace` و`taskqueue` و`task_type`): `temporal.task_queue.backlog` و`.backlog_age` (ثانية) و`.poll_timeouts`.
- نتائج سير العمل (`workflowtype`): `temporal.workflow.success` و`.failed` و`.timeout` و`.terminate` و`.cancel` و`.continued_as_new` و`.schedule_to_close_latency`. لم يُرَ إلا `terminate` أثناء الاختبار؛ وتظهر الأخرى مع حدثها.

### GitLab

ثلاثة ملفات تعريفية لتثبيت Omnibus، يقرؤها الوكيل على جهاز GitLab:

- `gitlab`: Rails وPuma، `/-/metrics` على Puma (`127.0.0.1:8080`) أو خلف nginx؛ ويجب أن يكون عنوان الوكيل في `gitlab_rails['monitoring_whitelist']` (127.0.0.0/8 افتراضيًا).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

المقاييس:

- `gitlab.http.requests` (`method` و`status`: 2xx… 5xx) و`gitlab.http.request_duration` و`gitlab.transaction.duration` و`gitlab.sql.duration` و`gitlab.rails.queue_duration` (ثانية).
- `gitlab.db.pool.busy` و`.waiting` و`.size` و`.dead` (`db_config_name`) و`gitlab.redis.requests` و`.exceptions` (`storage`) و`gitlab.sli.rails.requests` و`.errors` و`.apdex_total` و`.apdex_success`.
- `gitlab.puma.running` و`.queued_connections` و`.workers` و`gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done` و`fail`) و`gitlab_sidekiq.jobs.queue_duration` و`.jobs.running` و`.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`) و`gitaly.pack_objects.in_progress` و`.queued` و`gitaly.concurrency_limiting.queued` و`gitaly.commands.running`.

عمل الاختبار بإعدادات مخفَّضة (Puma بوضع مفرد، و5 خيوط Sidekiq، وPrometheus المضمَّن معطل)؛ وينطبق الملف التعريفي على الإعدادات الافتراضية أيضًا.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 وما بعده)، يُقرأ بترويسة رمز مرور النظام (`sonar.web.systemPasscode`) أو رمز مسؤول:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web` و`.health.compute_engine` و`.health.elasticsearch` (1 = يعمل).
- `sonarqube.compute_engine.pending_tasks` و`.compute_engine.task_duration` و`sonarqube.elasticsearch.disk_usage` (%) و`.disk_free` و`.read_only_indices` و`sonarqube.db.latency` (ثانية) و`sonarqube.web.api_v1.request_duration` و`.api_v2.request_duration` و`sonarqube.web.uptime_minutes`.

## Java

### مُصدِّر Prometheus JMX

لا تنشر Tomcat وKafka وActiveMQ وCassandra مقاييس Prometheus: بل تُقرأ MBeans الخاصة بها عبر **مُصدِّر Prometheus JMX** الرسمي، المحمَّل كـ javaagent في JVM. نزّل `jmx_prometheus_javaagent-1.7.0.jar` من إصدارات مشروع `prometheus/jmx_exporter` على GitHub (مجموع SHA-256 منشور بجانبه؛ وتتوقف Maven Central عند 1.0.1)، وضع ملف قواعد المنتج (أدناه) بجانبه، ثم أضف إلى JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

يُبقي `127.0.0.1:` قبل المنفذ المُصدِّر على الواجهة المحلية (loopback). ويحتفظ كل ملف تعريفي أيضًا بمقاييس JVM التي ينشرها المُصدِّر: `<namespace>.jvm.memory.used` و`.memory.committed` و`.memory.max` (`area`: `heap` و`nonheap`) و`<namespace>.jvm.gc.collection` (`.count` و`.sum`) و`.jvm.threads.current` و`.jvm.threads.deadlocked` و`.jvm.classes.loaded` و`<namespace>.process.cpu_seconds` و`.process.open_fds` و`<namespace>.jmx.scrape_error` (1 = MBeans غير مقروءة) و`.jmx.scrape_duration`.

تقيّد القواعد MBeans المقروءة (`includeObjectNames`): فالجمع الكامل لـ Kafka أو Cassandra مكلف لـ JVM ويعطي آلاف السلاسل.

### Apache Tomcat

في `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- لكل موصّل (`connector`): `tomcat.requests` و`tomcat.errors` و`tomcat.bytes_received` و`.bytes_sent` و`tomcat.processing_time` (ms في الثانية) و`tomcat.max_time` و`tomcat.threads.current` و`.busy` و`.max` و`tomcat.connections.current` و`.max`.
- لكل تطبيق (`context`): `tomcat.sessions.active` و`.max_active` و`.created` و`.expired` و`.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` قبل بدء الوسيط. وتقرأ أدوات Kafka (`kafka-*.sh`) أيضًا `KAFKA_OPTS`: شغّلها بـ `KAFKA_OPTS=` فارغ، وإلا استولت على منفذ المُصدِّر.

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

- الوسيط (كل المواضيع): `kafka.broker.messages_in` و`.bytes_in` و`.bytes_out` و`.bytes_rejected` و`.produce.requests` و`.produce.failed` و`.fetch.requests` و`.fetch.failed`.
- النسخ المتماثل: `kafka.replication.under_replicated_partitions` و`.under_min_isr_partitions` و`.offline_replicas` و`.partitions` و`.leaders` و`.isr_shrinks` و`.isr_expands`.
- المتحكم: `kafka.controller.active` (1 على المتحكم النشط) و`.offline_partitions` و`.topics` و`.partitions` و`.active_brokers` و`.fenced_brokers` و`.unclean_leader_elections`.
- الطلبات (`request`: Produce وFetchConsumer وFetchFollower وMetadata وOffsetCommit): `kafka.request.count` و`kafka.request.total_time.mean` و`.p99` (ms). الخمول: `kafka.network.processor_avg_idle` و`kafka.request_handler.avg_idle` (كسر، 1 = خامل). `kafka.log.flushes` و`kafka.log.flush_time.p99`.

يُقرأ تأخر المستهلكين (consumer lag) عند المستهلكين، لا في الوسيط.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (في `bin/setenv` أو البيئة): القيمة تحل محل قيمة النص البرمجي، فاحتفظ بإعدادات الذاكرة وتسجيل الدخول، مثلًا `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. وتقرأ الأوامر `activemq producer` و`consumer`… أيضًا `ACTIVEMQ_OPTS`: أعطها قيمة دون javaagent.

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

- الوسيط (`broker`): `activemq.broker.memory_usage` و`.store_usage` و`.temp_usage` (% من الحدود؛ وعند 100 % يُحجب المنتجون) و`.connections` و`.consumers` و`.producers` و`.messages` و`.enqueued` و`.dequeued`.
- الطوابير والمواضيع (`destination` و`destination_type`)، دون وجهات الإشعار `ActiveMQ.Advisory.*`: `activemq.destination.size` و`.consumers` و`.producers` و`.in_flight` و`.memory_usage` و`.average_enqueue_time` و`.enqueued` و`.dequeued` و`.dispatched` و`.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (يقرأه `cassandra-env.sh`). أزمنة استجابة طلبات العميل بالميكرو ثانية.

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

- طلبات العميل (`scope`: Read وWrite وCASRead وCASWrite وRangeSlice): `cassandra.client_request.count` و`.latency.mean` و`.latency.p99` و`.timeouts` و`.unavailables` و`.failures`.
- `cassandra.storage.load` و`.exceptions` و`.hints` و`cassandra.compaction.pending_tasks` و`.completed_tasks` و`.bytes_compacted` و`cassandra.thread_pools.pending_tasks` و`.active_tasks` و`.blocked_tasks` (`pool`) و`cassandra.dropped_messages` و`cassandra.client.connected_native_clients` و`cassandra.cache.hit_rate` (`cache`) و`cassandra.commitlog.pending_tasks`.

### Apache Solr (مقاييس أصلية)

تنشر Solr 9 و10 مقاييسها بتنسيق Prometheus على `/solr/admin/metrics?wt=prometheus`، دون مُصدِّر (لم يبقَ في Solr 10 أي MBeans JMX لقراءتها). تستخدم Solr 10 أسماء OpenTelemetry، وSolr 9 أسماء `solr_metrics_*`: وتُحفظ المجموعتان.

- Solr 10 (`core` و`category`): `solr.core.requests` و`solr.core.request_errors` و`solr.core.request_time` (ms، `.p95`) و`solr.core.num_docs` و`solr.core.index_size_mb` و`solr.core.segments` و`solr.core.cache.lookups` (`result`: hit وmiss) و`solr.core.update.docs_pending` و`solr.cores` و`solr.disk_space_mb` و`solr.jvm.memory.used` (`jvm_memory_type`) و`solr.jvm.gc.duration` و`solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests وerrors وtimeouts…) و`solr.metrics.core.request_time` (ms، ملخص) و`solr.metrics.core.index_size` و`solr.metrics.core.searcher_documents` و`solr.metrics.jetty.responses` (`status`) و`solr.metrics.node.cores`.

### WildFly (مقاييس أصلية)

تنشر WildFly مقاييسها على `/metrics` في واجهة الإدارة (9990، النظام الفرعي `metrics`)، دون مُصدِّر. إحصاءات Undertow ومصادر البيانات والمعاملات مع `-Dwildfly.statistics-enabled=true` (أو `statistics-enabled` لكل نظام فرعي). ولا يبدأ مُصدِّر JMX كـ javaagent على WildFly 42 (تعارض مع JBoss LogManager): فنقطة النهاية الأصلية هي السبيل.

- Undertow (`http_listener` و`https_listener`): `wildfly.undertow.requests` و`.errors` و`.max_processing_time` (ثانية).
- مصادر البيانات (`data_source`): `wildfly.datasource.pool.active` و`.available` و`.in_use` و`.idle` و`.max_used` و`.wait_count` و`.timed_out` و`.average_get_time` (ms).
- المعاملات: `wildfly.transactions.started` و`.committed` و`.aborted` و`.timed_out` و`.application_rollbacks` و`.resource_rollbacks` و`.inflight`.
- `wildfly.jvm.memory.heap_used` و`.heap_max` و`.nonheap_used` و`wildfly.jvm.threads` و`wildfly.jvm.gc.collections` و`wildfly.process.cpu_load` و`wildfly.ee.hung_threads`.

## Kubernetes

تعمل هذه المنتجات داخل العنقود: صرّح بها في الوكيل الذي يقرأ العنقود أصلًا (انظر [Kubernetes](/ar/docs/kubernetes/))، بعنوان خدمتها، مثلًا:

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

اختُبرت في عنقود k3s 1.35 مؤقت (k3d)، وقُرئت عبر تحويل المنافذ.

### cert-manager

مخطط Helm مع `prometheus.enabled=true` (خدمة على 9402).

- `cert_manager.certificate.ready` (`condition`: True وFalse وUnknown؛ و`namespace` و`name` و`issuer_name`) و`cert_manager.clusterissuer.ready` و`cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` و`.renewal_timestamp`: طوابع Unix الزمنية (ثواني)، و`cert_manager.clock_time` (ساعة cert-manager) و`cert_manager.controller.sync_calls` (`controller`).

يُنشر الانتهاء كطابع زمني: وتعرضه HYPHA كما هو، وينبّه قالب **شهادة cert-manager غير جاهزة** عند فشل الإصدار أو التجديد.

### Velero

خادم Velero، `/metrics` على 8085 (`metrics.enabled` في المخطط).

- `velero.backup.attempts` و`.success` و`.failure` و`.partial_failure` و`.validation_failure` (في الثانية) و`velero.backup.last_status` (`schedule`؛ 1 = نجح، 0 = فشل) و`velero.backups` و`velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`؛ 0 = تخزين لا يمكن الوصول إليه) و`velero.restore.success` و`.failed` و`.partial_failure`.
- `velero.backup.last_successful_timestamp` (الطابع الزمني لآخر نسخة احتياطية ناجحة): محتفَظ به، ولم يُرَ أثناء الاختبار الذي فشلت نسخته الاحتياطية لعدم توفر تخزين.

### Argo CD

- `argocd`: متحكم التطبيقات، 8082 (خدمة `argocd-metrics`). `argocd.app.info` تساوي 1 لكل تطبيق وتحمل تسمياته الحالة: `name` و`health_status` (Healthy وProgressing وDegraded وMissing…) و`sync_status` (Synced وOutOfSync وUnknown). و`argocd.app.syncs` (`phase`) و`argocd.app.reconcile` (ثانية) و`argocd.app.orphaned_resources` و`argocd.cluster.connection_status` و`.api_resource_objects` و`.cache_age`.
- `argocd_repo_server`: خادم المستودعات، 8084. `argocd_repo_server.git.requests` (`request_type`: fetch وls-remote) و`.git.request_duration` و`.pending_requests`.

### Linkerd

ينشر الوكيل الوسيط لكل pod داخل الشبكة المتشابكة (mesh) مقاييسه على `:4191/metrics`. وللشبكة كلها، وجّه بالأحرى إلى Prometheus الخاص بـ `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`)، الذي يعيد الأسماء نفسها مع التسميتين `namespace` و`deployment` (دون اختبار: فقد قرأ الاختبار وكيلًا وسيطًا واحدًا).

- `linkerd.requests` (`direction`: inbound وoutbound) و`linkerd.responses` (`classification`: success وfailure؛ و`status_code`) و`linkerd.response_latency` (ms، `.p95`).
- `linkerd.tcp.open_connections` و`.opens` و`.closes` و`linkerd.inbound.authz_allowed` و`.authz_denied` و`linkerd.identity.cert_expiration_timestamp` و`linkerd.identity.cert_refreshes` (`result`).

### KEDA

مشغّل KEDA، `/metrics` على 8080 (`prometheus.operator.enabled=true` في المخطط).

- `keda.scaler.errors` (`namespace` و`scaledobject` و`scaler`) و`keda.scaled_object.errors` و`keda.scaler.active` و`keda.scaler.metrics_value` و`keda.scaler.metrics_latency` (ثانية) و`keda.scale_loop_latency` (ثانية) و`keda.scaled_object.paused` و`keda.resources.registered` و`keda.triggers.registered`.

## قوالب المراقبين

في **المراقبون › جديد › من قالب**:

- **الجمع العام**: برنامج لا يمكن الوصول إليه (حسب `instance_name`)، وفشل جمع JMX.
- **البنية التحتية**: عنقود Consul غير سليم، وVault مختوم، وetcd دون قائد، وقرص etcd بطيء جدًا.
- **الشبكة**: استجابات SERVFAIL من CoreDNS، وخادم علوي في Traefik متوقف، وأخطاء 5xx من منبع Envoy، وKong لا يصل إلى قاعدة بياناته، وهدف منبع Kong غير سليم.
- **قواعد البيانات**: نطاقات CockroachDB غير متاحة أو ناقصة النسخ، ومهل Cassandra وعقد نسخ متماثلة غير متاحة، وعمليات الضغط (compaction) في Cassandra متأخرة، وScyllaDB مشبعة، وكتابات ScyllaDB فاشلة.
- **طوابير الرسائل**: أقسام Kafka ناقصة النسخ أو غير متصلة، وذاكرة وسيط ActiveMQ أو مخزنه مشبعان، وطابور ActiveMQ يتراكم، وتراكم Pulsar، وعامل Celery غير متصل، ومهام Celery فاشلة.
- **التطبيقات**: طابور مهام Temporal يتقادم، وأخطاء استمرارية Temporal، وسير عمل n8n فاشلة، وأخطاء 5xx في GitLab، وطلبات منتظرة في Puma، ومهام Sidekiq فاشلة، ومكوّن SonarQube متوقف، وقرص Elasticsearch في SonarQube.
- **الويب**: أخطاء Tomcat، وأخطاء WildFly ومعاملاته منتهية المهلة؛ و**البحث**: أخطاء طلبات Solr.
- **Kubernetes**: شهادة cert-manager غير جاهزة، وفشل آخر نسخة احتياطية في Velero، وتخزين Velero لا يمكن الوصول إليه، وتطبيق Argo CD متدهور أو غير متزامن، واستجابات فاشلة في شبكة Linkerd، ومقيّسات KEDA في حالة خطأ.

## لوحات المعلومات الجاهزة

**لوحات المعلومات › الفهرس**: لوحة لكل منتج (Consul وVault وetcd وCoreDNS وTraefik وEnvoy وKong وCockroachDB وn8n وTemporal وCelery وTomcat وKafka وActiveMQ وCassandra وSolr وWildFly وPulsar وScyllaDB وSonarQube وGitLab وcert-manager وVelero وArgo CD وLinkerd وKEDA)، تُثبَّت بنقرة واحدة، ثم تُحرَّر كأي لوحة.
