---
id: agent-docker
path: /pt/docs/agent-docker/
title: Executar o agente num contentor Docker
nav: Docker
section: Instalar o agente
order: 12
updated: 2026-11-19
description: Executar o hypha-agent num contentor Docker que vigia o anfitrião e os seus contentores; volumes, privilégios e ficheiros de registo.
lead: A imagem do agente vigia o anfitrião que a executa, os seus processos, a sua rede e os seus contentores.
---
## Executar

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

O separador **Docker** de **Definições › Instalar o agente** fornece o comando com a versão publicada atual.

| Opção | Porquê |
|---|---|
| `--network host`, `--pid host` | ver a rede e os processos do anfitrião, não os do contentor |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | associar cada ligação ao seu processo |
| `/proc`, `/sys`, `/` só de leitura | métricas do sistema e dos discos do anfitrião |
| `docker.sock` só de leitura | lista e métricas dos contentores |
| volume `hypha-agent` | identidade do agente e buffer de envio, conservados entre reinícios |

## Seguir ficheiros de registo

A imagem não lê o diário systemd do anfitrião: para isso, instale o agente no anfitrião ([Linux](/pt/docs/agent-linux/)). Para seguir ficheiros, monte-os e monte depois uma configuração que os declare:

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

`HYPHA_API_KEY` e `HYPHA_URL` passados com `-e` prevalecem sobre o ficheiro.

## O que muda num contentor

- As atualizações vêm com a imagem (`docker pull` de uma nova versão), nunca do próprio agente.
- As ações remotas sobre os serviços do anfitrião não estão disponíveis: a imagem não tem `systemctl`.
- Os testes sintéticos privados, o SNMP, o inventário e as integrações funcionam como num anfitrião; as suas definições são montadas em `/etc/hypha/conf.d/`.

## Relé OpenTelemetry e StatsD

Com `--network host`, as aplicações do anfitrião alcançam o relé OTLP do agente em `127.0.0.1:4318` e o StatsD em `127.0.0.1:8125/udp`. Ative `otlp.enabled: true` na configuração montada. Consulte [Rastreios](/pt/docs/traces/).
