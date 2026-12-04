---
id: integrations
path: /sk/docs/integrations/
title: Integrácie systému, webu a pošty
nav: Systém, web a pošta
section: Integrácie
order: 20
updated: 2026-12-02
description: "Integrácie agenta HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certifikáty, SMART, senzory, hodiny, aktualizácie, časovače systemd, VirtualBox, Btrfs, NFS."
lead: Agent rozpozná nainštalovaný softvér a zbiera jeho metriky s názvami kompatibilnými s Datadogom. Väčšina integrácií sa zapne sama.
---
## Ako to funguje

- `enabled: auto`: integrácia sa zapne po prvom úspešnom čítaní. Softvér chýba: stav „neprítomná“, žiadna kontrola, nový pokus každých 10 minút.
- `enabled: true` integráciu vynúti, `enabled: false` ju vypne.
- Každá integrácia publikuje kontrolu `<name>.can_connect` a nikdy agenta nerozbije, ak nástroj chýba.
- Stav každej z nich sa zobrazuje v **Nastavenia › Agenti**.

Nastavenia patria pod `integrations.<name>` v [konfigurácii](/sk/docs/configuration/). Databázy majú vlastnú stránku: [Databázy](/sk/docs/databases/).

## Webové servery a vyvažovače záťaže

| Integrácia | Zdroj | Hlavné metriky | Aktivácia |
|---|---|---|---|
| `nginx` | stránka `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` a `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | administračný socket (`show stat`) alebo stránka CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | počítadlá výkonu | `iis.requests_per_s`, `iis.current_connections` | auto |

Pri nginxe sprístupnite stavovú stránku len na loopbacku:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Prístupové záznamy nginxu, Apache a HAProxy sa spracúvajú pri príchode: metóda, cesta, kód HTTP, trvanie, adresa klienta. Pozrite [Záznamy](/sk/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn a Supervisor, rovnako ako PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper a Ceph, majú vlastné sondy: pozrite [Aplikácie a služby](/sk/docs/applications-and-services/).

Jenkins, GitHub (a GitHub Enterprise Cloud), register Zot a Odoo: pozrite [CI, forge a podnikové aplikácie](/sk/docs/ci-forges-and-business-apps/).

## DNS

`bind` číta štatistický kanál JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), inak `rndc status`. Metriky: `bind.queries` podľa typu, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` podľa zóny, `bind.recursive_clients`.

Pi-hole, AdGuard Home a Unbound, rovnako ako Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg a restic, majú vlastnú stránku: [Sieť, úložisko a zálohy](/sk/docs/network-storage-backups/).

Freebox a Livebox (čítanie routera len na čítanie) a obrana hostiteľa (počúvajúce porty, zlyhania overenia, sondovanie webu) majú vlastnú stránku: [Routery a obrana](/sk/docs/boxes-and-defense/).

## Pošta

