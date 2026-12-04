---
id: generic-collection
path: /sv/docs/generic-collection/
title: "Generisk insamling: OpenMetrics, plugin och syslog"
nav: OpenMetrics, plugin, syslog
section: Integrationer
order: 25
updated: 2026-11-23
description: HYPHA-agentens OpenMetrics-läsare och dess profiler, plugin (kontrollskript och kontrollprogram) som agenten kör, och mottagning av syslog från nätverksenheter.
lead: "Tre motorer för att övervaka det som saknar en egen integration: all programvara som publicerar sina mätvärden i OpenMetrics-format, dina kontrollskript och kontrollprogram, och loggar som skickas via syslog."
---
## OpenMetrics-läsare

Agenten läser `/metrics`-sidor i Prometheus exponeringsformat (text 0.0.4) eller OpenMetrics 1.0 (text). En post per mål, under `integrations.openmetrics`:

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

Listor från flera filer i `conf.d` läggs ihop: en fil per applikation. Andra rubriker anges i `headers`; `username` och `password` ger grundläggande autentisering. Rubrikvärden och lösenord visas aldrig av `hypha-agent check-config`.

### Hur mätvärden översätts

| Prometheus-typ | Vad HYPHA tar emot |
|---|---|
| gauge, unknown | värdet som det är |
| counter | en takt per sekund (`byte_per_second` för `_bytes`), ingenting vid första läsningen eller efter en nollställning |
| histogram | `<name>.count` och `<name>.sum` (takter), `<name>.avg`, percentiler `<name>.p50`, `.p95`, `.p99` uppskattade som `histogram_quantile`; buckets med `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` och varje publicerad kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA-namn: `<namespace>.<name>` (en counter förlorar sitt suffix `_total`), eller `<namespace>.<rename>`. Prometheus-etiketter utanför `labels` tas bort, och serier som bara skiljer sig åt på dem **läggs ihop** (till exempel ger `node_cpu_seconds_total` utan etiketten `cpu` tiden för alla kärnor). Varje serie bär `instance_name` och `endpoint`.

### Skydd mot kardinalitet

Över `max_series` serier för ett mål (2 000 som standard) behåller agenten de första i alfabetisk ordning, tar bort resten, anger det i agentens status och logg och publicerar `openmetrics.series.dropped`. Övervakarmallen ”Gränsen för OpenMetrics-serier nådd” varnar när det varar.

### Inbyggda profiler

En profil medför porten, sökvägen, de valda mätvärdena, deras namn och de användbara etiketterna. Det som posten lägger till (`metrics`, `rename`, `labels`, `tags`) kompletterar profilen.

| Profil | Port | Mätvärden (namnrymd) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` per läge, `node.memory.*`, `node.filesystem.*` per monteringspunkt, `node.network.*` och `node.disk.*` per enhet, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` per kod, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Ytterligare tjugonio profiler (Consul, Vault, etcd, Traefik, Kafka via JMX-exportören, GitLab, Argo CD…) beskrivs i [Programvara som exponerar Prometheus](/sv/docs/prometheus-software/).

### Agentens kontroll och mätvärden

