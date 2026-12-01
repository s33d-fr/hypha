---
id: prometheus-software
path: /es/docs/prometheus-software/
title: "Software que expone Prometheus: Consul, Vault, Traefik, Kafka, GitLab, Argo CD…"
nav: Software de Prometheus
section: Integraciones
order: 27
updated: 2026-11-20
description: "Monitoriza con HYPHA el software que publica métricas de Prometheus (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, ScyllaDB, Pulsar, Celery, n8n, Temporal, GitLab, SonarQube, Solr, WildFly, cert-manager, Velero, Argo CD, Linkerd, KEDA) y el software Java mediante el exportador JMX de Prometheus (Tomcat, Kafka, ActiveMQ, Cassandra)."
lead: "Veintinueve perfiles listos para usar con el lector de OpenMetrics del agente: una línea de configuración por producto, nombres de métricas limpios, plantillas de monitores y un panel de catálogo para cada uno."
---
## De un vistazo

Cada producto lo lee el [lector de OpenMetrics](/es/docs/generic-collection/) del agente con un **perfil** que define el puerto, la ruta, las familias que se conservan, sus nombres en HYPHA y las etiquetas que se mantienen. Los perfiles se escribieron a partir de las expositions de los productos reales, ejecutados en contenedores en un entorno de pruebas de S33D (versiones en la última columna).

| Producto | Perfil | Dirección por defecto | Espacio de nombres | Probado con |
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
| Celery (mediante Flower) | `celery` | `http://127.0.0.1:5555/metrics` | `celery.*` | Celery 5.7.0, Flower 2.2.0 |
| n8n | `n8n` | `http://127.0.0.1:5678/metrics` | `n8n.*` | n8n 2.48.6 |
| Temporal | `temporal` | `http://127.0.0.1:9090/metrics` | `temporal.*` | Temporal 1.32.2 |
| GitLab (Rails, Puma) | `gitlab` | `http://127.0.0.1:8080/-/metrics` | `gitlab.*` | GitLab CE 19.6.1 |
| GitLab (Sidekiq) | `gitlab_sidekiq` | `http://127.0.0.1:8082/metrics` | `gitlab_sidekiq.*` | GitLab CE 19.6.1 |
| GitLab (Gitaly) | `gitaly` | `http://127.0.0.1:9236/metrics` | `gitaly.*` | GitLab CE 19.6.1 |
| SonarQube | `sonarqube` | `http://127.0.0.1:9000/api/monitoring/metrics` | `sonarqube.*` | Community Build 26.11 |
| Apache Solr | `solr` | `http://127.0.0.1:8983/solr/admin/metrics?wt=prometheus` | `solr.*` | Solr 10.1.0 y 9.11.0 |
| WildFly | `wildfly` | `http://127.0.0.1:9990/metrics` | `wildfly.*` | WildFly 42.0.0 |
| Apache Tomcat | `tomcat` | `http://127.0.0.1:9404/metrics` (exportador JMX) | `tomcat.*` | Tomcat 11.0.29 |
| Apache Kafka | `kafka` | `http://127.0.0.1:9405/metrics` (exportador JMX) | `kafka.*` | Kafka 4.3.1 (KRaft) |
| Apache ActiveMQ Classic | `activemq` | `http://127.0.0.1:9406/metrics` (exportador JMX) | `activemq.*` | ActiveMQ 6.2.0 |
| Apache Cassandra | `cassandra` | `http://127.0.0.1:9407/metrics` (exportador JMX) | `cassandra.*` | Cassandra 5.0.9 |
| cert-manager | `cert_manager` | `http://127.0.0.1:9402/metrics` | `cert_manager.*` | cert-manager 1.21.3 (k3s 1.35) |
| Velero | `velero` | `http://127.0.0.1:8085/metrics` | `velero.*` | Velero 1.18.2 (k3s 1.35) |
| Argo CD (controlador) | `argocd` | `http://127.0.0.1:8082/metrics` | `argocd.*` | Argo CD 3.6.2 (k3s 1.35) |
| Argo CD (repositorios) | `argocd_repo_server` | `http://127.0.0.1:8084/metrics` | `argocd_repo_server.*` | Argo CD 3.6.2 (k3s 1.35) |
| Linkerd (proxy) | `linkerd` | `http://127.0.0.1:4191/metrics` | `linkerd.*` | Linkerd edge-26.11.2 (k3s 1.35) |
| KEDA | `keda` | `http://127.0.0.1:8080/metrics` | `keda.*` | KEDA 2.21.1 (k3s 1.35) |

