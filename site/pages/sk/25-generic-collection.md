---
id: generic-collection
path: /sk/docs/generic-collection/
title: "Všeobecný zber: OpenMetrics, pluginy a syslog"
nav: OpenMetrics, pluginy, syslog
section: Integrácie
order: 25
updated: 2026-11-23
description: Čítačka OpenMetrics agenta HYPHA a jej profily, pluginy (kontrolné skripty a programy) spúšťané agentom, príjem syslogu zo sieťových zariadení.
lead: "Tri nástroje na sledovanie toho, čo nemá vlastnú integráciu: akýkoľvek softvér publikujúci svoje metriky vo formáte OpenMetrics, vaše kontrolné skripty a programy a záznamy odosielané cez syslog."
---
## Čítačka OpenMetrics

Agent číta stránky `/metrics` vo formáte Prometheus exposition (text 0.0.4) alebo OpenMetrics 1.0 (text). Jedna položka na cieľ pod `integrations.openmetrics`:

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

Zoznamy z niekoľkých súborov `conf.d` sa sčítavajú: jeden súbor na aplikáciu. Ďalšie hlavičky patria do `headers`; `username` a `password` zabezpečujú základné overenie. Hodnoty hlavičiek a heslá `hypha-agent check-config` nikdy nezobrazuje.

### Ako sa metriky prevádzajú

| Typ Prometheus | Čo HYPHA prijíma |
|---|---|
| gauge, unknown | hodnota bez zmeny |
| counter | rýchlosť za sekundu (`byte_per_second` pre `_bytes`), nič pri prvom čítaní ani po resete |
| histogram | `<name>.count` a `<name>.sum` (rýchlosti), `<name>.avg`, percentily `<name>.p50`, `.p95`, `.p99` odhadnuté ako `histogram_quantile`; buckety s `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` a každý publikovaný kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

Názov v HYPHA: `<namespace>.<name>` (counter stráca príponu `_total`) alebo `<namespace>.<rename>`. Popisky Prometheus mimo `labels` sa zahadzujú a rady, ktoré sa líšia len nimi, sa **sčítavajú** (napríklad `node_cpu_seconds_total` bez popisku `cpu` dáva čas všetkých jadier). Každý rad nesie `instance_name` a `endpoint`.

### Ochrana kardinality

Nad `max_series` radov na cieľ (predvolene 2 000) agent ponechá prvých niekoľko v abecednom poradí, zvyšok zahodí, uvedie to v stave a zázname agenta a publikuje `openmetrics.series.dropped`. Šablóna monitora „Dosiahnutý strop radov OpenMetrics“ upozorní, ak stav trvá.

### Vstavané profily

Profil prináša port, cestu, vybrané metriky, ich názvy a užitočné popisky. To, čo pridá položka (`metrics`, `rename`, `labels`, `tags`), profil dopĺňa.

| Profil | Port | Metriky (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` podľa režimu, `node.memory.*`, `node.filesystem.*` podľa prípojného bodu, `node.network.*` a `node.disk.*` podľa zariadenia, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` podľa kódu, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Ďalších dvadsaťdeväť profilov (Consul, Vault, etcd, Traefik, Kafka cez exportér JMX, GitLab, Argo CD…) je opísaných v časti [Softvér vystavujúci Prometheus](/sk/docs/prometheus-software/).

### Kontrola a metriky agenta

- `openmetrics.can_connect`: kritická, keď cieľ neodpovedá, odpovie chybou alebo vráti nečitateľný výstup (formát protobuf sa nečíta).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` pre každý cieľ.

## Pluginy

Plugin je kontrolný program alebo skript: vracia návratový kód (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), riadok textu a za `|` výkonnostné údaje. Agent ho spúšťa v pravidelnom intervale a mení ho na kontrolu a metriky:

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

- Návratový kód 0, 1, 2, 3: kontrola `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, označená štítkom `plugin` (názov položky), s textom pluginu. Akýkoľvek iný kód sa počíta ako UNKNOWN, vypršanie časového limitu ako CRITICAL.
- Výkonnostné údaje (`'label'=value[unit];warn;crit;min;max`): metrika `plugin.perfdata` so štítkom `perf_label` a navyše `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, ak ich plugin uvádza. Prevádzané jednotky: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` ich vypne.
- `plugin.duration`: trvanie každého spustenia.

Pluginy už napísané pre iné monitorovacie nástroje sa riadia rovnakou konvenciou a bežia bez zmeny. Obvyklé balíčky: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), otvorený repozitár `centreon-plugins` (Perl, s `libjson-xs-perl`).

