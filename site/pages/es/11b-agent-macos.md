---
id: agent-macos
path: /es/docs/agent-macos/
title: Instalar el agente en macOS
nav: macOS
section: Instalar el agente
order: 11
updated: 2026-12-04
description: Instala hypha-agent en macOS con un solo comando, como daemon de launchd; qué recopila y cómo comprobarlo, actualizarlo y desinstalarlo.
lead: El mismo agente, como daemon de launchd, para Mac con chip de Apple y Mac con Intel.
---
## Requisitos

- Un Mac con chip de Apple (arm64) o Intel (amd64). Con Rosetta, el script elige igualmente el binario arm64.
- Una cuenta de administrador (`sudo`).
- HTTPS saliente hacia `hypha.s33d.fr`. El agente no abre ningún puerto de red.
- Una clave de ingesta: **Ajustes › Claves de API**, o el botón **Crear una clave e insertarla** de la página **Instalar el agente**.

## Instalar con un solo comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

El script descarga el binario, comprueba su suma SHA-256, escribe `/etc/hypha/hypha.yaml` (modo 600), instala el daemon `fr.s33d.hypha-agent` en `/Library/LaunchDaemons` y después lo inicia. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` y `HYPHA_TLS_PIN` funcionan como en [Linux](/es/docs/agent-linux/).

| Ruta | Contenido |
|---|---|
| `/usr/local/bin/hypha-agent` | el binario |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | la configuración |
| `/var/lib/hypha` | el estado y el búfer de envío |
| `/var/log/hypha-agent.log` | el registro del agente, que él mismo rota al llegar a 10 MB |

Descargado con `curl`, el binario no lleva el atributo de cuarentena: Gatekeeper no lo bloquea.

## Comprobar

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Qué recopila el agente en macOS

- Métricas del sistema cada 15 segundos: CPU, memoria, swap, volúmenes, E/S, red, carga, procesos, descriptores abiertos. El uso del disco se lee en `/System/Volumes/Data`: los volúmenes que macOS monta para sí mismo (sistema sellado, VM, Preboot…) quedan fuera.
- Una instantánea de los procesos y las conexiones de red cada minuto.
- Inventario al arrancar y después cada 6 horas: modelo, número de serie, firmware, chip, memoria, discos NVMe y SATA (`system_profiler`), versión de macOS, fórmulas y casks de Homebrew, aplicaciones de `/Applications`.
- Actualizaciones pendientes: la lista que macOS guarda tras su propia comprobación. El agente nunca consulta a Apple.
- Daemons de launchd: un daemon de terceros de `/Library/LaunchDaemons` que debe seguir en ejecución (`KeepAlive`) y que se encuentra detenido en dos lecturas seguidas pone el control `launchd.job` en crítico. `checks.launchd_jobs` añade daemons cuyo estado se informa en cada lectura. Los daemons de Apple no se vigilan.
- Puertos a la escucha en la red (control `defense.listeners`) y el software detectado, como en Linux.

Lo que el agente no ve en macOS: el registro unificado (ni recopilación de los registros del sistema ni recuento de los fallos de autenticación), la espera de disco (`iowait`) y si hace falta reiniciar tras una actualización, algo que macOS no publica. Las acciones remotas (reiniciar un servicio) no existen para launchd.

## Actualizar

- Script: vuelve a ejecutar el comando de instalación; solo una versión nueva reinicia el daemon.
- Automática: con `auto_update: true`, el agente sigue la versión de destino definida en **Ajustes › Agentes**, comprueba la firma del binario, lo sustituye y se cierra; launchd inicia el nuevo. Consulta [Flota y actualizaciones](/es/docs/fleet/).

## Desinstalar

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Se eliminan el daemon y el binario; la configuración, el estado y el registro se conservan. Para borrarlo todo: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
