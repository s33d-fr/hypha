---
id: agent-docker
path: /hr/docs/agent-docker/
title: Pokretanje agenta u Docker spremniku
nav: Docker
section: Instalacija agenta
order: 12
updated: 2026-11-19
description: Pokrenite hypha-agent u Docker spremniku koji nadzire host i njegove spremnike; volumeni, ovlasti i datoteke dnevnika.
lead: Slika agenta nadzire host na kojem radi, njegove procese, mrežu i spremnike.
---
## Pokretanje

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Kartica **Docker** na stranici **Postavke › Instalirajte agenta** daje naredbu s trenutačno objavljenom verzijom.

| Opcija | Zašto |
|---|---|
| `--network host`, `--pid host` | vide mrežu i procese hosta, a ne spremnika |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | povezuju svaku vezu s njezinim procesom |
| `/proc`, `/sys`, `/` samo za čitanje | metrike sustava i diskova hosta |
| `docker.sock` samo za čitanje | popis i metrike spremnika |
| volumen `hypha-agent` | identitet agenta i međuspremnik slanja, sačuvani pri restartima |

## Praćenje datoteka dnevnika

Slika ne čita systemd dnevnik hosta: za to instalirajte agenta na host ([Linux](/hr/docs/agent-linux/)). Za praćenje datoteka montirajte ih, zatim montirajte konfiguraciju koja ih navodi:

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

`HYPHA_API_KEY` i `HYPHA_URL` proslijeđeni s `-e` imaju prednost pred datotekom.

## Što se mijenja u spremniku

- Ažuriranja dolaze sa slikom (`docker pull` nove verzije), nikad od samog agenta.
- Udaljene radnje na servisima hosta nisu dostupne: slika nema `systemctl`.
- Privatni sintetički testovi, SNMP, popis i integracije rade kao na hostu; njihove se postavke montiraju u `/etc/hypha/conf.d/`.

## OpenTelemetry i StatsD relej

S `--network host` aplikacije hosta dosežu OTLP relej agenta na `127.0.0.1:4318` i StatsD na `127.0.0.1:8125/udp`. U montiranoj konfiguraciji uključite `otlp.enabled: true`. Pogledajte [Tragovi](/hr/docs/traces/).
