---
id: agent-docker
path: /es/docs/agent-docker/
title: Ejecutar el agente en un contenedor Docker
nav: Docker
section: Instalar el agente
order: 12
updated: 2026-11-19
description: Ejecuta hypha-agent en un contenedor Docker que vigila el host y sus contenedores; volúmenes, privilegios y archivos de registro.
lead: La imagen del agente vigila el host que la ejecuta, sus procesos, su red y sus contenedores.
---
## Ejecutar

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

La pestaña **Docker** de **Ajustes › Instalar el agente** da el comando con la versión publicada actual.

| Opción | Motivo |
|---|---|
| `--network host`, `--pid host` | ver la red y los procesos del host, no los del contenedor |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | vincular cada conexión con su proceso |
| `/proc`, `/sys`, `/` en solo lectura | métricas del sistema y de los discos del host |
| `docker.sock` en solo lectura | lista y métricas de los contenedores |
| volumen `hypha-agent` | identidad del agente y búfer de envío, que se conservan entre reinicios |

## Seguir archivos de registro

La imagen no lee el diario de systemd del host: para eso, instala el agente en el host ([Linux](/es/docs/agent-linux/)). Para seguir archivos, móntalos y monta después una configuración que los declare:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

`HYPHA_API_KEY` y `HYPHA_URL` pasados con `-e` tienen prioridad sobre el archivo.

## Qué cambia en un contenedor

- Las actualizaciones llegan con la imagen (`docker pull` de una versión nueva), nunca desde el propio agente.
- Las acciones remotas sobre los servicios del host no están disponibles: la imagen no tiene `systemctl`.
- Las pruebas sintéticas privadas, SNMP, el inventario y las integraciones funcionan igual que en un host; sus ajustes se montan en `/etc/hypha/conf.d/`.

## Relé de OpenTelemetry y StatsD

Con `--network host`, las aplicaciones del host llegan al relé OTLP del agente en `127.0.0.1:4318` y a StatsD en `127.0.0.1:8125/udp`. Activa `otlp.enabled: true` en la configuración montada. Consulta [Trazas](/es/docs/traces/).