«Probado» significa que el producto se ejecutó en un contenedor, el agente lo leyó y produjo los nombres que se describen aquí. Algunas familias que documenta el fabricante pero que no aparecieron durante la prueba (solo aparecen tras su evento) se conservan y se señalan más abajo.

## Declarar un producto

Una entrada por producto en `integrations.openmetrics`:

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

- `instance_name` es el nombre del perfil o `name`; cada serie lleva además `endpoint`.
- La comprobación `openmetrics.can_connect` pasa a crítica cuando el destino deja de responder; la plantilla **Software inaccesible (perfil de OpenMetrics)** la vigila para un `instance_name` dado.
- Los contadores se convierten en tasas por segundo; los histogramas y los resúmenes dan `.count`, `.sum`, `.avg` y sus percentiles (`.p50`, `.p95`, `.p99`…).
- `metrics`, `rename`, `labels` y `tags` de la entrada amplían el perfil; `max_series` (2000) limita las series de un destino.

## Infraestructura

### HashiCorp Consul

En la configuración del agente de Consul: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }` (sin tiempo de retención, la respuesta está vacía). Con ACL, un token `agent:read` (`bearer_token_file`).

- `consul.server.is_leader`, `consul.autopilot.healthy`, `consul.autopilot.failure_tolerance`, `consul.members.servers`, `consul.members.clients`.
- Catálogo: `consul.catalog.nodes`, `.catalog.services`, `.catalog.service_instances`, `consul.kv.entries`.
- Raft: `consul.raft.apply` (por s), `consul.raft.commit_time` y `consul.raft.leader.last_contact` (resúmenes en ms: `.p50`, `.p90`, `.p99`), `consul.raft.state.candidate` y `.state.leader` (elecciones).
- `consul.rpc.request`, `consul.rpc.request_error`, `consul.http.request` (ms, etiquetas `method` y `path`), `consul.kvs.apply`, `consul.runtime.alloc`, `consul.runtime.goroutines`, `consul.agent.tls_cert_expiry`.

Consul no publica el estado de sus comprobaciones de salud en formato Prometheus.

### HashiCorp Vault

En la configuración de Vault: `telemetry { prometheus_retention_time = "60s" disable_hostname = true }`. No hace falta token si el listener tiene `telemetry { unauthenticated_metrics_access = true }`; si no, un token cuya política lea `sys/metrics` (`bearer_token_file`). El perfil apunta a HTTPS, como un Vault de producción.

- `vault.core.unsealed` (0 = sellado), `vault.core.active`, `vault.core.performance_standby`, `vault.core.in_flight_requests`.
- Duraciones en ms (`.count`, `.p50`, `.p90`, `.p99`): `vault.core.handle_request`, `.core.handle_login_request`, `.core.check_token`, `vault.barrier.get`, `vault.barrier.put`.
- `vault.expire.num_leases`, `vault.expire.num_irrevocable_leases`, `vault.token.count_by_ttl`, `vault.identity.entity_count`, `vault.runtime.alloc`, `vault.runtime.goroutines`.
- Conservadas sin haberse visto durante la prueba (modo dev): `vault.audit.log_request_failure`, `vault.audit.log_response_failure` (con un dispositivo de auditoría), `vault.raft.leader.last_contact` (almacenamiento integrado).

### etcd

Puerto de cliente 2379, o la dirección de `--listen-metrics-urls` (`http://127.0.0.1:2381` con kubeadm).

- `etcd.server.has_leader`, `etcd.server.is_leader`, `etcd.server.leader_changes`, `etcd.server.proposals.failed`, `.proposals.pending`, `.proposals.committed`, `.proposals.applied`, `etcd.server.slow_apply`, `etcd.server.heartbeat_failures`.
- Base de datos: `etcd.db.size`, `etcd.db.size_in_use`, `etcd.server.quota_backend`, `etcd.mvcc.keys`, `etcd.mvcc.put`, `.range`, `.txn`, `.delete`.
- Disco (histogramas, s): `etcd.disk.wal_fsync.p99`, `etcd.disk.backend_commit.p99`. Red: `etcd.network.peer_round_trip`, `etcd.network.peer_sent_failures` (etiqueta `to`, clústeres con varios miembros), `etcd.grpc.handled` por `grpc_code`.

