---
id: agent-docker
path: /sk/docs/agent-docker/
title: Spustenie agenta v kontajneri Docker
nav: Docker
section: Inštalácia agenta
order: 12
updated: 2026-11-19
description: "Spustite hypha-agent v kontajneri Docker, ktorý sleduje hostiteľa a jeho kontajnery; zväzky, oprávnenia a súbory záznamov."
lead: Obraz agenta sleduje hostiteľa, na ktorom beží, jeho procesy, sieť a kontajnery.
---
## Spustenie

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Karta **Docker** na stránke **Nastavenia › Nainštalovať agenta** uvádza príkaz s aktuálnou zverejnenou verziou.

| Voľba | Prečo |
|---|---|
| `--network host`, `--pid host` | vidieť sieť a procesy hostiteľa, nie kontajnera |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | priradiť každé spojenie k jeho procesu |
| `/proc`, `/sys`, `/` len na čítanie | systémové a diskové metriky hostiteľa |
| `docker.sock` len na čítanie | zoznam a metriky kontajnerov |
| zväzok `hypha-agent` | identita agenta a vyrovnávacia pamäť odosielania, zachované medzi reštartmi |

## Sledovanie súborov záznamov

Obraz nečíta žurnál systemd hostiteľa: na to nainštalujte agenta priamo na hostiteľa ([Linux](/sk/docs/agent-linux/)). Ak chcete sledovať súbory, pripojte ich a potom pripojte konfiguráciu, ktorá ich deklaruje:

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

`HYPHA_API_KEY` a `HYPHA_URL` odovzdané cez `-e` majú prednosť pred súborom.

## Čo sa v kontajneri mení

- Aktualizácie prichádzajú s obrazom (`docker pull` novej verzie), nikdy od samotného agenta.
- Vzdialené akcie na službách hostiteľa nie sú dostupné: obraz neobsahuje `systemctl`.
- Súkromné syntetické testy, SNMP, inventár a integrácie fungujú ako na hostiteľovi; ich nastavenia sa pripájajú do `/etc/hypha/conf.d/`.

## Relay OpenTelemetry a StatsD

S `--network host` dosiahnu aplikácie hostiteľa na relay OTLP agenta na `127.0.0.1:4318` a na StatsD na `127.0.0.1:8125/udp`. V pripojenej konfigurácii zapnite `otlp.enabled: true`. Pozrite [Trasy](/sk/docs/traces/).
