---
id: integrations
path: /es/docs/integrations/
title: Integraciones de sistema, web y correo
nav: Sistema, web y correo
section: Integraciones
order: 20
updated: 2026-12-02
description: "Integraciones del agente de HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certificados, SMART, sensores, reloj, actualizaciones, temporizadores de systemd, VirtualBox, Btrfs, NFS."
lead: El agente reconoce el software instalado y recopila sus métricas, con nombres compatibles con Datadog. La mayoría de las integraciones se activan solas.
---
## Cómo funciona

- `enabled: auto`: la integración se activa tras una primera lectura correcta. Si el software no está, estado «ausente», sin comprobación y con un nuevo intento cada 10 minutos.
- `enabled: true` fuerza la integración y `enabled: false` la desactiva.
- Cada integración publica una comprobación `<name>.can_connect` y nunca rompe el agente si falta la herramienta.
- El estado de cada una se muestra en **Ajustes › Agentes**.

Los ajustes van en `integrations.<name>` dentro de [la configuración](/es/docs/configuration/). Las bases de datos tienen su propia página: [Bases de datos](/es/docs/databases/).

## Servidores web y balanceadores de carga

| Integración | Origen | Métricas principales | Activación |
|---|---|---|---|
| `nginx` | página `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` y `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | socket de administración (`show stat`) o página CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | contadores de rendimiento | `iis.requests_per_s`, `iis.current_connections` | auto |

En nginx, abre la página de estado solo al bucle local:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Los registros de acceso de nginx, Apache y HAProxy se analizan al recibirse: método, ruta, código HTTP, duración, dirección del cliente. Consulta [Registros](/es/docs/logs/#an-lisis-al-recibir).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn y Supervisor, así como PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper y Ceph, tienen sus sondas específicas: consulta [Aplicaciones y servicios](/es/docs/applications-and-services/).

Jenkins, GitHub (y GitHub Enterprise Cloud), el registro Zot y Odoo: consulta [CI, forjas y aplicaciones de negocio](/es/docs/ci-forges-and-business-apps/).

## DNS

`bind` lee el canal de estadísticas JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`) y, si no, `rndc status`. Métricas: `bind.queries` por tipo, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` por zona, `bind.recursive_clients`.

Pi-hole, AdGuard Home y Unbound, así como Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg y restic, tienen su propia página: [Red, almacenamiento y copias de seguridad](/es/docs/network-storage-backups/).

La Freebox y la Livebox (lectura del router en solo lectura) y la defensa del host (puertos a la escucha, fallos de autenticación, sondeos web) tienen su propia página: [Routers y defensa](/es/docs/boxes-and-defense/).

## Correo

| Integración | Origen | Métricas y comprobaciones |
|---|---|---|
| `postfix` | `postqueue -j` y registros de entrega | `postfix.queue.size` por cola (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | página `/stat` local | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` por acción, `rspamd.connections` |
| `exchange` (Windows) | contadores de rendimiento | `exchange.queue.<state>` por depósito de transporte, `exchange.database.mounted` (y comprobación), `exchange.imap.connections`; comprobaciones de mensajes venenosos y suspendidos |

