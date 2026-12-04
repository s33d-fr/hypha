---
id: integrations
path: /sl/docs/integrations/
title: Integracije sistema, spleta in pošte
nav: Sistem, splet in pošta
section: Integracije
order: 20
updated: 2026-12-02
description: "Integracije agenta HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, potrdila, SMART, senzorji, ura, posodobitve, časovniki systemd, VirtualBox, Btrfs, NFS."
lead: Agent prepozna nameščeno programsko opremo in zbira njene metrike z imeni, združljivimi z Datadog. Večina integracij se vklopi sama.
---
## Kako deluje

- `enabled: auto`: integracija se vklopi po prvem uspešnem branju. Programska oprema odsotna: stanje „odsotna“, brez preverjanja, nov poskus vsakih 10 minut.
- `enabled: true` integracijo vsili, `enabled: false` jo izklopi.
- Vsaka integracija objavi preverjanje `<name>.can_connect` in nikoli ne pokvari agenta, če orodja ni.
- Stanje vsake je prikazano v **Nastavitve › Agenti**.

Nastavitve so pod `integrations.<name>` v [konfiguraciji](/sl/docs/configuration/). Zbirke podatkov imajo svojo stran: [Zbirke podatkov](/sl/docs/databases/).

## Spletni strežniki in uravnoteževalniki obremenitve

| Integracija | Vir | Glavne metrike | Aktivacija |
|---|---|---|---|
| `nginx` | stran `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` in `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | samodejno |
| `haproxy` | skrbniški vtič (`show stat`) ali stran CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | samodejno |
| `iis` (Windows) | števci zmogljivosti | `iis.requests_per_s`, `iis.current_connections` | samodejno |

Za nginx stran stanja odprite samo za povratno zanko:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Dnevniki dostopov nginx, Apache in HAProxy se razčlenijo ob prihodu: metoda, pot, koda HTTP, trajanje, naslov odjemalca. Glejte [Dnevniki](/sl/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn in Supervisor ter PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper in Ceph imajo namenske sonde: glejte [Aplikacije in storitve](/sl/docs/applications-and-services/).

Jenkins, GitHub (in GitHub Enterprise Cloud), register Zot in Odoo: glejte [CI, forgi in poslovne aplikacije](/sl/docs/ci-forges-and-business-apps/).

## DNS

`bind` bere statistični kanal JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), sicer `rndc status`. Metrike: `bind.queries` po vrsti, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` po coni, `bind.recursive_clients`.

Pi-hole, AdGuard Home in Unbound ter Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg in restic imajo svojo stran: [Omrežje, shramba in varnostne kopije](/sl/docs/network-storage-backups/).

Freebox in Livebox (branje usmerjevalnika samo za branje) ter obramba gostitelja (vrata, ki poslušajo, spodletele overitve, spletno tipanje) imajo svojo stran: [Usmerjevalniki in obramba](/sl/docs/boxes-and-defense/).

## Pošta

