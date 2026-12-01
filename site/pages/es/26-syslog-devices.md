---
id: syslog-devices
path: /es/docs/syslog-devices/
title: Dispositivos de red y de seguridad (syslog)
nav: Dispositivos (syslog)
section: Integraciones
order: 26
updated: 2026-11-20
description: Envía el syslog de un cortafuegos o un router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) a un agente de HYPHA y lee denegaciones, amenazas, inicios de sesión de administradores y eventos de VPN.
lead: El dispositivo envía sus registros a un agente de tu red; el servidor los separa con el modelo del fabricante y deriva atributos comunes a todos los dispositivos.
---
## Cómo funciona

1. El dispositivo envía su syslog (UDP o TCP) a un agente de HYPHA de su red.
2. El agente lo recibe, decodifica la cabecera de syslog y registra, según su regla `parsers`, qué modelo de análisis se aplica (atributo `syslog.parser`).
3. El servidor separa el mensaje con ese modelo: acción del cortafuegos, direcciones y puertos, protocolo, regla, usuario, interfaz, gravedad propia del dispositivo, tipo de evento.

> **Probado con muestras, no con los dispositivos.** Cada modelo se comprobó con líneas tomadas de la documentación pública del fabricante (o, cuando el fabricante no publica ninguna, de una guía de integración pública o del formato documentado), enviadas por UDP y TCP a un agente de prueba. Ninguno de estos dispositivos estuvo realmente conectado. Una línea que el modelo no reconoce conserva todo su texto en el mensaje, sin ningún atributo añadido.

## Activar la recepción en un agente

La recepción de syslog está desactivada por defecto. Añade un archivo `conf.d/40-syslog.yaml` al agente que vaya a recibir los registros:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- Un puerto superior a 1024 (aquí 5514) no necesita derechos adicionales para el agente; el puerto 80 se rechaza.
- El agente nunca toca un cortafuegos: abre el puerto en el host solo para los dispositivos emisores.
- `match` es una dirección, una red CIDR o un patrón (`*`, `?`) sobre el nombre de host de la cabecera de syslog (si no, la dirección). Gana la primera regla que coincide.
- `rate_limit` (2000 líneas/s por defecto) y `max_connections` (64) acotan la recepción; las líneas descartadas se cuentan en `syslog.dropped`.
- Comprueba con `sudo hypha-agent check-config` y reinicia después el agente.

## Modelos

| Dispositivo | `parser` | Formato recibido | Muestras usadas en las pruebas |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | fabricante: «Sample logs by log type» (FortiOS 7.0) y Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | fabricante (alarma), FortiSIEM (filtro) |
| pfSense | `pfsense` | CSV `filterlog` | fabricante («Viewing the Firewall Log»); gramática de Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (mismo formato) | construido sobre la gramática de Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | construido sobre el orden de campos de PAN-OS 10.2 |
| Cisco ASA y FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | fabricante (Cisco Security Center); plantillas de la guía de mensajes |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` y después `Allow` o `Deny …` | fabricante (catálogo de registros de Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | construido sobre el formato de la guía de Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | fabricante (página «Log» de RouterOS) |
| Ubiquiti UniFi y EdgeOS | `ubiquiti` | registros del kernel (`[RULE] IN=… SRC=…`), CEF de UniFi Network | Graylog (el sitio del fabricante rechaza las lecturas automatizadas) |

El modelo `kv` (primera ola) sigue disponible para cualquier otro dispositivo que escriba pares `key=value`: cada clave se convierte en un atributo, sin normalización.

## Atributos producidos

Los mismos para todos los modelos, cuando el dispositivo los proporciona:

| Atributo | Valores |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | el nombre del evento del fabricante (subtipo, número de mensaje, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (inicios de sesión, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | nombre o número de la regla, política o lista de acceso |
| `network.source.ip`, `network.source.port` | origen del flujo |
| `network.destination.ip`, `network.destination.port` | destino del flujo |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protocolo e interfaces |
| `usr.name` | usuario o administrador |
| `threat.name`, `threat.type` | firma, virus, tipo de amenaza |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | túnel, par remoto, `up` o `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | dispositivo y gravedad que notifica |

