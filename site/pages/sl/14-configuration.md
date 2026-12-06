---
id: configuration
path: /sl/docs/configuration/
title: Referenca konfiguracije agenta
nav: Konfiguracija agenta
section: Namestitev agenta
order: 14
updated: 2026-12-04
description: "Vsi ključi hypha.yaml in conf.d: ključ, strežnik, oznake, dnevniki, procesi, omrežje, preverjanja, integracije, SNMP, ukrepi, posodobitve."
lead: Ena glavna datoteka, dodatki v conf.d in ukaz, ki vse preveri pred ponovnim zagonom.
---
## Kje je konfiguracija

| Sistem | Glavna datoteka | Dodatki |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` v vsebniku | priklopljen `/etc/hypha/conf.d/` |

Pravila branja:

- Datoteke `conf.d/*.yaml` se preberejo po glavni datoteki, po abecednem redu, in se združijo ključ za ključem: objekt se združi, seznam nadomesti seznam, manjkajoči ključ obdrži svojo vrednost.
- Spremenljivki `HYPHA_API_KEY` in `HYPHA_URL` imata prednost pred datotekami.
- Neberljiva ali neveljavna datoteka ustavi agenta: nikoli napol prebrana konfiguracija. Neznan ključ je le opozorilo.

Pred vsakim ponovnim zagonom:

```bash
sudo hypha-agent check-config
```

Ukaz prikaže združeno konfiguracijo s prikritimi skrivnostmi in za vsako napako navede izvorno datoteko.

## Splošni ključi

| Ključ | Privzeto | Namen |
|---|---|---|
| `api_key` | (obvezen) | ključ za zajem, `hph_` in 40 znakov |
| `url` | `https://hypha.s33d.fr` | strežnik za sprejem; vaš lasten naslov pri lastnem gostovanju |
| `hostname` | sistemsko ime | ime gostitelja v HYPHA |
| `language` | `fr` | Jezik lokalnega dnevnika, `hypha-agent status` in drugih ukazov: ena od 22 kod vmesnika (`en`, `de`, `ja`…); `HYPHA_LANG` ga prekine. Besedila, poslana v HYPHA, sledijo jeziku vsakega uporabnika. |
| `tags` | `{}` | oznake, dodane vsemu, kar agent pošlje; ključi `a-z 0-9 _ . - /` |
| `interval` | `15s` | interval metrik in preverjanj (najmanj 1 s) |
| `tls_skip_verify` | `false` | preverjanje potrdil izključite le za lastni strežnik z notranjim potrdilom |
| `proxy` | (prazno) | posredniški strežnik HTTP; prazno = spremenljivki `HTTPS_PROXY` in `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | medpomnilnik na disku za neuspela pošiljanja; najstarejša nad mejo se izbrišejo |

## Dnevniki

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

Vrstica JSON se dekodira: `message` ali `msg` postane sporočilo, `level` ali `severity` stanje, ostalo gre v atribute. Sporočilo se skrajša pri 32 KiB. Za zmanjšanje obsega na strani strežnika glejte tudi [izključitvene filtre](/sl/docs/logs/#exclusion-filters-and-sampling).

## Procesi, omrežje, vsebniki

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

## Preverjanja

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

Preverjanja HTTP in TCP se začnejo z gostitelja: vidijo notranje naslove. Za načrtovane teste z zgodovino in trditvami glejte [sintetične teste](/sl/docs/synthetics/).

## Integracije

Vsaka integracija se vklopi sama, ko je zaznana njena programska oprema (`enabled: auto`), ali pa se vsili (`true`) oziroma izključi (`false`). Njeno stanje je prikazano v **Nastavitve › Agenti**: ok, odsotna, onemogočena ali naletela napaka. Vsaka je opisana na straneh [Integracije](/sl/docs/integrations/), [Zbirke podatkov](/sl/docs/databases/), [SNMP](/sl/docs/snmp/), [Oblaki](/sl/docs/cloud/), [Virtualizacija](/sl/docs/virtualization/), [Kubernetes](/sl/docs/kubernetes/), [Umetna inteligenca in GPU](/sl/docs/ai-and-gpu/) in [Splošno zbiranje](/sl/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: seznama, ki se seštevata tudi prek datotek `conf.d`).

### Več primerkov

Za branje več ciljev ene integracije (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) podajte seznam `instances`. Vsaka vrstica ima `name` (male črke, števke, `-` in `_`), izhaja iz privzetih vrednosti integracije in se sešteva prek datotek `conf.d`. Njeni podatki nosijo oznako `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metrike aplikacij in sledi

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Poslušanje zunaj povratne zanke sproži opozorilo: odpre vrata v omrežje.

Sprejem syslog (`syslog:`, privzeto izklopljen) je opisan v [Splošnem zbiranju](/sl/docs/generic-collection/#syslog-reception).

## Nadzorni kanal, posodobitve, ukrepi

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

Ukrepi so privzeto izklopljeni. Storitve samega agenta se ne dotakne nikoli, ne glede na seznam. Poimenovana skripta mora imeti absolutno pot, pripadati uporabniku root in ne sme biti zapisljiva ne za skupino ne za druge; zažene se brez argumentov, njen izpis pa je omejen na 64 KiB. Glejte [Razlaga in popravilo](/sl/docs/explain-and-repair/) in [Flota in posodobitve](/sl/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Različice, profili in nastavitve SNMPv3 so na strani [SNMP](/sl/docs/snmp/). Skrivnosti SNMP ostanejo v konfiguraciji agenta: nikoli ne gredo na strežnik.
