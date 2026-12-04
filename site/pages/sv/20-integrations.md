---
id: integrations
path: /sv/docs/integrations/
title: Integrationer för system, webb och e-post
nav: System, webb och e-post
section: Integrationer
order: 20
updated: 2026-12-02
description: "Integrationer för HYPHA-agenten: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certifikat, SMART, sensorer, klocka, uppdateringar, systemd-timers, VirtualBox, Btrfs, NFS."
lead: Agenten känner igen installerad programvara och samlar in dess mätvärden, med Datadog-kompatibla namn. De flesta integrationer slår på sig själva.
---
## Så fungerar det

- `enabled: auto`: integrationen slås på efter en första lyckad avläsning. Programvaran saknas: tillståndet ”saknas”, ingen kontroll, nytt försök var 10:e minut.
- `enabled: true` tvingar på integrationen, `enabled: false` stänger av den.
- Varje integration publicerar en kontroll `<name>.can_connect` och får aldrig agenten att haverera om verktyget saknas.
- Tillståndet för varje integration visas i **Inställningar › Agenter**.

Inställningarna ligger under `integrations.<name>` i [konfigurationen](/sv/docs/configuration/). Databaser har en egen sida: [Databaser](/sv/docs/databases/).

## Webbservrar och lastbalanserare

| Integration | Källa | Viktigaste mätvärden | Aktivering |
|---|---|---|---|
| `nginx` | sidan `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` och `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | administrationssocket (`show stat`) eller CSV-sida | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | prestandaräknare | `iis.requests_per_s`, `iis.current_connections` | auto |

För nginx öppnar du statussidan bara mot loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Åtkomstloggarna från nginx, Apache och HAProxy tolkas när de kommer in: metod, sökväg, HTTP-kod, varaktighet, klientadress. Se [Loggar](/sv/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn och Supervisor, liksom PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper och Ceph, har egna sonder: se [Applikationer och tjänster](/sv/docs/applications-and-services/).

Jenkins, GitHub (och GitHub Enterprise Cloud), registret Zot och Odoo: se [CI, kodplattformar och affärsapplikationer](/sv/docs/ci-forges-and-business-apps/).

## DNS

`bind` läser JSON-statistikkanalen (`statistics-channels { inet 127.0.0.1 port 8053; };`), annars `rndc status`. Mätvärden: `bind.queries` per typ, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` per zon, `bind.recursive_clients`.

Pi-hole, AdGuard Home och Unbound, liksom Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg och restic, har en egen sida: [Nätverk, lagring och säkerhetskopior](/sv/docs/network-storage-backups/).

Freebox och Livebox (skrivskyddad avläsning av routern) och värdens försvar (lyssnande portar, misslyckade autentiseringar, webbsondering) har en egen sida: [Routrar och försvar](/sv/docs/boxes-and-defense/).

## E-post

