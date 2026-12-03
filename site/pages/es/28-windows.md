---
id: windows
path: /es/docs/windows/
title: "Windows: registros de eventos, contadores, WMI, Active Directory y DNS"
nav: Windows
section: Integraciones
order: 28
updated: 2026-11-21
description: Monitoriza Windows y Windows Server con HYPHA - registros de eventos filtrados por canal, nivel, origen e ID de evento, contadores de rendimiento y consultas WMI a tu elección, controladores de dominio de Active Directory y servidores DNS de Microsoft.
lead: Los registros de eventos que elijas, los contadores y las clases WMI de tu software, y dos roles de Windows Server vigilados de serie - Active Directory y DNS.
---
El agente de Windows ([instalación](/es/docs/agent-windows/)) se ejecuta como servicio con la cuenta del sistema: lee todos los registros, incluido Security, y los contadores de rendimiento del host. Todo lo que sigue es de solo lectura.

## Registros de eventos

Por defecto, el agente envía los registros **System** y **Application**. La lista `logs.windows_eventlog` admite nombres de canal u objetos con filtros:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| Ajuste | Efecto |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; vacío = todos |
| `event_ids`, `exclude_event_ids` | ID (`4625`) o rangos (`4624-4634`) que se conservan o se excluyen |
| `local_event_ids` | ID que el agente lee para sus propias comprobaciones (defensa del host), nunca enviados; inclúyelos también en `event_ids` si esa lista está definida |
| `providers`, `exclude_providers` | orígenes (proveedores) que se conservan o se excluyen, sin distinguir mayúsculas, con patrones `*` y `?` |
| `service` | servicio de HYPHA para las líneas del canal (por defecto, el nombre del origen) |
| `tags` | etiquetas añadidas a las líneas del canal |

Sin una entrada `Security` en la lista, el agente lee por defecto los eventos 4624 y 4625 de ese canal para la [defensa del host](/es/docs/boxes-and-defense/), solo en el host: ninguna de estas líneas se envía. Una entrada `Security` de tu lista tiene prioridad, con sus filtros.

Los niveles y los ID que se conservan pasan a la consulta XPath enviada a Windows: el registro Security de un controlador de dominio no se lee entero. Un evento filtrado no se envía, pero la posición de lectura avanza: tras un reinicio no se vuelve a leer nada. Los eventos de Security tienen nivel 0; fíltralos con `audit_success` y `audit_failure`, no con `information`. Un canal con nombre (`…/Operational`, `…/Admin`) se lee como cualquier otro; `wevtutil el` los lista.

Cada línea tiene el origen `eventlog` y los atributos `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 a 5), `.level_name` (los nombres de `levels` de arriba), `.audit` (`success` o `failure`), `.task`, `.opcode`, `.keywords`, las etiquetas que Windows genera en su propio idioma (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` y los datos del evento (`@eventlog.data.TargetUserName`…). Ejemplo de búsqueda: `source:eventlog @eventlog.event_id:4625`.

La métrica `windows.eventlog.events` cuenta los eventos recopilados por canal (`channel`) y estado (`status`). Plantillas de monitores (familia **Windows** del catálogo): evento crítico de Windows, apagado inesperado (6008), fallos de inicio de sesión (4625, añade el canal Security), cuenta bloqueada (4740), errores por registro. Panel listo para usar: «Journaux d'événements Windows».

## Contadores de rendimiento

Los contadores de tu software, los que tú elijas, en `integrations.perf_counters`: un conjunto por software, que se leen juntos.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