| Integrácia | Zdroj | Metriky a kontroly |
|---|---|---|
| `postfix` | `postqueue -j` a záznamy o doručení | `postfix.queue.size` podľa fronty (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | miestna stránka `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` podľa akcie, `rspamd.connections` |
| `exchange` (Windows) | počítadlá výkonu | `exchange.queue.<state>` podľa transportného úložiska, `exchange.database.mounted` (a kontrola), `exchange.imap.connections`; kontroly otrávených a pozastavených správ |

Ak chcete overiť poštu od začiatku do konca (banner SMTP, IMAP, odoslanie a následné vyzdvihnutie, SPF, DKIM, DMARC, blocklisty), pozrite [syntetické testy pošty](/sk/docs/synthetics/#mail).

## Zabezpečenie a prístup

- `openvpn`: stavové súbory (server: pripojení klienti; klient: priepustnosť tunela): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Súbor, ktorý sa 10 minút nemení, prepne `openvpn.can_connect` na kritický stav.
- `fail2ban`: `fail2ban-client status`, čítané každých 5 minút: `fail2ban.banned`, `fail2ban.failed` podľa jailu.
- Záznamy o overovaní: riadky `sshd`, `sudo`, `su` a `fail2ban` sa analyzujú pri príchode (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Opiera sa o ne šablóna „Útok hrubou silou na SSH“.
- `ssh`: dostupnosť a banner serverov SSH bez overenia (agent prečíta banner, odošle svoj a spojenie zatvorí; server zaznamená spojenie ukončené pred overením). Jedna kontrola `ssh.can_connect` na cieľ: kritická, ak port neodpovedá alebo nehovorí SSH, upozornenie, ak banner nezodpovedá `expect_banner` alebo oznamuje protokol 1; metrika `ssh.response_time`. Kým nezadáte ciele, je neaktívna:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: API REST správcu Wazuh (port 55000) s účtom API s rolou `readonly` (`url`, `username`, `password`, `insecure: true` pre jeho certifikát podpísaný samým sebou). Démoni správcu (`wazuh.manager.daemons`: kritické, ak je zastavený analysisd, remoted, wazuh-db, modulesd…), agenti podľa stavu spojenia (`wazuh.agents`, štítok `status`), prijaté, spracované a zahodené udalosti, zapísané výstrahy, využitie front analysisd a remoted, relácie a bajty remoted.
- `suricata`: súbor `eve.json` (predvolene `/var/log/suricata/eve.json`), sledovaný pri raste: posledný záznam `stats` (zachytené a zahodené pakety, podiel zahodených `suricata.capture.drop_rate`, dekódovanie, toky, TCP, detekcia, toky podľa aplikačného protokolu, pamäť) a výstrahy počítané podľa závažnosti a akcie (`suricata.alerts`). Kontrola `suricata.can_read`: kritická, ak je posledný záznam `stats` starší ako `stale_after` (5 min; Suricata zastavená alebo `stats` chýba v typoch `eve-log`). Pri prvom prechode sa číta len posledných 4 MiB súboru.

## Certifikáty

`x509` sleduje certifikáty nainštalované na hostiteľovi: `tls.cert.days_left` a kontrola `tls.cert.expiry` (upozornenie pod 21 dní, kritický stav pod 7 dní), čítané každú hodinu.

- Predvolene čítané cesty: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Zisťovanie (`discover`, predvolene zapnuté): certifikáty deklarované Apache, nginxom, Postfixom, Dovecotom a HAProxy.
- Windows: úložisko počítača (`stores: [My]`), bez certifikátov nahradených novším alebo exspirovaných pred viac ako 30 dňami.

Stránka **Certifikáty** v rozhraní zhromažďuje všetky certifikáty získané agentmi a syntetickými testami, zoradené podľa vypršania platnosti.

## Hardvér a systém

| Integrácia | Zdroj | Metriky a kontroly |
|---|---|---|
| `smart` | `smartctl`, každých 30 min, bez prebúdzania spiaceho disku | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` alebo `ntpq`; `w32tm` vo Windowse | `ntp.offset`, kontrola `ntp.in_sync` |
| `updates` | vyrovnávacia pamäť správcu balíčkov (bez `apt update`), čítané každú hodinu | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: kontrola `windows.updates.pending` |
| `systemd_timers` | `systemctl` | kontrola `systemd.timer`: kritická, ak posledný beh zlyhal, upozornenie, ak aktívny časovač nebežal dve periódy |
| `virtualbox` | `VirtualBox.xml` účtov a procesy | `virtualbox.vms.running`, `.total`, kontrola `virtualbox.vm.running` pre virtuálne stroje s automatickým spustením |
| `btrfs` | `/sys/fs/btrfs` (počítadlá chýb: jadro 5.14 a novšie, inak `btrfs device stats`) | pre každý pripojený súborový systém: `btrfs.allocated`, `.used`, `.usage` podľa typu (`usage_type`) a profilu (`replication_type`), `btrfs.unallocated` a `.unallocated.pct`, `btrfs.device.errors`; kontrola `btrfs.health`: kritická, ak zariadenie chýba, upozornenie, ak počítadlá chýb nie sú nulové |
| `nfs` | klient: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | klient, pre každé pripojenie: operácie, prečítané a zapísané bajty, priemerné doby odozvy a vykonania, opakované odoslania, vypršania časového limitu, využitie; kontrola `nfs.mount` (kritická, ak `statfs` neodpovie počas `timeout`, 5 s: zaseknuté pripojenie). Server: vlákna nfsd, volania RPC a chybné volania, bajty, operácie podľa verzie, exporty; kontrola `nfs.server` |

Server NFS v kontajneri uchováva svoje štatistiky vo vlastnom sieťovom mennom priestore: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` obmedzuje sledované pripojenia (vzory).

## Procesy, porty a stránky

Aj bez akejkoľvek konkrétnej integrácie môže agent tiež kontrolovať:

- že proces beží (`checks.processes`): kontrola `process.up` a metrika `process.count`;
- stránku HTTP (`checks.http`) alebo port TCP (`checks.tcp`) zo siete hostiteľa.

## Vaše vlastné metriky

Agent počúva StatsD vo formáte DogStatsD na `127.0.0.1:8125/udp`, agreguje po 15 sekundách a všetko odosiela ako bežné metriky:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Pre aplikáciu, ktorá už publikuje metriky OpenMetrics, kontrolné skripty alebo programy (pluginy) či záznamy odosielané cez syslog pozrite [Všeobecný zber](/sk/docs/generic-collection/).

Počítadlá (`c`) sa stanú súčtami, meradlá (`g`) hodnotami, časovače (`ms`, `h`) rozdeleniami (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Metriky OpenTelemetry pozrite [Trasy](/sk/docs/traces/).