## Red

### CoreDNS

Plugin `prometheus :9153` en el Corefile.

- `coredns.requests` (etiquetas `server`, `zone`, `type`), `coredns.responses` (`rcode`), `coredns.request_duration` (s, `.p95`).
- Caché: `coredns.cache.entries`, `.cache.hits`, `.cache.misses`. Reenvío: `coredns.proxy.request_duration` (CoreDNS ≥ 1.11) o `coredns.forward.*` (versiones anteriores).
- `coredns.panics`, `coredns.reload.failed`, `coredns.process.resident_memory`.

### Traefik Proxy

`--metrics.prometheus=true`; el punto de entrada `traefik` (8080) sirve las métricas, o el que defina `--metrics.prometheus.entryPoint`. Etiquetas de router y de servicio con `addRoutersLabels` y `addServicesLabels`.

- `traefik.entrypoint.requests` (`code`, `entrypoint`), `traefik.entrypoint.request_duration` (s), `.requests_bytes`, `.responses_bytes`, `traefik.open_connections`.
- `traefik.service.requests`, `traefik.service.request_duration`, `traefik.service.server_up` (`service`, `url`; 0 = comprobación de salud fallida), `traefik.router.requests`.
- `traefik.config.reloads`, `traefik.config.last_reload_success`, `traefik.tls.certs_not_after` (marca de tiempo, etiqueta `cn`).

### Envoy Proxy

Interfaz de administración (`admin`, 9901), ruta `/stats/prometheus`. Duraciones en milisegundos.

- `envoy.server.live`, `envoy.server.state`, `envoy.server.uptime`, `envoy.server.memory.allocated`, `envoy.server.total_connections`, `envoy.server.days_until_first_cert_expiring`.
- Upstream (`envoy_cluster_name`): `envoy.cluster.upstream.rq_total`, `.rq_xx` (`envoy_response_code_class`: 2, 4, 5…), `.rq_time.p99`, `.cx_active`, `.cx_connect_fail`, `.rq_timeout`, `.rq_retry`, `envoy.cluster.membership.healthy` y `.total`.
- Downstream (`envoy_http_conn_manager_prefix`): `envoy.http.downstream.rq_total`, `.rq_xx`, `.rq_time`, `.cx_active`; `envoy.listener.downstream.cx_active`.

### Kong Gateway

Plugin `prometheus` activado (globalmente o por servicio; `status_code_metrics`, `latency_metrics`, `bandwidth_metrics`, `upstream_health_metrics` en `true`), leído en el listener de estado (`status_listen = 0.0.0.0:8100`) o en la API de administración. Latencias en milisegundos.

- `kong.http.requests` (`service`, `route`, `code`), `kong.request_latency`, `kong.upstream_latency`, `kong.kong_latency` (`.p95`), `kong.bandwidth` (`direction`).
- `kong.datastore.reachable`, `kong.upstream.target_health` (`upstream`, `target`, `state`), `kong.nginx.connections` (`state`), `kong.memory.shared_dict.used` y `.total`.

## Bases de datos

### CockroachDB

`/_status/vars` en el puerto HTTP (8080), por HTTPS salvo con `--insecure` (`ca_file` apuntando a la CA del clúster), sin autenticación. La exposición es grande (≈ 1,8 MB): basta con `interval: 30s`. Latencias en nanosegundos.

- `cockroachdb.liveness.live_nodes`, `cockroachdb.ranges.unavailable`, `.ranges.underreplicated`, `.ranges.overreplicated`, `cockroachdb.replicas.*`, `cockroachdb.capacity.total`, `.available`, `.used`.
- SQL: `cockroachdb.sql.conns`, `.select`, `.insert`, `.update`, `.delete`, `.failure`, `.txn.commit`, `.txn.abort`, `cockroachdb.sql.service_latency.p99`, `.exec_latency`, `.txn_latency`.
- `cockroachdb.sys.cpu.combined_normalized`, `cockroachdb.sys.rss`, `cockroachdb.clock_offset.mean_nanos`, `cockroachdb.requests.slow.*`, `cockroachdb.storage.l0_sublevels`, `cockroachdb.admission.io_overload`. Etiquetas `node_id` y `store`.

