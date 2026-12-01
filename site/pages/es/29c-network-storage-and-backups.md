---
id: network-storage-backups
path: /es/docs/network-storage-backups/
title: "Red, almacenamiento y copias de seguridad autoalojados: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Red, almacenamiento y copias de seguridad
section: Integraciones
order: 29
updated: 2026-11-21
description: Monitoriza con HYPHA servicios autoalojados de red y de datos - Pi-hole y AdGuard Home (filtrado DNS), Unbound, Caddy, MinIO, el broker MQTT Mosquitto, Proxmox Backup Server, Borg y restic (antigüedad de la última copia de seguridad).
lead: Consultas DNS y bloqueo, servidores upstream, capacidad del almacenamiento de objetos, clientes MQTT y, sobre todo, la antigüedad y el estado de la última copia de seguridad de cada grupo o repositorio, en solo lectura.
---
## De un vistazo

| Software | Recopilación | Activación | Espacio de nombres | Probado con |
|---|---|---|---|---|
| Pi-hole | API REST de Pi-hole 6 (`/api`) | auto si existe `/etc/pihole`, o si se define `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (cuenta de la interfaz web) | en cuanto se definen `username` y `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto si existe `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API de administración (`:2019`) + perfil OpenMetrics `caddy` | sonda auto en `127.0.0.1:2019`; perfil por declarar | `caddy.*` | Caddy 2.11.9 |
| MinIO | perfiles OpenMetrics `minio` y `minio_bucket` | por declarar | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | topics `$SYS` sobre MQTT 3.1.1 | auto si existe `/etc/mosquitto`, o si se define `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token con el rol Audit | en cuanto se define el token | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (y `borg info`) | en cuanto se declara un repositorio | `borg.*` | Borg 1.4.4 (servidor 1.4.0) |
| restic | `restic snapshots --json` (y `restic stats`) | en cuanto se declara un repositorio | `restic.*` | restic 0.18.1, rest-server |

Cada software se ejecutó en un entorno de pruebas de S33D, en un contenedor, con datos reales: consultas DNS reales, copias de seguridad reales y después fallos provocados (copia interrumpida, chunk corrupto, upstream detenido). Las sondas aceptan **instancias** (`instances:`, una entrada con nombre por servidor adicional) y **etiquetas fijas** (`tags:`) que se añaden a todas sus métricas y comprobaciones. Nunca se escribe nada en este software.

## Pi-hole

Pi-hole 6 sirve una API REST en su servidor web (puertos 80 y 443 por defecto). Crea una **contraseña de aplicación** (Settings › Web interface / API › Configure app password): omite la autenticación de dos factores y se puede eliminar sin tocar la contraseña de la interfaz.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

El agente abre una sesión en la primera recopilación, la mantiene mientras Pi-hole la acepta y la cierra cuando se detiene: Pi-hole limita el número de sesiones abiertas. Un Pi-hole sin contraseña se lee sin `password`.

