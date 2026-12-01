---
id: self-hosted-apps
path: /es/docs/self-hosted-apps/
title: "Aplicaciones autoalojadas: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplicaciones autoalojadas
section: Integraciones
order: 29
updated: 2026-11-21
description: Monitoriza con HYPHA las aplicaciones autoalojadas más populares - Nextcloud, Jellyfin, Syncthing, Immich, Gitea y Forgejo, Matrix Synapse, Home Assistant y Mastodon - mediante su API o sus métricas de Prometheus.
lead: "Ocho aplicaciones que la gente aloja por su cuenta, leídas a través de su interfaz nativa: estado de salud, usuarios, colas de trabajos, almacenamiento, sincronización, con plantillas de monitores y un panel listo para usar para cada una."
---
## De un vistazo

Cada aplicación se lee de la forma más directa que ofrece: su API cuando sus métricas de Prometheus no cubren lo esencial (Nextcloud, Jellyfin, Syncthing, Immich) y, si no, un perfil del [lector de OpenMetrics](/es/docs/generic-collection/). Todo se probó con el software real ejecutándose en un contenedor en un entorno de pruebas de S33D (última columna).

| Aplicación | Recopilación | Activación | Espacio de nombres | Probado con |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` y API serverinfo | en cuanto se define `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` y API del servidor | auto en `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: API REST | auto en `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dos dispositivos enlazados) |
| Immich | sonda: API del servidor | en cuanto se define `url` | `immich.*` | Immich 3.4.2 |
| Gitea y Forgejo | perfil `gitea` o `forgejo` (`/metrics`) | por declarar | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | perfil `synapse` (`/_synapse/metrics`) | por declarar | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | perfil `homeassistant` (`/api/prometheus`) | por declarar | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | perfiles `mastodon` y `mastodon_streaming` | por declarar | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Las sondas solo leen: no escriben, no inician ningún trabajo y no hacen ninguna llamada que obligue a la aplicación a contactar con un servicio externo. Lo mejor es guardar las claves en un archivo que solo el agente pueda leer (`api_key_file`, `token_file`), que se vuelve a leer en cada recopilación: una clave modificada se recoge sin reiniciar el agente. `hypha-agent check-config` las muestra enmascaradas.

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

Las cuatro sondas aceptan `instances` (varios Nextcloud o Syncthing en una misma máquina, cada uno con su `name`, etiqueta `instance_name`).

## Nextcloud

La sonda lee `status.php` sin cuenta (instalado, modo de mantenimiento, actualización de la base de datos pendiente, versión) y después la API de la aplicación **serverinfo** (incluida y activada por defecto). Lo más sencillo es un token propio de serverinfo, que solo da acceso a estas estadísticas:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

El mismo token se pone en `token_file` (cabecera `NC-Token`). Si no, una cuenta de administrador y una contraseña de aplicación (`username`, `password`).

- Comprobaciones: `nextcloud.can_connect`, `nextcloud.status` (crítica en modo de mantenimiento, cuando la base de datos espera `occ upgrade` o cuando la instalación está sin terminar; serverinfo no se consulta entonces).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (etiqueta `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (etiqueta `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (espacio libre de la carpeta de datos), `nextcloud.database.size` (etiqueta `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Los recuentos de archivos y de almacenamientos son los que serverinfo mantiene actualizados mediante su tarea en segundo plano (`occ serverinfo:update-storage-statistics` los refresca). Las actualizaciones de aplicaciones no se leen: la sonda mantiene los valores por defecto de serverinfo (`skipApps`, `skipUpdate`) para que nunca se obligue a Nextcloud a consultar la tienda de aplicaciones.

Nextcloud 35 (visto en la prueba) también publica `/metrics` en formato OpenMetrics (usuarios activos, sesiones, trabajos en segundo plano), limitado por defecto al bucle local (`openmetrics_allowed_clients` en `config.php`): el lector genérico puede leerlo, y la sonda cubre lo esencial.

## Jellyfin

Sin clave, la sonda lee `/health` (`Healthy`, `Degraded`, `Unhealthy`) y la versión pública. Con una clave de API (**Panel › Claves de API**), lee además sesiones, bibliotecas y tareas programadas. Jellyfin 12.4 solo acepta la clave en la cabecera `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` y `?api_key=` se rechazan): es lo que envía el agente.