### ScyllaDB

`/metrics` en el puerto 9180. Las series se suman en todos los núcleos (se descarta la etiqueta `shard`); latencias del coordinador en microsegundos.

- `scylla.reactor.utilization` (%), `scylla.node.operation_mode` (3 = normal), `scylla.gossip.live`.
- `scylla.coordinator.read_latency` y `.write_latency` (`.p99`), `scylla.cql.requests_served`, `.connections`, `.reads`, `.inserts`, `.errors` (`type`).
- `scylla.database.reads`, `.writes`, `.reads_failed`, `.writes_failed`, `.writes_timedout`, `scylla.cache.row_hits`, `.row_misses`, `scylla.compaction.running`, `.pending`, `scylla.memory.allocated`, `.free`.

## Colas de mensajes

### Apache Pulsar

El `/metrics/` del broker (puerto HTTP 8080). Agregados del broker y por namespace de Pulsar: se descarta la etiqueta `topic`, de modo que un topic más no significa una serie más.

- `pulsar.broker.topics`, `.subscriptions`, `.producers`, `.consumers`, `.rate_in`, `.rate_out` (mensajes/s), `.throughput_in`, `.throughput_out` (bytes/s), `.msg_backlog`, `.storage_size`, `.publish_latency` (ms, `.p99`).
- Por namespace (`namespace`): `pulsar.namespace.topics`, `.msg_backlog`, `.rate_in`, `.rate_out`, `.storage_size`. JVM: `pulsar.jvm.memory.used` (`area`), `pulsar.jvm.gc.collection`.

### Celery (mediante Flower)

Flower publica las métricas de los workers en `/metrics` (5555). Los workers deben enviar sus eventos (`celery worker -E`, o `worker_send_task_events = True`).

- `celery.worker.online` (`worker`), `celery.worker.executing_tasks`, `celery.worker.prefetched_tasks`.
- `celery.events` por `type` (`task-received`, `task-started`, `task-succeeded`, `task-failed`…) y `task`, `celery.task.runtime` (s, `.p95`), `celery.task.prefetch_time`.

## Aplicaciones

### n8n

`N8N_METRICS=true`. Ejecuciones de flujos de trabajo con `N8N_METRICS_INCLUDE_MESSAGE_EVENT_BUS_METRICS=true`, por flujo con `N8N_METRICS_INCLUDE_WORKFLOW_ID_LABEL=true`.

- `n8n.workflows.active`, `n8n.workflow.started`, `.success`, `.failed` (por s), `n8n.workflow.execution_duration` (`status`, `.p95`).
- Modo cola (`EXECUTIONS_MODE=queue`): `n8n.queue.jobs.waiting`, `.active`, `.completed`, `.failed` (conservadas, sin probar: la prueba se hizo en modo normal).
- `n8n.nodejs.eventloop_lag_p99`, `n8n.nodejs.heap_used`, `n8n.process.resident_memory`, `n8n.process.cpu_seconds`.

### Temporal

El `global.metrics.prometheus.listenAddress` del servidor (9090 en el chart de Helm, 8000 en los ejemplos de Docker: ajusta `url`). Duraciones en segundos.

- `temporal.service.requests` y `.errors` (`service_name`, `namespace`, `error_type`), `temporal.service.latency` (`.p95`), `temporal.service.pending_requests`.
- `temporal.persistence.requests`, `.errors`, `.latency`.
- Task queues (`namespace`, `taskqueue`, `task_type`): `temporal.task_queue.backlog`, `.backlog_age` (s), `.poll_timeouts`.
- Resultados de los workflows (`workflowtype`): `temporal.workflow.success`, `.failed`, `.timeout`, `.terminate`, `.cancel`, `.continued_as_new`, `.schedule_to_close_latency`. Durante la prueba solo se vio `terminate`; las demás aparecen con su evento.

