---
id: configuration
path: /sv/docs/configuration/
title: Referens för agentens konfiguration
nav: Agentkonfiguration
section: Installera agenten
order: 14
updated: 2026-12-04
description: "Alla nycklar i hypha.yaml och conf.d: nyckel, server, taggar, loggar, processer, nätverk, kontroller, integrationer, SNMP, åtgärder, uppdateringar."
lead: En huvudfil, tillägg i conf.d och ett kommando som kontrollerar allt före en omstart.
---
## Var konfigurationen finns

| System | Huvudfil | Tillägg |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` i containern | monterad `/etc/hypha/conf.d/` |

Läsregler:

- Filerna `conf.d/*.yaml` läses efter huvudfilen, i alfabetisk ordning, och slås ihop nyckel för nyckel: ett objekt slås ihop, en lista ersätter listan, en saknad nyckel behåller sitt värde.
- Variablerna `HYPHA_API_KEY` och `HYPHA_URL` har företräde framför filerna.
- En oläsbar eller ogiltig fil stoppar agenten: aldrig en halvläst konfiguration. En okänd nyckel ger bara en varning.

Före varje omstart:

```bash
sudo hypha-agent check-config
```

Kommandot visar den hopslagna konfigurationen, med maskerade hemligheter, och anger källfilen för varje fel.

## Allmänna nycklar

| Nyckel | Standard | Syfte |
|---|---|---|
| `api_key` | (krävs) | inmatningsnyckel, `hph_` följt av 40 tecken |
| `url` | `https://hypha.s33d.fr` | inmatningsserver; din egen adress vid egen drift |
| `hostname` | systemets namn | värdnamn i HYPHA |
| `language` | `fr` | Språk för lokal logg, `hypha-agent status` och andra kommandon: en av de 22 gränssnittskoderna (`en`, `de`, `ja`…); `HYPHA_LANG` åsidosätter den. Texter som skickas till HYPHA följer varje användares språk |
| `tags` | `{}` | taggar som läggs till på allt agenten skickar; nycklar `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervall för mätvärden och kontroller (minst 1 s) |
| `tls_skip_verify` | `false` | stäng bara av certifikatkontrollen för en egendriftad server med ett internt certifikat |
| `proxy` | (tom) | HTTP-proxy; tom = variablerna `HTTPS_PROXY` och `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | buffert på disk för misslyckade sändningar; de äldsta försvinner när gränsen överskrids |

## Loggar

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

En JSON-rad avkodas: `message` eller `msg` blir meddelandet, `level` eller `severity` blir statusen, resten hamnar i attribut. Ett meddelande kapas vid 32 KiB. För att minska volymen på serversidan, se även [exkluderingsfiltren](/sv/docs/logs/#exclusion-filters-and-sampling).

## Processer, nätverk, containrar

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

## Kontroller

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

HTTP- och TCP-kontroller utgår från värden: de ser interna adresser. För schemalagda tester med historik och villkor, se [syntetiska tester](/sv/docs/synthetics/).

## Integrationer

Varje integration slår på sig själv när dess programvara upptäcks (`enabled: auto`), eller tvingas på (`true`) eller stängs av (`false`). Dess tillstånd visas i **Inställningar › Agenter**: ok, saknas, avstängd eller det fel som uppstod. Var och en beskrivs på sidorna [Integrationer](/sv/docs/integrations/), [Databaser](/sv/docs/databases/), [SNMP](/sv/docs/snmp/), [Moln](/sv/docs/cloud/), [Virtualisering](/sv/docs/virtualization/), [Kubernetes](/sv/docs/kubernetes/), [AI och GPU](/sv/docs/ai-and-gpu/) och [Generisk insamling](/sv/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: listor, som också läggs ihop över filerna i `conf.d`).

### Flera instanser

För att läsa av flera mål för en integration (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) anger du en lista `instances`. Varje post har ett `name` (små bokstäver, siffror, `-` och `_`), utgår från integrationens standardvärden och läggs ihop över filerna i `conf.d`. Dess data bär taggen `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Applikationsmätvärden och spårningar

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Att lyssna utanför loopback ger en varning: det öppnar porten mot nätverket.

Mottagning av syslog (`syslog:`, avstängd som standard) beskrivs i [Generisk insamling](/sv/docs/generic-collection/#syslog-reception).

## Kontrollkanal, uppdateringar, åtgärder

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

Åtgärder är avstängda som standard. Agentens egen tjänst rörs aldrig, oavsett listan. Ett namngivet skript måste ha en absolut sökväg, ägas av root och varken vara skrivbart för gruppen eller för andra; det körs utan argument och dess utdata är begränsad till 64 KiB. Se [Förklara och åtgärda](/sv/docs/explain-and-repair/) och [Serverpark och uppdateringar](/sv/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versioner, profiler och SNMPv3-inställningar finns på sidan [SNMP](/sv/docs/snmp/). SNMP-hemligheter stannar i agentens konfiguration: de går aldrig till servern.
