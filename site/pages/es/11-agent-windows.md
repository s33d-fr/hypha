---
id: agent-windows
path: /es/docs/agent-windows/
title: Instalar el agente en Windows
nav: Windows
section: Instalar el agente
order: 11
updated: 2026-11-19
description: Instala hypha-agent en Windows y Windows Server con un solo comando de PowerShell; servicio, registros de eventos, actualización y desinstalación.
lead: Un servicio de Windows, «Hypha Agent», que lee contadores de rendimiento, registros de eventos y servicios.
---
## Requisitos

- Windows Server 2016 o posterior, o Windows 10 y 11, de 64 bits (amd64).
- PowerShell ejecutado **como administrador**.
- Acceso HTTPS saliente a `hypha.s33d.fr`. El agente no abre ningún puerto.
- Una clave de ingesta (**Ajustes › Claves de API**).

## Instalar con un solo comando

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

El comienzo de la línea activa TLS 1.2, que PowerShell 5.1 no trae por defecto en Windows Server 2016 y 2019. La página **Ajustes › Instalar el agente** te da este comando listo para pegar.

El script descarga `hypha-agent.exe` en `C:\Program Files\Hypha`, comprueba su suma SHA-256, escribe `C:\ProgramData\Hypha\hypha.yaml` y después instala e inicia el servicio **Hypha Agent** (nombre corto `HyphaAgent`), con inicio automático, cuenta LocalSystem y reinicio en caso de fallo.

Las variables `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` y `HYPHA_TLS_PIN` (mediante `curl.exe`, Windows Server 2019 y posteriores) funcionan igual que en [Linux](/es/docs/agent-linux/#instalar-con-un-solo-comando).

## Comprobar

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Qué recopila el agente por defecto

- CPU, memoria (incluida la memoria confirmada), archivo de paginación, discos, E/S, red, procesos.
- Los registros de eventos **System** y **Application** (lista definida y filtrada por `logs.windows_eventlog`, consulta [Windows](/es/docs/windows/)).
- Contadores de rendimiento y consultas WMI a tu elección, controladores de dominio de Active Directory y servidores DNS: consulta [Windows](/es/docs/windows/).
- Servicios: en Windows Server se notifica un servicio automático detenido. Los servicios de actualización que se sabe que se detienen solos quedan excluidos; añade los tuyos en `checks.windows_services_exclude`.
- Actualizaciones de Windows pendientes, reloj (`w32tm`), certificados del almacén del equipo.
- IIS, SQL Server, Exchange y Hyper-V cuando están presentes. Consulta [Integraciones](/es/docs/integrations/) y [Virtualización](/es/docs/virtualization/).

En una edición de escritorio, los servicios detenidos no se notifican por defecto: define `checks.windows_auto_services: always` para seguirlos.

## Software antivirus

Algunos antivirus retienen o rechazan el primer arranque de un ejecutable que no conocen. Si una instalación o una actualización falla con «Acceso denegado», permite `C:\Program Files\Hypha\hypha-agent.exe`. Durante una actualización automática, el agente espera hasta 3 minutos a que responda el nuevo binario; si no responde, conserva el anterior y lo intenta de nuevo una hora después, tres veces como máximo.

## Actualizar

Vuelve a ejecutar el comando de instalación o deja que la flota se actualice sola con `auto_update: true`: consulta [Flota y actualizaciones](/es/docs/fleet/).

## Desinstalar

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Se eliminan el servicio y el binario. `C:\ProgramData\Hypha` (configuración y estado) se mantiene.