- `openmetrics.can_connect`: kritisk när målet inte svarar, svarar med ett fel eller returnerar en oläsbar exponering (protobuf-formatet läses inte).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` per mål.

## Plugin

Ett plugin är ett kontrollprogram eller kontrollskript: det returnerar en slutkod (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), en textrad och, efter `|`, prestandadata. Agenten kör det med jämna mellanrum och omvandlar det till en kontroll och mätvärden:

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

- Slutkod 0, 1, 2, 3: kontrollen `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, taggad `plugin` (postens namn), med pluginets text. All annan kod räknas som UNKNOWN, en tidsgräns som CRITICAL.
- Prestandadata (`'label'=value[unit];warn;crit;min;max`): mätvärdet `plugin.perfdata` taggat `perf_label`, plus `plugin.perfdata.warn`, `.crit`, `.min`, `.max` när pluginet anger dem. Omvandlade enheter: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` stänger av dem.
- `plugin.duration`: varaktighet för varje körning.

Plugin som redan skrivits för andra övervakningsverktyg följer den här konventionen och körs oförändrade. Vanliga paket: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), det öppna arkivet `centreon-plugins` (Perl, med `libjson-xs-perl`).

### Säkerhet

- Kommandon kommer **bara** från värdens konfigurationsfiler. HYPHA-servern kan varken skicka eller ändra dem.
- På Linux vägrar agenten köra något om en fil som deklarerar plugin, eller själva den körbara filen, inte ägs av root eller förblir skrivbar för sin grupp eller för alla (en kontroll UNKNOWN anger det).
- Direkt körning, inget skal: `$`, `*`, `|` eller `;` förblir vanliga tecken. Ett pluginnamn utan sökväg söks i `/usr/lib/hypha/plugins` och sedan i de mappar där paketen ovan installerar dem (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), aldrig i `PATH`.
- Begränsad miljö (systemets `PATH`, `LANG=C`), utan agentens variabler; utdata begränsad till 64 KiB; vid tidsgräns stoppas pluginet och dess barnprocesser; högst fyra plugin samtidigt.
- På Windows: en absolut sökväg krävs; skydda agentens konfigurationsmapp med dess behörigheter (bara administratörer).

Agenter äldre än 0.14.0 läser de här posterna under nyckeln `integrations.nagios`; agenten läser den fortfarande och servern lagrar deras resultat under namnen ovan.

## Mottagning av syslog

Agenten kan ta emot loggar från dina enheter (brandväggar, switchar, routrar, NAS, skrivare) och servrar. **Avstängd som standard.**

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

- Format: RFC 3164 (BSD) och RFC 5424, rsyslogs ISO 8601-tidsstämplar; över TCP ramar med längdprefix (octet counting, RFC 6587) eller ramar som avslutas med radbrytning. En rad som inte matchar något format behåller hela sin text.
- Agenten öppnar ingen brandvägg: tillåt porten själv, och bara från dina enheter. Port 80 vägras.
- Varje rad blir en HYPHA-loggrad: källa `syslog`, tjänst = programmets namn (annars `syslog`), status från allvarlighetsgraden (0 `emergency` … 7 `debug`), taggen `syslog_host` = värdnamnet i rubriken, annars avsändarens adress. Attribut: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Tiden som sparas är mottagningstiden (en enhets klocka kan gå fel).
- Tolkningsmodeller: `parsers` anger, via adress, nätverk eller värdnamn, den modell som servern tillämpar när raden kommer in (attributet `syslog.parser`). Medföljer: `kv`, som delar upp par av typen `key=value` (`action=deny srcip=203.0.113.9` blir `@action`, `@srcip`). De vanliga tolkarna (sshd, sudo, HTTP-åtkomst) tillämpas också.
- Mätvärden: `syslog.messages` per `syslog_host` (0 för en avsändare som setts de senaste 24 timmarna och blivit tyst), `syslog.dropped` per orsak, `syslog.connections`; kontrollen `syslog.can_receive`.

Mottagna loggar söks som de andra: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modeller för brandväggar och routrar (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): se [Nätverks- och säkerhetsenheter (syslog)](/sv/docs/syslog-devices/).

## Övervakarmallar och instrumentpaneler

Familjen **Collecte générique** i övervakarkatalogen: OpenMetrics-mål onåbart, seriegräns nådd, plugin larmar, syslog-mottagning misslyckas, tyst syslog-enhet, bortfallna syslog-rader, allvarliga fel mottagna via syslog.

[Katalogen över instrumentpaneler](/sv/docs/metrics/#ready-made-dashboard-catalogue) erbjuder ”Cibles OpenMetrics”, ”node_exporter (système Linux)”, ”Serveur Prometheus”, ”Greffons” och ”Journaux reçus par syslog”.
