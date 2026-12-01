---
id: generic-collection
path: /it/docs/generic-collection/
title: "Raccolta generica: OpenMetrics, plugin e syslog"
nav: OpenMetrics, plugin, syslog
section: Integrazioni
order: 25
updated: 2026-11-23
description: Il lettore OpenMetrics dell’agente HYPHA e i suoi profili, i plugin (script e programmi di controllo) eseguiti dall’agente, la ricezione di syslog dai dispositivi di rete.
lead: "Tre motori per monitorare ciò che non ha un’integrazione dedicata: qualsiasi software che pubblica le proprie metriche in formato OpenMetrics, i tuoi script e programmi di controllo, e i log inviati via syslog."
---
## Lettore OpenMetrics

L’agente legge le pagine `/metrics` nel formato di esposizione Prometheus (testo 0.0.4) o OpenMetrics 1.0 (testo). Una voce per destinazione, sotto `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

Gli elenchi di più file `conf.d` si sommano: un file per applicazione. Gli altri header vanno in `headers`; `username` e `password` forniscono l’autenticazione basic. I valori degli header e le password non vengono mai mostrati da `hypha-agent check-config`.

### Come vengono tradotte le metriche

| Tipo Prometheus | Cosa riceve HYPHA |
|---|---|
| gauge, unknown | il valore così com’è |
| counter | un tasso al secondo (`byte_per_second` per `_bytes`), nulla alla prima lettura o dopo un reset |
| histogram | `<name>.count` e `<name>.sum` (tassi), `<name>.avg`, percentili `<name>.p50`, `.p95`, `.p99` stimati come `histogram_quantile`; bucket con `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` e ogni quantile pubblicato (`0.5` → `p50`, `0.999` → `p99_9`) |

Nome HYPHA: `<namespace>.<name>` (un counter perde il suffisso `_total`), oppure `<namespace>.<rename>`. Le label Prometheus esterne a `labels` vengono scartate e le serie che differiscono solo per esse vengono **sommate** (per esempio `node_cpu_seconds_total` senza la label `cpu` dà il tempo di tutti i core). Ogni serie porta `instance_name` ed `endpoint`.

### Protezione della cardinalità

Oltre `max_series` serie per destinazione (2.000 per impostazione predefinita), l’agente conserva le prime in ordine alfabetico, scarta le altre, lo segnala nello stato e nel log dell’agente e pubblica `openmetrics.series.dropped`. Il modello di monitor «Limite di serie OpenMetrics raggiunto» avvisa quando la situazione si protrae.

### Profili integrati

Un profilo fornisce la porta, il percorso, le metriche selezionate, i loro nomi e le label utili. Ciò che la voce aggiunge (`metrics`, `rename`, `labels`, `tags`) completa il profilo.

| Profilo | Porta | Metriche (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` per modalità, `node.memory.*`, `node.filesystem.*` per punto di mount, `node.network.*` e `node.disk.*` per dispositivo, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` per codice, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Altri ventinove profili (Consul, Vault, etcd, Traefik, Kafka tramite l’exporter JMX, GitLab, Argo CD…) sono descritti in [Software che espone Prometheus](/it/docs/prometheus-software/).

### Controllo e metriche dell’agente

- `openmetrics.can_connect`: critico quando la destinazione non risponde, risponde con un errore o restituisce un’esposizione illeggibile (il formato protobuf non viene letto).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` per destinazione.

## Plugin

Un plugin è un programma o uno script di controllo: restituisce un exit code (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), una riga di testo e, dopo `|`, i dati di prestazione. L’agente lo esegue a intervalli regolari e lo trasforma in un controllo e in metriche:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Exit code 0, 1, 2, 3: controllo `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, con il tag `plugin` (il nome della voce), con il testo del plugin. Qualsiasi altro codice conta come UNKNOWN, un timeout come CRITICAL.
- Dati di prestazione (`'label'=value[unit];warn;crit;min;max`): metrica `plugin.perfdata` con il tag `perf_label`, più `plugin.perfdata.warn`, `.crit`, `.min`, `.max` quando il plugin li fornisce. Unità convertite: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` li disattiva.
- `plugin.duration`: durata di ogni esecuzione.