| Integration | Källa | Mätvärden och kontroller |
|---|---|---|
| `postfix` | `postqueue -j` och leveransloggar | `postfix.queue.size` per kö (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokal sida `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` per åtgärd, `rspamd.connections` |
| `exchange` (Windows) | prestandaräknare | `exchange.queue.<state>` per transportlager, `exchange.database.mounted` (och kontroll), `exchange.imap.connections`; kontroller för giftiga och uppskjutna meddelanden |

För att kontrollera e-post från ände till ände (SMTP-banner, IMAP, skicka och sedan hämta, SPF, DKIM, DMARC, blocklistor), se [syntetiska e-posttester](/sv/docs/synthetics/#mail).

## Säkerhet och åtkomst

- `openvpn`: statusfiler (server: anslutna klienter; klient: tunnelns genomströmning): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. En fil som står stilla i 10 minuter gör `openvpn.can_connect` kritisk.
- `fail2ban`: `fail2ban-client status`, läst var 5:e minut: `fail2ban.banned`, `fail2ban.failed` per jail.
- Autentiseringsloggar: rader från `sshd`, `sudo`, `su` och `fail2ban` analyseras när de kommer in (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Mallen ”Brute force-attack mot SSH” bygger på dem.
- `ssh`: tillgänglighet och banner för SSH-servrar, utan autentisering (agenten läser bannern, skickar sin egen och stänger; servern loggar en anslutning som stängts före autentiseringen). En kontroll `ssh.can_connect` per mål: kritisk om porten inte svarar eller inte talar SSH, varning om bannern inte matchar `expect_banner` eller annonserar protokoll 1; mätvärde `ssh.response_time`. Inaktiv tills mål anges:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST-API för Wazuh-managern (port 55000), med ett API-konto som har rollen `readonly` (`url`, `username`, `password`, `insecure: true` för dess självsignerade certifikat). Managerns demoner (`wazuh.manager.daemons`: kritisk om analysisd, remoted, wazuh-db, modulesd… är stoppad), agenter efter anslutningsstatus (`wazuh.agents`, taggen `status`), mottagna, behandlade och kasserade händelser, skrivna larm, användning av köerna för analysisd och remoted, sessioner och byte för remoted.
- `suricata`: filen `eve.json` (som standard `/var/log/suricata/eve.json`), följd medan den växer: senaste posten `stats` (fångade och kasserade paket, andelen kasserade `suricata.capture.drop_rate`, avkodning, flöden, TCP, detektering, flöden per applikationsprotokoll, minne) och larm räknade per allvarlighetsgrad och åtgärd (`suricata.alerts`). Kontrollen `suricata.can_read`: kritisk om den senaste posten `stats` är äldre än `stale_after` (5 min; Suricata stoppad, eller `stats` saknas bland typerna i `eve-log`). Vid första genomgången läses bara de sista 4 MiB av filen.

## Certifikat

`x509` övervakar certifikaten som är installerade på värden: `tls.cert.days_left` och kontrollen `tls.cert.expiry` (varning under 21 dagar, kritisk under 7 dagar), läst varje timme.

- Sökvägar som läses som standard: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Upptäckt (`discover`, på som standard): certifikaten som deklareras av Apache, nginx, Postfix, Dovecot och HAProxy.
- Windows: datorns arkiv (`stores: [My]`), utan certifikat som ersatts av ett nyare eller som gått ut för mer än 30 dagar sedan.

Sidan **Certifikat** i gränssnittet samlar varje certifikat som samlats in av agenter och syntetiska tester, sorterade efter utgångsdatum.

## Maskinvara och system

| Integration | Källa | Mätvärden och kontroller |
|---|---|---|
| `smart` | `smartctl`, var 30:e min, utan att väcka en sovande disk | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` eller `ntpq`; `w32tm` på Windows | `ntp.offset`, kontrollen `ntp.in_sync` |
| `updates` | pakethanterarens cache (ingen `apt update`), läst varje timme | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: kontrollen `windows.updates.pending` |
| `systemd_timers` | `systemctl` | kontrollen `systemd.timer`: kritisk om den senaste körningen misslyckades, varning om en aktiv timer inte har körts på två perioder |
| `virtualbox` | kontonas `VirtualBox.xml` och processer | `virtualbox.vms.running`, `.total`, kontrollen `virtualbox.vm.running` för VM:ar med autostart |
| `btrfs` | `/sys/fs/btrfs` (felräknare: kärna 5.14 och senare, annars `btrfs device stats`) | per monterat filsystem: `btrfs.allocated`, `.used`, `.usage` per typ (`usage_type`) och profil (`replication_type`), `btrfs.unallocated` och `.unallocated.pct`, `btrfs.device.errors`; kontrollen `btrfs.health`: kritisk om en enhet saknas, varning om felräknarna inte är noll |
| `nfs` | klient: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | klient, per montering: operationer, lästa och skrivna byte, genomsnittliga tider för tur och retur och för utförande, omsändningar, tidsgränser, användning; kontrollen `nfs.mount` (kritisk om `statfs` inte svarar inom `timeout`, 5 s: hängd montering). Server: nfsd-trådar, RPC-anrop och felaktiga anrop, byte, operationer per version, exporter; kontrollen `nfs.server` |

En NFS-server i en container för sin statistik i sitt eget nätverksnamnrymd: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` begränsar de följda monteringarna (mönster).

## Processer, portar och sidor

Utan någon specifik integration kan agenten också kontrollera:

- att en process finns (`checks.processes`): kontrollen `process.up` och mätvärdet `process.count`;
- en HTTP-sida (`checks.http`) eller en TCP-port (`checks.tcp`), från värdens nätverk.

## Dina egna mätvärden

Agenten lyssnar efter StatsD i DogStatsD-format på `127.0.0.1:8125/udp`, aggregerar över 15 sekunder och skickar allt som vanliga mätvärden:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

För en applikation som redan publicerar OpenMetrics-mätvärden, kontrollskript eller kontrollprogram (plugin) eller loggar som skickas via syslog, se [Generisk insamling](/sv/docs/generic-collection/).

Räknare (`c`) blir summor, mätare (`g`) värden, timers (`ms`, `h`) fördelningar (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). För OpenTelemetry-mätvärden, se [Spårningar](/sv/docs/traces/).