### GitLab

Tres perfiles para una instalación Omnibus, leídos por el agente en la máquina de GitLab:

- `gitlab`: Rails y Puma, `/-/metrics` en Puma (`127.0.0.1:8080`) o detrás de nginx; la dirección del agente debe estar en `gitlab_rails['monitoring_whitelist']` (127.0.0.0/8 por defecto).
- `gitlab_sidekiq`: `sidekiq['metrics_enabled'] = true` (`127.0.0.1:8082`).
- `gitaly`: `gitaly['configuration'][:prometheus_listen_addr]` (`127.0.0.1:9236`).

Métricas:

- `gitlab.http.requests` (`method`, `status`: 2xx… 5xx), `gitlab.http.request_duration`, `gitlab.transaction.duration`, `gitlab.sql.duration`, `gitlab.rails.queue_duration` (s).
- `gitlab.db.pool.busy`, `.waiting`, `.size`, `.dead` (`db_config_name`), `gitlab.redis.requests`, `.exceptions` (`storage`), `gitlab.sli.rails.requests`, `.errors`, `.apdex_total`, `.apdex_success`.
- `gitlab.puma.running`, `.queued_connections`, `.workers`, `gitlab.ruby.resident_memory`.
- `gitlab_sidekiq.jobs.completion` (`job_status`: `done`, `fail`), `gitlab_sidekiq.jobs.queue_duration`, `.jobs.running`, `.concurrency`.
- `gitaly.grpc.handled` (`grpc_code`), `gitaly.pack_objects.in_progress`, `.queued`, `gitaly.concurrency_limiting.queued`, `gitaly.commands.running`.

La prueba se ejecutó con ajustes reducidos (Puma en modo single, 5 hilos de Sidekiq, Prometheus integrado desactivado); el perfil también vale para la configuración por defecto.

### SonarQube

`/api/monitoring/metrics` (SonarQube 9.3 y posteriores), leído con la cabecera del passcode del sistema (`sonar.web.systemPasscode`) o un token de administrador:

```yaml
    - profile: sonarqube
      headers:
        X-Sonar-Passcode: "the passcode"   # configuration file in mode 600
```

- `sonarqube.health.web`, `.health.compute_engine`, `.health.elasticsearch` (1 = activo).
- `sonarqube.compute_engine.pending_tasks`, `.compute_engine.task_duration`, `sonarqube.elasticsearch.disk_usage` (%), `.disk_free`, `.read_only_indices`, `sonarqube.db.latency` (s), `sonarqube.web.api_v1.request_duration`, `.api_v2.request_duration`, `sonarqube.web.uptime_minutes`.

## Java

### El exportador JMX de Prometheus

Tomcat, Kafka, ActiveMQ y Cassandra no publican métricas de Prometheus: el **exportador JMX de Prometheus** oficial, cargado como javaagent en la JVM, lee sus MBeans JMX. Descarga `jmx_prometheus_javaagent-1.7.0.jar` de las releases del proyecto `prometheus/jmx_exporter` en GitHub (la suma SHA-256 se publica a su lado; Maven Central se queda en la 1.0.1), coloca a su lado el archivo de reglas del producto (más abajo) y añade a la JVM:

```text
-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml
```

`127.0.0.1:` antes del puerto mantiene el exportador en el bucle local. Cada perfil conserva además las métricas de la JVM que publica el exportador: `<namespace>.jvm.memory.used`, `.memory.committed`, `.memory.max` (`area`: `heap`, `nonheap`), `<namespace>.jvm.gc.collection` (`.count`, `.sum`), `.jvm.threads.current`, `.jvm.threads.deadlocked`, `.jvm.classes.loaded`, `<namespace>.process.cpu_seconds`, `.process.open_fds`, `<namespace>.jmx.scrape_error` (1 = MBeans ilegibles), `.jmx.scrape_duration`.

Las reglas restringen los MBeans leídos (`includeObjectNames`): una lectura completa de Kafka o Cassandra es costosa para la JVM y genera miles de series.

### Apache Tomcat

En `bin/setenv.sh`: `CATALINA_OPTS="$CATALINA_OPTS -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9404:/opt/jmx/tomcat.yml"`.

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

