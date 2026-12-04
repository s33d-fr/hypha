---
id: generic-collection
path: /hu/docs/generic-collection/
title: Általános gyűjtés: OpenMetrics, pluginek és syslog
nav: OpenMetrics, pluginek, syslog
section: Integrációk
order: 25
updated: 2026-11-23
description: A HYPHA-ügynök OpenMetrics-olvasója és profiljai, az ügynök által futtatott pluginek (ellenőrző szkriptek és programok), syslog fogadása hálózati eszközöktől.
lead: Három motor mindenhez, aminek nincs saját integrációja: bármely szoftver, amely OpenMetrics formátumban teszi közzé a metrikáit, az ellenőrző szkriptjeid és programjaid, valamint a syslogon küldött naplók.
---
## OpenMetrics-olvasó

Az ügynök a `/metrics` oldalakat olvassa Prometheus expozíciós formátumban (text 0.0.4) vagy OpenMetrics 1.0 formátumban (text). Célpontonként egy elem az `integrations.openmetrics` alatt:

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

A több `conf.d` fájlból származó listák összeadódnak: alkalmazásonként egy fájl. A további fejlécek a `headers` alá kerülnek; a `username` és a `password` alapszintű hitelesítést ad. A fejlécértékeket és a jelszavakat a `hypha-agent check-config` soha nem jeleníti meg.

### Hogyan fordítódnak le a metrikák

| Prometheus-típus | Amit a HYPHA kap |
|---|---|
| gauge, unknown | az érték változatlanul |
| counter | másodpercenkénti ráta (`byte_per_second` a `_bytes` esetén), az első olvasásnál vagy nullázás után semmi |
| histogram | `<name>.count` és `<name>.sum` (ráták), `<name>.avg`, percentilisek: `<name>.p50`, `.p95`, `.p99`, a `histogram_quantile` módján becsülve; a bucketek a `histogram_buckets: true` beállítással |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` és minden közzétett kvantilis (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA-név: `<namespace>.<name>` (a counter elveszíti a `_total` utótagját), vagy `<namespace>.<rename>`. A `labels` listán kívüli Prometheus-címkék elmaradnak, és az csak ezekben eltérő adatsorok **összeadódnak** (például a `cpu` címke nélküli `node_cpu_seconds_total` az összes mag idejét adja). Minden adatsor viseli az `instance_name` és az `endpoint` címkét.

### Kardinalitásvédelem

Egy célpont `max_series` adatsora felett (alapértelmezés szerint 2000) az ügynök az ábécésorrend szerinti elsőket megtartja, a többit eldobja, ezt jelzi az ügynök állapotában és naplójában, és közzéteszi az `openmetrics.series.dropped` metrikát. Az „OpenMetrics series cap reached” monitorsablon figyelmeztet, ha ez tartósan fennáll.

### Beépített profilok

Egy profil hozza a portot, az útvonalat, a kiválasztott metrikákat, a nevüket és a hasznos címkéket. Amit az elem hozzáad (`metrics`, `rename`, `labels`, `tags`), kiegészíti a profilt.

| Profil | Port | Metrikák (névtér) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` módonként, `node.memory.*`, `node.filesystem.*` csatolási pontonként, `node.network.*` és `node.disk.*` eszközönként, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` kódonként, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

További huszonkilenc profilt (Consul, Vault, etcd, Traefik, Kafka a JMX exporteren át, GitLab, Argo CD…) a [Prometheust közzétevő szoftverek](/hu/docs/prometheus-software/) oldal ismertet.

### Ügynökellenőrzés és metrikák

- `openmetrics.can_connect`: kritikus, ha a célpont nem válaszol, hibával válaszol, vagy olvashatatlan expozíciót ad vissza (a protobuf formátumot a rendszer nem olvassa).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` célpontonként.

## Pluginek

A plugin egy ellenőrző program vagy szkript: kilépési kódot ad vissza (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), egy szövegsort, és a `|` után teljesítményadatokat. Az ügynök rendszeres időközönként futtatja, és ellenőrzéssé és metrikákká alakítja:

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

