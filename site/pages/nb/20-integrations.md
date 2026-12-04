---
id: integrations
path: /nb/docs/integrations/
title: System-, web- og e-postintegrasjoner
nav: System, web og e-post
section: Integrasjoner
order: 20
updated: 2026-12-02
description: Integrasjoner i HYPHA-agenten: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, sertifikater, SMART, sensorer, klokke, oppdateringer, systemd-timere, VirtualBox, Btrfs, NFS.
lead: Agenten gjenkjenner installert programvare og samler inn metrikkene dens, med navn som er kompatible med Datadog. De fleste integrasjoner slår seg på av seg selv.
---
## Slik fungerer det

- `enabled: auto`: integrasjonen slår seg på etter en første vellykket lesing. Programvare som mangler: tilstand «absent», ingen kontroll, nytt forsøk hvert 10. minutt.
- `enabled: true` tvinger integrasjonen på, `enabled: false` slår den av.
- Hver integrasjon publiserer en kontroll `<name>.can_connect` og ødelegger aldri agenten hvis verktøyet mangler.
- Tilstanden til hver enkelt vises i **Innstillinger › Agenter**.

Innstillingene ligger under `integrations.<name>` i [konfigurasjonen](/nb/docs/configuration/). Databaser har sin egen side: [Databaser](/nb/docs/databases/).

## Webservere og lastbalansere

| Integrasjon | Kilde | Hovedmetrikker | Aktivering |
|---|---|---|---|
| `nginx` | siden `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` og `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | admin-socket (`show stat`) eller CSV-side | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | ytelsestellere | `iis.requests_per_s`, `iis.current_connections` | auto |

For nginx åpner du statussiden bare for loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Tilgangsloggene til nginx, Apache og HAProxy tolkes ved ankomst: metode, sti, HTTP-kode, varighet, klientadresse. Se [Logger](/nb/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn og Supervisor, samt PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper og Ceph, har egne dedikerte prober: se [Applikasjoner og tjenester](/nb/docs/applications-and-services/).

Jenkins, GitHub (og GitHub Enterprise Cloud), Zot-registeret og Odoo: se [CI, kodeplattformer og forretningsapper](/nb/docs/ci-forges-and-business-apps/).

## DNS

`bind` leser JSON-statistikkanalen (`statistics-channels { inet 127.0.0.1 port 8053; };`), ellers `rndc status`. Metrikker: `bind.queries` etter type, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` per sone, `bind.recursive_clients`.

Pi-hole, AdGuard Home og Unbound, samt Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg og restic, har sin egen side: [Nettverk, lagring og sikkerhetskopier](/nb/docs/network-storage-backups/).

Freebox og Livebox (skrivebeskyttet lesing av ruteren) og vertsforsvar (lyttende porter, mislykkede autentiseringer, websondering) har sin egen side: [Rutere og forsvar](/nb/docs/boxes-and-defense/).

## E-post

