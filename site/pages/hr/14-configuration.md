---
id: configuration
path: /hr/docs/configuration/
title: Referenca konfiguracije agenta
nav: Konfiguracija agenta
section: Instalacija agenta
order: 14
updated: 2026-12-04
description: "Svi ključevi hypha.yaml i conf.d: ključ, poslužitelj, oznake, dnevnici, procesi, mreža, provjere, integracije, SNMP, radnje, ažuriranja."
lead: Jedna glavna datoteka, dodaci u conf.d i naredba koja sve provjerava prije restarta.
---
## Gdje se nalazi konfiguracija

| Sustav | Glavna datoteka | Dodaci |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` u spremniku | montirani `/etc/hypha/conf.d/` |

Pravila čitanja:

- Datoteke `conf.d/*.yaml` čitaju se nakon glavne datoteke, abecednim redom, i spajaju se ključ po ključ: objekt se spaja, popis zamjenjuje popis, ključ koji nedostaje zadržava svoju vrijednost.
- Varijable `HYPHA_API_KEY` i `HYPHA_URL` imaju prednost pred datotekama.
- Nečitljiva ili nevaljana datoteka zaustavlja agenta: nikad napola pročitana konfiguracija. Nepoznat ključ samo je upozorenje.

Prije svakog restarta:

```bash
sudo hypha-agent check-config
```

Naredba prikazuje spojenu konfiguraciju sa skrivenim tajnama i za svaku pogrešku navodi izvornu datoteku.

## Opći ključevi

| Ključ | Zadano | Namjena |
|---|---|---|
| `api_key` | (obvezan) | ključ za unos, `hph_` i 40 znakova |
| `url` | `https://hypha.s33d.fr` | poslužitelj za prihvat; vaša vlastita adresa pri vlastitom hostingu |
| `hostname` | naziv sustava | naziv hosta u HYPHA |
| `language` | `fr` | Jezik lokalnog zapisa, `hypha-agent status` i ostalih naredbi: jedan od 22 kodova sučelja (`en`, `de`, `ja`…); `HYPHA_LANG` ga nadjačava. Tekstovi poslani u HYPHA slijede jezik svakog korisnika |
| `tags` | `{}` | oznake dodane svemu što agent šalje; ključevi `a-z 0-9 _ . - /` |
| `interval` | `15s` | interval metrika i provjera (najmanje 1 s) |
| `tls_skip_verify` | `false` | provjeru certifikata isključite samo za vlastiti poslužitelj s internim certifikatom |
| `proxy` | (prazno) | HTTP proxy; prazno = varijable `HTTPS_PROXY` i `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | međuspremnik na disku za neuspjela slanja; najstariji iznad ograničenja se brišu |

## Dnevnici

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

JSON redak se dekodira: `message` ili `msg` postaje poruka, `level` ili `severity` status, ostalo ide u atribute. Poruka se skraćuje na 32 KiB. Za smanjenje količine na strani poslužitelja pogledajte i [filtre isključivanja](/hr/docs/logs/#exclusion-filters-and-sampling).

## Procesi, mreža, spremnici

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

## Provjere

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

HTTP i TCP provjere polaze s hosta: vide interne adrese. Za zakazane testove s poviješću i tvrdnjama pogledajte [sintetičke testove](/hr/docs/synthetics/).

## Integracije

Svaka se integracija uključuje sama kad se otkrije njezin softver (`enabled: auto`), ili se nameće (`true`) odnosno isključuje (`false`). Njezino se stanje vidi u **Postavke › Agenti**: ok, odsutna, onemogućena ili naišla pogreška. Svaka je opisana na stranicama [Integracije](/hr/docs/integrations/), [Baze podataka](/hr/docs/databases/), [SNMP](/hr/docs/snmp/), [Oblaci](/hr/docs/cloud/), [Virtualizacija](/hr/docs/virtualization/), [Kubernetes](/hr/docs/kubernetes/), [Umjetna inteligencija i GPU](/hr/docs/ai-and-gpu/) i [Generičko prikupljanje](/hr/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: popisi koji se zbrajaju i preko datoteka `conf.d`).

### Više instanci

Za čitanje više ciljeva jedne integracije (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) zadajte popis `instances`. Svaki unos ima `name` (mala slova, znamenke, `-` i `_`), polazi od zadanih vrijednosti integracije i zbraja se preko datoteka `conf.d`. Njegovi podaci nose oznaku `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metrike aplikacija i tragovi

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Slušanje izvan loopbacka izaziva upozorenje: otvara port prema mreži.

Prijem syslog (`syslog:`, prema zadanim postavkama isključen) opisan je u [Generičkom prikupljanju](/hr/docs/generic-collection/#syslog-reception).

## Kontrolni kanal, ažuriranja, radnje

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

Radnje su prema zadanim postavkama isključene. Servis samog agenta nikad se ne dira, bez obzira na popis. Imenovana skripta mora imati apsolutnu putanju, pripadati korisniku root i ne smije biti zapisiva ni za grupu ni za ostale; pokreće se bez argumenata, a njezin je izlaz ograničen na 64 KiB. Pogledajte [Objašnjenje i popravak](/hr/docs/explain-and-repair/) i [Flota i ažuriranja](/hr/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Verzije, profili i postavke SNMPv3 nalaze se na stranici [SNMP](/hr/docs/snmp/). SNMP tajne ostaju u konfiguraciji agenta: nikad ne idu na poslužitelj.
