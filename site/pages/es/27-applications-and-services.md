---
id: applications
path: /es/docs/applications-and-services/
title: "Aplicaciones y servicios: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplicaciones y servicios
section: Integraciones
order: 27
updated: 2026-11-20
description: "Sondas específicas del agente de HYPHA para PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (servidor autoritativo y Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper y Ceph: ajustes, permisos, métricas y comprobaciones."
lead: Cada software se lee a través de su interfaz nativa (página de estado, socket de administración, comando de estadísticas, API REST), en solo lectura.
---
## Principio

Estas sondas siguen las reglas de las demás integraciones ([Sistema, web y correo](/es/docs/integrations/)): en modo `auto`, una sonda cuyo software responde en su dirección habitual se activa sola; las que necesitan una cuenta, una clave o una dirección sin valor por defecto solo arrancan cuando se les proporciona. Una vez visto el software, su comprobación `<name>.can_connect` pasa a crítica si deja de responder. Los contadores acumulativos se convierten en diferencias por intervalo. Varios destinos de una misma sonda se declaran con `instances` ([Configuración](/es/docs/configuration/)).

Cada sonda tiene sus [plantillas de monitores](/es/docs/monitors/) y su panel listo para usar (**Paneles › Catálogo**).

## PHP-FPM

El agente habla FastCGI directamente con el socket del pool y lee su página de estado: no hay que abrir ninguna página en el servidor web. Sin ajustes, se lee cada socket `/run/php/php*-fpm.sock` o `/run/php-fpm/*.sock`, un pool por socket. En la configuración de cada pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Métricas (etiqueta `pool`): procesos activos, inactivos y totales, proporción ocupada (`php_fpm.processes.usage`), cola de escucha (`php_fpm.listen_queue.size`), peticiones aceptadas y lentas, límite de `pm.max_children` alcanzado (`php_fpm.processes.max_reached`). Comprobaciones `php_fpm.can_connect` y `php_fpm.can_ping`. Un pool sin página de estado queda «inactivo» (lo indica `hypha-agent status`), sin generar alertas.

## Gunicorn

El agente reconoce los maestros de Gunicorn en `/proc` (título `gunicorn: master [name]` cuando setproctitle está instalado; si no, `--name` o el módulo WSGI de la línea de comandos) y cuenta sus workers, ocupados o inactivos (`gunicorn.worker_processes`, etiquetas `app` y `state`). Comprobación `gunicorn.is_running`: crítica si una aplicación ya vista (o incluida en `apps`) no tiene maestro o se ha quedado sin workers.

Las peticiones proceden del StatsD nativo de Gunicorn, que recibe el agente:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Métricas de StatsD de Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (formas de Varnish 6.5 y posteriores, y anteriores) y estado de los backends mediante `varnishadm backend.list -j`. Para un Varnish en un contenedor o una instancia con nombre:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Métricas: peticiones de clientes, aciertos de caché, pasos y fallos, tasa de aciertos (`varnish.cache_hit_rate`), objetos, caducidades y expulsiones (`varnish.n_lru_nuked`), sesiones descartadas, hilos de trabajo, conexiones, peticiones y fallos por backend, almacenamiento usado y libre. Una comprobación `varnish.backend_healthy` por backend (crítica cuando falla sus sondeos). Sin acceso al secreto de `varnishadm`, el estado de los backends no se lee y el resto continúa.

## Squid

Páginas del gestor de caché que sirve Squid en su propio puerto (`http://127.0.0.1:3128/squid-internal-mgr/counters` e `info`); la configuración por defecto (`http_access allow localhost manager`) basta desde la propia máquina. Un `cachemgr_passwd` se indica como `password`.

Métricas: peticiones de clientes, aciertos, errores, KiB intercambiados con clientes y servidores, tasa de aciertos (`squid.cachemgr.client_http.hit_rate`), peticiones abortadas, clientes, descriptores de archivo usados y máximos, almacenamiento.

## Lighttpd

Página `mod_status` (`status.status-url = "/server-status"`), leída como `?auto`. Como el puerto 80 del host suele pertenecer a Apache o nginx, se indica la dirección:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Métricas: peticiones y bytes (totales, por segundo), conexiones activas e inactivas, tiempo de actividad.

## Supervisor

