---
id: generic-collection
path: /ro/docs/generic-collection/
title: Colectare generică: OpenMetrics, plugin-uri și syslog
nav: OpenMetrics, plugin-uri, syslog
section: Integrări
order: 25
updated: 2026-11-23
description: Cititorul OpenMetrics al agentului HYPHA și profilurile lui, plugin-urile (scripturi și programe de verificare) rulate de agent, primirea syslog de la dispozitive de rețea.
lead: Trei motoare pentru tot ce nu are o integrare dedicată: orice software care își publică metricile în format OpenMetrics, scripturile și programele tale de verificare și jurnalele trimise prin syslog.
---
## Cititor OpenMetrics

Agentul citește paginile `/metrics` în formatul de expunere Prometheus (text 0.0.4) sau OpenMetrics 1.0 (text). O intrare pe țintă, sub `integrations.openmetrics`:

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

Listele din mai multe fișiere `conf.d` se adună: un fișier pe aplicație. Alte anteturi se pun în `headers`; `username` și `password` dau autentificare de bază. Valorile antetelor și parolele nu sunt afișate niciodată de `hypha-agent check-config`.

### Cum sunt traduse metricile

| Tip Prometheus | Ce primește HYPHA |
|---|---|
| gauge, unknown | valoarea ca atare |
| counter | o rată pe secundă (`byte_per_second` pentru `_bytes`), nimic la prima citire sau după o resetare |
| histogram | `<name>.count` și `<name>.sum` (rate), `<name>.avg`, percentile `<name>.p50`, `.p95`, `.p99` estimate ca `histogram_quantile`; bucket-urile cu `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` și fiecare cuantilă publicată (`0.5` → `p50`, `0.999` → `p99_9`) |

Nume HYPHA: `<namespace>.<name>` (un counter pierde sufixul `_total`) sau `<namespace>.<rename>`. Etichetele Prometheus din afara `labels` sunt eliminate, iar seriile care diferă doar prin ele sunt **adunate** (de exemplu `node_cpu_seconds_total` fără eticheta `cpu` dă timpul tuturor nucleelor). Fiecare serie poartă `instance_name` și `endpoint`.

### Protecția cardinalității

Peste `max_series` serii pentru o țintă (implicit 2000), agentul le păstrează pe primele în ordine alfabetică, le elimină pe restul, o spune în starea și în jurnalul agentului și publică `openmetrics.series.dropped`. Șablonul de monitor „OpenMetrics series cap reached” avertizează când situația durează.

### Profiluri integrate

Un profil aduce portul, calea, metricile selectate, numele lor și etichetele utile. Ce adaugă intrarea (`metrics`, `rename`, `labels`, `tags`) completează profilul.

| Profil | Port | Metrici (spațiu de nume) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` pe mod, `node.memory.*`, `node.filesystem.*` pe punct de montare, `node.network.*` și `node.disk.*` pe dispozitiv, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` pe cod, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Alte douăzeci și nouă de profiluri (Consul, Vault, etcd, Traefik, Kafka prin JMX exporter, GitLab, Argo CD…) sunt descrise în [Software care expune Prometheus](/ro/docs/prometheus-software/).

### Verificarea agentului și metrici