| Integracija | Vir | Metrike in preverjanja |
|---|---|---|
| `postfix` | `postqueue -j` in dnevniki dostave | `postfix.queue.size` po čakalni vrsti (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokalna stran `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` po ukrepu, `rspamd.connections` |
| `exchange` (Windows) | števci zmogljivosti | `exchange.queue.<state>` po transportni shrambi, `exchange.database.mounted` (in preverjanje), `exchange.imap.connections`; preverjanja za zastrupljena in zadržana sporočila |

Za preverjanje pošte od konca do konca (pozdrav SMTP, IMAP, pošiljanje in nato prevzem, SPF, DKIM, DMARC, črni seznami) glejte [sintetične teste pošte](/sl/docs/synthetics/#mail).

## Varnost in dostop

- `openvpn`: datoteke stanja (strežnik: povezani odjemalci; odjemalec: prepustnost tunela): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Datoteka, zamrznjena 10 minut, postavi `openvpn.can_connect` na kritično.
- `fail2ban`: `fail2ban-client status`, prebran vsakih 5 minut: `fail2ban.banned`, `fail2ban.failed` po zaporu (jail).
- Dnevniki overitve: vrstice `sshd`, `sudo`, `su` in `fail2ban` se analizirajo ob prihodu (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Nanje se opira predloga „Napad z grobo silo na SSH“.
- `ssh`: razpoložljivost in pozdrav strežnikov SSH, brez overitve (agent prebere pozdrav, pošlje svojega in zapre; strežnik zabeleži povezavo, zaprto pred overitvijo). Eno preverjanje `ssh.can_connect` na cilj: kritično, če vrata ne odgovorijo ali ne govorijo SSH, opozorilo, če pozdrav ne ustreza `expect_banner` ali napoveduje protokol 1; metrika `ssh.response_time`. Neaktivno, dokler ni podan noben cilj:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST upravitelja Wazuh (vrata 55000), z računom API z vlogo `readonly` (`url`, `username`, `password`, `insecure: true` za njegovo samopodpisano potrdilo). Demoni upravitelja (`wazuh.manager.daemons`: kritično, če je analysisd, remoted, wazuh-db, modulesd … ustavljen), agenti po stanju povezave (`wazuh.agents`, oznaka `status`), prejeti, obdelani in zavrženi dogodki, zapisani alarmi, zasedenost čakalnih vrst analysisd in remoted, seje in bajti remoted.
- `suricata`: datoteka `eve.json` (privzeto `/var/log/suricata/eve.json`), ki ji sledimo ob rasti: zadnji zapis `stats` (zajeti in zavrženi paketi, delež zavrženih `suricata.capture.drop_rate`, dekodiranje, tokovi, TCP, zaznavanje, tokovi po aplikacijskem protokolu, pomnilnik) in alarmi, šteti po resnosti in ukrepu (`suricata.alerts`). Preverjanje `suricata.can_read`: kritično, če je zadnji zapis `stats` starejši od `stale_after` (5 min; Suricata ustavljena ali `stats` manjka med vrstami `eve-log`). Ob prvem prehodu se prebere le zadnjih 4 MiB datoteke.

## Potrdila

`x509` nadzoruje potrdila, nameščena na gostitelju: `tls.cert.days_left` in preverjanje `tls.cert.expiry` (opozorilo pod 21 dni, kritično pod 7 dni), prebrano vsako uro.

- Privzeto prebrane poti: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Odkrivanje (`discover`, privzeto vklopljeno): potrdila, ki jih navajajo Apache, nginx, Postfix, Dovecot in HAProxy.
- Windows: shramba računalnika (`stores: [My]`), brez potrdil, ki jih je nadomestilo novejše, ali tistih, ki so potekla pred več kot 30 dnevi.

Stran **Potrdila** v vmesniku zbere vsako potrdilo, ki so ga zbrali agenti in sintetični testi, razvrščeno po poteku.

## Strojna oprema in sistem

| Integracija | Vir | Metrike in preverjanja |
|---|---|---|
| `smart` | `smartctl`, vsakih 30 min, brez zbujanja diska v mirovanju | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` ali `ntpq`; `w32tm` v Windows | `ntp.offset`, preverjanje `ntp.in_sync` |
| `updates` | predpomnilnik upravitelja paketov (brez `apt update`), prebran vsako uro | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: preverjanje `windows.updates.pending` |
| `systemd_timers` | `systemctl` | preverjanje `systemd.timer`: kritično, če je zadnji zagon spodletel, opozorilo, če aktivni časovnik ni stekel dve obdobji |
| `virtualbox` | `VirtualBox.xml` računov in procesi | `virtualbox.vms.running`, `.total`, preverjanje `virtualbox.vm.running` za VM s samodejnim zagonom |
| `btrfs` | `/sys/fs/btrfs` (števci napak: jedro 5.14 in novejše, sicer `btrfs device stats`) | po priklopljenem datotečnem sistemu: `btrfs.allocated`, `.used`, `.usage` po vrsti (`usage_type`) in profilu (`replication_type`), `btrfs.unallocated` in `.unallocated.pct`, `btrfs.device.errors`; preverjanje `btrfs.health`: kritično, če naprava manjka, opozorilo, če števci napak niso nič |
| `nfs` | odjemalec: `/proc/1/mountstats`; strežnik: `/proc/net/rpc/nfsd` | odjemalec, po priklopu: operacije, prebrani in zapisani bajti, povprečni časi obhoda in izvajanja, ponovna pošiljanja, časovne omejitve, uporaba; preverjanje `nfs.mount` (kritično, če `statfs` ne odgovori v `timeout`, 5 s: obešen priklop). Strežnik: niti nfsd, klici RPC in napačni klici, bajti, operacije po različici, izvozi; preverjanje `nfs.server` |

Strežnik NFS v vsebniku hrani svojo statistiko v lastnem omrežnem imenskem prostoru: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` omeji spremljane priklope (vzorci).

## Procesi, vrata in strani

Brez posebne integracije agent lahko preveri tudi:

- da je proces prisoten (`checks.processes`): preverjanje `process.up` in metrika `process.count`;
- stran HTTP (`checks.http`) ali vrata TCP (`checks.tcp`), iz omrežja gostitelja.

## Vaše lastne metrike

Agent posluša StatsD v obliki DogStatsD na `127.0.0.1:8125/udp`, agregira v 15 sekundah in vse pošlje kot običajne metrike:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Za aplikacijo, ki že objavlja metrike OpenMetrics, skripte ali programe za preverjanje (vtičnike) ali dnevnike, poslane prek syslog, glejte [Splošno zbiranje](/sl/docs/generic-collection/).

Števci (`c`) postanejo vsote, merilniki (`g`) vrednosti, časovniki (`ms`, `h`) porazdelitve (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Za metrike OpenTelemetry glejte [Sledi](/sl/docs/traces/).
