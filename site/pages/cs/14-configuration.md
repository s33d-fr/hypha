---
id: configuration
path: /cs/docs/configuration/
title: Reference konfigurace agenta
nav: Konfigurace agenta
section: Instalace agenta
order: 14
updated: 2026-12-04
description: "Všechny klíče hypha.yaml a conf.d: klíč, server, štítky, záznamy, procesy, síť, kontroly, integrace, SNMP, akce, aktualizace."
lead: Jeden hlavní soubor, doplňky v conf.d a příkaz, který před restartem zkontroluje vše.
---
## Kde konfigurace leží

| Systém | Hlavní soubor | Doplňky |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` v kontejneru | připojený `/etc/hypha/conf.d/` |

Pravidla čtení:

- Soubory `conf.d/*.yaml` se čtou po hlavním souboru v abecedním pořadí a slučují se klíč po klíči: objekt se sloučí, seznam nahradí seznam, chybějící klíč si ponechá svou hodnotu.
- Proměnné `HYPHA_API_KEY` a `HYPHA_URL` mají přednost před soubory.
- Nečitelný nebo neplatný soubor agenta zastaví: nikdy nedojde k napůl přečtené konfiguraci. Neznámý klíč je pouze upozornění.

Před každým restartem:

```bash
sudo hypha-agent check-config
```

Příkaz zobrazí sloučenou konfiguraci s maskovanými tajnými údaji a u každé chyby uvede zdrojový soubor.

## Obecné klíče

| Klíč | Výchozí hodnota | Účel |
|---|---|---|
| `api_key` | (povinný) | klíč pro příjem dat, `hph_` následované 40 znaky |
| `url` | `https://hypha.s33d.fr` | server pro příjem; při vlastním hostování vaše adresa |
| `hostname` | název systému | název hostitele v HYPHA |
| `language` | `fr` | Jazyk místního protokolu, příkazu `hypha-agent status` a dalších příkazů: jeden z 22 kódů rozhraní (`en`, `de`, `ja`…); přepíše jej `HYPHA_LANG`. Texty odesílané do HYPHA se řídí jazykem každého uživatele |
| `tags` | `{}` | štítky přidané ke všemu, co agent odešle; klíče `a-z 0-9 _ . - /` |
| `interval` | `15s` | interval metrik a kontrol (minimálně 1 s) |
| `tls_skip_verify` | `false` | kontrolu certifikátů vypněte jen u vlastního serveru s interním certifikátem |
| `proxy` | (prázdné) | proxy HTTP; prázdné = proměnné `HTTPS_PROXY` a `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | disková vyrovnávací paměť pro neúspěšná odeslání; nejstarší se nad limit zahodí |

## Záznamy

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Řádek JSON se dekóduje: `message` nebo `msg` se stane zprávou, `level` nebo `severity` stavem, zbytek přejde do atributů. Zpráva se zkracuje na 32 KiB. Pro snížení objemu na straně serveru viz také [vylučovací filtry](/cs/docs/logs/#exclusion-filters-and-sampling).

## Procesy, síť, kontejnery

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Kontroly

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

Kontroly HTTP a TCP vycházejí z hostitele: vidí interní adresy. Pro plánované testy s historií a asercemi viz [syntetické testy](/cs/docs/synthetics/).

## Integrace

Každá integrace se zapne sama, když je zjištěn její software (`enabled: auto`), nebo je vynucena (`true`) či vypnuta (`false`). Její stav se zobrazuje v **Nastavení › Agenti**: ok, nepřítomná, vypnutá, nebo zjištěná chyba. Každá je popsána na stránkách [Integrace](/cs/docs/integrations/), [Databáze](/cs/docs/databases/), [SNMP](/cs/docs/snmp/), [Cloudy](/cs/docs/cloud/), [Virtualizace](/cs/docs/virtualization/), [Kubernetes](/cs/docs/kubernetes/), [AI a GPU](/cs/docs/ai-and-gpu/) a [Obecný sběr](/cs/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: seznamy, které se navíc sčítají napříč soubory `conf.d`).

### Několik instancí

Chcete-li číst několik cílů jedné integrace (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), uveďte seznam `instances`. Každá položka má `name` (malá písmena, číslice, `-` a `_`), vychází z výchozích hodnot integrace a sčítá se napříč soubory `conf.d`. Její data nesou štítek `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metriky aplikací a trasy

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Naslouchání mimo loopback vyvolá upozornění: otevírá port do sítě.

Příjem syslogu (`syslog:`, ve výchozím stavu vypnutý) je popsán v části [Obecný sběr](/cs/docs/generic-collection/#syslog-reception).

## Řídicí kanál, aktualizace, akce

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Akce jsou ve výchozím stavu vypnuté. Vlastní služby agenta se nikdy nedotknou, ať seznam říká cokoli. Pojmenovaný skript musí mít absolutní cestu, patřit uživateli root a nesmí být zapisovatelný ani skupinou, ani ostatními; spouští se bez argumentů a jeho výstup je omezen na 64 KiB. Viz [Vysvětlení a oprava](/cs/docs/explain-and-repair/) a [Flotila a aktualizace](/cs/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Verze, profily a nastavení SNMPv3 jsou na stránce [SNMP](/cs/docs/snmp/). Tajné údaje SNMP zůstávají v konfiguraci agenta: nikdy se neodesílají na server.