API XML-RPC de Supervisor, mediante el socket Unix de `[unix_http_server]` (se encuentra solo en `/run/supervisor.sock`, `/var/run/supervisor.sock`…) o el `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Un socket bajo `/tmp` es invisible para el agente (`PrivateTmp` de su unidad systemd): colócalo bajo `/run`.

Una comprobación `supervisord.process.status` por programa: RUNNING OK, STARTING UNKNOWN, STOPPED aviso, FATAL, EXITED y BACKOFF crítica, con el motivo que indica Supervisor. Métricas: programas por estado, tiempo de actividad de cada uno.

## Fluentd

El plugin `monitor_agent` de Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Por plugin (etiquetas `plugin_id`, `type`, `plugin_category`): chunks y bytes en cola, espacio libre del búfer (`fluentd.buffer_available_buffer_space_ratios`), reintentos, registros emitidos y escritos, rollbacks, vaciados lentos. Pon nombre a cada plugin (`@id`): sin él, su identificador cambia en cada reinicio de Fluentd.

## PowerDNS

API del servidor web integrado, con la clave de API (`webserver=yes`, `api=yes`, `api-key=…`). Dos sondas: `powerdns` (servidor autoritativo, puerto 8081) y `powerdns_recursor` (puerto 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Servidor autoritativo: consultas UDP y TCP, respuestas, latencia, cachés de paquetes y de consultas (tasa de aciertos), SERVFAIL, tiempos de espera agotados, paquetes corruptos, cola, firmas. Recursor: preguntas, consultas salientes, respuestas por tramo de latencia, cachés y tasa de aciertos, SERVFAIL, NXDOMAIN, tiempos de espera agotados, consultas concurrentes, latencia. Comprobaciones `powerdns.authoritative.security_status` y `powerdns.recursor.security_status`: aviso cuando PowerDNS recomienda actualizar, crítica cuando la versión es vulnerable.

## OpenLDAP

Base de datos `cn=Monitor` de slapd: conexiones, operaciones iniciadas y completadas por tipo, bytes y entradas enviados, hilos (`openldap.threads`, etiqueta `status`), esperas de lectura y escritura, tiempo de actividad. La base de datos `monitor` debe declararse en slapd con acceso de lectura para la cuenta del agente:

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

Estado de salud en el puerto de gestión (`KC_HEALTH_ENABLED=true`, `/health/ready`, base de datos incluida) y sesiones mediante la API de administración. Para las sesiones, un cliente confidencial del realm `master` con «Service accounts roles», cuya cuenta de servicio tenga `view-realm` y `view-users` del cliente `<realm>-realm` de cada realm leído:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Métricas: `keycloak.health.ready`, sesiones activas y fuera de línea por realm y por cliente, usuarios por realm. Comprobaciones `keycloak.can_connect` (DOWN: crítica, con las comprobaciones que fallan) y `keycloak.admin_api`. Las métricas de la JVM y de HTTP de Keycloak solo se publican en formato Prometheus (`/metrics`): léelas con el [lector de OpenMetrics](/es/docs/generic-collection/).

## Sonatype Nexus

API REST: disponibilidad (`/service/rest/v1/status`) y capacidad de escritura (`nexus.writable`, crítica cuando está en solo lectura) sin cuenta; con una cuenta cuyo rol tenga `nx-metrics-all` y `nx-blobstores-read`: comprobaciones de salud del sistema (`nexus.health`, aviso con los nombres de las comprobaciones que fallan), heap de la JVM, hilos, peticiones y respuestas HTTP por clase, latencia, tamaño y espacio libre de los blob stores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: estado de salud de cada componente (`harbor.component`, no necesita cuenta) y del conjunto (`harbor.status`), versión e indicador de solo lectura; con una cuenta de administrador: proyectos, repositorios, almacenamiento consumido, disco del registro (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Comandos de cuatro letras `mntr` y `ruok` en `127.0.0.1:2181`. Desde ZooKeeper 3.5 deben figurar en `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` en la imagen oficial de Docker). Métricas: latencias, peticiones pendientes, conexiones, znodes, watches, efímeros, tamaño de los datos, descriptores de archivo, followers y followers sincronizados (en el líder), paquetes, rol (`zookeeper.server_state`). Comprobaciones `zookeeper.can_connect` y `zookeeper.ruok`.

## Ceph

`ceph status` y `ceph df` en JSON, en un nodo del clúster con la herramienta `ceph` y un keyring legible; en modo auto, solo cuando existe `/etc/ceph/ceph.conf`. Basta un cliente de solo lectura (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Métricas (etiqueta `ceph_fsid`): monitores y quórum, OSD up e in, placement groups por estado y proporción active+clean, capacidad y uso, caudal y operaciones, uso y espacio disponible de cada pool. Comprobación `ceph.overall_status`: HEALTH_WARN como aviso, HEALTH_ERR como crítica, con las comprobaciones de salud no silenciadas. Basta un agente por clúster.