- `openmetrics.can_connect`: critică dacă ținta nu răspunde, răspunde cu o eroare sau returnează o expunere ilizibilă (formatul protobuf nu este citit).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` pe țintă.

## Plugin-uri

Un plugin este un program sau un script de verificare: returnează un cod de ieșire (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), o linie de text și, după `|`, date de performanță. Agentul îl rulează la intervale regulate și îl transformă într-o verificare și în metrici:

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

- Cod de ieșire 0, 1, 2, 3: verificarea `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, cu eticheta `plugin` (numele intrării), cu textul pluginului. Orice alt cod se numără ca UNKNOWN, o expirare ca CRITICAL.
- Date de performanță (`'label'=value[unit];warn;crit;min;max`): metrica `plugin.perfdata` cu eticheta `perf_label`, plus `plugin.perfdata.warn`, `.crit`, `.min`, `.max` când pluginul le dă. Unități convertite: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` le dezactivează.
- `plugin.duration`: durata fiecărei rulări.

Plugin-urile deja scrise pentru alte unelte de monitorizare urmează această convenție și rulează neschimbate. Pachete obișnuite: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), depozitul deschis `centreon-plugins` (Perl, cu `libjson-xs-perl`).

### Securitate

- Comenzile vin **doar** din fișierele de configurare ale gazdei. Serverul HYPHA nu le poate nici trimite, nici schimba.
- Pe Linux, agentul refuză să ruleze orice dacă un fișier care declară plugin-uri sau executabilul însuși nu aparține lui root ori rămâne inscriptibil de grupul lui sau de toată lumea (o verificare UNKNOWN o spune).
- Execuție directă, fără shell: `$`, `*`, `|` sau `;` rămân caractere obișnuite. Un nume de plugin simplu este căutat în `/usr/lib/hypha/plugins`, apoi în dosarele în care îl instalează pachetele de mai sus (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), niciodată în `PATH`.
- Mediu redus (`PATH` de sistem, `LANG=C`), fără variabilele agentului; ieșire limitată la 64 KiB; la expirare, pluginul și copiii lui sunt opriți; cel mult patru plugin-uri în același timp.
- Pe Windows: cale absolută obligatorie; protejează dosarul de configurare al agentului prin permisiunile lui (doar administratori).

Agenții anteriori versiunii 0.14.0 citesc aceste intrări sub cheia `integrations.nagios`; agentul o citește în continuare, iar serverul stochează rezultatele lor sub numele de mai sus.

## Primirea syslog

Agentul poate primi jurnale de la dispozitivele tale (firewall-uri, switch-uri, routere, NAS-uri, imprimante) și de la servere. **Dezactivată implicit.**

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

- Formate: RFC 3164 (BSD) și RFC 5424, marcaje de timp ISO 8601 ale rsyslog; prin TCP, cadre cu prefix de lungime (octet counting, RFC 6587) sau terminate prin linie nouă. O linie care nu se potrivește cu niciun format își păstrează tot textul.
- Agentul nu deschide niciun firewall: permite singur portul, și doar de la dispozitivele tale. Portul 80 este refuzat.
- Fiecare linie devine un jurnal HYPHA: sursa `syslog`, serviciu = numele aplicației (altfel `syslog`), stare din severitate (0 `emergency` … 7 `debug`), eticheta `syslog_host` = numele de gazdă din antet, altfel adresa expeditorului. Atribute: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Ora păstrată este ora primirii (ceasul unui dispozitiv poate fi greșit).
- Modele de analiză: `parsers` desemnează, după adresă, rețea sau nume de gazdă, modelul pe care serverul îl aplică la sosire (atributul `syslog.parser`). Livrat: `kv`, care desparte perechile `key=value` (`action=deny srcip=203.0.113.9` devine `@action`, `@srcip`). Analizoarele obișnuite (sshd, sudo, acces HTTP) se aplică și ele.
- Metrici: `syslog.messages` pe `syslog_host` (0 pentru un expeditor văzut în ultimele 24 de ore care a tăcut), `syslog.dropped` pe motiv, `syslog.connections`; verificarea `syslog.can_receive`.

Jurnalele primite se caută ca toate celelalte: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modele pentru firewall-uri și routere (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): vezi [Dispozitive de rețea și de securitate (syslog)](/ro/docs/syslog-devices/).

## Șabloane de monitoare și panouri de control

Familia **Collecte générique** din catalogul de monitoare: țintă OpenMetrics inaccesibilă, plafon de serii atins, plugin care alertează, primire syslog defectă, dispozitiv syslog tăcut, linii syslog abandonate, erori grave primite prin syslog.

[Catalogul de panouri de control](/ro/docs/metrics/#ready-made-dashboard-catalogue) oferă „Cibles OpenMetrics”, „node_exporter (système Linux)”, „Serveur Prometheus”, „Greffons” și „Journaux reçus par syslog”.