- Por conector (`connector`): `tomcat.requests`, `tomcat.errors`, `tomcat.bytes_received`, `.bytes_sent`, `tomcat.processing_time` (ms por s), `tomcat.max_time`, `tomcat.threads.current`, `.busy`, `.max`, `tomcat.connections.current`, `.max`.
- Por aplicación (`context`): `tomcat.sessions.active`, `.max_active`, `.created`, `.expired`, `.rejected`.

### Apache Kafka

`KAFKA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9405:/opt/jmx/kafka.yml"` antes de arrancar el broker. Las herramientas de Kafka (`kafka-*.sh`) también leen `KAFKA_OPTS`: ejecútalas con `KAFKA_OPTS=` vacío; si no, se quedan con el puerto del exportador.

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

- Broker (todos los topics): `kafka.broker.messages_in`, `.bytes_in`, `.bytes_out`, `.bytes_rejected`, `.produce.requests`, `.produce.failed`, `.fetch.requests`, `.fetch.failed`.
- Replicación: `kafka.replication.under_replicated_partitions`, `.under_min_isr_partitions`, `.offline_replicas`, `.partitions`, `.leaders`, `.isr_shrinks`, `.isr_expands`.
- Controlador: `kafka.controller.active` (1 en el controlador activo), `.offline_partitions`, `.topics`, `.partitions`, `.active_brokers`, `.fenced_brokers`, `.unclean_leader_elections`.
- Peticiones (`request`: Produce, FetchConsumer, FetchFollower, Metadata, OffsetCommit): `kafka.request.count`, `kafka.request.total_time.mean` y `.p99` (ms). Inactividad: `kafka.network.processor_avg_idle`, `kafka.request_handler.avg_idle` (fracción, 1 = inactivo). `kafka.log.flushes`, `kafka.log.flush_time.p99`.

El retraso de los consumidores se lee en los consumidores, no en el broker.

### Apache ActiveMQ Classic

`ACTIVEMQ_OPTS` (en `bin/setenv` o en el entorno): el valor sustituye al del script, así que conserva los ajustes de memoria y de inicio de sesión, por ejemplo `-Xms64M -Xmx1G -Djava.util.logging.config.file=logging.properties -Djava.security.auth.login.config=$ACTIVEMQ_CONF/login.config -javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9406:/opt/jmx/activemq.yml`. Los comandos `activemq producer`, `consumer`… también leen `ACTIVEMQ_OPTS`: dales un valor sin el javaagent.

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

- Broker (`broker`): `activemq.broker.memory_usage`, `.store_usage`, `.temp_usage` (% de los límites; al 100 % se bloquea a los productores), `.connections`, `.consumers`, `.producers`, `.messages`, `.enqueued`, `.dequeued`.
- Colas y topics (`destination`, `destination_type`), sin los destinos de aviso `ActiveMQ.Advisory.*`: `activemq.destination.size`, `.consumers`, `.producers`, `.in_flight`, `.memory_usage`, `.average_enqueue_time`, `.enqueued`, `.dequeued`, `.dispatched`, `.expired`.

### Apache Cassandra

`JVM_EXTRA_OPTS="-javaagent:/opt/jmx/jmx_prometheus_javaagent-1.7.0.jar=127.0.0.1:9407:/opt/jmx/cassandra.yml"` (lo lee `cassandra-env.sh`). Latencias de las peticiones de cliente en microsegundos.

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

- Peticiones de cliente (`scope`: Read, Write, CASRead, CASWrite, RangeSlice): `cassandra.client_request.count`, `.latency.mean`, `.latency.p99`, `.timeouts`, `.unavailables`, `.failures`.
- `cassandra.storage.load`, `.exceptions`, `.hints`, `cassandra.compaction.pending_tasks`, `.completed_tasks`, `.bytes_compacted`, `cassandra.thread_pools.pending_tasks`, `.active_tasks`, `.blocked_tasks` (`pool`), `cassandra.dropped_messages`, `cassandra.client.connected_native_clients`, `cassandra.cache.hit_rate` (`cache`), `cassandra.commitlog.pending_tasks`.

### Apache Solr (métricas nativas)