### Zabezpečenie

- Príkazy pochádzajú **výhradne** z konfiguračných súborov hostiteľa. Server HYPHA ich nemôže ani poslať, ani zmeniť.
- V Linuxe agent odmietne čokoľvek spustiť, ak súbor deklarujúci pluginy alebo samotný spustiteľný súbor nepatrí používateľovi root alebo zostáva zapisovateľný skupinou či všetkými (kontrola UNKNOWN to oznámi).
- Priame spustenie, bez shellu: `$`, `*`, `|` alebo `;` zostávajú bežnými znakmi. Holý názov pluginu sa hľadá v `/usr/lib/hypha/plugins`, potom v priečinkoch, kam ho inštalujú vyššie uvedené balíčky (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nikdy v `PATH`.
- Obmedzené prostredie (systémová `PATH`, `LANG=C`), bez premenných agenta; výstup obmedzený na 64 KiB; pri vypršaní časového limitu sa plugin a jeho potomkovia zastavia; najviac štyri pluginy súčasne.
- Vo Windowse: vyžaduje sa absolútna cesta; priečinok s konfiguráciou agenta chráňte jeho oprávneniami (len správcovia).

Agenti pred verziou 0.14.0 čítajú tieto položky pod kľúčom `integrations.nagios`; agent ho stále číta a server ukladá ich výsledky pod vyššie uvedenými názvami.

## Príjem syslogu

Agent môže prijímať záznamy z vašich zariadení (firewally, switche, routery, NAS, tlačiarne) a serverov. **Predvolene vypnuté.**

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

- Formáty: RFC 3164 (BSD) a RFC 5424, časové značky ISO 8601 z rsyslogu; cez TCP rámce s predponou dĺžky (octet counting, RFC 6587) alebo ukončené novým riadkom. Riadok, ktorý nezodpovedá žiadnemu formátu, si ponechá celý svoj text.
- Agent neotvára žiadny firewall: port povoľte sami, a to len pre svoje zariadenia. Port 80 je odmietnutý.
- Každý riadok sa stane záznamom HYPHA: zdroj `syslog`, služba = názov aplikácie (inak `syslog`), stav podľa závažnosti (0 `emergency` … 7 `debug`), štítok `syslog_host` = názov hostiteľa z hlavičky, inak adresa odosielateľa. Atribúty: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Zachovaný čas je čas príjmu (hodiny zariadenia môžu ísť zle).
- Modely spracovania: `parsers` určuje podľa adresy, siete alebo názvu hostiteľa model, ktorý server použije pri príchode (atribút `syslog.parser`). Dodávaný: `kv`, ktorý rozdeľuje dvojice `key=value` (`action=deny srcip=203.0.113.9` sa stane `@action`, `@srcip`). Použijú sa aj obvyklé parsery (sshd, sudo, prístup HTTP).
- Metriky: `syslog.messages` podľa `syslog_host` (0 pre odosielateľa videného za posledných 24 hodín, ktorý zmĺkol), `syslog.dropped` podľa dôvodu, `syslog.connections`; kontrola `syslog.can_receive`.

Prijaté záznamy sa vyhľadávajú ako ostatné: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modely pre firewally a routery (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): pozrite [Sieťové a bezpečnostné zariadenia (syslog)](/sk/docs/syslog-devices/).

## Šablóny monitorov a prístrojové panely

Rodina **Collecte générique** v katalógu monitorov: cieľ OpenMetrics nedostupný, dosiahnutý strop radov, plugin vyvoláva výstrahu, príjem syslogu zlyháva, mlčiace zariadenie syslog, zahodené riadky syslogu, závažné chyby prijaté cez syslog.

[Katalóg prístrojových panelov](/sk/docs/metrics/#ready-made-dashboard-catalogue) ponúka „Cibles OpenMetrics“, „node_exporter (système Linux)“, „Serveur Prometheus“, „Greffons“ a „Journaux reçus par syslog“.
