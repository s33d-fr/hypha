---
id: generic-collection
path: /sl/docs/generic-collection/
title: "Splošno zbiranje: OpenMetrics, vtičniki in syslog"
nav: OpenMetrics, vtičniki, syslog
section: Integracije
order: 25
updated: 2026-11-23
description: Bralnik OpenMetrics agenta HYPHA in njegovi profili, vtičniki (preverjevalne skripte in programi), ki jih zažene agent, sprejem syslog iz omrežnih naprav.
lead: "Trije mehanizmi za nadzor tistega, za kar ni namenske integracije: vsaka programska oprema, ki objavlja metrike v obliki OpenMetrics, vaše preverjevalne skripte in programi ter dnevniki, poslani prek syslog."
---
## Bralnik OpenMetrics

Agent bere strani `/metrics` v obliki Prometheus exposition (besedilo 0.0.4) ali OpenMetrics 1.0 (besedilo). Ena vrstica na cilj, pod `integrations.openmetrics`:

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

Seznami iz več datotek `conf.d` se seštevajo: ena datoteka na aplikacijo. Druge glave gredo v `headers`; `username` in `password` dasta osnovno overitev. Vrednosti glav in gesla `hypha-agent check-config` nikoli ne prikaže.

### Kako se metrike prevedejo

| Vrsta Prometheus | Kaj prejme HYPHA |
|---|---|
| gauge, unknown | vrednost, kakršna je |
| counter | stopnja na sekundo (`byte_per_second` za `_bytes`), nič ob prvem branju ali po ponastavitvi |
| histogram | `<name>.count` in `<name>.sum` (stopnji), `<name>.avg`, percentili `<name>.p50`, `.p95`, `.p99`, ocenjeni kot `histogram_quantile`; vedra z `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` in vsak objavljeni kvantil (`0.5` → `p50`, `0.999` → `p99_9`) |

Ime HYPHA: `<namespace>.<name>` (counter izgubi pripono `_total`) ali `<namespace>.<rename>`. Oznake Prometheus zunaj `labels` se zavržejo, serije, ki se razlikujejo le po njih, pa se **seštejejo** (na primer `node_cpu_seconds_total` brez oznake `cpu` da čas vseh jeder). Vsaka serija nosi `instance_name` in `endpoint`.

### Varovalo kardinalnosti

Preko `max_series` serij za cilj (privzeto 2.000) agent obdrži prve po abecednem redu, ostale zavrže, to zapiše v stanje in dnevnik agenta ter objavi `openmetrics.series.dropped`. Predloga monitorja „OpenMetrics series cap reached“ opozori, ko to traja.

### Vgrajeni profili

Profil prinese vrata, pot, izbrane metrike, njihova imena in uporabne oznake. Kar vrstica doda (`metrics`, `rename`, `labels`, `tags`), profil dopolni.

| Profil | Vrata | Metrike (imenski prostor) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` po načinu, `node.memory.*`, `node.filesystem.*` po priklopni točki, `node.network.*` in `node.disk.*` po napravi, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` po kodi, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Še devetindvajset profilov (Consul, Vault, etcd, Traefik, Kafka prek izvoznika JMX, GitLab, Argo CD …) je opisanih v [Programska oprema, ki izpostavlja Prometheus](/sl/docs/prometheus-software/).

### Preverjanje in metrike agenta