Solr 9 y 10 publican sus métricas en formato Prometheus en `/solr/admin/metrics?wt=prometheus`, sin exportador (Solr 10 ya no tiene MBeans JMX que leer). Solr 10 usa nombres de OpenTelemetry y Solr 9 nombres `solr_metrics_*`: se conservan ambos conjuntos.

- Solr 10 (`core`, `category`): `solr.core.requests`, `solr.core.request_errors`, `solr.core.request_time` (ms, `.p95`), `solr.core.num_docs`, `solr.core.index_size_mb`, `solr.core.segments`, `solr.core.cache.lookups` (`result`: hit, miss), `solr.core.update.docs_pending`, `solr.cores`, `solr.disk_space_mb`, `solr.jvm.memory.used` (`jvm_memory_type`), `solr.jvm.gc.duration`, `solr.jvm.threads`.
- Solr 9: `solr.metrics.core.requests` (`type`: requests, errors, timeouts…), `solr.metrics.core.request_time` (ms, resumen), `solr.metrics.core.index_size`, `solr.metrics.core.searcher_documents`, `solr.metrics.jetty.responses` (`status`), `solr.metrics.node.cores`.

### WildFly (métricas nativas)

WildFly publica sus métricas en `/metrics` de la interfaz de gestión (9990, subsistema `metrics`), sin exportador. Estadísticas de Undertow, de datasources y de transacciones con `-Dwildfly.statistics-enabled=true` (o `statistics-enabled` por subsistema). El exportador JMX como javaagent no arranca en WildFly 42 (conflicto con el JBoss LogManager): el endpoint nativo es el camino.

- Undertow (`http_listener`, `https_listener`): `wildfly.undertow.requests`, `.errors`, `.max_processing_time` (s).
- Datasources (`data_source`): `wildfly.datasource.pool.active`, `.available`, `.in_use`, `.idle`, `.max_used`, `.wait_count`, `.timed_out`, `.average_get_time` (ms).
- Transacciones: `wildfly.transactions.started`, `.committed`, `.aborted`, `.timed_out`, `.application_rollbacks`, `.resource_rollbacks`, `.inflight`.
- `wildfly.jvm.memory.heap_used`, `.heap_max`, `.nonheap_used`, `wildfly.jvm.threads`, `wildfly.jvm.gc.collections`, `wildfly.process.cpu_load`, `wildfly.ee.hung_threads`.

## Kubernetes

Estos productos se ejecutan dentro del clúster: decláralos en el agente que ya lee el clúster (consulta [Kubernetes](/es/docs/kubernetes/)), con la dirección de su servicio, por ejemplo:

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

Se probaron en un clúster k3s 1.35 desechable (k3d), leídos mediante reenvío de puertos.

### cert-manager

Chart de Helm con `prometheus.enabled=true` (servicio en el 9402).

- `cert_manager.certificate.ready` (`condition`: True, False, Unknown; `namespace`, `name`, `issuer_name`), `cert_manager.clusterissuer.ready`, `cert_manager.issuer.ready`.
- `cert_manager.certificate.expiration_timestamp` y `.renewal_timestamp`: marcas de tiempo Unix (segundos), `cert_manager.clock_time` (el reloj de cert-manager), `cert_manager.controller.sync_calls` (`controller`).

La caducidad se publica como una marca de tiempo: HYPHA la muestra tal cual, y la plantilla **Certificado de cert-manager no listo** alerta cuando falla la emisión o la renovación.

### Velero

Servidor de Velero, `/metrics` en el 8085 (`metrics.enabled` en el chart).

- `velero.backup.attempts`, `.success`, `.failure`, `.partial_failure`, `.validation_failure` (por s), `velero.backup.last_status` (`schedule`; 1 = correcta, 0 = fallida), `velero.backups`, `velero.backup.items_errors`.
- `velero.backup_location.available` (`backup_location_name`; 0 = almacenamiento inaccesible), `velero.restore.success`, `.failed`, `.partial_failure`.
- `velero.backup.last_successful_timestamp` (marca de tiempo de la última copia correcta): conservada, no vista durante la prueba, cuya copia falló por falta de almacenamiento.

### Argo CD

