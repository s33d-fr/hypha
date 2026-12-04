---
id: generic-collection
path: /nb/docs/generic-collection/
title: "Generisk innsamling: OpenMetrics, plugins og syslog"
nav: OpenMetrics, plugins, syslog
section: Integrasjoner
order: 25
updated: 2026-11-23
description: HYPHA-agentens OpenMetrics-leser og profilene, plugins (kontrollskript og -programmer) kjørt av agenten, mottak av syslog fra nettverksenheter.
lead: Tre motorer for å overvåke det som ikke har noen dedikert integrasjon: all programvare som publiserer metrikkene sine i OpenMetrics-format, dine kontrollskript og -programmer, og logger sendt over syslog.
---
## OpenMetrics-leser

Agenten leser sider av typen `/metrics` i Prometheus-formatet (tekst 0.0.4) eller OpenMetrics 1.0 (tekst). Én oppføring per mål, under `integrations.openmetrics`:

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

Lister fra flere `conf.d`-filer legges sammen: én fil per applikasjon. Andre hoder settes i `headers`; `username` og `password` gir grunnleggende autentisering (basic). Hodeverdier og passord vises aldri av `hypha-agent check-config`.

### Hvordan metrikker oversettes

| Prometheus-type | Hva HYPHA mottar |
|---|---|
| gauge, unknown | verdien som den er |
| counter | en rate per sekund (`byte_per_second` for `_bytes`), ingenting ved første lesing eller etter en nullstilling |
| histogram | `<name>.count` og `<name>.sum` (rater), `<name>.avg`, persentiler `<name>.p50`, `.p95`, `.p99` estimert som `histogram_quantile`; bøtter med `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` og hver publiserte kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA-navn: `<namespace>.<name>` (en counter mister suffikset `_total`), eller `<namespace>.<rename>`. Prometheus-etiketter utenfor `labels` fjernes, og serier som bare skiller seg på dem, **summeres** (for eksempel gir `node_cpu_seconds_total` uten etiketten `cpu` tiden for alle kjerner). Hver serie bærer `instance_name` og `endpoint`.

### Vern mot kardinalitet

Utover `max_series` serier for et mål (2 000 som standard) beholder agenten de første i alfabetisk rekkefølge, forkaster resten, sier fra om det i agentens status og logg, og publiserer `openmetrics.series.dropped`. Overvåkermalen «OpenMetrics series cap reached» varsler når det varer.

### Innebygde profiler

En profil gir porten, stien, de valgte metrikkene, navnene deres og de nyttige etikettene. Det oppføringen legger til (`metrics`, `rename`, `labels`, `tags`) utfyller profilen.

