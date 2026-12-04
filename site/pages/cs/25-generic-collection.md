---
id: generic-collection
path: /cs/docs/generic-collection/
title: "Obecný sběr: OpenMetrics, pluginy a syslog"
nav: OpenMetrics, pluginy, syslog
section: Integrace
order: 25
updated: 2026-11-23
description: Čtečka OpenMetrics agenta HYPHA a její profily, pluginy (kontrolní skripty a programy) spouštěné agentem, příjem syslogu ze síťových zařízení.
lead: "Tři nástroje pro sledování toho, co nemá vlastní integraci: jakýkoli software publikující své metriky ve formátu OpenMetrics, vaše kontrolní skripty a programy a záznamy odesílané přes syslog."
---
## Čtečka OpenMetrics

Agent čte stránky `/metrics` ve formátu Prometheus exposition (text 0.0.4) nebo OpenMetrics 1.0 (text). Jedna položka na cíl pod `integrations.openmetrics`:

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

Seznamy z několika souborů `conf.d` se sčítají: jeden soubor na aplikaci. Další hlavičky patří do `headers`; `username` a `password` zajišťují základní ověření. Hodnoty hlaviček a hesla `hypha-agent check-config` nikdy nezobrazuje.

### Jak se metriky převádějí

| Typ Prometheus | Co HYPHA přijímá |
|---|---|
| gauge, unknown | hodnota beze změny |
| counter | rychlost za sekundu (`byte_per_second` pro `_bytes`), nic při prvním čtení ani po resetu |
| histogram | `<name>.count` a `<name>.sum` (rychlosti), `<name>.avg`, percentily `<name>.p50`, `.p95`, `.p99` odhadnuté jako `histogram_quantile`; buckety s `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` a každý publikovaný kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

Název v HYPHA: `<namespace>.<name>` (counter ztrácí příponu `_total`) nebo `<namespace>.<rename>`. Popisky Prometheus mimo `labels` se zahazují a řady, které se liší jen jimi, se **sčítají** (například `node_cpu_seconds_total` bez popisku `cpu` dává čas všech jader). Každá řada nese `instance_name` a `endpoint`.

### Ochrana kardinality

Nad `max_series` řad na cíl (výchozí 2 000) agent ponechá prvních několik v abecedním pořadí, zbytek zahodí, uvede to ve stavu a záznamu agenta a publikuje `openmetrics.series.dropped`. Šablona monitoru „Dosažen strop řad OpenMetrics“ upozorní, pokud stav trvá.

### Vestavěné profily

Profil přináší port, cestu, vybrané metriky, jejich názvy a užitečné popisky. To, co přidá položka (`metrics`, `rename`, `labels`, `tags`), profil doplňuje.

| Profil | Port | Metriky (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` podle režimu, `node.memory.*`, `node.filesystem.*` podle přípojného bodu, `node.network.*` a `node.disk.*` podle zařízení, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` podle kódu, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Dalších dvacet devět profilů (Consul, Vault, etcd, Traefik, Kafka přes exportér JMX, GitLab, Argo CD…) je popsáno v části [Software vystavující Prometheus](/cs/docs/prometheus-software/).

### Kontrola a metriky agenta

- `openmetrics.can_connect`: kritická, když cíl neodpovídá, odpoví chybou nebo vrátí nečitelný výstup (formát protobuf se nečte).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` pro každý cíl.

## Pluginy

Plugin je kontrolní program nebo skript: vrací návratový kód (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), řádek textu a za `|` výkonnostní data. Agent jej spouští v pravidelném intervalu a mění jej na kontrolu a metriky:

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

- Návratový kód 0, 1, 2, 3: kontrola `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, označená štítkem `plugin` (název položky), s textem pluginu. Jakýkoli jiný kód se počítá jako UNKNOWN, vypršení časového limitu jako CRITICAL.
- Výkonnostní data (`'label'=value[unit];warn;crit;min;max`): metrika `plugin.perfdata` se štítkem `perf_label` a navíc `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, pokud je plugin uvádí. Převáděné jednotky: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` je vypne.
- `plugin.duration`: doba trvání každého spuštění.

Pluginy již napsané pro jiné monitorovací nástroje se řídí toutéž konvencí a běží beze změny. Obvyklé balíčky: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), otevřený repozitář `centreon-plugins` (Perl, s `libjson-xs-perl`).

