---
id: generic-collection
path: /hr/docs/generic-collection/
title: "Generičko prikupljanje: OpenMetrics, dodaci i syslog"
nav: OpenMetrics, dodaci, syslog
section: Integracije
order: 25
updated: 2026-11-23
description: OpenMetrics čitač HYPHA agenta i njegovi profili, dodaci (skripte i programi za provjeru) koje pokreće agent, primanje syslog poruka s mrežnih uređaja.
lead: "Tri mehanizma za nadzor onoga za što nema namjenske integracije: svaki softver koji objavljuje metrike u formatu OpenMetrics, vaše skripte i programi za provjeru te dnevnici poslani preko syslog-a."
---
## OpenMetrics čitač

Agent čita stranice `/metrics` u formatu Prometheus exposition (tekst 0.0.4) ili OpenMetrics 1.0 (tekst). Jedan unos po cilju, pod `integrations.openmetrics`:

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

Popisi iz više datoteka `conf.d` zbrajaju se: jedna datoteka po aplikaciji. Ostala zaglavlja idu u `headers`; `username` i `password` daju osnovnu autentifikaciju. Vrijednosti zaglavlja i lozinke `hypha-agent check-config` nikad ne prikazuje.

### Kako se metrike prevode

| Prometheus tip | Što HYPHA prima |
|---|---|
| gauge, unknown | vrijednost kakva jest |
| counter | stopa u sekundi (`byte_per_second` za `_bytes`), ništa pri prvom čitanju ili nakon resetiranja |
| histogram | `<name>.count` i `<name>.sum` (stope), `<name>.avg`, percentili `<name>.p50`, `.p95`, `.p99` procijenjeni kao `histogram_quantile`; bucketi s `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` i svaki objavljeni kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA naziv: `<namespace>.<name>` (counter gubi sufiks `_total`) ili `<namespace>.<rename>`. Prometheus oznake izvan `labels` odbacuju se, a serije koje se razlikuju samo po njima **zbrajaju se** (na primjer `node_cpu_seconds_total` bez oznake `cpu` daje vrijeme svih jezgri). Svaka serija nosi `instance_name` i `endpoint`.

### Zaštita kardinalnosti

Iznad `max_series` serija za cilj (prema zadanim postavkama 2.000) agent zadržava prve po abecednom redu, ostale odbacuje, to bilježi u stanju i dnevniku agenta i objavljuje `openmetrics.series.dropped`. Predložak monitora „OpenMetrics series cap reached“ upozorava kad to potraje.

### Ugrađeni profili

Profil donosi port, putanju, odabrane metrike, njihove nazive i korisne oznake. Ono što unos dodaje (`metrics`, `rename`, `labels`, `tags`) nadopunjuje profil.

| Profil | Port | Metrike (imenski prostor) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` po načinu, `node.memory.*`, `node.filesystem.*` po točki montiranja, `node.network.*` i `node.disk.*` po uređaju, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` po kodu, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Još dvadeset i devet profila (Consul, Vault, etcd, Traefik, Kafka preko JMX exportera, GitLab, Argo CD …) opisano je u [Softver koji izlaže Prometheus](/hr/docs/prometheus-software/).

### Provjera i metrike agenta

