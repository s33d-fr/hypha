---
id: configuration
path: /sk/docs/configuration/
title: Referencia konfigurácie agenta
nav: Konfigurácia agenta
section: Inštalácia agenta
order: 14
updated: 2026-12-04
description: "Všetky kľúče hypha.yaml a conf.d: kľúč, server, štítky, záznamy, procesy, sieť, kontroly, integrácie, SNMP, akcie, aktualizácie."
lead: Jeden hlavný súbor, doplnky v conf.d a príkaz, ktorý pred reštartom skontroluje všetko.
---
## Kde konfigurácia leží

| Systém | Hlavný súbor | Doplnky |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` v kontajneri | pripojený `/etc/hypha/conf.d/` |

Pravidlá čítania:

- Súbory `conf.d/*.yaml` sa čítajú po hlavnom súbore v abecednom poradí a zlučujú sa kľúč po kľúči: objekt sa zlúči, zoznam nahradí zoznam, chýbajúci kľúč si ponechá svoju hodnotu.
- Premenné `HYPHA_API_KEY` a `HYPHA_URL` majú prednosť pred súbormi.
- Nečitateľný alebo neplatný súbor agenta zastaví: nikdy nedôjde k napoly prečítanej konfigurácii. Neznámy kľúč je iba upozornenie.

Pred každým reštartom:

```bash
sudo hypha-agent check-config
```

Príkaz zobrazí zlúčenú konfiguráciu s maskovanými tajnými údajmi a pri každej chybe uvedie zdrojový súbor.

## Všeobecné kľúče

| Kľúč | Predvolená hodnota | Účel |
|---|---|---|
| `api_key` | (povinný) | kľúč na príjem údajov, `hph_` nasledované 40 znakmi |
| `url` | `https://hypha.s33d.fr` | server na príjem; pri vlastnom hostovaní vaša adresa |
| `hostname` | názov systému | názov hostiteľa v HYPHA |
| `language` | `fr` | Jazyk miestneho denníka, `hypha-agent status` a ostatných príkazov: jeden z 22 kódov rozhrania (`en`, `de`, `ja`…); `HYPHA_LANG` ho prepisuje. Texty odosielané do HYPHA sa riadia jazykom každého používateľa |
| `tags` | `{}` | štítky pridané ku všetkému, čo agent odošle; kľúče `a-z 0-9 _ . - /` |
| `interval` | `15s` | interval metrík a kontrol (minimálne 1 s) |
| `tls_skip_verify` | `false` | kontrolu certifikátov vypnite len pri vlastnom serveri s interným certifikátom |
| `proxy` | (prázdne) | proxy HTTP; prázdne = premenné `HTTPS_PROXY` a `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | disková vyrovnávacia pamäť pre neúspešné odoslania; najstaršie sa nad limit zahodia |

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

Riadok JSON sa dekóduje: `message` alebo `msg` sa stane správou, `level` alebo `severity` stavom, zvyšok prejde do atribútov. Správa sa skracuje na 32 KiB. Na zníženie objemu na strane servera pozrite aj [vylučovacie filtre](/sk/docs/logs/#exclusion-filters-and-sampling).

## Procesy, sieť, kontajnery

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

Kontroly HTTP a TCP vychádzajú z hostiteľa: vidia interné adresy. Na plánované testy s históriou a aserciami pozrite [syntetické testy](/sk/docs/synthetics/).

## Integrácie

Každá integrácia sa zapne sama, keď je zistený jej softvér (`enabled: auto`), alebo je vynútená (`true`) či vypnutá (`false`). Jej stav sa zobrazuje v **Nastavenia › Agenti**: ok, neprítomná, vypnutá, alebo zistená chyba. Každá je opísaná na stránkach [Integrácie](/sk/docs/integrations/), [Databázy](/sk/docs/databases/), [SNMP](/sk/docs/snmp/), [Cloudy](/sk/docs/cloud/), [Virtualizácia](/sk/docs/virtualization/), [Kubernetes](/sk/docs/kubernetes/), [AI a GPU](/sk/docs/ai-and-gpu/) a [Všeobecný zber](/sk/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: zoznamy, ktoré sa navyše sčítavajú naprieč súbormi `conf.d`).

### Niekoľko inštancií

Ak chcete čítať niekoľko cieľov jednej integrácie (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), uveďte zoznam `instances`. Každá položka má `name` (malé písmená, číslice, `-` a `_`), vychádza z predvolených hodnôt integrácie a sčítava sa naprieč súbormi `conf.d`. Jej údaje nesú štítok `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metriky aplikácií a trasy

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Počúvanie mimo loopback vyvolá upozornenie: otvára port do siete.

Príjem syslogu (`syslog:`, predvolene vypnutý) je opísaný v časti [Všeobecný zber](/sk/docs/generic-collection/#syslog-reception).

## Riadiaci kanál, aktualizácie, akcie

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

Akcie sú predvolene vypnuté. Vlastnej služby agenta sa nikdy nedotknú, nech zoznam hovorí čokoľvek. Pomenovaný skript musí mať absolútnu cestu, patriť používateľovi root a nesmie byť zapisovateľný ani skupinou, ani ostatnými; spúšťa sa bez argumentov a jeho výstup je obmedzený na 64 KiB. Pozrite [Vysvetlenie a oprava](/sk/docs/explain-and-repair/) a [Flotila a aktualizácie](/sk/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Verzie, profily a nastavenia SNMPv3 sú na stránke [SNMP](/sk/docs/snmp/). Tajné údaje SNMP zostávajú v konfigurácii agenta: nikdy sa neodosielajú na server.
