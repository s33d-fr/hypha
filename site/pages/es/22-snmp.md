---
id: snmp
path: /es/docs/snmp/
title: Dispositivos de red por SNMP
nav: SNMP
section: Integraciones
order: 22
updated: 2026-11-19
description: Monitoriza conmutadores, routers, NAS, impresoras y SAI por SNMP v1, v2c y v3 desde un agente de HYPHA, sin instalar nada en el dispositivo.
lead: Un agente consulta los dispositivos de su red y los publica como hosts completos. Los secretos de SNMP nunca salen del agente.
---
## Declarar un dispositivo

En la configuración de un agente que llegue al dispositivo, preferiblemente un archivo `conf.d/20-snmp.yaml` (modo 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Otros ajustes por dispositivo: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (patrones), `interface_down`.

Consejos:

- prefiere SNMPv3 con `authPriv`, con una cuenta de solo lectura limitada a la dirección del agente;
- desactiva la comunidad `public` del dispositivo antes de activar SNMP;
- comprueba con `sudo hypha-agent check-config` y reinicia después el agente.

## Perfiles

`profile: auto` lee `sysObjectID` y elige el perfil:

| Perfil | Qué añade |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfaces, CPU, memoria, almacenamiento |
| `mikrotik` | CPU, temperaturas, ventiladores y fuentes de alimentación de RouterOS |
| `synology` | estado de discos, volúmenes y RAID |
| ASUSTOR (detectado) | temperaturas, ventiladores, estado y temperatura de los discos, estado y uso de los volúmenes; comprobaciones `snmp.disk.health` y `snmp.volume.health` |
| `printer` | estado de la impresora y niveles de consumibles |
| `ups` | UPS-MIB: carga de la batería, autonomía, carga de salida |

## Métricas y comprobaciones

| Métrica | Unidad |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bytes por segundo |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | porcentaje de la velocidad de la interfaz |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | paquetes por segundo |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | estado |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | porcentaje |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | grados, RPM, estado |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | porcentaje, segundos |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | segundos, milisegundos |

Comprobaciones:

- `snmp.can_poll`: crítica cuando el dispositivo deja de responder;
- `snmp.interface.status`: crítica para una interfaz que está activa a nivel administrativo pero caída. Con `interface_down: seen` (valor por defecto), solo cuenta una interfaz que ya se haya visto activa: un puerto libre de un conmutador sigue en OK. `always` aplica la regla a todas las interfaces activas.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Cada trap v1 o v2c recibido se convierte en un evento (`source:snmp type:snmp_trap`), con un máximo de 60 por minuto. Un monitor de «eventos» puede alertar sobre ellos.

## En la interfaz

- **Infraestructura** filtra por tipo (servidores o dispositivos de red). La página de un dispositivo muestra su identidad y sus interfaces en una tabla: nombre, alias, estado, velocidad, caudal, errores, con pequeños gráficos.
- **Ajustes › Dispositivos** lista los dispositivos vistos, el agente que los consulta y su último contacto.
- El mapa de red muestra los dispositivos como nodos.

Plantillas del catálogo (familia **Red**): interfaz de red caída, dispositivo inaccesible.
