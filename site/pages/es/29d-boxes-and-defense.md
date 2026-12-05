---
id: boxes-defense
path: /es/docs/boxes-and-defense/
title: "Routers de operador y defensa del host: Freebox, Livebox, puertos abiertos, fallos de autenticación, sondeos web"
nav: Routers y defensa
section: Integraciones
order: 29
updated: 2026-12-04
description: HYPHA lee la Freebox o la Livebox en solo lectura (línea, caudal, dispositivos, todo lo que el router abre a Internet) y vigila el host - puertos a la escucha, ráfagas de fallos de autenticación, sondeos web, alertas de Suricata.
lead: Saber qué abre tu router a Internet y en qué escuchan tus servidores, recibir un aviso cuando eso cambia, ver las ráfagas de inicios de sesión fallidos y los sondeos web. Solo detección, no se bloquea nada.
---
## De un vistazo

| Parte | Qué lee el agente | Qué se envía a HYPHA |
|---|---|---|
| Router | La interfaz local del router, por HTTPS | Línea, caudal, temperaturas, número de dispositivos, lista de lo que abre el router |
| Puertos a la escucha | Los sockets del host | Puertos a la escucha en una dirección de red, con su proceso |
| Autenticación | Registros ya recogidos | Número de fallos, direcciones por encima del umbral, cuenta de un inicio de sesión que tiene éxito justo después de una ráfaga |
| Sondeos web | Registros de acceso, leídos en el sitio | Número de sondeos, direcciones por encima del umbral, tres peticiones de ejemplo |

La defensa está activa por defecto en cada agente a partir de la 0.17.0. Un router se declara en la configuración.

## Routers de operador

HYPHA lee la **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, y la Pro si su interfaz local está abierta) y la **Livebox** (comprobado en una Livebox 7). Los routers de Bouygues Telecom y de SFR todavía no son compatibles. El agente funciona en una máquina de la red del router: no se instala en el router.

La lectura pasa por HTTPS. El certificado del router no lo firma ninguna autoridad pública: en el primer contacto el agente retiene la clave de la autoridad que lo firma (o del propio certificado) y su nombre, y después rechaza cualquier otro certificado. Un evento «Certificado del router retenido» lo indica.

Lo que sale de tu red: el estado de la línea, el caudal, las temperaturas, el **número** de dispositivos conectados y activos, y la lista de lo que el router abre a Internet, con el puerto, la dirección local de destino y la descripción de la regla de cada apertura. Nunca la dirección pública del router, ni la lista de dispositivos conectados: sus nombres, direcciones y direcciones MAC se quedan en tu red. Para reconocer un dispositivo ya visto, el agente guarda en el host un hash con sal de cada dirección MAC (archivo `appareils-<box>.json` del directorio de estado, olvidado tras 180 días sin ver el dispositivo): el hash de una dirección MAC no es anónimo y nunca sale del host. Solo se envía el número de dispositivos nunca vistos (`box.devices.new`).

