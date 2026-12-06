---
id: configuration
path: /nb/docs/configuration/
title: Referanse for agentkonfigurasjon
nav: Agentkonfigurasjon
section: Installer agenten
order: 14
updated: 2026-12-04
description: Hver nøkkel i hypha.yaml og conf.d: nøkkel, server, tagger, logger, prosesser, nettverk, kontroller, integrasjoner, SNMP, handlinger, oppdateringer.
lead: Én hovedfil, tillegg i conf.d, og en kommando som kontrollerer alt før en omstart.
---
## Hvor konfigurasjonen ligger

| System | Hovedfil | Tillegg |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` i containeren | montert `/etc/hypha/conf.d/` |

Leseregler:

- Filene `conf.d/*.yaml` leses etter hovedfilen, i alfabetisk rekkefølge, og slås sammen nøkkel for nøkkel: et objekt slås sammen, en liste erstatter listen, en manglende nøkkel beholder verdien sin.
- Variablene `HYPHA_API_KEY` og `HYPHA_URL` har forrang over filene.
- En uleselig eller ugyldig fil stanser agenten: aldri en halvlest konfigurasjon. En ukjent nøkkel gir bare en advarsel.

Før hver omstart:

```bash
sudo hypha-agent check-config
```

Kommandoen viser den sammenslåtte konfigurasjonen med maskerte hemmeligheter, og navngir kildefilen til hver feil.

## Generelle nøkler

| Nøkkel | Standard | Formål |
|---|---|---|
| `api_key` | (påkrevd) | innsamlingsnøkkel, `hph_` etterfulgt av 40 tegn |
| `url` | `https://hypha.s33d.fr` | innsamlingsserver; din egen adresse ved egendrift |
| `hostname` | systemets navn | vertsnavn i HYPHA |
| `language` | `fr` | språk for lokal logg, `hypha-agent status` og andre kommandoer: én av de 22 grensesnittkodene (`en`, `de`, `ja`…); `HYPHA_LANG` overstyrer den. Tekster sendt til HYPHA følger språket til hver enkelt bruker |
| `tags` | `{}` | tagger som legges til alt agenten sender; nøkler `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervall for metrikker og kontroller (minst 1 s) |
| `tls_skip_verify` | `false` | slå bare av sertifikatkontrollen for en egendriftet server med internt sertifikat |
| `proxy` | (tom) | HTTP-proxy; tom = variablene `HTTPS_PROXY` og `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | diskbuffer for sendinger som feilet; de eldste forsvinner når grensen overskrides |

## Logger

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

En JSON-linje dekodes: `message` eller `msg` blir meldingen, `level` eller `severity` blir statusen, resten havner i attributter. En melding kuttes ved 32 KiB. For å redusere volumet på serversiden, se også [ekskluderingsfiltre](/nb/docs/logs/#exclusion-filters-and-sampling).

## Prosesser, nettverk, containere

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

HTTP- og TCP-kontrollene starter fra verten: de ser interne adresser. For planlagte tester med historikk og påstander, se [syntetiske tester](/nb/docs/synthetics/).

## Integrasjoner

Hver integrasjon slår seg på når programvaren oppdages (`enabled: auto`), eller tvinges på (`true`) eller slås av (`false`). Tilstanden vises i **Innstillinger › Agenter**: ok, fraværende, deaktivert, eller feilen som oppsto. Hver av dem er beskrevet på sidene [Integrasjoner](/nb/docs/integrations/), [Databaser](/nb/docs/databases/), [SNMP](/nb/docs/snmp/), [Skyer](/nb/docs/cloud/), [Virtualisering](/nb/docs/virtualization/), [Kubernetes](/nb/docs/kubernetes/), [KI og GPU](/nb/docs/ai-and-gpu/) og [Generisk innsamling](/nb/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: lister, som også legges sammen på tvers av `conf.d`-filer).

### Flere instanser

For å lese flere mål for én integrasjon (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) oppgir du en `instances`-liste. Hver oppføring har et `name` (små bokstaver, sifre, `-` og `_`), tar utgangspunkt i integrasjonens standardverdier, og legges sammen på tvers av `conf.d`-filer. Dataene bærer taggen `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Applikasjonsmetrikker og sporinger

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Lytting utenfor loopback utløser en advarsel: det åpner porten mot nettverket.

Mottak av syslog (`syslog:`, av som standard) er beskrevet i [Generisk innsamling](/nb/docs/generic-collection/#syslog-reception).

## Kontrollkanal, oppdateringer, handlinger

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

Handlinger er av som standard. Agentens egen tjeneste berøres aldri, uansett listen. Et navngitt skript må ha en absolutt sti, eies av root og verken kunne skrives til av gruppen eller andre; det kjøres uten argumenter, og utdataene begrenses til 64 KiB. Se [Forklar og utbedre](/nb/docs/explain-and-repair/) og [Serverpark og oppdateringer](/nb/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versjoner, profiler og SNMPv3-innstillinger står på siden [SNMP](/nb/docs/snmp/). SNMP-hemmeligheter blir i agentens konfigurasjon: de går aldri til serveren.
