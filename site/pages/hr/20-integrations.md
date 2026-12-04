---
id: integrations
path: /hr/docs/integrations/
title: Integracije sustava, weba i pošte
nav: Sustav, web i pošta
section: Integracije
order: 20
updated: 2026-12-02
description: "Integracije HYPHA agenta: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certifikati, SMART, senzori, sat, ažuriranja, systemd timeri, VirtualBox, Btrfs, NFS."
lead: Agent prepoznaje instalirani softver i prikuplja njegove metrike s nazivima kompatibilnima s Datadogom. Većina se integracija uključuje sama.
---
## Kako radi

- `enabled: auto`: integracija se uključuje nakon prvog uspješnog čitanja. Softver odsutan: stanje „odsutna“, bez provjere, novi pokušaj svakih 10 minuta.
- `enabled: true` nameće integraciju, `enabled: false` je isključuje.
- Svaka integracija objavljuje provjeru `<name>.can_connect` i nikad ne kvari agenta ako alata nema.
- Stanje svake prikazuje se u **Postavke › Agenti**.

Postavke idu pod `integrations.<name>` u [konfiguraciji](/hr/docs/configuration/). Baze podataka imaju vlastitu stranicu: [Baze podataka](/hr/docs/databases/).

## Web poslužitelji i balanseri opterećenja

| Integracija | Izvor | Glavne metrike | Aktivacija |
|---|---|---|---|
| `nginx` | stranica `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` i `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | automatski |
| `haproxy` | admin socket (`show stat`) ili CSV stranica | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | automatski |
| `iis` (Windows) | brojači performansi | `iis.requests_per_s`, `iis.current_connections` | automatski |

Za nginx stranicu stanja otvorite samo za loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Dnevnici pristupa nginxa, Apachea i HAProxyja parsiraju se pri dolasku: metoda, putanja, HTTP kôd, trajanje, adresa klijenta. Pogledajte [Dnevnici](/hr/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn i Supervisor, kao i PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper i Ceph, imaju namjenske sonde: pogledajte [Aplikacije i servisi](/hr/docs/applications-and-services/).

Jenkins, GitHub (i GitHub Enterprise Cloud), registar Zot i Odoo: pogledajte [CI, forgeovi i poslovne aplikacije](/hr/docs/ci-forges-and-business-apps/).

## DNS

`bind` čita JSON statistički kanal (`statistics-channels { inet 127.0.0.1 port 8053; };`), inače `rndc status`. Metrike: `bind.queries` po vrsti, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` po zoni, `bind.recursive_clients`.

Pi-hole, AdGuard Home i Unbound, kao i Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg i restic, imaju vlastitu stranicu: [Mreža, pohrana i sigurnosne kopije](/hr/docs/network-storage-backups/).

Freebox i Livebox (čitanje routera samo za čitanje) te obrana hosta (otvoreni portovi, neuspjele autentifikacije, web sondiranje) imaju vlastitu stranicu: [Routeri i obrana](/hr/docs/boxes-and-defense/).

## Pošta