**Freebox.** Pide un token de lectura y valídalo en el router (flecha derecha de la pantalla, o pantalla de la Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

En Freebox OS (Ajustes › Gestión de accesos › Aplicaciones), deja desactivado el permiso «Modificación de los ajustes de la Freebox»: la lectura basta.

**Livebox.** La cuenta `admin` de la interfaz, con su contraseña en un archivo en modo 600. Tras una contraseña rechazada, el agente espera 15 minutos antes de volver a intentarlo: la Livebox bloquea su interfaz tras varios fallos.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Lo que el agente cuenta como abierto a Internet: cada redirección de puerto activa, cada apertura UPnP, el propio UPnP (cualquier dispositivo de la red puede entonces abrir un puerto), el host expuesto (DMZ), el acceso remoto a la interfaz del router, los servicios del router accesibles desde Internet (Freebox: acceso remoto, FTP, VPN, BitTorrent), las aperturas IPv6 de la Livebox y un cortafuegos IPv6 desactivado.

| Métrica o control | Significado |
|---|---|
| `box.can_connect` | Router leído (crítico: router inaccesible, contraseña o token rechazados, certificado cambiado) |
| `box.wan`, `box.wan.up` | Línea de Internet en servicio |
| `box.wan.rate_in`, `box.wan.rate_out` | Caudal en bytes por segundo (Freebox) |
| `box.temperature`, `box.fan.speed` | Sensores del router (Freebox) |
| `box.devices.total`, `box.devices.active` | Número de dispositivos, leído cada 5 minutos |
| `box.devices.new` | Dispositivos que el agente nunca había visto, contados durante una hora desde su primera aparición; la primera lectura registra la lista sin contar nada, y un dispositivo que el router olvida y vuelve a aprender no cuenta (agente 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Lo que abre el router, y lo que está fuera de la referencia aceptada |

## Defensa del host

Solo detección: el agente no bloquea nada ni cambia ningún cortafuegos.

**Puertos a la escucha.** Los puertos TCP a la escucha y los puertos UDP abiertos en una dirección de red del host, con su proceso. La interfaz de bucle local (127.0.0.1, ::1) no cuenta. Un puerto UDP del rango efímero es un cliente (resolución DNS, NTP): se ignora. Un puerto TCP del rango efímero cambia en cada arranque (RPC, NFS, servicios de Windows): se sigue por el nombre de su proceso. «A la escucha en la red» no significa «accesible desde Internet»: el cortafuegos del host o el router pueden cerrarlo. Los puertos cliente de DHCP (68) y DHCPv6 (546) también se ignoran. El rango efímero es el del sistema: `ip_local_port_range` en Linux, los ajustes TCP y UDP en Windows, que pueden hacerlo empezar muy por debajo de 49152; en un host así, un puerto nuevo de un proceso que ya escuchaba no cuenta, solo cuenta un proceso nuevo a la escucha. En Windows, los dos puertos UDP reservados (512 a 1023) que el cliente NFS abre como System cambian en cada arranque: se siguen como puerto variable de System. Una referencia fijada por los agentes 0.17.0 a 0.17.2 pasa a estas reglas en la primera lectura del agente 0.17.3, sin anunciar nada.

**Fallos de autenticación.** Se leen en los registros que el agente ya recoge: SSH, SMTP autenticado de Postfix, IMAP y POP de Dovecot y, en Windows, los inicios de sesión del canal Security (4625 fallidos, 4624 correctos). El agente lee estos dos eventos por defecto, en el host: ninguna de estas líneas se envía. Para verlas también en HYPHA, incluye tú mismo el canal en la lista (ejemplo más abajo). Los fallos que Exchange registra sin dirección de origen (SMTP, IMAP y POP autenticados) cuentan para el umbral global. Aviso cuando una dirección supera el umbral en la ventana, o cuando todas juntas superan el umbral global (ataque distribuido). Crítico cuando un inicio de sesión tiene éxito desde una dirección que acababa de fallar. En macOS, el agente no cuenta los fallos de autenticación: no lee el registro unificado.

**Sondeos web.** El agente lee en el sitio los registros de acceso de nginx y Apache (formatos common, combined y vhost_combined): no se envía ninguna línea. Una petición cuenta como sondeo si apunta a un archivo sensible (`.env`, `.git`, copias de configuración) o a un archivo del sistema (`etc/passwd`), según las listas públicas del OWASP Core Rule Set, o si sube por el árbol de directorios (`../`, codificado o no). Al arrancar, la lectura empieza al final de cada registro. `max_read_mb` limita lo que lee una pasada.

**Suricata.** Si Suricata funciona en el host, cada alerta de gravedad alta se convierte en un evento de HYPHA, agrupado por firma, por el host que abrió el flujo y por destino, como mucho una vez por hora. El host retenido es el que abrió el flujo, no el emisor del paquete alertado: un servidor que responde a tus peticiones nunca figura como origen.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Referencia de exposición

En la primera lectura el agente fija una referencia: todo lo abierto se acepta, y un evento da la lista completa, para que nada ya abierto pase sin verse. Después, cualquier elemento abierto fuera de la referencia pone el control (`box.exposure` o `defense.listeners`) en aviso. La alerta desaparece en cuanto el elemento se cierra, o cuando lo aceptas en el host del agente:

```bash
sudo hypha-agent exposition                     # lo que está abierto; «+» = fuera de la referencia
sudo hypha-agent exposition accepter listeners  # acepta los puertos del host
sudo hypha-agent exposition accepter box-freebox
```

## Monitores y paneles listos

Plantillas de monitores: «Router inaccesible o lectura rechazada», «Línea de Internet del router cortada», «El router abre algo nuevo a Internet», «Router demasiado caliente», «Nuevo dispositivo en el router», «Nuevo puerto a la escucha en la red», «Ráfaga de fallos de autenticación», «Ráfaga de sondeos web». Paneles listos: «Router de operador» y «Defensa del host». Consulta también [Seguridad](/es/docs/security/).

## Límites

Leído en routers reales: Freebox Delta (Freebox OS 4.13) y Livebox 7. Aún no probado en un router real: una apertura UPnP (UPnP está desactivado en nuestros routers), la Freebox Pop, Ultra y Pro, y el comando `freebox-autoriser`, que requiere pulsar en el router (probado contra un router simulado). La defensa avisa; no garantiza que ningún ataque pase.
