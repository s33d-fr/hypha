---
id: generic-collection
path: /de/docs/generic-collection/
title: "Generische Erfassung: OpenMetrics, Plugins und Syslog"
nav: OpenMetrics, Plugins, Syslog
section: Integrationen
order: 25
updated: 2026-11-23
description: Der OpenMetrics-Reader des HYPHA-Agents und seine Profile, vom Agent ausgeführte Plugins (Prüfskripte und -programme), Empfang von Syslog aus Netzwerkgeräten.
lead: "Drei Engines für alles, was keine eigene Integration hat: jede Software, die ihre Metriken im OpenMetrics-Format veröffentlicht, Ihre Prüfskripte und -programme sowie über Syslog gesendete Logs."
---
## OpenMetrics-Reader

Der Agent liest `/metrics`-Seiten im Prometheus-Exposition-Format (Text 0.0.4) oder OpenMetrics 1.0 (Text). Ein Eintrag pro Ziel, unter `integrations.openmetrics`:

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

Listen aus mehreren `conf.d`-Dateien addieren sich: eine Datei pro Anwendung. Weitere Header gehören in `headers`; `username` und `password` ergeben Basic-Authentifizierung. Header-Werte und Passwörter werden von `hypha-agent check-config` nie angezeigt.

### Wie Metriken übersetzt werden

