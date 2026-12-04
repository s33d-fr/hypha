---
id: agent-docker
path: /sv/docs/agent-docker/
title: Kör agenten i en Docker-container
nav: Docker
section: Installera agenten
order: 12
updated: 2026-11-19
description: Kör hypha-agent i en Docker-container som övervakar värden och dess containrar; volymer, behörigheter och loggfiler.
lead: Agentavbilden övervakar värden som den körs på, dess processer, dess nätverk och dess containrar.
---
## Köra

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Fliken **Docker** under **Inställningar › Installera agenten** ger kommandot med den aktuella publicerade versionen.

| Alternativ | Varför |
|---|---|
| `--network host`, `--pid host` | se värdens nätverk och processer, inte containerns |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | koppla varje anslutning till sin process |
| `/proc`, `/sys`, `/` skrivskyddade | system- och diskmätvärden för värden |
| `docker.sock` skrivskyddad | lista över och mätvärden för containrarna |
| volymen `hypha-agent` | agentens identitet och sändningsbuffert, bevarade över omstarter |

## Följa loggfiler

Avbilden läser inte värdens systemd-journal: installera i stället agenten på värden ([Linux](/sv/docs/agent-linux/)). För att följa filer monterar du dem och monterar sedan en konfiguration som deklarerar dem:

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

`HYPHA_API_KEY` och `HYPHA_URL` som skickas med `-e` har företräde framför filen.

## Vad som ändras i en container

- Uppdateringar kommer med avbilden (`docker pull` av en ny version), aldrig från agenten själv.
- Fjärråtgärder på värdens tjänster är inte tillgängliga: avbilden har ingen `systemctl`.
- Privata syntetiska tester, SNMP, inventering och integrationer fungerar som på en värd; deras inställningar monteras i `/etc/hypha/conf.d/`.

## Relä för OpenTelemetry och StatsD

Med `--network host` når värdens applikationer agentens OTLP-relä på `127.0.0.1:4318` och StatsD på `127.0.0.1:8125/udp`. Aktivera `otlp.enabled: true` i den monterade konfigurationen. Se [Spårningar](/sv/docs/traces/).
