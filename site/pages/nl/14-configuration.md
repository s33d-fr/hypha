---
id: configuration
path: /nl/docs/configuration/
title: Referentie van de agentconfiguratie
nav: Agentconfiguratie
section: De agent installeren
order: 14
updated: 2026-12-04
description: "Alle sleutels van hypha.yaml en conf.d: sleutel, server, tags, logboeken, processen, netwerk, controles, integraties, SNMP, acties, updates."
lead: Eén hoofdbestand, aanvullingen in conf.d en een opdracht die alles controleert vóór een herstart.
---
## Waar de configuratie staat

| Systeem | Hoofdbestand | Aanvullingen |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` in de container | gekoppelde `/etc/hypha/conf.d/` |

Leesregels:

- De bestanden `conf.d/*.yaml` worden na het hoofdbestand gelezen, in alfabetische volgorde, en sleutel voor sleutel samengevoegd: een object wordt samengevoegd, een lijst vervangt de lijst, een ontbrekende sleutel behoudt zijn waarde.
- De variabelen `HYPHA_API_KEY` en `HYPHA_URL` hebben voorrang op de bestanden.
- Een onleesbaar of ongeldig bestand stopt de agent: nooit een half gelezen configuratie. Een onbekende sleutel is slechts een waarschuwing.

Vóór elke herstart:

```bash
sudo hypha-agent check-config
```

De opdracht toont de samengevoegde configuratie, met gemaskeerde geheimen, en noemt het bronbestand van elke fout.

## Algemene sleutels

| Sleutel | Standaard | Doel |
|---|---|---|
| `api_key` | (vereist) | ingestiesleutel, `hph_` gevolgd door 40 tekens |
| `url` | `https://hypha.s33d.fr` | invoerserver; je eigen adres bij zelf hosten |
| `hostname` | systeemnaam | hostnaam in HYPHA |
| `language` | `fr` | Taal van het lokale logboek, `hypha-agent status` en de andere commando's: een van de 22 interfacecodes (`en`, `de`, `ja`…); `HYPHA_LANG` overschrijft dit. Teksten verzonden naar HYPHA volgen de taal van elke gebruiker |
| `tags` | `{}` | tags die worden toegevoegd aan alles wat de agent verstuurt; sleutels `a-z 0-9 _ . - /` |
| `interval` | `15s` | interval van metrieken en controles (minimaal 1 s) |
| `tls_skip_verify` | `false` | schakel de certificaatcontrole alleen uit voor een zelf gehoste server met een intern certificaat |
| `proxy` | (leeg) | HTTP-proxy; leeg = variabelen `HTTPS_PROXY` en `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | buffer op schijf voor mislukte verzendingen; de oudste gaan weg boven de limiet |

## Logboeken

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

Een JSON-regel wordt gedecodeerd: `message` of `msg` wordt het bericht, `level` of `severity` de status, de rest komt in attributen. Een bericht wordt bij 32 KiB afgekapt. Om het volume aan de serverkant te verkleinen, zie ook de [uitsluitingsfilters](/nl/docs/logs/#exclusion-filters-and-sampling).

## Processen, netwerk, containers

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

## Controles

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

HTTP- en TCP-controles vertrekken vanaf de host: ze zien interne adressen. Voor geplande tests met geschiedenis en assertions, zie [synthetische tests](/nl/docs/synthetics/).

## Integraties

Elke integratie schakelt zichzelf in wanneer haar software wordt gedetecteerd (`enabled: auto`), of wordt geforceerd (`true`) of uitgeschakeld (`false`). Haar status staat in **Instellingen › Agents**: ok, afwezig, uitgeschakeld of de opgetreden fout. Elk daarvan wordt beschreven op de pagina’s [Integraties](/nl/docs/integrations/), [Databases](/nl/docs/databases/), [SNMP](/nl/docs/snmp/), [Clouds](/nl/docs/cloud/), [Virtualisatie](/nl/docs/virtualization/), [Kubernetes](/nl/docs/kubernetes/), [AI en GPU](/nl/docs/ai-and-gpu/) en [Generieke verzameling](/nl/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: lijsten, die ook over de bestanden van `conf.d` heen worden opgeteld).

### Meerdere instanties

Om meerdere doelen van één integratie uit te lezen (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) geef je een lijst `instances` op. Elk item heeft een `name` (kleine letters, cijfers, `-` en `_`), vertrekt vanaf de standaardwaarden van de integratie en wordt over de bestanden van `conf.d` heen opgeteld. Zijn gegevens dragen de tag `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Applicatiemetrieken en traces

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Luisteren buiten de loopback geeft een waarschuwing: het opent de poort naar het netwerk.

Het ontvangen van syslog (`syslog:`, standaard uit) wordt beschreven in [Generieke verzameling](/nl/docs/generic-collection/#syslog-reception).

## Controlekanaal, updates, acties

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

Acties staan standaard uit. De eigen service van de agent wordt nooit aangeraakt, wat de lijst ook zegt. Een benoemd script moet een absoluut pad hebben, van root zijn en noch voor de groep noch voor anderen beschrijfbaar zijn; het draait zonder argumenten en zijn uitvoer is beperkt tot 64 KiB. Zie [Uitleggen en herstellen](/nl/docs/explain-and-repair/) en [Serverpark en updates](/nl/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versies, profielen en SNMPv3-instellingen staan op de pagina [SNMP](/nl/docs/snmp/). SNMP-geheimen blijven in de configuratie van de agent: ze gaan nooit naar de server.