| Integracija | Izvor | Metrike i provjere |
|---|---|---|
| `postfix` | `postqueue -j` i dnevnici isporuke | `postfix.queue.size` po redu (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokalna stranica `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` po radnji, `rspamd.connections` |
| `exchange` (Windows) | brojači performansi | `exchange.queue.<state>` po transportnom spremištu, `exchange.database.mounted` (i provjera), `exchange.imap.connections`; provjere za otrovne i obustavljene poruke |

Za provjeru pošte od kraja do kraja (SMTP banner, IMAP, slanje pa preuzimanje, SPF, DKIM, DMARC, crne liste) pogledajte [sintetičke testove pošte](/hr/docs/synthetics/#mail).

## Sigurnost i pristup

- `openvpn`: datoteke stanja (poslužitelj: spojeni klijenti; klijent: propusnost tunela): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Datoteka zamrznuta 10 minuta postavlja `openvpn.can_connect` na kritično.
- `fail2ban`: `fail2ban-client status`, čitan svakih 5 minuta: `fail2ban.banned`, `fail2ban.failed` po jailu.
- Dnevnici autentifikacije: retci `sshd`, `sudo`, `su` i `fail2ban` analiziraju se pri dolasku (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Na njima se temelji predložak „SSH brute-force napad“.
- `ssh`: dostupnost i banner SSH poslužitelja, bez autentifikacije (agent čita banner, šalje svoj i zatvara; poslužitelj bilježi vezu zatvorenu prije autentifikacije). Jedna provjera `ssh.can_connect` po cilju: kritično ako port ne odgovara ili ne govori SSH, upozorenje ako banner ne odgovara `expect_banner` ili najavljuje protokol 1; metrika `ssh.response_time`. Neaktivno dok se ne zadaju ciljevi:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST API Wazuh managera (port 55000), s API računom s ulogom `readonly` (`url`, `username`, `password`, `insecure: true` za njegov samopotpisani certifikat). Daemoni managera (`wazuh.manager.daemons`: kritično ako su analysisd, remoted, wazuh-db, modulesd … zaustavljeni), agenti po stanju veze (`wazuh.agents`, oznaka `status`), primljeni, obrađeni i odbačeni događaji, zapisani alarmi, popunjenost redova analysisd i remoted, sesije i bajtovi remoted.
- `suricata`: datoteka `eve.json` (prema zadanim postavkama `/var/log/suricata/eve.json`), praćena dok raste: posljednji zapis `stats` (zahvaćeni i odbačeni paketi, udio odbačenih `suricata.capture.drop_rate`, dekodiranje, tokovi, TCP, detekcija, tokovi po aplikacijskom protokolu, memorija) i alarmi prebrojani po ozbiljnosti i radnji (`suricata.alerts`). Provjera `suricata.can_read`: kritično ako je posljednji zapis `stats` stariji od `stale_after` (5 min; Suricata zaustavljena ili `stats` nedostaje među tipovima `eve-log`). Pri prvom prolazu čita se samo posljednjih 4 MiB datoteke.

## Certifikati

`x509` nadzire certifikate instalirane na hostu: `tls.cert.days_left` i provjeru `tls.cert.expiry` (upozorenje ispod 21 dan, kritično ispod 7 dana), čitano svakog sata.

- Prema zadanim postavkama čitane putanje: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Otkrivanje (`discover`, prema zadanim postavkama uključeno): certifikati koje navode Apache, nginx, Postfix, Dovecot i HAProxy.
- Windows: pohrana računala (`stores: [My]`), bez certifikata zamijenjenih novijim ili isteklih prije više od 30 dana.

Stranica **Certifikati** u sučelju okuplja svaki certifikat koji su prikupili agenti i sintetički testovi, poredan po isteku.

## Hardver i sustav

| Integracija | Izvor | Metrike i provjere |
|---|---|---|
| `smart` | `smartctl`, svakih 30 min, bez buđenja usnulog diska | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` ili `ntpq`; `w32tm` na Windowsu | `ntp.offset`, provjera `ntp.in_sync` |
| `updates` | predmemorija upravitelja paketa (bez `apt update`), čitana svakog sata | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: provjera `windows.updates.pending` |
| `systemd_timers` | `systemctl` | provjera `systemd.timer`: kritično ako je zadnje izvođenje neuspjelo, upozorenje ako aktivni timer nije radio dva razdoblja |
| `virtualbox` | `VirtualBox.xml` računa i procesi | `virtualbox.vms.running`, `.total`, provjera `virtualbox.vm.running` za VM-ove s automatskim pokretanjem |
| `btrfs` | `/sys/fs/btrfs` (brojači pogrešaka: jezgra 5.14 i novija, inače `btrfs device stats`) | po montiranom datotečnom sustavu: `btrfs.allocated`, `.used`, `.usage` po tipu (`usage_type`) i profilu (`replication_type`), `btrfs.unallocated` i `.unallocated.pct`, `btrfs.device.errors`; provjera `btrfs.health`: kritično ako uređaj nedostaje, upozorenje ako brojači pogrešaka nisu nula |
| `nfs` | klijent: `/proc/1/mountstats`; poslužitelj: `/proc/net/rpc/nfsd` | klijent, po montiranju: operacije, pročitani i zapisani bajtovi, prosječna vremena obilaska i izvođenja, ponovna slanja, istekla vremena, korištenje; provjera `nfs.mount` (kritično ako `statfs` ne odgovori unutar `timeout`, 5 s: zablokirano montiranje). Poslužitelj: nfsd dretve, RPC pozivi i neispravni pozivi, bajtovi, operacije po verziji, izvozi; provjera `nfs.server` |

NFS poslužitelj u spremniku čuva svoju statistiku u vlastitom mrežnom imenskom prostoru: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` ograničava praćena montiranja (obrasci).

## Procesi, portovi i stranice

Bez ikakve posebne integracije agent može provjeravati i:

- je li proces prisutan (`checks.processes`): provjera `process.up` i metrika `process.count`;
- HTTP stranicu (`checks.http`) ili TCP port (`checks.tcp`), iz mreže hosta.

## Vaše vlastite metrike

Agent sluša StatsD u DogStatsD formatu na `127.0.0.1:8125/udp`, agregira tijekom 15 sekundi i sve šalje kao uobičajene metrike:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Za aplikaciju koja već objavljuje OpenMetrics metrike, skripte ili programe za provjeru (dodatke) ili dnevnike poslane preko syslog-a, pogledajte [Generičko prikupljanje](/hr/docs/generic-collection/).

Brojači (`c`) postaju zbrojevi, mjerači (`g`) vrijednosti, timeri (`ms`, `h`) distribucije (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Za OpenTelemetry metrike pogledajte [Tragovi](/hr/docs/traces/).