I plugin già scritti per altri strumenti di monitoraggio seguono questa convenzione e funzionano senza modifiche. Pacchetti usuali: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), il repository aperto `centreon-plugins` (Perl, con `libjson-xs-perl`).

### Sicurezza

- I comandi provengono **solo** dai file di configurazione dell’host. Il server HYPHA non può né inviarli né modificarli.
- Su Linux, l’agente rifiuta di eseguire qualsiasi cosa se un file che dichiara plugin, o l’eseguibile stesso, non appartiene a root o resta scrivibile dal suo gruppo o da tutti (un controllo UNKNOWN lo segnala).
- Esecuzione diretta, nessuna shell: `$`, `*`, `|` o `;` restano caratteri ordinari. Un nome di plugin senza percorso viene cercato in `/usr/lib/hypha/plugins`, poi nelle cartelle in cui i pacchetti sopra lo installano (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), mai nel `PATH`.
- Ambiente ridotto (`PATH` di sistema, `LANG=C`), senza le variabili dell’agente; output limitato a 64 KiB; allo scadere del timeout, il plugin e i suoi figli vengono fermati; al massimo quattro plugin contemporaneamente.
- Su Windows: percorso assoluto obbligatorio; proteggi la cartella di configurazione dell’agente con i suoi permessi (solo amministratori).

Gli agenti precedenti alla 0.14.0 leggono queste voci sotto la chiave `integrations.nagios`; l’agente la legge ancora e il server registra i loro risultati con i nomi indicati sopra.

## Ricezione syslog

L’agente può ricevere i log dei tuoi dispositivi (firewall, switch, router, NAS, stampanti) e dei server. **Disattivata per impostazione predefinita.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Formati: RFC 3164 (BSD) e RFC 5424, timestamp ISO 8601 di rsyslog; su TCP, frame con prefisso di lunghezza (octet counting, RFC 6587) o terminati da newline. Una riga che non corrisponde ad alcun formato conserva tutto il suo testo.
- L’agente non apre alcun firewall: autorizza tu la porta, e solo dai tuoi dispositivi. La porta 80 è rifiutata.
- Ogni riga diventa un log HYPHA: sorgente `syslog`, servizio = nome dell’applicazione (altrimenti `syslog`), stato derivato dalla severità (0 `emergency` … 7 `debug`), tag `syslog_host` = hostname dell’header, altrimenti l’indirizzo del mittente. Attributi: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. L’ora conservata è quella di ricezione (l’orologio di un dispositivo può essere sbagliato).
- Modelli di parsing: `parsers` indica, per indirizzo, rete o hostname, il modello che il server applica all’arrivo (attributo `syslog.parser`). Fornito: `kv`, che separa le coppie `key=value` (`action=deny srcip=203.0.113.9` diventa `@action`, `@srcip`). Si applicano anche i parser usuali (sshd, sudo, accessi HTTP).
- Metriche: `syslog.messages` per `syslog_host` (0 per un mittente visto nelle ultime 24 ore che è diventato silenzioso), `syslog.dropped` per motivo, `syslog.connections`; controllo `syslog.can_receive`.

I log ricevuti si cercano come gli altri: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modelli per firewall e router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): vedi [Dispositivi di rete e sicurezza (syslog)](/it/docs/syslog-devices/).

## Modelli di monitor e dashboard

Famiglia **Collecte générique** del catalogo dei monitor: destinazione OpenMetrics irraggiungibile, limite di serie raggiunto, plugin in allarme, ricezione syslog in errore, dispositivo syslog silenzioso, righe syslog scartate, errori gravi ricevuti via syslog.

Il [catalogo di dashboard pronte](/it/docs/metrics/#catalogo-di-dashboard-pronte) propone «Cibles OpenMetrics», «node_exporter (système Linux)», «Serveur Prometheus», «Greffons» e «Journaux reçus par syslog».