| Profil | Port | Metrikker (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` etter modus, `node.memory.*`, `node.filesystem.*` etter monteringspunkt, `node.network.*` og `node.disk.*` etter enhet, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` etter kode, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Ni og tjue profiler til (Consul, Vault, etcd, Traefik, Kafka via JMX-eksportøren, GitLab, Argo CD …) er beskrevet i [Programvare som eksponerer Prometheus](/nb/docs/prometheus-software/).

### Agentkontroll og metrikker

- `openmetrics.can_connect`: kritisk når målet ikke svarer, svarer med en feil eller returnerer en uleselig eksponering (protobuf-formatet leses ikke).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` per mål.

## Plugins

En plugin er et kontrollprogram eller -skript: den returnerer en utgangskode (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), en tekstlinje og, etter `|`, ytelsesdata. Agenten kjører den med jevne mellomrom og gjør den om til en kontroll og metrikker:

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

- Utgangskode 0, 1, 2, 3: kontrollen `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, merket `plugin` (oppføringens navn), med pluginens tekst. Enhver annen kode teller som UNKNOWN, et tidsavbrudd som CRITICAL.
- Ytelsesdata (`'label'=value[unit];warn;crit;min;max`): metrikken `plugin.perfdata` merket `perf_label`, pluss `plugin.perfdata.warn`, `.crit`, `.min`, `.max` når pluginen oppgir dem. Konverterte enheter: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` slår dem av.
- `plugin.duration`: varigheten av hver kjøring.

Plugins som allerede er skrevet for andre overvåkingsverktøy, følger denne konvensjonen og kjører uendret. Vanlige pakker: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), det åpne depotet `centreon-plugins` (Perl, med `libjson-xs-perl`).

### Sikkerhet

- Kommandoer kommer **bare** fra vertens konfigurasjonsfiler. HYPHA-serveren kan verken sende eller endre dem.
- På Linux nekter agenten å kjøre noe hvis en fil som deklarerer plugins, eller selve den kjørbare filen, ikke eies av root eller kan skrives til av gruppen eller av alle (en UNKNOWN-kontroll sier fra om det).
- Direkte kjøring, uten shell: `$`, `*`, `|` eller `;` forblir vanlige tegn. Et bart plugin-navn slås opp i `/usr/lib/hypha/plugins`, deretter i mappene der pakkene ovenfor installerer dem (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), aldri i `PATH`.
- Redusert miljø (system-`PATH`, `LANG=C`), uten agentens variabler; utdata begrenset til 64 KiB; ved tidsavbrudd stoppes pluginen og underprosessene; høyst fire plugins samtidig.
- På Windows: absolutt sti kreves; beskytt agentens konfigurasjonsmappe med tillatelsene (kun administratorer).

Agenter eldre enn 0.14.0 leste disse oppføringene under nøkkelen `integrations.nagios`; agenten leser den fortsatt, og serveren lagrer resultatene deres under navnene ovenfor.

## Mottak av syslog

Agenten kan motta logger fra enhetene dine (brannmurer, svitsjer, rutere, NAS, skrivere) og serverne dine. **Av som standard.**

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

- Formater: RFC 3164 (BSD) og RFC 5424, ISO 8601-tidsstempler fra rsyslog; over TCP, rammer med lengdeprefiks (octet counting, RFC 6587) eller rammer avsluttet med linjeskift. En linje som ikke samsvarer med noe format, beholder all teksten sin.
- Agenten åpner ingen brannmur: tillat porten selv, og bare fra enhetene dine. Port 80 nektes.
- Hver linje blir en HYPHA-logg: kilde `syslog`, tjeneste = applikasjonsnavnet (ellers `syslog`), status fra alvorlighetsgraden (0 `emergency` … 7 `debug`), taggen `syslog_host` = vertsnavnet i hodet, ellers avsenderens adresse. Attributter: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Tidspunktet som beholdes, er mottakstidspunktet (klokken i en enhet kan gå feil).
- Tolkningsmodeller: `parsers` utpeker, etter adresse, nettverk eller vertsnavn, modellen serveren bruker ved ankomst (attributtet `syslog.parser`). Levert: `kv`, som deler opp `key=value`-par (`action=deny srcip=203.0.113.9` blir `@action`, `@srcip`). De vanlige tolkerne (sshd, sudo, HTTP-tilgang) gjelder også.
- Metrikker: `syslog.messages` etter `syslog_host` (0 for en avsender som er sett de siste 24 timene og har blitt stille), `syslog.dropped` etter årsak, `syslog.connections`; kontrollen `syslog.can_receive`.

Mottatte logger søkes som de andre: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modeller for brannmurer og rutere (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): se [Nettverks- og sikkerhetsenheter (syslog)](/nb/docs/syslog-devices/).

## Overvåkermaler og dashbord

Familien **Collecte générique** i overvåkerkatalogen: OpenMetrics-mål utilgjengelig, seriegrense nådd, plugin som varsler, syslog-mottak som feiler, syslog-enhet som har blitt stille, forkastede syslog-linjer, alvorlige feil mottatt over syslog.

[Dashbordkatalogen](/nb/docs/metrics/#ready-made-dashboard-catalogue) tilbyr «Cibles OpenMetrics», «node_exporter (système Linux)», «Serveur Prometheus», «Greffons» og «Journaux reçus par syslog».