### Zabezpečení

- Příkazy pocházejí **výhradně** z konfiguračních souborů hostitele. Server HYPHA je nemůže ani poslat, ani změnit.
- V Linuxu agent odmítne cokoli spustit, pokud soubor deklarující pluginy nebo samotný spustitelný soubor nepatří uživateli root nebo zůstává zapisovatelný skupinou či všemi (kontrola UNKNOWN to oznámí).
- Přímé spuštění, bez shellu: `$`, `*`, `|` nebo `;` zůstávají běžnými znaky. Holý název pluginu se hledá v `/usr/lib/hypha/plugins`, poté ve složkách, kam jej instalují výše uvedené balíčky (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nikdy v `PATH`.
- Omezené prostředí (systémová `PATH`, `LANG=C`), bez proměnných agenta; výstup omezen na 64 KiB; při vypršení časového limitu se plugin a jeho potomci zastaví; nejvýše čtyři pluginy současně.
- Ve Windows: vyžaduje se absolutní cesta; složku s konfigurací agenta chraňte jejími oprávněními (jen správci).

Agenti před verzí 0.14.0 čtou tyto položky pod klíčem `integrations.nagios`; agent jej stále čte a server ukládá jejich výsledky pod výše uvedenými názvy.

## Příjem syslogu

Agent může přijímat záznamy z vašich zařízení (firewally, switche, routery, NAS, tiskárny) a serverů. **Ve výchozím stavu vypnuto.**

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

- Formáty: RFC 3164 (BSD) a RFC 5424, časové značky ISO 8601 z rsyslogu; přes TCP rámce s předponou délky (octet counting, RFC 6587) nebo ukončené novým řádkem. Řádek, který neodpovídá žádnému formátu, si ponechá celý svůj text.
- Agent neotevírá žádný firewall: port povolte sami, a to jen pro svá zařízení. Port 80 je odmítnut.
- Každý řádek se stane záznamem HYPHA: zdroj `syslog`, služba = název aplikace (jinak `syslog`), stav podle závažnosti (0 `emergency` … 7 `debug`), štítek `syslog_host` = název hostitele z hlavičky, jinak adresa odesílatele. Atributy: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Zachovaný čas je čas příjmu (hodiny zařízení mohou jít špatně).
- Modely zpracování: `parsers` určuje podle adresy, sítě nebo názvu hostitele model, který server použije při příchodu (atribut `syslog.parser`). Dodávaný: `kv`, který rozděluje dvojice `key=value` (`action=deny srcip=203.0.113.9` se stane `@action`, `@srcip`). Použijí se i obvyklé parsery (sshd, sudo, přístup HTTP).
- Metriky: `syslog.messages` podle `syslog_host` (0 pro odesílatele viděného za posledních 24 hodin, který zmlkl), `syslog.dropped` podle důvodu, `syslog.connections`; kontrola `syslog.can_receive`.

Přijaté záznamy se vyhledávají jako ostatní: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modely pro firewally a routery (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): viz [Síťová a bezpečnostní zařízení (syslog)](/cs/docs/syslog-devices/).

## Šablony monitorů a řídicí panely

Rodina **Collecte générique** v katalogu monitorů: cíl OpenMetrics nedostupný, dosažen strop řad, plugin vyvolává výstrahu, příjem syslogu selhává, mlčící zařízení syslog, zahozené řádky syslogu, závažné chyby přijaté přes syslog.

[Katalog řídicích panelů](/cs/docs/metrics/#ready-made-dashboard-catalogue) nabízí „Cibles OpenMetrics“, „node_exporter (système Linux)“, „Serveur Prometheus“, „Greffons“ a „Journaux reçus par syslog“.