- Kilépési kód 0, 1, 2, 3: `plugin.check` ellenőrzés OK, WARNING, CRITICAL, UNKNOWN, `plugin` címkével (az elem neve), a plugin szövegével. Bármely más kód UNKNOWN-nak számít, az időtúllépés CRITICAL-nak.
- Teljesítményadatok (`'label'=value[unit];warn;crit;min;max`): `plugin.perfdata` metrika `perf_label` címkével, valamint `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, ha a plugin megadja őket. Átváltott egységek: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. A `perfdata: false` kikapcsolja őket.
- `plugin.duration`: az egyes futások időtartama.

Más monitorozó eszközökhöz már megírt pluginek ezt a konvenciót követik, és változtatás nélkül futnak. Szokásos csomagok: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), a nyílt `centreon-plugins` tároló (Perl, a `libjson-xs-perl` csomaggal).

### Biztonság

- A parancsok **kizárólag** a gazdagép konfigurációs fájljaiból származnak. A HYPHA-szerver sem elküldeni, sem módosítani nem tudja őket.
- Linuxon az ügynök megtagad bármilyen futtatást, ha a pluginokat deklaráló fájl vagy maga a futtatható fájl nem a root tulajdonában van, vagy a csoportja vagy mindenki számára írható marad (egy UNKNOWN ellenőrzés jelzi ezt).
- Közvetlen végrehajtás, shell nélkül: a `$`, a `*`, a `|` és a `;` közönséges karakter marad. A puszta pluginnevet a rendszer a `/usr/lib/hypha/plugins` mappában keresi, majd azokban a mappákban, ahová a fenti csomagok telepítenek (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), soha nem a `PATH` útvonalon.
- Csökkentett környezet (rendszer-`PATH`, `LANG=C`), az ügynök változói nélkül; a kimenet 64 KiB-ra korlátozott; időtúllépéskor a plugint és a gyerekeit leállítja a rendszer; egyszerre legfeljebb négy plugin fut.
- Windowson: abszolút útvonal kötelező; az ügynök konfigurációs mappáját védd a jogosultságaival (csak rendszergazdák).

A 0.14.0 előtti ügynökök ezeket az elemeket az `integrations.nagios` kulcs alatt olvassák; az ügynök ezt még mindig olvassa, a szerver pedig a fenti nevek alatt tárolja az eredményeiket.

## Syslog fogadása

Az ügynök fogadhat naplókat az eszközeidtől (tűzfalak, switchek, routerek, NAS-ok, nyomtatók) és a szervereidtől. **Alapértelmezés szerint ki van kapcsolva.**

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

- Formátumok: RFC 3164 (BSD) és RFC 5424, az rsyslog ISO 8601 időbélyegei; TCP-n hosszelőtagos keretek (octet counting, RFC 6587) vagy újsorral lezártak. Az a sor, amely egyik formátumnak sem felel meg, a teljes szövegét megtartja.
- Az ügynök nem nyit tűzfalat: a portot magad engedélyezd, és csak az eszközeidtől. A 80-as portot a rendszer elutasítja.
- Minden sor HYPHA-naplóvá válik: forrás `syslog`, szolgáltatás = az alkalmazás neve (egyébként `syslog`), állapot a súlyosságból (0 `emergency` … 7 `debug`), a `syslog_host` címke = a fejléc gazdagépneve, egyébként a küldő címe. Attribútumok: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. A megtartott idő a fogadás ideje (egy eszköz órája téves lehet).
- Értelmezési modellek: a `parsers` cím, hálózat vagy gazdagépnév alapján kijelöli azt a modellt, amelyet a szerver érkezéskor alkalmaz (`syslog.parser` attribútum). Mellékelve: a `kv`, amely a `key=value` párokat bontja (az `action=deny srcip=203.0.113.9` `@action` és `@srcip` lesz). A szokásos értelmezők (sshd, sudo, HTTP-hozzáférés) szintén érvényesek.
- Metrikák: `syslog.messages` a `syslog_host` szerint (0 az olyan küldőnél, amelyet az elmúlt 24 órában láttak, és elnémult), `syslog.dropped` ok szerint, `syslog.connections`; `syslog.can_receive` ellenőrzés.

A fogadott naplókban ugyanúgy lehet keresni, mint a többiben: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Tűzfalakhoz és routerekhez való modellek (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): lásd a [Hálózati és biztonsági eszközök (syslog)](/hu/docs/syslog-devices/) oldalt.

## Monitorsablonok és irányítópultok

A monitorkatalógus **Collecte générique** családja: elérhetetlen OpenMetrics-célpont, elért adatsorplafon, riasztó plugin, hibázó syslog-fogadás, elnémult syslog-eszköz, eldobott syslog-sorok, syslogon fogadott súlyos hibák.

Az [irányítópult-katalógus](/hu/docs/metrics/#ready-made-dashboard-catalogue) a „Cibles OpenMetrics”, a „node_exporter (système Linux)”, a „Serveur Prometheus”, a „Greffons” és a „Journaux reçus par syslog” irányítópultot kínálja.
