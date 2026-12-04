---
id: generic-collection
path: /nl/docs/generic-collection/
title: "Generieke verzameling: OpenMetrics, plug-ins en syslog"
nav: OpenMetrics, plug-ins, syslog
section: Integraties
order: 25
updated: 2026-11-23
description: De OpenMetrics-lezer van de HYPHA-agent en zijn profielen, plug-ins (controlescripts en -programma’s) die de agent uitvoert, en het ontvangen van syslog van netwerkapparaten.
lead: "Drie motoren om te monitoren wat geen eigen integratie heeft: elke software die haar metrieken in OpenMetrics-formaat publiceert, je controlescripts en -programma’s, en logboeken die via syslog worden verstuurd."
---
## OpenMetrics-lezer

De agent leest `/metrics`-pagina’s in het Prometheus-expositieformaat (tekst 0.0.4) of OpenMetrics 1.0 (tekst). Eén item per doel, onder `integrations.openmetrics`:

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

Lijsten uit meerdere bestanden in `conf.d` worden opgeteld: één bestand per applicatie. Andere headers komen in `headers`; `username` en `password` geven basisauthenticatie. Headerwaarden en wachtwoorden worden nooit getoond door `hypha-agent check-config`.

### Hoe metrieken worden vertaald

| Prometheus-type | Wat HYPHA ontvangt |
|---|---|
| gauge, unknown | de waarde zoals ze is |
| counter | een snelheid per seconde (`byte_per_second` voor `_bytes`), niets bij de eerste uitlezing of na een reset |
| histogram | `<name>.count` en `<name>.sum` (snelheden), `<name>.avg`, percentielen `<name>.p50`, `.p95`, `.p99` geschat zoals `histogram_quantile`; buckets met `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` en elk gepubliceerd kwantiel (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA-naam: `<namespace>.<name>` (een counter verliest zijn achtervoegsel `_total`), of `<namespace>.<rename>`. Prometheus-labels buiten `labels` worden weggelaten en reeksen die alleen daarin verschillen, worden **opgeteld** (bijvoorbeeld `node_cpu_seconds_total` zonder het label `cpu` geeft de tijd van alle kernen). Elke reeks draagt `instance_name` en `endpoint`.

### Bescherming tegen cardinaliteit

Boven `max_series` reeksen voor een doel (standaard 2.000) houdt de agent de eerste in alfabetische volgorde, laat de rest vallen, meldt dat in de status en het logboek van de agent en publiceert `openmetrics.series.dropped`. Het monitorsjabloon “OpenMetrics-reeksenlimiet bereikt” waarschuwt wanneer dat aanhoudt.

### Ingebouwde profielen

Een profiel brengt de poort, het pad, de geselecteerde metrieken, hun namen en de nuttige labels mee. Wat het item toevoegt (`metrics`, `rename`, `labels`, `tags`) vult het profiel aan.

| Profiel | Poort | Metrieken (naamruimte) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` per modus, `node.memory.*`, `node.filesystem.*` per koppelpunt, `node.network.*` en `node.disk.*` per apparaat, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` per code, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Negenentwintig andere profielen (Consul, Vault, etcd, Traefik, Kafka via de JMX-exporter, GitLab, Argo CD…) worden beschreven in [Software die Prometheus aanbiedt](/nl/docs/prometheus-software/).

### Controle en metrieken van de agent

- `openmetrics.can_connect`: kritiek wanneer het doel niet antwoordt, met een fout antwoordt of een onleesbare expositie teruggeeft (het protobuf-formaat wordt niet gelezen).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` per doel.

## Plug-ins

Een plug-in is een controleprogramma of -script: het geeft een afsluitcode terug (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), een tekstregel en, na `|`, prestatiegegevens. De agent voert het met regelmatige tussenpozen uit en zet het om in een controle en metrieken:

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

- Afsluitcode 0, 1, 2, 3: controle `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, getagd met `plugin` (de naam van het item), met de tekst van de plug-in. Elke andere code telt als UNKNOWN, een time-out als CRITICAL.
- Prestatiegegevens (`'label'=value[unit];warn;crit;min;max`): metriek `plugin.perfdata` getagd met `perf_label`, plus `plugin.perfdata.warn`, `.crit`, `.min`, `.max` wanneer de plug-in ze geeft. Omgezette eenheden: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` schakelt ze uit.
- `plugin.duration`: duur van elke uitvoering.

Plug-ins die al voor andere monitoringtools zijn geschreven, volgen deze conventie en draaien ongewijzigd. Gebruikelijke pakketten: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), de open repository `centreon-plugins` (Perl, met `libjson-xs-perl`).

### Beveiliging

- Opdrachten komen **uitsluitend** uit de configuratiebestanden van de host. De HYPHA-server kan ze niet versturen en niet wijzigen.
- Op Linux weigert de agent iets uit te voeren als een bestand dat plug-ins declareert, of het uitvoerbare bestand zelf, niet van root is of beschrijfbaar blijft voor zijn groep of voor iedereen (een controle UNKNOWN meldt dat).
- Directe uitvoering, geen shell: `$`, `*`, `|` of `;` blijven gewone tekens. Een kale plug-innaam wordt gezocht in `/usr/lib/hypha/plugins` en daarna in de mappen waar de bovenstaande pakketten ze installeren (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nooit in `PATH`.
- Beperkte omgeving (`PATH` van het systeem, `LANG=C`), zonder de variabelen van de agent; uitvoer beperkt tot 64 KiB; bij een time-out worden de plug-in en zijn kindprocessen gestopt; maximaal vier plug-ins tegelijk.
- Op Windows: een absoluut pad is vereist; bescherm de configuratiemap van de agent met zijn rechten (alleen beheerders).

Agents van vóór 0.14.0 lezen deze items onder de sleutel `integrations.nagios`; de agent leest die nog steeds en de server slaat hun resultaten op onder de bovenstaande namen.

## Syslog ontvangen

De agent kan logboeken ontvangen van je apparaten (firewalls, switches, routers, NAS-systemen, printers) en servers. **Standaard uit.**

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

- Formaten: RFC 3164 (BSD) en RFC 5424, ISO 8601-tijdstempels van rsyslog; via TCP frames met lengteprefix (octet counting, RFC 6587) of frames die op een nieuwe regel eindigen. Een regel die met geen enkel formaat overeenkomt, behoudt al zijn tekst.
- De agent opent geen firewall: sta de poort zelf toe, en alleen vanaf je apparaten. Poort 80 wordt geweigerd.
- Elke regel wordt een HYPHA-logboekregel: bron `syslog`, service = naam van de applicatie (anders `syslog`), status afgeleid van de ernst (0 `emergency` … 7 `debug`), tag `syslog_host` = hostnaam uit de header, anders het adres van de afzender. Attributen: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. De bewaarde tijd is het ontvangsttijdstip (de klok van een apparaat kan verkeerd staan).
- Parsingmodellen: `parsers` wijst, op adres, netwerk of hostnaam, het model aan dat de server bij binnenkomst toepast (attribuut `syslog.parser`). Meegeleverd: `kv`, dat paren `key=value` splitst (`action=deny srcip=203.0.113.9` wordt `@action`, `@srcip`). De gebruikelijke parsers (sshd, sudo, HTTP-toegang) gelden ook.
- Metrieken: `syslog.messages` per `syslog_host` (0 voor een afzender die in de afgelopen 24 uur is gezien en stil is geworden), `syslog.dropped` per reden, `syslog.connections`; controle `syslog.can_receive`.

Ontvangen logboeken doorzoek je zoals de andere: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modellen voor firewalls en routers (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): zie [Netwerk- en beveiligingsapparaten (syslog)](/nl/docs/syslog-devices/).

## Monitorsjablonen en dashboards

Familie **Collecte générique** van de monitorcatalogus: OpenMetrics-doel onbereikbaar, reeksenlimiet bereikt, plug-in alarmeert, syslog-ontvangst mislukt, stil syslog-apparaat, weggevallen syslog-regels, ernstige fouten ontvangen via syslog.

De [dashboardcatalogus](/nl/docs/metrics/#ready-made-dashboard-catalogue) biedt “Cibles OpenMetrics”, “node_exporter (système Linux)”, “Serveur Prometheus”, “Greffons” en “Journaux reçus par syslog”.
