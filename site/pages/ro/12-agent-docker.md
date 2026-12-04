---
id: agent-docker
path: /ro/docs/agent-docker/
title: Rularea agentului într-un container Docker
nav: Docker
section: Instalarea agentului
order: 12
updated: 2026-11-19
description: Rulează hypha-agent într-un container Docker care supraveghează gazda și containerele ei; volume, privilegii și fișiere de jurnal.
lead: Imaginea agentului supraveghează gazda pe care rulează, procesele, rețeaua și containerele ei.
---
## Rulare

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Fila **Docker** din **Setări › Instalează agentul** îți dă comanda cu versiunea publicată în prezent.

| Opțiune | De ce |
|---|---|
| `--network host`, `--pid host` | vede rețeaua și procesele gazdei, nu pe cele ale containerului |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | leagă fiecare conexiune de procesul ei |
| `/proc`, `/sys`, `/` doar în citire | metrici de sistem și de disc ale gazdei |
| `docker.sock` doar în citire | lista și metricile containerelor |
| volumul `hypha-agent` | identitatea agentului și tamponul de trimitere, păstrate între reporniri |

## Urmărirea fișierelor de jurnal

Imaginea nu citește jurnalul systemd al gazdei: pentru asta, instalează agentul pe gazdă ([Linux](/ro/docs/agent-linux/)). Ca să urmărești fișiere, montează-le, apoi montează o configurație care le declară:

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

`HYPHA_API_KEY` și `HYPHA_URL` transmise cu `-e` au prioritate față de fișier.

## Ce se schimbă într-un container

- Actualizările vin odată cu imaginea (`docker pull` pentru o versiune nouă), niciodată de la agentul însuși.
- Acțiunile la distanță asupra serviciilor gazdei nu sunt disponibile: imaginea nu are `systemctl`.
- Testele sintetice private, SNMP, inventarul și integrările funcționează ca pe o gazdă; setările lor se montează în `/etc/hypha/conf.d/`.

## Releu OpenTelemetry și StatsD

Cu `--network host`, aplicațiile gazdei ajung la releul OTLP al agentului pe `127.0.0.1:4318` și la StatsD pe `127.0.0.1:8125/udp`. Activează `otlp.enabled: true` în configurația montată. Vezi [Urme](/ro/docs/traces/).
