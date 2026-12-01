---
id: databases
path: /es/docs/databases/
title: Bases de datos, cachés, colas y motores de búsqueda
nav: Bases de datos
section: Integraciones
order: 21
updated: 2026-11-20
description: "PostgreSQL y sus consultas más costosas (DBM), MySQL y MariaDB, Redis y Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch y Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: ajustes, permisos y métricas."
lead: Cada integración lee el software con una cuenta de monitorización de solo lectura o, cuando es posible, a través del socket local.
---
## PostgreSQL

Activada por defecto si existe el socket `/var/run/postgresql/.s.PGSQL.5432`. El agente se conecta por ese socket como usuario del sistema `postgres` (autenticación `peer`, sin contraseña), en una sesión de solo lectura.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Métricas: conexiones y su proporción del máximo, transacciones confirmadas y revertidas, filas leídas y escritas, tamaños de las bases de datos, tasa de aciertos de caché, bloqueos, consultas en espera, consulta más larga, sesiones inactivas en transacción, background writer, rol de primario o réplica, retraso de replicación (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Consultas más costosas (DBM)

Si la extensión `pg_stat_statements` existe en la base de datos `postgres`, el agente envía cada 5 minutos las 50 consultas más costosas (tiempo total), con el texto normalizado que devuelve PostgreSQL. La página **Bases de datos** las clasifica por tiempo total, número de llamadas o tiempo medio, con la tasa de aciertos de caché y la tendencia de cada consulta.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

El agente vuelve a comprobar la extensión una vez por hora: tras crearla, reinicia `hypha-agent` para verla al instante.

## MySQL y MariaDB

Sin ajustes, el agente se conecta como `root` por el socket local `/run/mysqld/mysqld.sock` (autenticación por socket de los paquetes de Debian y Ubuntu). En caso contrario, usa una cuenta de monitorización:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Métricas: conexiones (actuales, máximo, proporción usada, rechazadas, abortadas), consultas y consultas lentas, comandos por tipo, hilos en ejecución, tablas temporales en disco, buffer pool de InnoDB, esperas de bloqueo de filas, tamaños de las bases de datos, retraso y estado de la replicación (`mysql.replication`).

## Redis y Valkey

El comando `INFO`, en `127.0.0.1:6379` por defecto, o un socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Métricas: clientes conectados y bloqueados, memoria usada, límite, fragmentación, tasa de aciertos de caché, claves, claves caducadas y expulsadas, comandos, caudal de red, replicación y réplicas, persistencia en disco (`redis.persistence`).

## Memcached

El comando `stats` en `127.0.0.1:11211`: bytes y límite, tasa de aciertos de get, expulsiones, conexiones y conexiones rechazadas, elementos, hilos.

## MongoDB

Un URI de conexión, `mongodb://127.0.0.1:27017` por defecto. Con la autenticación activada, una cuenta con el rol `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Métricas: conexiones actuales y disponibles, operaciones, colas de lectura y escritura, caché de WiredTiger, memoria residente, tamaños de las bases de datos, estado y retraso del replica set.

## RabbitMQ

La API de administración (`http://127.0.0.1:15672`), con una cuenta que tenga la etiqueta `monitoring` (sin cuenta: `guest`, que RabbitMQ solo acepta desde la propia máquina).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Métricas: conexiones, canales, consumidores, colas, mensajes listos y sin confirmar, tasas de publicación, entrega y ack, alarmas de nodo (memoria, disco, descriptores) mediante la comprobación `rabbitmq.node`, mensajes por cola.

## OpenSearch y Elasticsearch

La API REST del nodo local: el agente encuentra la dirección en la que escucha el puerto 9200, o usa `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Métricas: estado del clúster (`opensearch.cluster_health`), nodos, shards activos, en inicialización y sin asignar, tareas pendientes, heap de la JVM y recolección de basura, uso de disco, documentos, indexación y búsqueda (tasa, latencia), escrituras y búsquedas rechazadas, circuit breakers activados.

## SQL Server

En Windows, mediante contadores de rendimiento, cuando SQL Server está presente: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Consola de administración (base de datos `pgbouncer`), con una cuenta incluida en `stats_users` de `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Métricas: clientes activos y en espera, conexiones de servidor activas, inactivas, usadas, en prueba y en inicio de sesión, espera más larga (`pgbouncer.pools.maxwait`) por base de datos y usuario; consultas, transacciones, bytes recibidos y enviados, tiempos medios de consulta y de transacción por base de datos; conexiones y tamaño del pool por base de datos. Comprobaciones `pgbouncer.can_connect` y `pgbouncer.database` (aviso para una base de datos en pausa o desactivada).

## ProxySQL

Interfaz de administración (puerto 6032), con la cuenta `admin-stats_credentials` (lee solo las tablas `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Métricas: transacciones activas, conexiones de cliente y de servidor (abiertas, creadas, abortadas), consultas y consultas lentas, tiempo de procesamiento, memoria de búferes, caché de consultas (tasa de aciertos), accesos denegados; por servidor MySQL detrás de ProxySQL (etiquetas `hostgroup`, `backend`): conexiones usadas y libres, conexiones correctas y fallidas, consultas, bytes, latencia. Una comprobación `proxysql.backend.status` por servidor: ONLINE OK, OFFLINE_SOFT aviso, SHUNNED y OFFLINE_HARD crítica.

## ClickHouse

Interfaz HTTP (`http://127.0.0.1:8123`), tablas `system.metrics`, `system.events` y `system.asynchronous_metrics`. Basta una cuenta de solo lectura (`readonly = 1`); sin cuenta, el usuario `default`. La identidad viaja en las cabeceras `X-ClickHouse-User` y `X-ClickHouse-Key`, nunca en la URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Métricas: consultas en ejecución, contadas y fallidas (SELECT e INSERT por separado), duración media, filas y bytes insertados y leídos, inserciones retrasadas y rechazadas, fusiones y mutaciones, conexiones por protocolo, memoria rastreada y residente, partes por partición (`clickhouse.part.max_per_partition`), réplicas de solo lectura, retraso y cola de réplicas, número de bases de datos, tablas y partes, tiempo de actividad.

## CouchDB

API REST del nodo (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 restringe estas páginas a un administrador del servidor: la sonda espera esa cuenta.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Métricas: peticiones HTTP (incluidas las peticiones masivas y las lecturas de vistas), respuestas por clase de estado, tiempo de respuesta (media, p95, p99, máximo), lecturas y escrituras de documentos, bases de datos y archivos abiertos, replicaciones en ejecución, pendientes y fallidas (`couchdb.couch_replicator.jobs.crashed`), tareas activas por tipo, memoria de Erlang y cola de ejecución.

## Couchbase

API REST del clúster (puerto 8091), con una cuenta «Read-Only Admin»:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Métricas: RAM y disco del clúster (totales, usados, cuotas), nodos activos, equilibrio; por nodo: CPU, memoria, operaciones, elementos; por bucket: operaciones por segundo, elementos, memoria, disco, cuota de RAM usada (`couchbase.by_bucket.quota_percent_used`). Una comprobación `couchbase.node.health` por nodo: crítica si está fuera del clúster o en mal estado, aviso mientras se calienta.

## Plantillas de monitores

Las familias **Bases de datos**, **Colas de mensajes** y **Búsqueda** del catálogo: inaccesible, replicación detenida o con retraso, conexiones casi saturadas, memoria de Redis casi llena, persistencia de Redis fallida, cola de RabbitMQ creciente, alarma de nodo de RabbitMQ, clúster de OpenSearch degradado, heap de la JVM saturado, disco en el watermark, escrituras rechazadas; clientes de PgBouncer en espera y espera demasiado larga, servidor MySQL aislado por ProxySQL, demasiadas partes de ClickHouse, réplica de ClickHouse de solo lectura, replicación de CouchDB fallida, nodo de Couchbase caído, bucket de Couchbase casi lleno.