Los campos en bruto del fabricante se quedan bajo su prefijo (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` sigue siendo la dirección del dispositivo emisor.

El estado de la línea se eleva, nunca se reduce: amenaza → `warning` (`error` cuando el dispositivo la califica de alta o crítica); inicio de sesión de administrador fallido, fallo de VPN, túnel caído → `warning`.

Ejemplos de búsqueda: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Configurar el envío en el dispositivo

Sustituye `192.0.2.50` por la dirección del agente y `5514` por su puerto. Los menús cambian entre versiones: consulta la documentación de la tuya.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (o `reliable` para TCP), `set format default`; después, activa el registro en las políticas que quieras.
- **Stormshield**: módulo *Logs - Syslog - IPFIX*, pestaña *Syslog*: un perfil hacia el agente (UDP o TCP, puerto, formato RFC 5424), con las familias de registros marcadas (filtrado, alarmas, VPN, administración).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, servidor `192.0.2.50:5514`, contenido *Firewall Events* y *System Events*. pfSense solo envía por UDP.
- **OPNsense**: *System > Settings > Logging*, pestaña de destinos remotos: transporte UDP o TCP, aplicaciones `filter` (filterlog) y `audit`, puerto.
- **Palo Alto**: *Device > Server Profiles > Syslog* (servidor, UDP o TCP, puerto, formato BSD o IETF), después un perfil *Log Forwarding* en las reglas (tráfico, amenazas) y *Device > Log Settings* (sistema, configuración, GlobalProtect). El formato CSV predeterminado es el que espera el modelo.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (o `tcp/5514`; con TCP añade `logging permit-hostdown`, de lo contrario el ASA bloquea el tráfico cuando el servidor de syslog deja de responder).
- **SonicWall**: *Device > Log > Syslog*, añade el servidor (dirección, puerto), formato *Default*.
- **WatchGuard**: *System > Logging*, pestaña *Syslog Server*: dirección, puerto, formato *Syslog*.
- **Check Point**: en el servidor de registros, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, y después `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, y después `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS no indica qué hizo una regla de registro: define `log=yes log-prefix="drop"` en las reglas drop para que `fw.action` sea `deny`.
- **Ubiquiti**: UniFi Network 9 y posteriores, *Settings > Control Plane > Integrations > Activity Logging*, servidor SIEM (CEF); registro activado en las reglas de cortafuegos que quieras. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` y `log enable` en las reglas.

## Monitores y paneles listos para usar

Familia *Dispositivos de red y de seguridad* del [catálogo de monitores](/es/docs/monitors/), cada uno agrupado por dispositivo emisor y, opcionalmente, restringido a un modelo (variable `parser`):

- **Pico de denegaciones del cortafuegos** (`fw.action:deny`, 5 minutos);
- **Amenazas detectadas por un dispositivo** (`evt.category:threat`);
- **Inicios de sesión de administrador fallidos en un dispositivo** (10 minutos);
- **Túnel VPN caído** (`vpn.status:down`) y **Fallos repetidos de VPN** (15 minutos).

La propia recepción tiene los suyos: *Recepción de syslog fallida*, *Dispositivo de syslog en silencio*, *Líneas de syslog descartadas*.

El catálogo de paneles ofrece un panel por modelo (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): líneas recibidas por dispositivo, líneas descartadas y después tráfico denegado, amenazas, administración, VPN y errores, filtrables por agente y por dispositivo.

## Qué se ha probado

En una máquina de pruebas, un agente recibió en un puerto sin privilegios, primero por UDP y después por TCP, todas las líneas de muestra de los once modelos, cada modelo enviado desde su propia dirección; los atributos analizados se leyeron de nuevo en HYPHA. Las líneas de muestra y sus fuentes están en `server/tests/test_equipements.py`. No se ha probado: el comportamiento de dispositivos reales (formatos específicos de cada versión, campos ausentes, volúmenes) ni los mensajes de administración y VPN que los fabricantes no publican como muestras (Stormshield, SonicWall, Check Point, UniFi). Si un registro de tu dispositivo no se reconoce, la línea conserva todo su texto: envíanos una muestra anonimizada.
