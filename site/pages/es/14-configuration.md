---
id: configuration
path: /es/docs/configuration/
title: Referencia de configuración del agente
nav: Configuración del agente
section: Instalar el agente
order: 14
updated: 2026-12-04
description: "Todas las claves de hypha.yaml y conf.d: clave, servidor, etiquetas, registros, procesos, red, comprobaciones, integraciones, SNMP, acciones, actualizaciones."
lead: Un archivo principal, ampliaciones en conf.d y un comando que lo comprueba todo antes de reiniciar.
---
## Dónde está la configuración

| Sistema | Archivo principal | Ampliaciones |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` en el contenedor | `/etc/hypha/conf.d/` montado |

Reglas de lectura:

- Los archivos `conf.d/*.yaml` se leen después del principal, por orden alfabético, y se combinan clave a clave: un objeto se fusiona, una lista sustituye a la lista, una clave ausente conserva su valor.
- Las variables `HYPHA_API_KEY` y `HYPHA_URL` tienen prioridad sobre los archivos.
- Un archivo ilegible o no válido detiene el agente: nunca hay una configuración leída a medias. Una clave desconocida solo genera un aviso.

Antes de cada reinicio:

```bash
sudo hypha-agent check-config
```

El comando muestra la configuración combinada, con los secretos enmascarados, e indica el archivo de origen de cada error.

## Claves generales

| Clave | Valor por defecto | Utilidad |
|---|---|---|
| `api_key` | (obligatoria) | clave de ingesta, `hph_` seguido de 40 caracteres |
| `url` | `https://hypha.s33d.fr` | servidor de ingesta; tu propia dirección si autoaloja |
| `hostname` | nombre del sistema | nombre del host en HYPHA |
| `language` | `fr` | Idioma del registro local, de `hypha-agent status` y de los demás comandos: uno de los 22 códigos de la interfaz (`en`, `de`, `ja`…); `HYPHA_LANG` lo sustituye. Los textos enviados a HYPHA siguen el idioma de cada usuario |
| `tags` | `{}` | etiquetas añadidas a todo lo que envía el agente; claves `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervalo de métricas y comprobaciones (mínimo 1 s) |
| `tls_skip_verify` | `false` | desactiva la comprobación de certificados solo para un servidor autoalojado con certificado interno |
| `proxy` | (vacío) | proxy HTTP; vacío = variables `HTTPS_PROXY` y `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | búfer en disco para los envíos fallidos; los más antiguos se descartan al superar el límite |

## Registros

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Una línea JSON se decodifica: `message` o `msg` pasa a ser el mensaje, `level` o `severity` el estado, y el resto va a los atributos. Un mensaje se trunca a 32 KiB. Para reducir el volumen en el servidor, consulta también los [filtros de exclusión](/es/docs/logs/#filtros-de-exclusi-n-y-muestreo).

## Procesos, red, contenedores

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Comprobaciones

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

Las comprobaciones HTTP y TCP parten del host: ven las direcciones internas. Para pruebas programadas con historial y aserciones, consulta las [pruebas sintéticas](/es/docs/synthetics/).

## Integraciones

Cada integración se activa sola cuando se detecta su software (`enabled: auto`), o se fuerza (`true`) o se desactiva (`false`). Su estado aparece en **Ajustes › Agentes**: ok, ausente, desactivada o el error encontrado. Cada una se describe en las páginas [Integraciones](/es/docs/integrations/), [Bases de datos](/es/docs/databases/), [SNMP](/es/docs/snmp/), [Nubes](/es/docs/cloud/), [Virtualización](/es/docs/virtualization/), [Kubernetes](/es/docs/kubernetes/), [IA y GPU](/es/docs/ai-and-gpu/) y [Recopilación genérica](/es/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: listas, que además se acumulan entre los archivos de `conf.d`).

### Varias instancias

Para leer varios destinos de una misma integración (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), indica una lista `instances`. Cada entrada tiene un `name` (letras minúsculas, cifras, `-` y `_`), parte de los valores por defecto de la integración y se acumula entre los archivos de `conf.d`. Sus datos llevan la etiqueta `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Métricas de aplicación y trazas

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Escuchar fuera del bucle local genera un aviso: abre el puerto a la red.

La recepción de syslog (`syslog:`, desactivada por defecto) se describe en [Recopilación genérica](/es/docs/generic-collection/#recepci-n-de-syslog).

## Canal de control, actualizaciones, acciones

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Las acciones están desactivadas por defecto. El propio servicio del agente nunca se toca, sea cual sea la lista. Un script con nombre debe tener una ruta absoluta, pertenecer a root y no ser escribible ni por el grupo ni por otros; se ejecuta sin argumentos y su salida se limita a 64 KiB. Consulta [Explicar y reparar](/es/docs/explain-and-repair/) y [Flota y actualizaciones](/es/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Las versiones, los perfiles y los ajustes de SNMPv3 están en la página [SNMP](/es/docs/snmp/). Los secretos de SNMP permanecen en la configuración del agente: nunca van al servidor.