| Métrica | Significado |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | en las últimas 24 horas (ventana deslizante de FTL) |
| `pihole.queries.percent_blocked` | proporción de consultas bloqueadas (%) |
| `pihole.queries.frequency` | consultas por segundo (media reciente de FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | consultas por tratamiento (gravity, caché, reenviada…) y por respuesta |
| `pihole.clients.active`, `pihole.clients.total` | clientes |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | dominios listados, segundos desde la última actualización de las listas |
| `pihole.blocking.enabled` | 1 cuando el bloqueo está activado |
| `pihole.messages`, `pihole.messages.by_type` | avisos de FTL (Tools › Diagnosis) |
| `pihole.updates_available` | componentes (core, web, FTL) para los que Pi-hole indica una versión más reciente |

Comprobaciones: `pihole.can_connect` y `pihole.blocking` (aviso: bloqueo desactivado, con el tiempo restante; crítica: bloqueo fallido).

## AdGuard Home

El agente lee `/control/status`, `/control/stats` y `/control/filtering/status` con la cuenta de la interfaz web, mediante autenticación básica. Nunca llama a `/control/version.json` (que consulta los servidores de AdGuard) ni a ninguna ruta de escritura.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Métrica | Significado |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | en la ventana de estadísticas de AdGuard Home (24 h por defecto) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | respuestas sustituidas por navegación segura, búsqueda segura, control parental |
| `adguard.processing_time` | tiempo medio de procesamiento (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | respuestas y tiempo medio (ms) de cada servidor upstream |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | reglas y antigüedad (s) de cada lista activada |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | listas activadas, reglas totales, listas vacías o nunca descargadas, actualización más antigua |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Comprobaciones: `adguard.can_connect` y `adguard.protection` (aviso: protección desactivada; crítica: servidor DNS detenido).

## Unbound

Activa el canal de control (el paquete de Debian ya lo hace, en un socket Unix) y, preferiblemente, las estadísticas extendidas:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

El agente ejecuta `unbound-control stats_noreset` cada 30 segundos, sin shell: los contadores no se reinician. Los contadores dan una diferencia por intervalo; si otra herramienta lee `stats` (que reinicia), se pierde un único intervalo.

- Contadores: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Comprobación `unbound.can_connect`: crítica cuando `unbound-control` falla (Unbound detenido, canal de control desactivado, claves ilegibles).

## Caddy

Caddy sirve sus métricas de Prometheus en su API de administración (`/metrics`, puerto 2019). Las métricas del servidor HTTP necesitan la opción global `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

Perfil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (por `server` y `handler`), `caddy.http.request.duration` (histograma: `.count` por `code` = respuestas por código, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 por `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

La sonda `caddy` solo lee (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) y `/reverse_proxy/upstreams` (`caddy.upstream.requests`: peticiones en curso, `caddy.upstream.fails`: fallos contados por las comprobaciones de salud pasivas, `caddy.upstreams`, `caddy.upstreams.failing`). Comprobación `caddy.can_connect`. La API de administración no debe abrirse nunca a la red.

## MinIO

MinIO sirve sus métricas en `/minio/v2/metrics/cluster` (clúster) y `/minio/v2/metrics/bucket` (por bucket). Crea el token de Prometheus de MinIO y guarda después el valor de `bearer_token` en un archivo que solo el agente pueda leer:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

Sin token, MinIO responde 403, salvo con `MINIO_PROMETHEUS_AUTH_TYPE=public`. En un clúster basta un agente (el endpoint del clúster agrega todos los nodos; etiqueta `server`).

- Estado de salud: `minio.cluster.health.status` (1 = sano), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Capacidad: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bytes).
- Uso (tras la primera pasada del escáner de MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; por bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Nodos: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO ya no publica imágenes ni binarios de su edición gratuita: la versión probada se compiló a partir de sus fuentes oficiales.

## Mosquitto

El agente se conecta al broker por MQTT 3.1.1, se suscribe a `$SYS/broker/#` con QoS 0, lee los valores retenidos y se desconecta: nunca publica. Dale una cuenta que solo lea `$SYS`:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- Gauges: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Contadores (diferencia por intervalo): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Comprobación `mosquitto.can_connect`: cuenta rechazada (CONNACK 4 o 5), suscripción rechazada por la ACL o ningún topic `$SYS` recibido (`sys_interval 0`).

## Proxmox Backup Server

Crea un usuario y un token de API con el rol **Audit**, en la ruta `/`, para el usuario Y para el token (los derechos de un token son la intersección de ambos):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

La suscripción nunca se lee. En cada recopilación:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (estimación de PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Grupos de copia (VM, contenedor, host; todos los namespaces): `proxmox_backup.group.last_backup.age` (segundos desde la última copia) y `proxmox_backup.group.snapshots`, etiquetas `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verificaciones (cada 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Tareas fallidas desde la recopilación anterior: `proxmox_backup.tasks.failed` (`pbs_task`) y un evento por tarea.
- Servidor: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Comprobaciones: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (crítica: datastore con error), `proxmox_backup.job` (última ejecución de cada trabajo de verificación, prune, sincronización y recolección de basura; crítica en caso de fallo), `proxmox_backup.backup` (última tarea de copia de cada grupo en 7 días, que se vuelve a leer cada 5 min: crítica en caso de fallo, se borra en cuanto la siguiente tiene éxito).

## Borg y restic

El agente ejecuta la herramienta instalada en la máquina, sin shell y **sin bloqueo**: `borg --bypass-lock`, `restic --no-lock`. La monitorización nunca estorba ni retrasa una copia, un prune o una comprobación en curso. Cada repositorio se vuelve a leer cada 15 minutos.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- La frase de contraseña nunca va en la línea de comandos ni en una variable de entorno visible: Borg la recibe por su entrada estándar (`BORG_PASSPHRASE_FD=0`), y restic lee él mismo su `--password-file`. Se rechaza un archivo de frase de contraseña, contraseña o dirección abierto al grupo o a todo el mundo, o que no pertenezca a root.
- `env:` pasa variables sin secretos (por ejemplo `AWS_SHARED_CREDENTIALS_FILE` apuntando a un archivo accesible solo para root); se rechaza una contraseña dentro de la dirección de un repositorio (usa `repository_file`).
- Bajo systemd, la herramienta se ejecuta en su propia unidad acotada (512 MiB, medio núcleo, prioridad de E/S baja, limitada a `timeout`): un repositorio grande no pesa sobre el agente. Borg mantiene su directorio de trabajo en `/var/lib/hypha/borg`.
- restic reintenta durante varios minutos contra un servidor inaccesible: la recopilación se detiene en `timeout` y la comprobación pasa a crítica.

| Métrica | Significado |
|---|---|
| `borg.last_archive.age` | segundos desde el inicio del último archivo completo |
| `borg.archives`, `borg.checkpoints` | archivos completos, checkpoints (`.checkpoint`) |
| `borg.repository.last_modified.age` | segundos desde la última escritura en el repositorio |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | con `stats: true`: tamaño almacenado (deduplicado y comprimido), deduplicado, total |
| `restic.last_snapshot.age` | segundos desde la última instantánea |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | instantáneas, antigüedad de la última por máquina |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | última instantánea (restic 0.17 o posterior) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | con `stats: true` |

Etiqueta `repository` (el `name` del repositorio). Comprobaciones: `borg.can_connect` y `restic.can_connect` (repositorio legible; si no, crítica: servidor inaccesible, frase de contraseña rechazada, archivo mal protegido), `borg.backup` (aviso: la última copia se detuvo a medias, un checkpoint más reciente que el último archivo completo; crítica: ningún archivo) y `restic.backup` (crítica: ninguna instantánea).

## Plantillas de monitores

- **DNS**: Pi-hole inaccesible, bloqueo de Pi-hole desactivado, listas de bloqueo de Pi-hole antiguas, avisos de Pi-hole, AdGuard Home inaccesible, protección de AdGuard Home desactivada, listas de filtros antiguas o vacías, Unbound inaccesible, respuestas SERVFAIL de Unbound, consultas descartadas por Unbound, respuestas DNSSEC no válidas.
- **Web**: API de administración de Caddy inaccesible, upstream de Caddy caído, recarga de la configuración de Caddy fallida, respuestas 5xx de Caddy.
- **Almacenamiento**: clúster de MinIO en mal estado, discos o nodos de MinIO fuera de línea, discos en reparación, poco espacio libre en MinIO, errores 5xx de la API S3.
- **Colas de mensajes**: Mosquitto inaccesible, mensajes MQTT descartados, clientes MQTT ausentes.
- **Copias de seguridad**: Proxmox Backup Server inaccesible, datastore no disponible o casi lleno, copia de PBS fallida, trabajo de PBS fallido, instantáneas que no pasan la verificación, repositorio de Borg o restic ilegible, última copia de Borg interrumpida, repositorio de restic sin instantáneas y **última copia demasiado antigua** en PBS (por grupo), Borg y restic (por repositorio), con umbrales en horas (48 h crítica, 26 h aviso por defecto).

## Paneles listos para usar

**Paneles › Catálogo**: Pi-hole, AdGuard Home y Unbound (familia **DNS**), Caddy (**Web**), MinIO (**Almacenamiento**), Mosquitto (**Colas de mensajes**), Proxmox Backup Server, Borg y restic (**Copias de seguridad**).

## No probado

- Clúster de MinIO con varios nodos (probado con un nodo y un disco) y reparación de discos.
- Proxmox Backup Server: sincronización entre dos servidores, cintas, datastores extraíbles y namespaces (se leen a través de la API, sin prueba real).
- Pi-hole 6 por HTTPS y autenticación de dos factores; AdGuard Home detrás de un proxy inverso.
- Mosquitto por TLS (`mqtts://`); otros brokers MQTT (EMQX, HiveMQ: sus topics `$SYS` son distintos).
- Borg 2 (nuevo formato y nuevos comandos); repositorios de restic en S3 o SFTP.
