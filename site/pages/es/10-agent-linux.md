---
id: agent-linux
path: /es/docs/agent-linux/
title: Instalar el agente en Linux
nav: Linux
section: Instalar el agente
order: 10
updated: 2026-11-19
description: Instala hypha-agent en Linux con un solo comando o desde paquetes .deb y .rpm; compruébalo, actualízalo y desinstálalo.
lead: Un único binario sin dependencias, para amd64 y arm64. Se ejecuta como servicio systemd y usa menos del uno por ciento de un núcleo.
---
## Requisitos

- Una distribución con systemd, en amd64 o arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, Raspberry Pi OS de 64 bits…).
- Acceso HTTPS saliente a `hypha.s33d.fr`, directo o a través de un proxy. El agente no abre ningún puerto en el host.
- Una clave de ingesta: **Ajustes › Claves de API**, o el botón **Crear una clave e insertarla** de la página **Instalar el agente**.

## Instalar con un solo comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

El script descarga el binario para tu arquitectura, comprueba su suma SHA-256, escribe `/etc/hypha/hypha.yaml` (modo 600), instala la unidad `hypha-agent.service` y la inicia. No hace ninguna pregunta y se puede volver a ejecutar: con la misma versión no reinicia el servicio.

Variables aceptadas:

| Variable | Utilidad |
|---|---|
| `HYPHA_API_KEY` | clave de ingesta, obligatoria en la primera instalación |
| `HYPHA_URL` | servidor de destino, `https://hypha.s33d.fr` por defecto; tu propia dirección si autoaloja |
| `HYPHA_TAGS` | etiquetas añadidas a todo lo que envía el agente: `env:prod,role:web` o `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | nombre del host en HYPHA (por defecto, el nombre del sistema) |
| `HYPHA_LANG` | idioma del registro local y de la línea de comandos del agente (`en`, `de`, `ja`…), escrito en la creación del archivo; el comando mostrado en **Configuración › Instalar el agente** lleva el de la interfaz; `fr` por defecto |
| `HYPHA_FORCE_CONF` | `1` reescribe `api_key` y `url` en una configuración existente |
| `HYPHA_TLS_PIN` | servidor autoalojado con un certificado autofirmado o de una autoridad interna: huella `sha256//…` de su clave pública, que se muestra en **Ajustes › Instalar el agente**; las descargas la comprueban y la configuración la conserva (`tls_pin`) |

`HYPHA_TAGS` y `HYPHA_HOSTNAME` solo se aplican cuando se crea el archivo: una configuración existente nunca se reescribe, salvo `api_key` y `url` con `HYPHA_FORCE_CONF=1`.

## Instalar desde un paquete

Los paquetes `.deb` y `.rpm` se publican junto al binario, en [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

El paquete instala la configuración de ejemplo. Define `api_key` en `/etc/hypha/hypha.yaml` y después:

```bash
sudo systemctl start hypha-agent
```

Un agente instalado desde un paquete lo actualiza el gestor de paquetes; el script de instalación se niega entonces a sustituirlo.

## Comprobar

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

El host aparece en **Infraestructura** en menos de un minuto. **Ajustes › Agentes** muestra su versión, el estado de cada recolector y el último error.

## Qué recopila el agente por defecto

- Métricas del sistema cada 15 segundos: CPU, memoria, swap, discos, E/S, red, carga, procesos.
- El diario de systemd (`journalctl`), que se reanuda tras el último envío correcto.
- Una instantánea de los procesos y las conexiones de red cada minuto.
- Contenedores Docker si existe `/var/run/docker.sock`.
- Inventario de hardware y software al arrancar y después cada 6 horas.
- Unidades systemd fallidas y temporizadores retrasados, actualizaciones pendientes, reloj, certificados, sensores y discos SMART cuando las herramientas están presentes.
- Software detectado: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix y las demás [integraciones](/es/docs/integrations/).

Todo se define en `/etc/hypha/hypha.yaml` y `/etc/hypha/conf.d/*.yaml`: consulta la [referencia de configuración](/es/docs/configuration/).

## Privilegios y huella

- El agente se ejecuta como `root` para leer todos los registros y el `/proc` de cada proceso.
- La unidad systemd lo refuerza: `/usr`, `/boot` y `/etc` en solo lectura para él, `/home` en solo lectura, `/tmp` privado, sin escalada de privilegios; solo escribe en `/var/lib/hypha`.
- Prioridad baja (`Nice=10`, clase de E/S inactiva) y límites por si se desboca: 25 % de un núcleo, 256 MB de memoria.
- Si el servidor no está accesible, los envíos esperan en un búfer en disco (256 MB por defecto) y después salen de nuevo.

## Actualizar

- Script: vuelve a ejecutar el comando de instalación; solo una versión nueva reinicia el servicio.
- Automática: con `auto_update: true`, el agente sigue la versión de destino definida en **Ajustes › Agentes** y comprueba la firma de cada binario. Consulta [Flota y actualizaciones](/es/docs/fleet/).
- Paquete: `apt upgrade` o `dnf upgrade` tras descargar el paquete nuevo.

## Desinstalar

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

La configuración (`/etc/hypha`) y el estado (`/var/lib/hypha`) se conservan. Para borrarlo todo: `sudo rm -rf /etc/hypha /var/lib/hypha`. Un agente instalado desde un paquete se elimina con `apt remove hypha-agent` o `dnf remove hypha-agent`.
