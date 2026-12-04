---
id: agent-docker
path: /hu/docs/agent-docker/
title: Az ügynök futtatása Docker-konténerben
nav: Docker
section: Az ügynök telepítése
order: 12
updated: 2026-11-19
description: Futtasd a hypha-agent programot Docker-konténerben, amely a gazdagépet és a konténereit figyeli; kötetek, jogosultságok és naplófájlok.
lead: Az ügynök képfájlja azt a gazdagépet figyeli, amelyen fut, annak folyamatait, hálózatát és konténereit.
---
## Futtatás

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

A **Beállítások › Ügynök telepítése** oldal **Docker** lapja az éppen közzétett verzióval adja meg a parancsot.

| Kapcsoló | Miért |
|---|---|
| `--network host`, `--pid host` | a gazdagép hálózatát és folyamatait látja, nem a konténerét |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | minden kapcsolatot a folyamatához rendel |
| `/proc`, `/sys`, `/` csak olvasható | a gazdagép rendszer- és lemezmetrikái |
| `docker.sock` csak olvasható | konténerlista és konténermetrikák |
| `hypha-agent` kötet | az ügynök azonosítója és a küldési puffer, újraindítások között megőrizve |

## Naplófájlok követése

A képfájl nem olvassa a gazdagép systemd-naplóját: ahhoz telepítsd az ügynököt a gazdagépre ([Linux](/hu/docs/agent-linux/)). Fájlok követéséhez csatold őket, majd csatolj egy konfigurációt, amely deklarálja őket:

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

A `-e` kapcsolóval átadott `HYPHA_API_KEY` és `HYPHA_URL` elsőbbséget élvez a fájllal szemben.

## Mi változik konténerben

- A frissítések a képfájllal érkeznek (új verzió `docker pull` parancsa), soha nem magától az ügynöktől.
- A gazdagép szolgáltatásain végzett távoli műveletek nem érhetők el: a képfájlban nincs `systemctl`.
- A privát szintetikus tesztek, az SNMP, a leltár és az integrációk úgy működnek, mint egy gazdagépen; a beállításaikat az `/etc/hypha/conf.d/` mappába csatolod.

## OpenTelemetry- és StatsD-továbbító

A `--network host` kapcsolóval a gazdagép alkalmazásai elérik az ügynök OTLP-továbbítóját a `127.0.0.1:4318` címen és a StatsD-t a `127.0.0.1:8125/udp` címen. Kapcsold be az `otlp.enabled: true` beállítást a csatolt konfigurációban. Lásd a [Nyomkövetések](/hu/docs/traces/) oldalt.