| Integrasjon | Kilde | Metrikker og kontroller |
|---|---|---|
| `postfix` | `postqueue -j` og leveringslogger | `postfix.queue.size` per kø (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokal side `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` per handling, `rspamd.connections` |
| `exchange` (Windows) | ytelsestellere | `exchange.queue.<state>` per transportlager, `exchange.database.mounted` (og kontroll), `exchange.imap.connections`; kontroller for giftige og suspenderte meldinger |

For å kontrollere e-post fra ende til annen (SMTP-banner, IMAP, send og hent, SPF, DKIM, DMARC, svartelister), se [syntetiske e-posttester](/nb/docs/synthetics/#mail).

## Sikkerhet og tilgang

- `openvpn`: statusfiler (server: tilkoblede klienter; klient: tunnelens gjennomstrømning): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. En fil som har stått stille i 10 minutter, setter `openvpn.can_connect` til kritisk.
- `fail2ban`: `fail2ban-client status`, lest hvert 5. minutt: `fail2ban.banned`, `fail2ban.failed` per jail.
- Autentiseringslogger: linjer fra `sshd`, `sudo`, `su` og `fail2ban` analyseres ved ankomst (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Malen «SSH-brute-force-angrep» bygger på dem.
- `ssh`: tilgjengelighet og banner for SSH-servere, uten autentisering (agenten leser banneret, sender sitt eget og lukker; serveren logger en tilkobling som ble lukket før autentisering). Én kontroll `ssh.can_connect` per mål: kritisk hvis porten ikke svarer eller ikke snakker SSH, advarsel hvis banneret ikke samsvarer med `expect_banner` eller kunngjør protokoll 1; metrikk `ssh.response_time`. Inaktiv til mål er oppgitt:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST-API-et til Wazuh-manageren (port 55000), med en API-konto som har rollen `readonly` (`url`, `username`, `password`, `insecure: true` for det selvsignerte sertifikatet). Managerens daemoner (`wazuh.manager.daemons`: kritisk hvis analysisd, remoted, wazuh-db, modulesd … er stoppet), agenter etter tilkoblingsstatus (`wazuh.agents`, taggen `status`), hendelser mottatt, behandlet og forkastet, alarmer skrevet, bruk av køene til analysisd og remoted, remoted-økter og byte.
- `suricata`: filen `eve.json` (standard `/var/log/suricata/eve.json`), fulgt etter hvert som den vokser: siste `stats`-post (fangede og forkastede pakker, forkastingsandel `suricata.capture.drop_rate`, dekoding, flyter, TCP, deteksjon, flyter per applikasjonsprotokoll, minne) og alarmer telt etter alvorlighetsgrad og handling (`suricata.alerts`). Kontrollen `suricata.can_read`: kritisk hvis den siste `stats`-posten er eldre enn `stale_after` (5 min; Suricata stoppet, eller `stats` mangler i `eve-log`-typene). Ved første gjennomgang leses bare de siste 4 MiB av filen.

## Sertifikater

`x509` overvåker sertifikatene som er installert på verten: `tls.cert.days_left` og kontrollen `tls.cert.expiry` (advarsel under 21 dager, kritisk under 7 dager), lest hver time.

- Stier som leses som standard: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Oppdaging (`discover`, på som standard): sertifikatene som er deklarert av Apache, nginx, Postfix, Dovecot og HAProxy.
- Windows: maskinens sertifikatlager (`stores: [My]`), uten sertifikater som er erstattet av et nyere eller har vært utløpt i mer enn 30 dager.

Siden **Sertifikater** i grensesnittet samler alle sertifikater innsamlet av agenter og syntetiske tester, sortert etter utløpsdato.

## Maskinvare og system

| Integrasjon | Kilde | Metrikker og kontroller |
|---|---|---|
| `smart` | `smartctl`, hvert 30. minutt, uten å vekke en disk som sover | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` eller `ntpq`; `w32tm` på Windows | `ntp.offset`, kontrollen `ntp.in_sync` |
| `updates` | cache hos pakkebehandleren (ingen `apt update`), lest hver time | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: kontrollen `windows.updates.pending` |
| `systemd_timers` | `systemctl` | kontrollen `systemd.timer`: kritisk hvis siste kjøring feilet, advarsel hvis en aktiv timer ikke har kjørt på to perioder |
| `virtualbox` | kontoenes `VirtualBox.xml` og prosesser | `virtualbox.vms.running`, `.total`, kontrollen `virtualbox.vm.running` for VM-er med autostart |
| `btrfs` | `/sys/fs/btrfs` (feiltellere: kjerne 5.14 og nyere, ellers `btrfs device stats`) | per montert filsystem: `btrfs.allocated`, `.used`, `.usage` per type (`usage_type`) og profil (`replication_type`), `btrfs.unallocated` og `.unallocated.pct`, `btrfs.device.errors`; kontrollen `btrfs.health`: kritisk hvis en enhet mangler, advarsel hvis feiltellerne ikke er null |
| `nfs` | klient: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | klient, per montering: operasjoner, byte lest og skrevet, gjennomsnittlig rundtur- og utføringstid, retransmisjoner, tidsavbrudd, bruk; kontrollen `nfs.mount` (kritisk hvis `statfs` ikke svarer innen `timeout`, 5 s: hengende montering). Server: nfsd-tråder, RPC-kall og ugyldige kall, byte, operasjoner per versjon, eksporter; kontrollen `nfs.server` |

En NFS-server i en container beholder statistikken sin i sitt eget nettverksnavnerom: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` begrenser de fulgte monteringene (mønstre).

## Prosesser, porter og sider

Uten noen spesifikk integrasjon kan agenten også kontrollere:

- at en prosess er til stede (`checks.processes`): kontrollen `process.up` og metrikken `process.count`;
- en HTTP-side (`checks.http`) eller en TCP-port (`checks.tcp`), fra vertens nettverk.

## Dine egne metrikker

Agenten lytter etter StatsD i DogStatsD-format på `127.0.0.1:8125/udp`, aggregerer over 15 sekunder og sender alt som vanlige metrikker:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

For en applikasjon som allerede publiserer OpenMetrics-metrikker, kontrollskript eller programmer (plugins), eller logger sendt over syslog, se [Generisk innsamling](/nb/docs/generic-collection/).

Tellere (`c`) blir summer, målere (`g`) verdier, tidtakere (`ms`, `h`) fordelinger (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). For OpenTelemetry-metrikker, se [Sporinger](/nb/docs/traces/).