Para comprobar el correo de extremo a extremo (banner SMTP, IMAP, envío y posterior recepción, SPF, DKIM, DMARC, listas de bloqueo), consulta las [pruebas sintéticas de correo](/es/docs/synthetics/#correo).

## Seguridad y acceso

- `openvpn`: archivos de estado (servidor: clientes conectados; cliente: caudal del túnel): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Un archivo congelado durante 10 minutos pone `openvpn.can_connect` en crítico.
- `fail2ban`: `fail2ban-client status`, leído cada 5 minutos: `fail2ban.banned`, `fail2ban.failed` por jail.
- Registros de autenticación: las líneas de `sshd`, `sudo`, `su` y `fail2ban` se analizan al recibirse (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). La plantilla «Ataque de fuerza bruta por SSH» se apoya en ellas.
- `ssh`: disponibilidad y banner de servidores SSH, sin autenticación (el agente lee el banner, envía el suyo y cierra; el servidor registra una conexión cerrada antes de la autenticación). Una comprobación `ssh.can_connect` por destino: crítica si el puerto no responde o no habla SSH, aviso si el banner no coincide con `expect_banner` o anuncia el protocolo 1; métrica `ssh.response_time`. Inactiva hasta que se indican destinos:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST del gestor de Wazuh (puerto 55000), con una cuenta de API que tenga el rol `readonly` (`url`, `username`, `password`, `insecure: true` para su certificado autofirmado). Demonios del gestor (`wazuh.manager.daemons`: crítico si analysisd, remoted, wazuh-db, modulesd… está detenido), agentes por estado de conexión (`wazuh.agents`, etiqueta `status`), eventos recibidos, procesados y descartados, alertas escritas, uso de las colas de analysisd y remoted, sesiones y bytes de remoted.
- `suricata`: el archivo `eve.json` (por defecto `/var/log/suricata/eve.json`), seguido a medida que crece: último registro `stats` (paquetes capturados y descartados, proporción de descartes `suricata.capture.drop_rate`, decodificación, flujos, TCP, detección, flujos por protocolo de aplicación, memoria) y alertas contadas por gravedad y acción (`suricata.alerts`). Comprobación `suricata.can_read`: crítica si el último registro `stats` es más antiguo que `stale_after` (5 min; Suricata detenido o `stats` ausente de los tipos de `eve-log`). En la primera pasada solo se leen los últimos 4 MiB del archivo.

## Certificados

`x509` vigila los certificados instalados en el host: `tls.cert.days_left` y la comprobación `tls.cert.expiry` (aviso a menos de 21 días, crítica a menos de 7 días), leídos cada hora.

- Rutas leídas por defecto: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Descubrimiento (`discover`, activado por defecto): los certificados declarados por Apache, nginx, Postfix, Dovecot y HAProxy.
- Windows: el almacén del equipo (`stores: [My]`), sin los certificados sustituidos por uno más reciente ni los caducados hace más de 30 días.

La página **Certificados** de la interfaz reúne todos los certificados recopilados por los agentes y las pruebas sintéticas, ordenados por fecha de caducidad.

## Hardware y sistema

| Integración | Origen | Métricas y comprobaciones |
|---|---|---|
| `smart` | `smartctl`, cada 30 min, sin despertar un disco en reposo | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` o `ntpq`; `w32tm` en Windows | `ntp.offset`, comprobación `ntp.in_sync` |
| `updates` | caché del gestor de paquetes (sin `apt update`), leída cada hora | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: comprobación `windows.updates.pending` |
| `systemd_timers` | `systemctl` | comprobación `systemd.timer`: crítica si la última ejecución falló, aviso si un temporizador activo no se ha ejecutado en dos periodos |
| `virtualbox` | `VirtualBox.xml` de las cuentas y procesos | `virtualbox.vms.running`, `.total`, comprobación `virtualbox.vm.running` para las VM con inicio automático |
| `btrfs` | `/sys/fs/btrfs` (contadores de errores: kernel 5.14 y posteriores; si no, `btrfs device stats`) | por sistema de archivos montado: `btrfs.allocated`, `.used`, `.usage` por tipo (`usage_type`) y perfil (`replication_type`), `btrfs.unallocated` y `.unallocated.pct`, `btrfs.device.errors`; comprobación `btrfs.health`: crítica si falta un dispositivo, aviso si los contadores de errores no son cero |
| `nfs` | cliente: `/proc/1/mountstats`; servidor: `/proc/net/rpc/nfsd` | cliente, por montaje: operaciones, bytes leídos y escritos, tiempos medios de ida y vuelta y de ejecución, retransmisiones, tiempos de espera agotados, uso; comprobación `nfs.mount` (crítica si `statfs` no responde en `timeout`, 5 s: montaje bloqueado). Servidor: hilos de nfsd, llamadas RPC y llamadas erróneas, bytes, operaciones por versión, exportaciones; comprobación `nfs.server` |

Un servidor NFS en un contenedor mantiene sus estadísticas en su propio espacio de nombres de red: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` restringe los montajes seguidos (patrones).

## Procesos, puertos y páginas

Sin ninguna integración específica, el agente también puede comprobar:

- que un proceso está presente (`checks.processes`): comprobación `process.up` y métrica `process.count`;
- una página HTTP (`checks.http`) o un puerto TCP (`checks.tcp`), desde la red del host.

## Tus propias métricas

El agente escucha StatsD en formato DogStatsD en `127.0.0.1:8125/udp`, agrega durante 15 segundos y lo envía todo como métricas normales:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Para una aplicación que ya publica métricas OpenMetrics, scripts o programas de comprobación (plugins), o registros enviados por syslog, consulta [Recopilación genérica](/es/docs/generic-collection/).

Los contadores (`c`) se convierten en sumas, los indicadores (`g`) en valores y los temporizadores (`ms`, `h`) en distribuciones (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Para las métricas de OpenTelemetry, consulta [Trazas](/es/docs/traces/).
