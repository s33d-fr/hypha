---
id: generic-collection
path: /es/docs/generic-collection/
title: "Recopilación genérica: OpenMetrics, plugins y syslog"
nav: OpenMetrics, plugins, syslog
section: Integraciones
order: 25
updated: 2026-11-23
description: El lector de OpenMetrics del agente de HYPHA y sus perfiles, los plugins (scripts y programas de comprobación) que ejecuta el agente y la recepción de syslog de dispositivos de red.
lead: "Tres motores para monitorizar lo que no tiene una integración específica: cualquier software que publique sus métricas en formato OpenMetrics, tus scripts y programas de comprobación, y los registros enviados por syslog."
---
## Lector de OpenMetrics

El agente lee páginas `/metrics` en el formato de exposición de Prometheus (texto 0.0.4) o en OpenMetrics 1.0 (texto). Una entrada por destino, en `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

Las listas de varios archivos de `conf.d` se acumulan: un archivo por aplicación. Otras cabeceras van en `headers`; `username` y `password` dan autenticación básica. Los valores de las cabeceras y las contraseñas nunca los muestra `hypha-agent check-config`.

### Cómo se traducen las métricas

| Tipo de Prometheus | Lo que recibe HYPHA |
|---|---|
| gauge, unknown | el valor tal cual |
| counter | una tasa por segundo (`byte_per_second` para `_bytes`), nada en la primera lectura ni tras un reinicio del contador |
| histogram | `<name>.count` y `<name>.sum` (tasas), `<name>.avg`, percentiles `<name>.p50`, `.p95`, `.p99` estimados como `histogram_quantile`; buckets con `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` y todos los cuantiles publicados (`0.5` → `p50`, `0.999` → `p99_9`) |

Nombre en HYPHA: `<namespace>.<name>` (un counter pierde su sufijo `_total`), o `<namespace>.<rename>`. Las etiquetas de Prometheus que no figuran en `labels` se descartan, y las series que solo se diferencian por ellas se **suman** (por ejemplo, `node_cpu_seconds_total` sin la etiqueta `cpu` da el tiempo de todos los núcleos). Cada serie lleva `instance_name` y `endpoint`.

### Protección de cardinalidad

Si un destino supera `max_series` series (2000 por defecto), el agente conserva las primeras por orden alfabético, descarta el resto, lo indica en el estado y en el registro del agente y publica `openmetrics.series.dropped`. La plantilla de monitor «Límite de series de OpenMetrics alcanzado» avisa cuando se prolonga.

### Perfiles integrados

Un perfil aporta el puerto, la ruta, las métricas seleccionadas, sus nombres y las etiquetas útiles. Lo que añade la entrada (`metrics`, `rename`, `labels`, `tags`) completa el perfil.

| Perfil | Puerto | Métricas (espacio de nombres) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` por modo, `node.memory.*`, `node.filesystem.*` por punto de montaje, `node.network.*` y `node.disk.*` por dispositivo, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` por código, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Otros veintinueve perfiles (Consul, Vault, etcd, Traefik, Kafka mediante el exportador JMX, GitLab, Argo CD…) se describen en [Software que expone Prometheus](/es/docs/prometheus-software/).

### Comprobación y métricas del agente

- `openmetrics.can_connect`: crítica cuando el destino no responde, responde con un error o devuelve una exposición ilegible (el formato protobuf no se lee).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` por destino.

## Plugins