- Comprobaciones: `jellyfin.can_connect`, `jellyfin.health` (aviso si `Degraded`, crítica si `Unhealthy`), `jellyfin.scheduled_tasks` (aviso cuando falló la última ejecución de una tarea, con su nombre y su mensaje).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sesiones activas en los últimos 16 minutos: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (etiqueta `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (etiqueta `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

El `/metrics` de Jellyfin (`EnableMetrics` en `system.xml`) solo publica métricas del runtime de .NET y de las peticiones HTTP: el lector genérico también puede leerlo.

## Syncthing

Sin clave, la sonda lee `/rest/noauth/health`. Con la clave de la GUI (**Acciones › Ajustes › GUI › Clave de API**, cabecera `X-API-Key`), lee dispositivos, conexiones, carpetas y errores cada minuto. Como `/rest/db/status` es costoso para Syncthing, la sonda hace una petición por carpeta y por minuto, y se detiene en 100 carpetas.

- Comprobaciones: `syncthing.can_connect`; `syncthing.folder` por carpeta (etiquetas `folder`, `folder_label`, `folder_type`): crítica en caso de error (falta el marcador `.stfolder`, permisos, disco), aviso cuando no se pueden recibir archivos o falla el vigilante de cambios, OK cuando está en pausa; `syncthing.device` por dispositivo remoto (etiquetas `device`, `device_id` con 7 caracteres): OK conectado o en pausa, aviso desconectado, con la fecha en que se vio por última vez.
- Carpetas: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (etiqueta `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Dispositivos: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 mientras está conectado), `syncthing.device.transfer.in` y `.transfer.out` (bytes); `syncthing.devices` (etiqueta `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 también publica `/metrics` (requiere clave): estados y volúmenes de las carpetas como códigos, sin errores ni dispositivos ausentes; la sonda REST los da en palabras claras.

## Immich

Sin clave, la sonda lee `/api/server/ping` y la versión. Con una clave de API (**Ajustes de la cuenta › Claves de API**) que tenga los permisos `server.storage`, `server.statistics` y `job.read` (y nada más), lee el disco de la biblioteca, el número de fotos y vídeos y las colas de trabajos.

- Comprobaciones: `immich.can_connect`, `immich.queues` (aviso cuando una cola está en pausa o contiene trabajos fallidos, con sus nombres).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bytes), `immich.storage.usage` (%).
- `immich.assets` y `immich.usage.by_type` (etiqueta `type`: `photo`, `video`), `immich.usage`, `immich.users`; por cuenta (etiqueta `user`): `immich.user.usage`, `immich.user.assets` y, con cuota, `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (etiquetas `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… y `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Las métricas de Prometheus de Immich (`IMMICH_TELEMETRY_INCLUDE=all`, puertos 8081 y 8082) dan sobre todo duraciones internas y actividad de las colas, sin el disco ni el estado de las colas: el lector genérico también puede leerlas. Problema visto en Immich 3.4.2: con la dirección de escucha por defecto (`::`), ambos puertos responden «400 Bad Request» a cualquier petición; con `IMMICH_HOST=0.0.0.0` se pueden leer.

## Gitea y Forgejo

En `app.ini`: `[metrics] ENABLED = true` (o `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` en un contenedor). Con `[metrics] TOKEN = …`, el token va en `bearer_token_file`. Forgejo publica las mismas familias `gitea_*` que Gitea: los perfiles `gitea` y `forgejo` son idénticos y dan los mismos nombres `gitea.*`, y por tanto los mismos paneles y monitores (`instance_name` los distingue).

- `gitea.repositories`, `gitea.users` (etiqueta `state`: `active`, `inactive` en Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (etiqueta `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Son recuentos de la base de datos (gauges): el estado de salud de la forja se sigue mediante `openmetrics.can_connect` y una prueba sintética HTTP sobre la interfaz web.

## Matrix Synapse

En `homeserver.yaml`: `enable_metrics: true` y un listener dedicado, enlazado al bucle local.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (etiquetas `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, etiqueta `name`: `federation_sender`, `appservice_sender`…).
- Federación: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Usuarios: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (espera de una conexión a la base de datos), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

El estado de salud público de Synapse también se sigue con una prueba sintética HTTP sobre `/health` (respuesta `OK`) del listener de clientes.

## Home Assistant

En `configuration.yaml`: `prometheus:` (la integración nativa de Prometheus). Su ruta `/api/prometheus` exige un token de acceso de larga duración (**Perfil › Seguridad › Tokens de acceso de larga duración**), definido en `bearer_token_file`.

- Por entidad (etiquetas `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = no disponible), `homeassistant.entity.state_changes`.
- Sensores: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (etiqueta `state`).
- Termostatos: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (etiqueta `action`).
- `homeassistant.update.available` (1 = hay una actualización pendiente), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Una casa con varios cientos de entidades supera el límite de 2000 series de un destino (al menos dos series por entidad): aumenta `max_series` en la entrada o excluye dominios en la configuración de la integración de Prometheus de Home Assistant (`filter`). Otras familias (`homeassistant_sensor_unit_*`, tiempos de actualización) se pueden añadir mediante `metrics` y `rename`.

## Mastodon

Variables de entorno de Mastodon (vistas en la 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` y, o bien `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web y Sidekiq sirven cada uno su propio `/metrics` en `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 por defecto: un puerto por servicio cuando se ejecutan en la misma máquina), o bien el proceso `bin/prometheus_exporter` que los reúne. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` añade las colas de Sidekiq (tamaño, latencia) y `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` las peticiones HTTP. El servidor de streaming publica `/metrics` en su puerto (4000) sin ningún ajuste.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detallado): `mastodon.http.requests` (etiqueta `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (resúmenes en s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (con la cabecera `X-Request-Start` del proxy inverso).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (etiqueta `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` y `.queue.latency` (s, por `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (etiqueta `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` y `.messages_sent` (etiqueta `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Las métricas de Puma y de las colas de Sidekiq las reúne Mastodon a intervalos: justo después de un reinicio faltan durante un breve periodo. El estado de salud público también se sigue con una prueba sintética HTTP sobre `/health` (respuesta `OK`) y `/api/v1/streaming/health`.

## Plantillas de monitores

En **Monitores › Nuevo › Desde una plantilla**, familia **Applications auto-hébergées** (aplicaciones autoalojadas):

- **Nextcloud**: inaccesible, fuera de servicio (mantenimiento, actualización pendiente), espacio libre (GiB), OPcache llena.
- **Jellyfin**: inaccesible, en mal estado, tareas programadas fallidas, transcodificaciones simultáneas.
- **Syncthing**: inaccesible, carpeta con fallos, dispositivo desconectado, dispositivo ausente durante N horas, carpeta con una hora de retraso.
- **Immich**: inaccesible, colas de trabajos bloqueadas (en pausa, fallos), disco de la biblioteca, trabajos en espera.
- **Gitea y Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: destino inaccesible (por `instance_name`); retraso en el procesamiento de eventos, cola de federación y peticiones lentas en Synapse; entidad no disponible, batería baja y actualización disponible en Home Assistant; colas de Sidekiq con retraso, trabajos por reintentar y peticiones en espera en Puma en Mastodon.

## Paneles listos para usar

**Paneles › Catálogo**, familia **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea y Forgejo, Matrix Synapse, Home Assistant, Mastodon (con streaming), que se instalan con un clic y después se editan como cualquier panel.

## Qué se ha probado

Cada aplicación se ejecutó en un contenedor en el entorno de pruebas de S33D, con cuentas y datos de prueba creados para la ocasión. El agente primero la leyó en modo de simulación (dry-run) y después el agente 0.11 del host de pruebas envió sus métricas a HYPHA: allí se vieron todas las comprobaciones y todas las métricas de los paneles listos para usar, salvo `synapse.push.processed` y `synapse.push.failed` (no había pasarela de push en la prueba).

Fallos provocados, vistos y después de nuevo a la normalidad: Nextcloud en modo de mantenimiento (`nextcloud.status` crítica); Jellyfin, Home Assistant y el Sidekiq de Mastodon detenidos (crítica); segundo Syncthing detenido (`syncthing.can_connect` crítica y, en el primero, dispositivo desconectado como aviso con su fecha de última conexión); carpeta de Syncthing sin su marcador `.stfolder` (crítica); cola de Immich en pausa (aviso).

Pendiente de ver en una instalación real: transcodificación de Jellyfin, notificaciones push y federación de Synapse entre dos servidores Matrix, una casa de Home Assistant con varios cientos de entidades (la prueba tenía 127), Mastodon federado bajo carga, cuotas de Immich; las tareas programadas fallidas de Jellyfin y los trabajos fallidos de Immich solo se han probado con respuestas reales alteradas en las pruebas.
