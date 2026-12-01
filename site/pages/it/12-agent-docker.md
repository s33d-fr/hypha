---
id: agent-docker
path: /it/docs/agent-docker/
title: Eseguire l’agente in un container Docker
nav: Docker
section: Installare l’agente
order: 12
updated: 2026-11-19
description: Esegui hypha-agent in un container Docker che sorveglia l’host e i suoi container; volumi, privilegi e file di log.
lead: L’immagine dell’agente sorveglia l’host che la esegue, i suoi processi, la sua rete e i suoi container.
---
## Eseguire

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

La scheda **Docker** di **Impostazioni › Installa l’agente** fornisce il comando con la versione pubblicata corrente.

| Opzione | Perché |
|---|---|
| `--network host`, `--pid host` | vedere la rete e i processi dell’host, non quelli del container |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | collegare ogni connessione al suo processo |
| `/proc`, `/sys`, `/` in sola lettura | metriche di sistema e dei dischi dell’host |
| `docker.sock` in sola lettura | elenco e metriche dei container |
| volume `hypha-agent` | identità dell’agente e buffer di invio, conservati tra i riavvii |

## Seguire i file di log

L’immagine non legge il journal systemd dell’host: per quello, installa l’agente sull’host ([Linux](/it/docs/agent-linux/)). Per seguire dei file, montali, poi monta una configurazione che li dichiari:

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

`HYPHA_API_KEY` e `HYPHA_URL` passati con `-e` hanno la precedenza sul file.

## Cosa cambia in un container

- Gli aggiornamenti arrivano con l’immagine (`docker pull` di una nuova versione), mai dall’agente stesso.
- Le azioni remote sui servizi dell’host non sono disponibili: l’immagine non ha `systemctl`.
- I test sintetici privati, SNMP, inventario e integrazioni funzionano come su un host; le loro impostazioni si montano in `/etc/hypha/conf.d/`.

## Relay OpenTelemetry e StatsD

Con `--network host`, le applicazioni dell’host raggiungono il relay OTLP dell’agente su `127.0.0.1:4318` e StatsD su `127.0.0.1:8125/udp`. Abilita `otlp.enabled: true` nella configurazione montata. Vedi [Tracce](/it/docs/traces/).