- `argocd`: controlador de aplicaciones, 8082 (servicio `argocd-metrics`). `argocd.app.info` vale 1 por aplicación y sus etiquetas llevan el estado: `name`, `health_status` (Healthy, Progressing, Degraded, Missing…), `sync_status` (Synced, OutOfSync, Unknown). `argocd.app.syncs` (`phase`), `argocd.app.reconcile` (s), `argocd.app.orphaned_resources`, `argocd.cluster.connection_status`, `.api_resource_objects`, `.cache_age`.
- `argocd_repo_server`: servidor de repositorios, 8084. `argocd_repo_server.git.requests` (`request_type`: fetch, ls-remote), `.git.request_duration`, `.pending_requests`.

### Linkerd

El proxy de cada pod con malla publica sus métricas en `:4191/metrics`. Para toda la malla, apunta mejor al Prometheus de `linkerd-viz` (`/federate?match[]={job="linkerd-proxy"}`), que devuelve los mismos nombres con las etiquetas `namespace` y `deployment` (sin probar: la prueba leyó un solo proxy).

- `linkerd.requests` (`direction`: inbound, outbound), `linkerd.responses` (`classification`: success, failure; `status_code`), `linkerd.response_latency` (ms, `.p95`).
- `linkerd.tcp.open_connections`, `.opens`, `.closes`, `linkerd.inbound.authz_allowed` y `.authz_denied`, `linkerd.identity.cert_expiration_timestamp`, `linkerd.identity.cert_refreshes` (`result`).

### KEDA

Operador de KEDA, `/metrics` en el 8080 (`prometheus.operator.enabled=true` en el chart).

- `keda.scaler.errors` (`namespace`, `scaledobject`, `scaler`), `keda.scaled_object.errors`, `keda.scaler.active`, `keda.scaler.metrics_value`, `keda.scaler.metrics_latency` (s), `keda.scale_loop_latency` (s), `keda.scaled_object.paused`, `keda.resources.registered`, `keda.triggers.registered`.

## Plantillas de monitores

En **Monitores › Nuevo › Desde una plantilla**:

- **Recopilación genérica**: software inaccesible (por `instance_name`), lectura JMX fallida.
- **Infraestructura**: clúster de Consul en mal estado, Vault sellado, etcd sin líder, disco de etcd demasiado lento.
- **Red**: respuestas SERVFAIL de CoreDNS, servidor upstream de Traefik caído, errores 5xx upstream de Envoy, Kong no puede llegar a su base de datos, destino upstream de Kong en mal estado.
- **Bases de datos**: rangos de CockroachDB no disponibles o con réplicas insuficientes, tiempos de espera agotados y réplicas no disponibles en Cassandra, compactaciones de Cassandra con retraso, ScyllaDB saturado, escrituras fallidas en ScyllaDB.
- **Colas de mensajes**: particiones de Kafka con réplicas insuficientes o fuera de línea, memoria o almacén del broker de ActiveMQ saturado, cola de ActiveMQ acumulándose, backlog de Pulsar, worker de Celery fuera de línea, tareas de Celery fallidas.
- **Aplicaciones**: cola de tareas de Temporal envejeciendo, errores de persistencia de Temporal, flujos de n8n fallidos, errores 5xx de GitLab, peticiones en espera en Puma, trabajos de Sidekiq fallidos, componente de SonarQube caído, disco de Elasticsearch de SonarQube.
- **Web**: errores de Tomcat, errores de WildFly y transacciones con tiempo agotado; **Búsqueda**: errores de peticiones de Solr.
- **Kubernetes**: certificado de cert-manager no listo, última copia de Velero fallida, almacenamiento de Velero inaccesible, aplicación de Argo CD degradada o desincronizada, respuestas fallidas en la malla de Linkerd, escaladores de KEDA con error.

## Paneles listos para usar

**Paneles › Catálogo**: un panel por producto (Consul, Vault, etcd, CoreDNS, Traefik, Envoy, Kong, CockroachDB, n8n, Temporal, Celery, Tomcat, Kafka, ActiveMQ, Cassandra, Solr, WildFly, Pulsar, ScyllaDB, SonarQube, GitLab, cert-manager, Velero, Argo CD, Linkerd, KEDA), que se instala con un clic y después se puede editar como cualquier panel.
