---
id: configuration
path: /ro/docs/configuration/
title: Referința de configurare a agentului
nav: Configurarea agentului
section: Instalarea agentului
order: 14
updated: 2026-12-04
description: Toate cheile din hypha.yaml și conf.d: cheie, server, etichete, jurnale, procese, rețea, verificări, integrări, SNMP, acțiuni, actualizări.
lead: Un fișier principal, completări în conf.d și o comandă care verifică totul înainte de repornire.
---
## Unde se află configurația

| Sistem | Fișier principal | Completări |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` în container | `/etc/hypha/conf.d/` montat |

Reguli de citire:

- Fișierele `conf.d/*.yaml` sunt citite după fișierul principal, în ordine alfabetică, și îmbinate cheie cu cheie: un obiect se îmbină, o listă o înlocuiește pe cea existentă, o cheie lipsă își păstrează valoarea.
- Variabilele `HYPHA_API_KEY` și `HYPHA_URL` au prioritate față de fișiere.
- Un fișier ilizibil sau invalid oprește agentul: niciodată o configurație citită pe jumătate. O cheie necunoscută este doar un avertisment.

Înainte de fiecare repornire:

```bash
sudo hypha-agent check-config
```

Comanda arată configurația îmbinată, cu secretele mascate, și numește fișierul-sursă al fiecărei erori.

## Chei generale

| Cheie | Implicit | Rol |
|---|---|---|
| `api_key` | (obligatorie) | cheie de ingestie, `hph_` urmat de 40 de caractere |
| `url` | `https://hypha.s33d.fr` | serverul de primire; adresa ta, dacă îl găzduiești singur |
| `hostname` | numele sistemului | numele gazdei în HYPHA |
| `language` | `fr` | Limba jurnalului local, `hypha-agent status` și a celorlalte comenzi: unul dintre cele 22 de coduri ale interfeței (`en`, `de`, `ja`…); `HYPHA_LANG` o înlocuiește. Textele trimise către HYPHA urmează limba fiecărui utilizator |
| `tags` | `{}` | etichete adăugate la tot ce trimite agentul; chei `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervalul metricilor și al verificărilor (minimum 1 s) |
| `tls_skip_verify` | `false` | dezactivează verificarea certificatelor doar pentru un server autogăzduit cu certificat intern |
| `proxy` | (gol) | proxy HTTP; gol = variabilele `HTTPS_PROXY` și `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | tampon pe disc pentru trimiterile eșuate; cele mai vechi pleacă peste limită |

## Jurnale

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

O linie JSON este decodificată: `message` sau `msg` devine mesajul, `level` sau `severity` devine starea, restul intră în atribute. Un mesaj este trunchiat la 32 KiB. Ca să reduci volumul pe partea de server, vezi și [filtrele de excludere](/ro/docs/logs/#exclusion-filters-and-sampling).

## Procese, rețea, containere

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

## Verificări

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

Verificările HTTP și TCP pornesc de pe gazdă: văd adresele interne. Pentru teste programate cu istoric și aserțiuni, vezi [testele sintetice](/ro/docs/synthetics/).

## Integrări

Fiecare integrare se activează singură când software-ul ei este detectat (`enabled: auto`), sau este forțată (`true`) ori dezactivată (`false`). Starea ei apare în **Setări › Agenți**: ok, absentă, dezactivată sau eroarea întâlnită. Fiecare este descrisă pe paginile [Integrări](/ro/docs/integrations/), [Baze de date](/ro/docs/databases/), [SNMP](/ro/docs/snmp/), [Cloud-uri](/ro/docs/cloud/), [Virtualizare](/ro/docs/virtualization/), [Kubernetes](/ro/docs/kubernetes/), [AI și GPU](/ro/docs/ai-and-gpu/) și [Colectare generică](/ro/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: liste, care se adună și între fișierele `conf.d`).

### Mai multe instanțe

Ca să citești mai multe ținte ale unei integrări (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), dă o listă `instances`. Fiecare intrare are un `name` (litere mici, cifre, `-` și `_`), pornește de la valorile implicite ale integrării și se adună între fișierele `conf.d`. Datele ei poartă eticheta `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metrici de aplicație și urme

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Ascultarea în afara interfeței loopback declanșează un avertisment: deschide portul către rețea.

Primirea syslog (`syslog:`, dezactivată implicit) este descrisă în [Colectare generică](/ro/docs/generic-collection/#syslog-reception).

## Canal de control, actualizări, acțiuni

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

Acțiunile sunt dezactivate implicit. Serviciul propriu al agentului nu este atins niciodată, indiferent de listă. Un script numit trebuie să aibă o cale absolută, să aparțină lui root și să nu poată fi scris nici de grup, nici de ceilalți; rulează fără argumente, iar ieșirea lui este limitată la 64 KiB. Vezi [Explică și repară](/ro/docs/explain-and-repair/) și [Flotă și actualizări](/ro/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versiunile, profilurile și setările SNMPv3 sunt pe pagina [SNMP](/ro/docs/snmp/). Secretele SNMP rămân în configurația agentului: nu ajung niciodată pe server.