| Prometheus-Typ | Was HYPHA erhält |
|---|---|
| Gauge, unknown | der Wert unverändert |
| Counter | eine Rate pro Sekunde (`byte_per_second` für `_bytes`), nichts beim ersten Lesen oder nach einem Reset |
| Histogram | `<name>.count` und `<name>.sum` (Raten), `<name>.avg`, Perzentile `<name>.p50`, `.p95`, `.p99`, geschätzt wie `histogram_quantile`; Buckets mit `histogram_buckets: true` |
| Summary | `<name>.count`, `<name>.sum`, `<name>.avg` und jedes veröffentlichte Quantil (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA-Name: `<namespace>.<name>` (ein Counter verliert sein Suffix `_total`) oder `<namespace>.<rename>`. Prometheus-Labels außerhalb von `labels` werden verworfen, und Serien, die sich nur durch sie unterscheiden, werden **addiert** (zum Beispiel ergibt `node_cpu_seconds_total` ohne das Label `cpu` die Zeit aller Kerne). Jede Serie trägt `instance_name` und `endpoint`.

### Kardinalitätsschutz

Über `max_series` Serien hinaus für ein Ziel (standardmäßig 2.000) behält der Agent die ersten in alphabetischer Reihenfolge, verwirft den Rest, vermerkt das im Agent-Status und im Log und veröffentlicht `openmetrics.series.dropped`. Die Monitor-Vorlage „OpenMetrics series cap reached“ warnt, wenn dies anhält.

### Eingebaute Profile

Ein Profil bringt Port, Pfad, ausgewählte Metriken, ihre Namen und die nützlichen Labels mit. Was der Eintrag ergänzt (`metrics`, `rename`, `labels`, `tags`), vervollständigt das Profil.

| Profil | Port | Metriken (Namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` nach Modus, `node.memory.*`, `node.filesystem.*` nach Mount-Punkt, `node.network.*` und `node.disk.*` nach Gerät, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` nach Code, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Neunundzwanzig weitere Profile (Consul, Vault, etcd, Traefik, Kafka über den JMX-Exporter, GitLab, Argo CD …) sind unter [Software mit Prometheus-Schnittstelle](/de/docs/prometheus-software/) beschrieben.

### Prüfung und Metriken des Agents

- `openmetrics.can_connect`: kritisch, wenn das Ziel nicht antwortet, mit einem Fehler antwortet oder eine unlesbare Exposition liefert (das Protobuf-Format wird nicht gelesen).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` pro Ziel.

## Plugins

Ein Plugin ist ein Prüfprogramm oder -skript: Es liefert einen Exit-Code (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), eine Textzeile und nach `|` Performance-Daten. Der Agent führt es in regelmäßigem Abstand aus und macht daraus eine Prüfung und Metriken:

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

- Exit-Code 0, 1, 2, 3: Prüfung `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, mit dem Tag `plugin` (dem Eintragsnamen) und dem Text des Plugins. Jeder andere Code zählt als UNKNOWN, ein Timeout als CRITICAL.
- Performance-Daten (`'label'=value[unit];warn;crit;min;max`): Metrik `plugin.perfdata` mit dem Tag `perf_label`, dazu `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, wenn das Plugin sie liefert. Umgerechnete Einheiten: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` schaltet sie ab.
- `plugin.duration`: Dauer jedes Laufs.

Plugins, die bereits für andere Monitoring-Werkzeuge geschrieben wurden, folgen dieser Konvention und laufen unverändert. Übliche Pakete: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), das offene Repository `centreon-plugins` (Perl, mit `libjson-xs-perl`).

### Sicherheit

- Befehle stammen **ausschließlich** aus den Konfigurationsdateien des Hosts. Der HYPHA-Server kann sie weder senden noch ändern.
- Unter Linux weigert sich der Agent, irgendetwas auszuführen, wenn eine Datei, die Plugins deklariert, oder die ausführbare Datei selbst nicht root gehört oder für ihre Gruppe oder für alle schreibbar bleibt (eine Prüfung UNKNOWN weist darauf hin).
- Direkte Ausführung, keine Shell: `$`, `*`, `|` oder `;` bleiben gewöhnliche Zeichen. Ein bloßer Plugin-Name wird in `/usr/lib/hypha/plugins` gesucht, dann in den Ordnern, in die die oben genannten Pakete sie installieren (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nie im `PATH`.
- Reduzierte Umgebung (System-`PATH`, `LANG=C`), ohne die Variablen des Agents; Ausgabe auf 64 KiB begrenzt; bei Timeout werden das Plugin und seine Kindprozesse gestoppt; höchstens vier Plugins gleichzeitig.
- Unter Windows: absoluter Pfad erforderlich; schützen Sie den Konfigurationsordner des Agents über seine Berechtigungen (nur Administratoren).

Agents vor 0.14.0 lesen diese Einträge unter dem Schlüssel `integrations.nagios`; der Agent liest ihn weiterhin, und der Server speichert ihre Ergebnisse unter den oben genannten Namen.

## Syslog-Empfang

Der Agent kann Logs Ihrer Geräte (Firewalls, Switches, Router, NAS, Drucker) und Server empfangen. **Standardmäßig aus.**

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

- Formate: RFC 3164 (BSD) und RFC 5424, ISO-8601-Zeitstempel von rsyslog; über TCP längenpräfixierte Frames (Octet Counting, RFC 6587) oder durch Zeilenumbruch abgeschlossene. Eine Zeile, die zu keinem Format passt, behält ihren gesamten Text.
- Der Agent öffnet keine Firewall: Geben Sie den Port selbst frei, und nur für Ihre Geräte. Port 80 wird abgelehnt.
- Jede Zeile wird zu einem HYPHA-Log: Quelle `syslog`, Service = Anwendungsname (sonst `syslog`), Status aus dem Schweregrad (0 `emergency` … 7 `debug`), Tag `syslog_host` = Hostname aus dem Header, sonst die Adresse des Absenders. Attribute: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Als Zeit gilt der Empfangszeitpunkt (die Uhr eines Geräts kann falsch gehen).
- Parsing-Modelle: `parsers` bestimmt nach Adresse, Netzwerk oder Hostname das Modell, das der Server beim Eintreffen anwendet (Attribut `syslog.parser`). Mitgeliefert: `kv`, das `key=value`-Paare zerlegt (`action=deny srcip=203.0.113.9` wird zu `@action`, `@srcip`). Die üblichen Parser (sshd, sudo, HTTP-Zugriff) greifen ebenfalls.
- Metriken: `syslog.messages` nach `syslog_host` (0 für einen in den letzten 24 Stunden gesehenen Absender, der verstummt ist), `syslog.dropped` nach Grund, `syslog.connections`; Prüfung `syslog.can_receive`.

Empfangene Logs werden wie die anderen durchsucht: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modelle für Firewalls und Router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): siehe [Netzwerk- und Sicherheitsgeräte (Syslog)](/de/docs/syslog-devices/).

## Monitor-Vorlagen und Dashboards

Familie **Collecte générique** des Monitor-Katalogs: OpenMetrics-Ziel nicht erreichbar, Serienlimit erreicht, Plugin alarmiert, Syslog-Empfang fehlerhaft, stummes Syslog-Gerät, verworfene Syslog-Zeilen, über Syslog empfangene schwere Fehler.

Der [Dashboard-Katalog](/de/docs/metrics/#katalog-fertiger-dashboards) bietet „Cibles OpenMetrics“, „node_exporter (système Linux)“, „Serveur Prometheus“, „Greffons“ und „Journaux reçus par syslog“.
