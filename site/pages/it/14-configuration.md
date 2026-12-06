---
id: configuration
path: /it/docs/configuration/
title: Riferimento della configurazione dell’agente
nav: Configurazione dell’agente
section: Installare l’agente
order: 14
updated: 2026-12-04
description: Ogni chiave di hypha.yaml e conf.d: chiave, server, tag, log, processi, rete, controlli, integrazioni, SNMP, azioni, aggiornamenti.
lead: Un file principale, aggiunte in conf.d e un comando che verifica tutto prima di un riavvio.
---
## Dove risiede la configurazione

| Sistema | File principale | Aggiunte |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` nel container | `/etc/hypha/conf.d/` montata |

Regole di lettura:

- I file `conf.d/*.yaml` vengono letti dopo il file principale, in ordine alfabetico, e uniti chiave per chiave: un oggetto viene unito, un elenco sostituisce l’elenco, una chiave assente conserva il suo valore.
- Le variabili `HYPHA_API_KEY` e `HYPHA_URL` hanno la precedenza sui file.
- Un file illeggibile o non valido ferma l’agente: mai una configurazione letta a metà. Una chiave sconosciuta è solo un avvertimento.

Prima di ogni riavvio:

```bash
sudo hypha-agent check-config
```

Il comando mostra la configurazione unita, con i segreti mascherati, e indica il file di origine di ogni errore.

## Chiavi generali

| Chiave | Predefinito | Scopo |
|---|---|---|
| `api_key` | (obbligatoria) | chiave di acquisizione, `hph_` seguito da 40 caratteri |
| `url` | `https://hypha.s33d.fr` | server di acquisizione; il tuo indirizzo in self-hosting |
| `hostname` | nome di sistema | nome dell’host in HYPHA |
| `language` | `fr` | Lingua del log locale, di `hypha-agent status` e degli altri comandi: uno dei 22 codici dell'interfaccia (`en`, `de`, `ja`…); `HYPHA_LANG` lo sostituisce. I testi inviati a HYPHA seguono la lingua di ciascun utente |
| `tags` | `{}` | tag aggiunti a tutto ciò che l’agente invia; chiavi `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervallo di metriche e controlli (minimo 1 s) |
| `tls_skip_verify` | `false` | disattiva la verifica dei certificati solo per un server self-hosted con certificato interno |
| `proxy` | (vuoto) | proxy HTTP; vuoto = variabili `HTTPS_PROXY` e `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | buffer su disco per gli invii falliti; oltre il limite vengono scartati i più vecchi |

## Log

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

Una riga JSON viene decodificata: `message` o `msg` diventa il messaggio, `level` o `severity` lo stato, il resto va negli attributi. Un messaggio viene troncato a 32 KiB. Per ridurre il volume lato server, vedi anche i [filtri di esclusione](/it/docs/logs/#filtri-di-esclusione-e-campionamento).

## Processi, rete, container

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

## Controlli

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

I controlli HTTP e TCP partono dall’host: vedono gli indirizzi interni. Per i test pianificati con storico e asserzioni, vedi i [test sintetici](/it/docs/synthetics/).

## Integrazioni

Ogni integrazione si attiva da sola quando il suo software viene rilevato (`enabled: auto`), oppure viene forzata (`true`) o disattivata (`false`). Il suo stato compare in **Impostazioni › Agenti**: ok, assente, disattivata, o l’errore riscontrato. Ognuna è descritta nelle pagine [Integrazioni](/it/docs/integrations/), [Database](/it/docs/databases/), [SNMP](/it/docs/snmp/), [Cloud](/it/docs/cloud/), [Virtualizzazione](/it/docs/virtualization/), [Kubernetes](/it/docs/kubernetes/), [IA e GPU](/it/docs/ai-and-gpu/) e [Raccolta generica](/it/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: elenchi, che si sommano anche tra i file `conf.d`).

### Più istanze

Per leggere più destinazioni di una stessa integrazione (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), indica un elenco `instances`. Ogni voce ha un `name` (lettere minuscole, cifre, `-` e `_`), parte dai valori predefiniti dell’integrazione e si somma tra i file `conf.d`. I suoi dati portano il tag `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Metriche applicative e tracce

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Mettersi in ascolto fuori dal loopback genera un avvertimento: apre la porta alla rete.

La ricezione syslog (`syslog:`, disattivata per impostazione predefinita) è descritta in [Raccolta generica](/it/docs/generic-collection/#ricezione-syslog).

## Canale di controllo, aggiornamenti, azioni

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

Le azioni sono disattivate per impostazione predefinita. Il servizio dell’agente stesso non viene mai toccato, qualunque sia l’elenco. Uno script con nome deve avere un percorso assoluto, appartenere a root e non essere scrivibile né dal gruppo né dagli altri; viene eseguito senza argomenti e il suo output è limitato a 64 KiB. Vedi [Spiegare e riparare](/it/docs/explain-and-repair/) e [Flotta e aggiornamenti](/it/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versioni, profili e impostazioni SNMPv3 sono nella pagina [SNMP](/it/docs/snmp/). I segreti SNMP restano nella configurazione dell’agente: non vanno mai al server.
