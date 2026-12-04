---
id: integrations
path: /hu/docs/integrations/
title: Rendszer-, web- és levelezési integrációk
nav: Rendszer, web és levelezés
section: Integrációk
order: 20
updated: 2026-12-02
description: A HYPHA-ügynök integrációi: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, tanúsítványok, SMART, szenzorok, óra, frissítések, systemd-időzítők, VirtualBox, Btrfs, NFS.
lead: Az ügynök felismeri a telepített szoftvert, és a metrikáit a Datadoggal kompatibilis nevekkel gyűjti. A legtöbb integráció magától bekapcsol.
---
## Hogyan működik

- `enabled: auto`: az integráció az első sikeres olvasás után bekapcsol. Ha a szoftver hiányzik: „hiányzik” állapot, nincs ellenőrzés, új próbálkozás 10 percenként.
- Az `enabled: true` kikényszeríti az integrációt, az `enabled: false` kikapcsolja.
- Minden integráció közzétesz egy `<name>.can_connect` ellenőrzést, és soha nem töri meg az ügynököt, ha az eszköz hiányzik.
- Mindegyik állapota a **Beállítások › Ügynökök** oldalon látszik.

A beállítások az `integrations.<name>` alá kerülnek [a konfigurációban](/hu/docs/configuration/). Az adatbázisoknak saját oldaluk van: [Adatbázisok](/hu/docs/databases/).

## Webszerverek és terheléselosztók

| Integráció | Forrás | Fő metrikák | Aktiválás |
|---|---|---|---|
| `nginx` | `stub_status` oldal | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` és `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | admin socket (`show stat`) vagy CSV-oldal | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | teljesítményszámlálók | `iis.requests_per_s`, `iis.current_connections` | auto |

