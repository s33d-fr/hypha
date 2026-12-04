---
id: agent-docker
path: /cs/docs/agent-docker/
title: Spuštění agenta v kontejneru Docker
nav: Docker
section: Instalace agenta
order: 12
updated: 2026-11-19
description: "Spusťte hypha-agent v kontejneru Docker, který sleduje hostitele a jeho kontejnery; svazky, oprávnění a soubory záznamů."
lead: Obraz agenta sleduje hostitele, na němž běží, jeho procesy, síť a kontejnery.
---
## Spuštění

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Karta **Docker** na stránce **Nastavení › Nainstalovat agenta** uvádí příkaz s aktuální zveřejněnou verzí.

| Volba | Proč |
|---|---|
| `--network host`, `--pid host` | vidět síť a procesy hostitele, nikoli kontejneru |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | přiřadit každé spojení k jeho procesu |
| `/proc`, `/sys`, `/` jen ke čtení | systémové a diskové metriky hostitele |
| `docker.sock` jen ke čtení | seznam a metriky kontejnerů |
| svazek `hypha-agent` | identita agenta a vyrovnávací paměť odesílání, zachované mezi restarty |

## Sledování souborů záznamů

Obraz nečte žurnál systemd hostitele: k tomu nainstalujte agenta přímo na hostitele ([Linux](/cs/docs/agent-linux/)). Chcete-li sledovat soubory, připojte je a poté připojte konfiguraci, která je deklaruje:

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

`HYPHA_API_KEY` a `HYPHA_URL` předané přes `-e` mají přednost před souborem.

## Co se v kontejneru mění

- Aktualizace přicházejí s obrazem (`docker pull` nové verze), nikdy od samotného agenta.
- Vzdálené akce na službách hostitele nejsou dostupné: obraz neobsahuje `systemctl`.
- Soukromé syntetické testy, SNMP, inventář a integrace fungují jako na hostiteli; jejich nastavení se připojují do `/etc/hypha/conf.d/`.

## Relay OpenTelemetry a StatsD

S `--network host` dosáhnou aplikace hostitele na relay OTLP agenta na `127.0.0.1:4318` a na StatsD na `127.0.0.1:8125/udp`. V připojené konfiguraci zapněte `otlp.enabled: true`. Viz [Trasy](/cs/docs/traces/).