- `openmetrics.can_connect`: kritično kad cilj ne odgovara, odgovara pogreškom ili vraća nečitljiv izlaz (protobuf format se ne čita).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` po cilju.

## Dodaci

Dodatak je program ili skripta za provjeru: vraća izlazni kôd (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), redak teksta i, nakon `|`, podatke o performansama. Agent ga pokreće u redovitim razmacima i pretvara u provjeru i metrike:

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

- Izlazni kôd 0, 1, 2, 3: provjera `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, s oznakom `plugin` (naziv unosa), s tekstom dodatka. Svaki drugi kôd računa se kao UNKNOWN, istek vremena kao CRITICAL.
- Podaci o performansama (`'label'=value[unit];warn;crit;min;max`): metrika `plugin.perfdata` s oznakom `perf_label`, uz `plugin.perfdata.warn`, `.crit`, `.min`, `.max` kad ih dodatak daje. Pretvorene jedinice: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` ih isključuje.
- `plugin.duration`: trajanje svakog pokretanja.

Dodaci već napisani za druge alate za nadzor slijede ovu konvenciju i rade nepromijenjeni. Uobičajeni paketi: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), otvoreni repozitorij `centreon-plugins` (Perl, s `libjson-xs-perl`).

### Sigurnost

- Naredbe dolaze **isključivo** iz konfiguracijskih datoteka hosta. HYPHA poslužitelj ih ne može ni poslati ni promijeniti.
- Na Linuxu agent odbija pokrenuti bilo što ako datoteka koja navodi dodatke ili sama izvršna datoteka nije u vlasništvu korisnika root ili je zapisiva za grupu ili za sve (provjera UNKNOWN to javlja).
- Izravno izvođenje, bez ljuske: `$`, `*`, `|` ili `;` ostaju obični znakovi. Goli naziv dodatka traži se u `/usr/lib/hypha/plugins`, zatim u mapama u koje ga instaliraju gornji paketi (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nikad u `PATH`.
- Reducirano okruženje (sistemski `PATH`, `LANG=C`), bez varijabli agenta; izlaz ograničen na 64 KiB; pri isteku vremena dodatak i njegovi potomci se zaustavljaju; istodobno najviše četiri dodatka.
- Na Windowsu: obvezna apsolutna putanja; zaštitite mapu konfiguracije agenta njezinim dozvolama (samo administratori).

Agenti prije 0.14.0 čitali su te unose pod ključem `integrations.nagios`; agent ga i dalje čita, a poslužitelj pohranjuje njihove rezultate pod gornjim nazivima.

## Primanje syslog poruka

Agent može primati dnevnike s vaših uređaja (vatrozidi, switchevi, routeri, NAS, pisači) i poslužitelja. **Prema zadanim postavkama isključeno.**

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

- Formati: RFC 3164 (BSD) i RFC 5424, ISO 8601 vremenske oznake rsyslog-a; preko TCP-a okviri s prefiksom duljine (brojanje okteta, RFC 6587) ili završeni novim retkom. Redak koji ne odgovara nijednom formatu zadržava sav svoj tekst.
- Agent ne otvara vatrozid: port dopustite sami, i to samo s vaših uređaja. Port 80 se odbija.
- Svaki redak postaje HYPHA dnevnik: izvor `syslog`, servis = naziv aplikacije (inače `syslog`), status iz ozbiljnosti (0 `emergency` … 7 `debug`), oznaka `syslog_host` = naziv hosta iz zaglavlja, inače adresa pošiljatelja. Atributi: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Zadržano vrijeme je vrijeme primitka (sat uređaja može biti pogrešan).
- Modeli parsiranja: `parsers` po adresi, mreži ili nazivu hosta određuje model koji poslužitelj primjenjuje pri dolasku (atribut `syslog.parser`). Isporučen: `kv`, koji razdvaja parove `key=value` (`action=deny srcip=203.0.113.9` postaje `@action`, `@srcip`). Primjenjuju se i uobičajeni parseri (sshd, sudo, HTTP pristup).
- Metrike: `syslog.messages` po `syslog_host` (0 za pošiljatelja viđenog u posljednja 24 sata koji je utihnuo), `syslog.dropped` po razlogu, `syslog.connections`; provjera `syslog.can_receive`.

Primljeni dnevnici pretražuju se kao ostali: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modeli za vatrozide i routere (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): pogledajte [Mrežni i sigurnosni uređaji (syslog)](/hr/docs/syslog-devices/).

## Predlošci monitora i nadzorne ploče

Obitelj **Collecte générique** kataloga monitora: OpenMetrics cilj nedostupan, dosegnuto ograničenje serija, dodatak alarmira, primanje syslog poruka ne uspijeva, uređaj syslog šuti, odbačeni syslog reci, teške pogreške primljene preko syslog-a.

[Katalog nadzornih ploča](/hr/docs/metrics/#ready-made-dashboard-catalogue) nudi „Cibles OpenMetrics“, „node_exporter (système Linux)“, „Serveur Prometheus“, „Greffons“ i „Journaux reçus par syslog“.