Un plugin es un programa o script de comprobación: devuelve un código de salida (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), una línea de texto y, tras `|`, datos de rendimiento. El agente lo ejecuta a intervalos regulares y lo convierte en una comprobación y en métricas:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Código de salida 0, 1, 2, 3: comprobación `plugin.check` en OK, WARNING, CRITICAL, UNKNOWN, etiquetada `plugin` (el nombre de la entrada), con el texto del plugin. Cualquier otro código cuenta como UNKNOWN y un tiempo de espera agotado como CRITICAL.
- Datos de rendimiento (`'label'=value[unit];warn;crit;min;max`): métrica `plugin.perfdata` etiquetada `perf_label`, más `plugin.perfdata.warn`, `.crit`, `.min`, `.max` cuando el plugin los proporciona. Unidades convertidas: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` los desactiva.
- `plugin.duration`: duración de cada ejecución.

Los plugins ya escritos para otras herramientas de monitorización siguen esta convención y se ejecutan sin cambios. Paquetes habituales: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), el repositorio abierto `centreon-plugins` (Perl, con `libjson-xs-perl`).

### Seguridad

- Los comandos proceden **únicamente** de los archivos de configuración del host. El servidor de HYPHA no puede ni enviarlos ni modificarlos.
- En Linux, el agente se niega a ejecutar nada si un archivo que declara plugins, o el propio ejecutable, no pertenece a root o es escribible por su grupo o por todo el mundo (una comprobación UNKNOWN lo indica).
- Ejecución directa, sin shell: `$`, `*`, `|` o `;` siguen siendo caracteres normales. Un nombre de plugin sin ruta se busca en `/usr/lib/hypha/plugins` y después en las carpetas donde los paquetes anteriores los instalan (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nunca en `PATH`.
- Entorno reducido (`PATH` del sistema, `LANG=C`), sin las variables del agente; salida limitada a 64 KiB; al agotarse el tiempo, el plugin y sus hijos se detienen; como máximo cuatro plugins a la vez.
- En Windows: se exige una ruta absoluta; protege la carpeta de configuración del agente con sus permisos (solo administradores).

Los agentes anteriores a la 0.14.0 leen estas entradas bajo la clave `integrations.nagios`; el agente todavía la lee y el servidor guarda sus resultados con los nombres indicados arriba.

## Recepción de syslog

El agente puede recibir los registros de tus dispositivos (cortafuegos, conmutadores, routers, NAS, impresoras) y servidores. **Desactivada por defecto.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Formatos: RFC 3164 (BSD) y RFC 5424, marcas de tiempo ISO 8601 de rsyslog; por TCP, tramas con prefijo de longitud (octet counting, RFC 6587) o terminadas en salto de línea. Una línea que no coincide con ningún formato conserva todo su texto.
- El agente no abre ningún cortafuegos: permite tú mismo el puerto, y solo desde tus dispositivos. El puerto 80 se rechaza.
- Cada línea se convierte en un registro de HYPHA: origen `syslog`, servicio = nombre de la aplicación (si no, `syslog`), estado según la gravedad (0 `emergency` … 7 `debug`), etiqueta `syslog_host` = nombre de host de la cabecera o, si no, la dirección del remitente. Atributos: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. La hora que se conserva es la de recepción (el reloj de un dispositivo puede ser erróneo).
- Modelos de análisis: `parsers` designa, por dirección, red o nombre de host, el modelo que aplica el servidor al recibir (atributo `syslog.parser`). Incluido: `kv`, que separa los pares `key=value` (`action=deny srcip=203.0.113.9` se convierte en `@action`, `@srcip`). Los analizadores habituales (sshd, sudo, acceso HTTP) también se aplican.
- Métricas: `syslog.messages` por `syslog_host` (0 para un remitente visto en las últimas 24 horas que ha enmudecido), `syslog.dropped` por motivo, `syslog.connections`; comprobación `syslog.can_receive`.

Los registros recibidos se buscan como los demás: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modelos para cortafuegos y routers (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): consulta [Dispositivos de red y de seguridad (syslog)](/es/docs/syslog-devices/).

## Plantillas de monitores y paneles

Familia **Collecte générique** del catálogo de monitores: destino de OpenMetrics inaccesible, límite de series alcanzado, plugin en alerta, recepción de syslog fallida, dispositivo de syslog en silencio, líneas de syslog descartadas, errores graves recibidos por syslog.

El [catálogo de paneles](/es/docs/metrics/#cat-logo-de-paneles-listos-para-usar) ofrece «Cibles OpenMetrics», «node_exporter (système Linux)», «Serveur Prometheus», «Greffons» y «Journaux reçus par syslog».
