---
id: security
path: /es/docs/security/
title: Seguridad
nav: Seguridad
section: Administrar
order: 54
updated: 2026-12-02
description: "Medidas de seguridad de HYPHA: agente sin puerto abierto, actualizaciones firmadas, conectores de solo lectura, reparaciones en lista de permitidos, claves con hash, enmascaramiento, auditoría, alojamiento en Francia."
lead: Lo que hace HYPHA para limitar lo que pueden hacer un agente, una clave o una cuenta, y adónde van tus datos.
---
## El agente

- **Ningún puerto abierto** por defecto en el host: el agente envía sus datos por HTTPS y consulta él mismo al servidor para recibir instrucciones. StatsD y el relé OTLP solo escuchan en el bucle local; cualquier otra dirección genera un aviso.
- **Receptores de red, desactivados por defecto**: dos receptores abren un puerto en todas las direcciones del host cuando los activas. Las traps SNMP (`snmp.traps`) escuchan en el puerto UDP 162. La recepción syslog (`syslog`) escucha en el puerto 514 por UDP y TCP. Para restringirlos, fija una dirección de escucha concreta (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), limita los emisores syslog admitidos con `syslog.allowed_sources` y filtra estos puertos en el cortafuegos.
- **Routers y defensa**: el agente lee el router en solo lectura y no cambia nada en él; de los dispositivos conectados solo sale de la red su número, y cada apertura del router se envía con su puerto y la dirección local de destino. Los registros de acceso web se leen en el sitio y nunca se envían. Los inicios de sesión de Windows (4624, 4625), que el agente lee por defecto para la defensa, se quedan en el host salvo que listes el canal Security. Para reconocer los dispositivos ya vistos, el agente guarda en el host un hash con sal de sus direcciones MAC; ese hash no es anónimo y nunca sale del host. La defensa detecta y no bloquea nada. Consulta [Routers y defensa](/es/docs/boxes-and-defense/).
- **Certificado del servidor comprobado**; desactivar la comprobación (`tls_skip_verify`) genera un aviso.
- **Privilegios**: en Linux, el agente se ejecuta como root para leer todos los registros y `/proc`. La unidad systemd lo refuerza: `/usr`, `/boot` y `/etc` en solo lectura para él, `/home` en solo lectura, `/tmp` privado, sin escalada de privilegios, escritura solo en `/var/lib/hypha`, límites de CPU y memoria. En Windows, se ejecuta como un servicio LocalSystem.
- **Configuración**: `hypha.yaml` en modo 600. Los secretos (SNMP, bases de datos, nubes) permanecen en la configuración del agente y nunca van al servidor; `check-config` los muestra enmascarados.

## Actualizaciones firmadas

Todos los binarios publicados figuran en `SHA256SUMS`, firmado con **ed25519**. El agente comprueba la firma con la clave pública integrada en él, después la suma del binario y luego lo ejecuta para comprobar su versión y la configuración, antes de instalarlo. Una firma ausente o incorrecta detiene la actualización. Consulta [Flota y actualizaciones](/es/docs/fleet/).

La instalación con script comprueba la suma SHA-256 del binario descargado.

## Conectores de solo lectura

Cada conector pide el permiso de lectura más pequeño que ofrece el proveedor:

| Conector | Permiso solicitado |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rol Reader en la suscripción |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | clave «consumer» limitada a `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rol ReadOnly |
| Proxmox VE | token con el rol PVEAuditor |
| Kubernetes | `get`, `list`, `watch` sobre nodos, pods, eventos, cargas de trabajo; sin secrets, registros ni `exec` |
| Bases de datos | `pg_monitor`, `PROCESS` y `REPLICATION CLIENT`, `clusterMonitor`, etiqueta `monitoring` de RabbitMQ; sesiones de solo lectura |
| SNMP | cuenta v3 de solo lectura, se recomienda `authPriv` |

## Reparaciones en lista de permitidos

Las acciones remotas están desactivadas por defecto. Cuando se activan, solo pasan acciones con nombre, sobre los servicios que permita la configuración del host, con una lista de denegación (SSH, el propio agente, systemd). Ningún comando libre; un script se designa por su nombre y su ruta procede del host. Una acción debe ser aprobada por un administrador y caduca si nadie la recoge. Consulta [Explicar y reparar](/es/docs/explain-and-repair/).

## Cuentas, claves y registros

- Cuatro roles (solo lectura, miembro, administrador, propietario).
- Claves de 40 caracteres aleatorios; HYPHA solo conserva su huella SHA-256 y las muestra una sola vez. Una clave de ingesta no da acceso a la API de la interfaz.
- Los secretos de los canales de notificación no se vuelven a mostrar nunca.
- El [registro de auditoría](/es/docs/accounts-and-roles/#registro-de-auditor-a) conserva toda escritura, su autor y su dirección IP durante 13 meses.

## Datos

- Servicio alojado: en la infraestructura propia de S33D, en Francia. Cifrado en tránsito (HTTPS).
- Las explicaciones y los postmortems los escribe el modelo de S33D, en sus propios servidores: nada va a ningún proveedor de IA.
- El [enmascaramiento](/es/docs/logs/#enmascaramiento-de-datos-sensibles) elimina los secretos de los registros antes de escribirlos, por defecto con la regla `secrets`.
- Las pruebas sintéticas y los webhooks ejecutados desde S33D solo apuntan a direcciones públicas: la red interna de S33D les está cerrada.
- Las páginas de estado públicas y los paneles compartidos solo exponen lo que hayas elegido.
- Autoalojamiento: nada sale de tu servidor.

El tratamiento de datos personales se describe en la [política de privacidad](/es/privacy/).

## Notificar una vulnerabilidad

Escribe a [contact@s33d.fr](mailto:contact@s33d.fr) con los pasos para reproducirla. Te pedimos que nos des tiempo para corregirla antes de cualquier divulgación.
