---
id: configuration
path: /hu/docs/configuration/
title: Az ügynök konfigurációs referenciája
nav: Az ügynök konfigurációja
section: Az ügynök telepítése
order: 14
updated: 2026-12-04
description: A hypha.yaml és a conf.d minden kulcsa: kulcs, szerver, címkék, naplók, folyamatok, hálózat, ellenőrzések, integrációk, SNMP, műveletek, frissítések.
lead: Egy fő fájl, kiegészítések a conf.d mappában, és egy parancs, amely újraindítás előtt mindent ellenőriz.
---
## Hol található a konfiguráció

| Rendszer | Fő fájl | Kiegészítések |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` a konténerben | csatolt `/etc/hypha/conf.d/` |

Olvasási szabályok:

- A `conf.d/*.yaml` fájlokat a fő fájl után, ábécésorrendben olvassa be a rendszer, és kulcsonként egyesíti őket: az objektum egyesül, a lista felváltja a listát, a hiányzó kulcs megtartja az értékét.
- A `HYPHA_API_KEY` és a `HYPHA_URL` változó elsőbbséget élvez a fájlokkal szemben.
- Egy olvashatatlan vagy érvénytelen fájl leállítja az ügynököt: soha nem marad félig beolvasott konfiguráció. Egy ismeretlen kulcs csak figyelmeztetést okoz.

Minden újraindítás előtt:

```bash
sudo hypha-agent check-config
```

A parancs megmutatja az egyesített konfigurációt, a titkokat elfedve, és megnevezi minden hiba forrásfájlját.

## Általános kulcsok

| Kulcs | Alapértelmezés | Szerep |
|---|---|---|
| `api_key` | (kötelező) | betöltési kulcs, `hph_` és utána 40 karakter |
| `url` | `https://hypha.s33d.fr` | befogadó szerver; saját üzemeltetésnél a saját címed |
| `hostname` | a rendszer neve | a gazdagép neve a HYPHA-ban |
| `language` | `fr` | A helyi napló, a `hypha-agent status` és a többi parancs nyelve: a 22 interfész kód egyike (`en`, `de`, `ja`…); a `HYPHA_LANG` felülírja. A HYPHA-hoz küldött szövegek az egyes felhasználók nyelvét követik |
| `tags` | `{}` | az ügynök által küldött mindenhez hozzáadott címkék; a kulcsok `a-z 0-9 _ . - /` |
| `interval` | `15s` | metrika- és ellenőrzési időköz (legalább 1 s) |
| `tls_skip_verify` | `false` | a tanúsítványellenőrzést csak belső tanúsítványú, saját üzemeltetésű szerver esetén kapcsold ki |
| `proxy` | (üres) | HTTP-proxy; üres = a `HTTPS_PROXY` és a `NO_PROXY` változó |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | lemezpuffer a sikertelen küldésekhez; a korlát felett a legrégebbiek mennek el |

## Naplók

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

A JSON-sort a rendszer dekódolja: a `message` vagy a `msg` lesz az üzenet, a `level` vagy a `severity` az állapot, a többi az attribútumokba kerül. Az üzenetet 32 KiB-nál vágja le a rendszer. A mennyiség szerveroldali csökkentéséhez lásd még a [kizáró szűrőket](/hu/docs/logs/#exclusion-filters-and-sampling).

## Folyamatok, hálózat, konténerek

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

## Ellenőrzések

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

A HTTP- és TCP-ellenőrzések a gazdagépről indulnak: látják a belső címeket. Az előzményekkel és állításokkal rendelkező, ütemezett tesztekhez lásd a [szintetikus teszteket](/hu/docs/synthetics/).

## Integrációk

Minden integráció magától bekapcsol, amikor a szoftverét felismeri (`enabled: auto`), vagy kényszerítheted (`true`), illetve kikapcsolhatod (`false`). Az állapota a **Beállítások › Ügynökök** oldalon látszik: rendben, hiányzik, letiltva, vagy a felmerült hiba. Mindegyiket az [Integrációk](/hu/docs/integrations/), az [Adatbázisok](/hu/docs/databases/), az [SNMP](/hu/docs/snmp/), a [Felhők](/hu/docs/cloud/), a [Virtualizáció](/hu/docs/virtualization/), a [Kubernetes](/hu/docs/kubernetes/), az [MI és GPU](/hu/docs/ai-and-gpu/) és az [Általános gyűjtés](/hu/docs/generic-collection/) oldal ismerteti (`integrations.openmetrics`, `integrations.plugins`: listák, amelyek a `conf.d` fájlok között is összeadódnak).

### Több példány

Egy integráció több célpontjának olvasásához (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) adj meg egy `instances` listát. Minden elemnek van `name` értéke (kisbetűk, számjegyek, `-` és `_`), az integráció alapértelmezéseiből indul, és a `conf.d` fájlok között összeadódik. Az adatai az `instance_name` címkét viselik.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Alkalmazásmetrikák és nyomkövetések

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

A loopbacken kívüli figyelés figyelmeztetést vált ki: megnyitja a portot a hálózat felé.

A syslog-fogadást (`syslog:`, alapértelmezés szerint kikapcsolva) az [Általános gyűjtés](/hu/docs/generic-collection/#syslog-reception) oldal írja le.

## Vezérlőcsatorna, frissítések, műveletek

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

A műveletek alapértelmezés szerint ki vannak kapcsolva. Az ügynök saját szolgáltatásához a lista bármi legyen is, soha nem nyúl a rendszer. A megnevezett szkriptnek abszolút elérési úttal kell rendelkeznie, a root tulajdonában kell lennie, és sem a csoport, sem mások nem írhatják; argumentumok nélkül fut, a kimenete 64 KiB-ra korlátozott. Lásd a [Magyarázat és javítás](/hu/docs/explain-and-repair/) és a [Géppark és frissítések](/hu/docs/fleet/) oldalt.

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

A verziók, a profilok és az SNMPv3-beállítások az [SNMP](/hu/docs/snmp/) oldalon találhatók. Az SNMP-titkok az ügynök konfigurációjában maradnak: soha nem kerülnek a szerverre.
