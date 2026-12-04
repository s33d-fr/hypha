---
id: agent-docker
path: /nl/docs/agent-docker/
title: De agent in een Docker-container draaien
nav: Docker
section: De agent installeren
order: 12
updated: 2026-11-19
description: Draai hypha-agent in een Docker-container die de host en zijn containers bewaakt; volumes, rechten en logbestanden.
lead: Het agent-image bewaakt de host waarop het draait, zijn processen, zijn netwerk en zijn containers.
---
## Uitvoeren

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Het tabblad **Docker** van **Instellingen › Agent installeren** geeft de opdracht met de huidige gepubliceerde versie.

| Optie | Waarom |
|---|---|
| `--network host`, `--pid host` | het netwerk en de processen van de host zien, niet die van de container |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | elke verbinding aan haar proces koppelen |
| `/proc`, `/sys`, `/` alleen-lezen | systeem- en schijfmetrieken van de host |
| `docker.sock` alleen-lezen | lijst en metrieken van de containers |
| volume `hypha-agent` | identiteit van de agent en verzendbuffer, bewaard bij herstarts |

## Logbestanden volgen

Het image leest het systemd-journal van de host niet: installeer daarvoor de agent op de host ([Linux](/nl/docs/agent-linux/)). Om bestanden te volgen koppel je ze en koppel je daarna een configuratie die ze declareert:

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

`HYPHA_API_KEY` en `HYPHA_URL`, met `-e` meegegeven, hebben voorrang op het bestand.

## Wat er in een container verandert

- Updates komen met het image (`docker pull` van een nieuwe versie), nooit van de agent zelf.
- Acties op afstand op de services van de host zijn niet beschikbaar: het image heeft geen `systemctl`.
- Privé synthetische tests, SNMP, inventaris en integraties werken zoals op een host; hun instellingen worden gekoppeld in `/etc/hypha/conf.d/`.

## OpenTelemetry- en StatsD-relay

Met `--network host` bereiken de applicaties van de host de OTLP-relay van de agent op `127.0.0.1:4318` en StatsD op `127.0.0.1:8125/udp`. Schakel `otlp.enabled: true` in de gekoppelde configuratie in. Zie [Traces](/nl/docs/traces/).
