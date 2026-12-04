---
id: agent-docker
path: /nb/docs/agent-docker/
title: Kjør agenten i en Docker-container
nav: Docker
section: Installer agenten
order: 12
updated: 2026-11-19
description: Kjør hypha-agent i en Docker-container som overvåker verten og containerne på den; volumer, rettigheter og loggfiler.
lead: Agentavbildningen overvåker verten den kjører på, prosessene, nettverket og containerne til verten.
---
## Kjør

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Fanen **Docker** under **Innstillinger › Installer agenten** gir kommandoen med den gjeldende publiserte versjonen.

| Alternativ | Hvorfor |
|---|---|
| `--network host`, `--pid host` | se vertens nettverk og prosesser, ikke containerens |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | knytte hver tilkobling til prosessen sin |
| `/proc`, `/sys`, `/` skrivebeskyttet | metrikker for vertens system og disker |
| `docker.sock` skrivebeskyttet | containerliste og containermetrikker |
| volumet `hypha-agent` | agentens identitet og sendebuffer, bevart mellom omstarter |

## Følg loggfiler

Avbildningen leser ikke vertens systemd-journal: for det må du installere agenten på verten ([Linux](/nb/docs/agent-linux/)). For å følge filer må du montere dem, og deretter montere en konfigurasjon som deklarerer dem:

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

`HYPHA_API_KEY` og `HYPHA_URL` som sendes med `-e`, har forrang over filen.

## Hva som endres i en container

- Oppdateringer kommer med avbildningen (`docker pull` av en ny versjon), aldri fra agenten selv.
- Eksterne handlinger på vertens tjenester er ikke tilgjengelige: avbildningen har ingen `systemctl`.
- Private syntetiske tester, SNMP, inventar og integrasjoner fungerer som på en vert; innstillingene deres monteres i `/etc/hypha/conf.d/`.

## OpenTelemetry- og StatsD-relé

Med `--network host` når vertens applikasjoner agentens OTLP-relé på `127.0.0.1:4318` og StatsD på `127.0.0.1:8125/udp`. Aktiver `otlp.enabled: true` i den monterte konfigurasjonen. Se [Sporinger](/nb/docs/traces/).