Las rutas usan los **nombres en inglés** de los objetos y los contadores, sea cual sea el idioma de Windows (PowerShell los muestra traducidos). La lista en inglés: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` lee todas las instancias (una serie cada una, filtradas por `instances` y `exclude_instances`, con patrones glob); una instancia con nombre (`(_Total)`) da una sola serie. Sin `metric`, el nombre sale del contador: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Los contadores «/sec» ya son tasas.

Salvaguardas: por encima de `max_series`, se descartan las series adicionales; una lectura que supera `timeout` se abandona y no empieza ninguna otra hasta que vuelva. La comprobación `perf_counters.can_collect` pasa a aviso cuando un contador no existe en el host o se descartan series, y a crítica cuando no se puede leer nada. Métricas de lectura: `perf_counters.series`, `.series.dropped`, `.duration`.

## Consultas WMI

Para lo que los contadores no dicen (estados, tamaños, clases específicas de un software), `integrations.wmi` ejecuta consultas WQL de solo lectura:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

Cada propiedad numérica de cada fila se convierte en una serie `<namespace>.<metric>` (por defecto, el nombre de la propiedad, `FreePhysicalMemory` → `free_physical_memory`), etiquetada por `tag_by` (`FriendlyName` → `friendly_name`). Los enteros de 64 bits, que WMI devuelve como texto, se convierten; una propiedad no numérica se notifica (ponla en `tag_by`). Intervalo de 15 s a 1 h (1 min por defecto), con las mismas salvaguardas `timeout` y `max_series` que los contadores. La comprobación `wmi.can_query` pasa a aviso cuando la consulta no devuelve ninguna fila, y a crítica cuando falla. Métricas: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Para una tasa, prefiere el contador de rendimiento: una clase `Win32_PerfFormattedData_*` leída de vez en cuando da promedios poco fiables.

Las listas `perf_counters` y `wmi` de varios archivos de `conf.d` se acumulan. Plantillas de monitores (familia **Collecte générique**): contadores de rendimiento ilegibles, consulta WMI fallida. Panel listo para usar: «Compteurs de performance et WMI».

## Active Directory

En un controlador de dominio (servicio NTDS presente), el agente se activa solo: `integrations.active_directory: {enabled: auto}` (`false` para desactivarlo).

- **Cada 30 s**, contadores: sesiones LDAP, búsquedas, escrituras y enlaces y su duración (`active_directory.ldap.*`), lecturas, escrituras y búsquedas del directorio (`.ds.*`), replicación entrante y saliente y operaciones pendientes (`.dra.*`), cola ATQ, autenticaciones Kerberos y NTLM (`.kerberos.*`, `.ntlm.authentications`), semáforos de Netlogon, el cuello de botella de autenticación NTLM (`.netlogon.*`).
- **Cada 30 s**, comprobación `active_directory.service` de los servicios del rol presentes: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (un servicio desactivado se ignora); `active_directory.can_connect` crítica cuando NTDS está detenido o sus contadores son ilegibles.
- **Cada 5 min**, mediante PowerShell (módulo ActiveDirectory, servido por ADWS): socios de replicación entrante, comprobación `active_directory.replication` por socio y partición (aviso en caso de fallo, crítica sin ningún éxito en 24 h o nunca), antigüedad del último éxito (`.replication.age`), roles FSMO que se poseen (`.fsmo_roles`, y en el mensaje de `can_connect`), comprobación `active_directory.sysvol` (recursos compartidos SYSVOL y NETLOGON).
- Registros **Directory Service** y **DFS Replication** añadidos a la recopilación (`logs: false` para excluirlos; una entrada para el mismo canal en `logs.windows_eventlog` prevalece, con sus filtros).

Plantillas de monitores (familia **Active Directory**): controlador de dominio caído, servicio del rol detenido, replicación fallida, SYSVOL o NETLOGON no compartidos, enlaces LDAP lentos, cuello de botella de Netlogon (NTLM). Panel listo para usar: «Active Directory». Para los fallos de inicio de sesión y las cuentas bloqueadas, añade el canal Security (consulta más arriba).

## DNS de Microsoft

En un servidor DNS de Windows (servicio DNS presente), mismo principio: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Cada 30 s**: consultas recibidas (UDP, TCP, descartadas), respuestas, consultas recursivas y sus fallos y tiempos de espera agotados, actualizaciones dinámicas (`windows_dns.*`); actualizaciones rechazadas, actualizaciones seguras fallidas, transferencias de zona correctas y fallidas, contadas entre dos lecturas; memoria de caché y de base de datos.
- **Cada 30 s**, el agente hace una pregunta SOA real al servidor: `windows_dns.can_connect` crítica cuando el servicio está detenido, no responde, responde con un error (REFUSED, SERVFAIL…) o sin autoridad; tiempo de respuesta `windows_dns.response_time`.
- **Cada 5 min**, mediante PowerShell (módulo DnsServer): comprobación `windows_dns.zone` por zona (aviso cuando está en pausa o cuando falló la última transferencia de una zona secundaria, crítica cuando está apagada o ha caducado), número de serie de las zonas primarias (`windows_dns.zone.serial`), antigüedad de la última transferencia correcta de las zonas secundarias.
- Registro **DNS Server** añadido a la recopilación. Los cambios de registros están en el canal `Microsoft-Windows-DNSServer/Audit`; añádelo a `logs.windows_eventlog` si quieres conservarlos (voluminoso con muchas actualizaciones dinámicas).

Plantillas de monitores (familia **DNS Microsoft**): servidor DNS en silencio, zona con fallos, fallos de recursión. Panel listo para usar: «DNS Microsoft».

## WSUS

La sonda está **desactivada por defecto**: solo arranca con una decisión explícita, en el propio servidor WSUS (`integrations.wsus.enabled: true`). Lee la API de administración de WSUS (PowerShell, ensamblado `Microsoft.UpdateServices.Administration`, instalado con la consola del rol), en solo lectura: no se aprueba, rechaza, sincroniza ni limpia nada.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Cada 60 s**: servicios del rol (`WsusService`, IIS `W3SVC`, base de datos interna `MSSQL$MICROSOFT##WID`), comprobación `wsus.service` por servicio.
- **Cada 5 min**, cada minuto mientras se detecta una avería: equipos (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), actualizaciones (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sincronización (`wsus.sync.age` desde la última correcta, `wsus.sync.duration`, `wsus.sync.failed`), tamaño de SUSDB (base de datos interna) y espacio libre de la carpeta de contenido (`wsus.database.size`, `wsus.content.free`).
- Comprobaciones: `wsus.can_connect` (servicio detenido o API con fallos: CRIT), `wsus.sync` (última sincronización fallida: CRIT, con el mensaje de WSUS; ninguna correcta, más antigua que `sync_max_age` o cancelada: WARN; en curso: OK), `wsus.app_pool` (grupo de aplicaciones `WsusPool` de IIS detenido: CRIT).

Plantillas de monitores: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Panel listo para usar: **WSUS**.

Probado en un servidor WSUS de pruebas (Windows Server 2025 en francés, base de datos interna WID), visto en HYPHA: nunca sincronizado (WARN), primera sincronización con Microsoft Update en curso (OK), WsusService y el grupo WsusPool detenidos (CRIT, y después OK al volver), fallo de sincronización causado por un proxy inexistente (CRIT, con el mensaje de WSUS). Aún no visto en un servidor real: una sincronización correcta (la primera sincronización de categorías tardó más de una hora en la máquina de pruebas) y equipos cliente que informan.

## Compatibilidad

Windows Server 2016 y posteriores, además de Windows 10 y 11 para registros, contadores y WMI. Probado en Windows Server 2025 en francés, único controlador de dominio de un dominio con DNS integrado en el directorio: la replicación entre varios controladores y las zonas secundarias se leen, pero todavía no se han probado en un servidor real.