Az nginxnél az állapotoldalt csak a loopback felé nyisd meg:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Az nginx, az Apache és a HAProxy hozzáférési naplóit a rendszer érkezéskor értelmezi: metódus, útvonal, HTTP-kód, időtartam, kliens címe. Lásd a [Naplók](/hu/docs/logs/#parsing-on-arrival) oldalt.

A PHP-FPM, a Varnish, a Squid, a Lighttpd, a Gunicorn és a Supervisor, valamint a PowerDNS, az OpenLDAP, a Keycloak, a Nexus, a Harbor, a ZooKeeper és a Ceph külön szondákkal rendelkezik: lásd az [Alkalmazások és szolgáltatások](/hu/docs/applications-and-services/) oldalt.

A Jenkins, a GitHub (és a GitHub Enterprise Cloud), a Zot registry és az Odoo: lásd a [CI, forge-ok és üzleti alkalmazások](/hu/docs/ci-forges-and-business-apps/) oldalt.

## DNS

A `bind` a JSON statisztikai csatornát olvassa (`statistics-channels { inet 127.0.0.1 port 8053; };`), ennek hiányában az `rndc status` parancsot. Metrikák: `bind.queries` típusonként, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` zónánként, `bind.recursive_clients`.

A Pi-hole, az AdGuard Home és az Unbound, valamint a Caddy, a MinIO, a Mosquitto, a Proxmox Backup Server, a Borg és a restic külön oldalon szerepel: [Hálózat, tárolás és mentések](/hu/docs/network-storage-backups/).

A Freebox és a Livebox (csak olvasási jogú routerolvasás), valamint a gazdagép védelme (figyelő portok, hitelesítési hibák, webes szondázás) külön oldalon szerepel: [Routerek és védelem](/hu/docs/boxes-and-defense/).

## Levelezés

| Integráció | Forrás | Metrikák és ellenőrzések |
|---|---|---|
| `postfix` | `postqueue -j` és kézbesítési naplók | `postfix.queue.size` soronként (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | helyi `/stat` oldal | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` műveletenként, `rspamd.connections` |
| `exchange` (Windows) | teljesítményszámlálók | `exchange.queue.<state>` szállítási tárolónként, `exchange.database.mounted` (és ellenőrzés), `exchange.imap.connections`; ellenőrzések a mérgező és a felfüggesztett üzenetekre |

A levelezés végpontok közötti ellenőrzéséhez (SMTP-banner, IMAP, küldés majd lekérés, SPF, DKIM, DMARC, tiltólisták) lásd a [levelezési szintetikus teszteket](/hu/docs/synthetics/#mail).

## Biztonság és hozzáférés

- `openvpn`: állapotfájlok (szerver: csatlakozott kliensek; kliens: alagút-átbocsátás): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Egy 10 percig befagyott fájl kritikusra állítja az `openvpn.can_connect` értékét.
- `fail2ban`: `fail2ban-client status`, 5 percenként olvasva: `fail2ban.banned`, `fail2ban.failed` jailenként.
- Hitelesítési naplók: az `sshd`, `sudo`, `su` és `fail2ban` sorokat a rendszer érkezéskor elemzi (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Az „SSH-brute-force támadás” sablon ezekre épül.
- `ssh`: SSH-szerverek elérhetősége és bannere, hitelesítés nélkül (az ügynök elolvassa a bannert, elküldi a sajátját, és lezár; a szerver naplózza a hitelesítés előtt lezárt kapcsolatot). Célpontonként egy `ssh.can_connect` ellenőrzés: kritikus, ha a port nem válaszol vagy nem SSH-t beszél, figyelmeztetés, ha a banner nem felel meg az `expect_banner` értéknek vagy az 1-es protokollt hirdeti; metrika: `ssh.response_time`. Inaktív, amíg célpontokat nem adsz meg:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: a Wazuh manager REST API-ja (55000-es port), a `readonly` szerepű API-fiókkal (`url`, `username`, `password`, `insecure: true` az önaláírt tanúsítványához). A manager démonjai (`wazuh.manager.daemons`: kritikus, ha az analysisd, a remoted, a wazuh-db, a modulesd… leállt), az ügynökök kapcsolati állapot szerint (`wazuh.agents`, `status` címke), a fogadott, feldolgozott és eldobott események, az írt riasztások, az analysisd és a remoted sorainak kihasználtsága, a remoted munkamenetei és bájtjai.
- `suricata`: az `eve.json` fájl (alapértelmezés szerint `/var/log/suricata/eve.json`), a növekedését követve: a legutóbbi `stats` rekord (elfogott és eldobott csomagok, az eldobási arány `suricata.capture.drop_rate`, dekódolás, folyamok, TCP, észlelés, folyamok alkalmazásprotokollonként, memória), valamint a súlyosság és a művelet szerint számolt riasztások (`suricata.alerts`). `suricata.can_read` ellenőrzés: kritikus, ha a legutóbbi `stats` rekord régebbi, mint a `stale_after` (5 perc; a Suricata leállt, vagy a `stats` hiányzik az `eve-log` típusai közül). Az első menetben csak a fájl utolsó 4 MiB-ját olvassa a rendszer.

## Tanúsítványok

Az `x509` a gazdagépre telepített tanúsítványokat figyeli: `tls.cert.days_left` és a `tls.cert.expiry` ellenőrzés (figyelmeztetés 21 nap alatt, kritikus 7 nap alatt), óránként olvasva.

- Alapértelmezés szerint olvasott útvonalak: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Felderítés (`discover`, alapértelmezés szerint bekapcsolva): az Apache, az nginx, a Postfix, a Dovecot és a HAProxy által deklarált tanúsítványok.
- Windows: a számítógép tárolója (`stores: [My]`), az újabbal lecserélt vagy több mint 30 napja lejárt tanúsítványok nélkül.

A felület **Tanúsítványok** oldala összegyűjti az ügynökök és a szintetikus tesztek által gyűjtött összes tanúsítványt, lejárat szerint rendezve.

## Hardver és rendszer

| Integráció | Forrás | Metrikák és ellenőrzések |
|---|---|---|
| `smart` | `smartctl`, 30 percenként, alvó lemez felébresztése nélkül | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` vagy `ntpq`; Windowson `w32tm` | `ntp.offset`, `ntp.in_sync` ellenőrzés |
| `updates` | csomagkezelő gyorsítótára (`apt update` nélkül), óránként olvasva | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: `windows.updates.pending` ellenőrzés |
| `systemd_timers` | `systemctl` | `systemd.timer` ellenőrzés: kritikus, ha az utolsó futás hibás volt, figyelmeztetés, ha egy aktív időzítő két perióduson át nem futott |
| `virtualbox` | a fiókok `VirtualBox.xml` fájlja és a folyamatok | `virtualbox.vms.running`, `.total`, `virtualbox.vm.running` ellenőrzés az automatikusan induló virtuális gépekre |
| `btrfs` | `/sys/fs/btrfs` (hibaszámlálók: 5.14-es és újabb kernel, egyébként `btrfs device stats`) | csatolt fájlrendszerenként: `btrfs.allocated`, `.used`, `.usage` típusonként (`usage_type`) és profilonként (`replication_type`), `btrfs.unallocated` és `.unallocated.pct`, `btrfs.device.errors`; `btrfs.health` ellenőrzés: kritikus, ha egy eszköz hiányzik, figyelmeztetés, ha a hibaszámlálók nem nullák |
| `nfs` | kliens: `/proc/1/mountstats`; szerver: `/proc/net/rpc/nfsd` | kliens, csatolásonként: műveletek, olvasott és írt bájtok, átlagos körbefordulási és végrehajtási idők, újraküldések, időtúllépések, használat; `nfs.mount` ellenőrzés (kritikus, ha a `statfs` a `timeout` (5 s) alatt nem válaszol: lefagyott csatolás). Szerver: nfsd-szálak, RPC-hívások és hibás hívások, bájtok, műveletek verziónként, exportok; `nfs.server` ellenőrzés |

A konténerben futó NFS-szerver a statisztikáit a saját hálózati névterében tartja: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. Az `nfs.mounts` a követett csatolásokat korlátozza (minták).

## Folyamatok, portok és oldalak

Külön integráció nélkül az ügynök a következőket is ellenőrizheti:

- egy folyamat jelenlétét (`checks.processes`): `process.up` ellenőrzés és `process.count` metrika;
- egy HTTP-oldalt (`checks.http`) vagy egy TCP-portot (`checks.tcp`), a gazdagép hálózatáról.

## Saját metrikáid

Az ügynök DogStatsD formátumú StatsD-t figyel a `127.0.0.1:8125/udp` címen, 15 másodpercen át aggregál, és mindent szokásos metrikaként küld el:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Az olyan alkalmazáshoz, amely már OpenMetrics-metrikákat tesz közzé, az ellenőrző szkriptekhez vagy programokhoz (pluginek), illetve a syslogon küldött naplókhoz lásd az [Általános gyűjtés](/hu/docs/generic-collection/) oldalt.

A számlálók (`c`) összegekké, a mérők (`g`) értékekké, az időmérők (`ms`, `h`) eloszlásokká (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`) válnak. Az OpenTelemetry-metrikákhoz lásd a [Nyomkövetések](/hu/docs/traces/) oldalt.