- `openmetrics.can_connect`: kritično, ko cilj ne odgovori, odgovori z napako ali vrne neberljiv izpis (oblika protobuf se ne bere).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` na cilj.

## Vtičniki

Vtičnik je preverjevalni program ali skripta: vrne izhodno kodo (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), vrstico besedila in za `|` podatke o zmogljivosti. Agent ga zaganja v rednih presledkih in ga pretvori v preverjanje in metrike:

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

- Izhodna koda 0, 1, 2, 3: preverjanje `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, z oznako `plugin` (ime vrstice), z besedilom vtičnika. Vsaka druga koda šteje kot UNKNOWN, časovna omejitev kot CRITICAL.
- Podatki o zmogljivosti (`'label'=value[unit];warn;crit;min;max`): metrika `plugin.perfdata` z oznako `perf_label`, poleg tega `plugin.perfdata.warn`, `.crit`, `.min`, `.max`, kadar jih vtičnik poda. Pretvorjene enote: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` jih izklopi.
- `plugin.duration`: trajanje vsakega zagona.

Vtičniki, že napisani za druga orodja za nadzor, upoštevajo to konvencijo in tečejo nespremenjeni. Običajni paketi: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), odprto skladišče `centreon-plugins` (Perl, z `libjson-xs-perl`).

### Varnost

- Ukazi prihajajo **samo** iz konfiguracijskih datotek gostitelja. Strežnik HYPHA jih ne more ne poslati ne spremeniti.
- V Linuxu agent noče zagnati ničesar, če datoteka, ki navaja vtičnike, ali sama izvedljiva datoteka ni v lasti uporabnika root ali je zapisljiva za skupino ali za vse (preverjanje UNKNOWN to sporoči).
- Neposredno izvajanje, brez lupine: `$`, `*`, `|` ali `;` ostanejo navadni znaki. Golo ime vtičnika se išče v `/usr/lib/hypha/plugins`, nato v mapah, kamor ga namestijo zgornji paketi (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nikoli v `PATH`.
- Zmanjšano okolje (sistemski `PATH`, `LANG=C`), brez spremenljivk agenta; izpis omejen na 64 KiB; ob časovni omejitvi se vtičnik in njegovi otroci ustavijo; hkrati največ štirje vtičniki.
- V Windows: obvezna absolutna pot; mapo konfiguracije agenta zaščitite z njenimi dovoljenji (samo skrbniki).

Agenti pred 0.14.0 so te vrstice brali pod ključem `integrations.nagios`; agent ga še vedno bere, strežnik pa shrani njihove rezultate pod zgornjimi imeni.

## Sprejem syslog

Agent lahko prejema dnevnike iz vaših naprav (požarni zidovi, stikala, usmerjevalniki, NAS, tiskalniki) in strežnikov. **Privzeto izklopljeno.**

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

- Oblike: RFC 3164 (BSD) in RFC 5424, časovni žigi ISO 8601 rsyslog; prek TCP okviri z dolžinsko predpono (štetje oktetov, RFC 6587) ali zaključeni z novo vrstico. Vrstica, ki ne ustreza nobeni obliki, ohrani vse svoje besedilo.
- Agent ne odpira požarnega zidu: vrata dovolite sami, in to samo iz svojih naprav. Vrata 80 so zavrnjena.
- Vsaka vrstica postane dnevnik HYPHA: vir `syslog`, storitev = ime aplikacije (sicer `syslog`), stanje iz resnosti (0 `emergency` … 7 `debug`), oznaka `syslog_host` = ime gostitelja iz glave, sicer naslov pošiljatelja. Atributi: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Ohranjen čas je čas sprejema (ura naprave je lahko napačna).
- Modeli razčlenjevanja: `parsers` po naslovu, omrežju ali imenu gostitelja določi model, ki ga strežnik uporabi ob prihodu (atribut `syslog.parser`). Priložen: `kv`, ki razdeli pare `key=value` (`action=deny srcip=203.0.113.9` postane `@action`, `@srcip`). Uporabljajo se tudi običajni razčlenjevalniki (sshd, sudo, dostop HTTP).
- Metrike: `syslog.messages` po `syslog_host` (0 za pošiljatelja, videnega v zadnjih 24 urah, ki je utihnil), `syslog.dropped` po razlogu, `syslog.connections`; preverjanje `syslog.can_receive`.

Prejeti dnevniki se iščejo kot drugi: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modeli za požarne zidove in usmerjevalnike (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): glejte [Omrežne in varnostne naprave (syslog)](/sl/docs/syslog-devices/).

## Predloge monitorjev in nadzorne plošče

Družina **Collecte générique** kataloga monitorjev: cilj OpenMetrics nedosegljiv, dosežena omejitev serij, vtičnik sproža alarm, sprejem syslog spodleta, naprava syslog molči, zavržene vrstice syslog, hude napake, prejete prek syslog.

[Katalog nadzornih plošč](/sl/docs/metrics/#ready-made-dashboard-catalogue) ponuja „Cibles OpenMetrics“,„node_exporter (système Linux)“,„Serveur Prometheus“,„Greffons“ in „Journaux reçus par syslog“.
