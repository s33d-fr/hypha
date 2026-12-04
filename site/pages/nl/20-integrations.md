---
id: integrations
path: /nl/docs/integrations/
title: Systeem-, web- en mailintegraties
nav: Systeem, web en mail
section: Integraties
order: 20
updated: 2026-12-02
description: "Integraties van de HYPHA-agent: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, certificaten, SMART, sensoren, klok, updates, systemd-timers, VirtualBox, Btrfs, NFS."
lead: De agent herkent geïnstalleerde software en verzamelt de metrieken ervan, met Datadog-compatibele namen. De meeste integraties schakelen zichzelf in.
---
## Hoe het werkt

- `enabled: auto`: de integratie wordt ingeschakeld na een eerste geslaagde uitlezing. Software afwezig: status “afwezig”, geen controle, elke 10 minuten een nieuwe poging.
- `enabled: true` forceert de integratie, `enabled: false` schakelt haar uit.
- Elke integratie publiceert een controle `<name>.can_connect` en laat de agent nooit crashen als het gereedschap ontbreekt.
- De status van elke integratie staat in **Instellingen › Agents**.

Instellingen staan onder `integrations.<name>` in [de configuratie](/nl/docs/configuration/). Databases hebben een eigen pagina: [Databases](/nl/docs/databases/).

## Webservers en load balancers

| Integratie | Bron | Belangrijkste metrieken | Activering |
|---|---|---|---|
| `nginx` | pagina `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` en `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | beheersocket (`show stat`) of CSV-pagina | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | prestatiemeters | `iis.requests_per_s`, `iis.current_connections` | auto |

Open voor nginx de statuspagina alleen op de loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

De toegangslogboeken van nginx, Apache en HAProxy worden bij binnenkomst geparseerd: methode, pad, HTTP-code, duur, clientadres. Zie [Logboeken](/nl/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn en Supervisor, evenals PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper en Ceph, hebben hun eigen probes: zie [Applicaties en services](/nl/docs/applications-and-services/).

Jenkins, GitHub (en GitHub Enterprise Cloud), het Zot-register en Odoo: zie [CI, forges en bedrijfsapplicaties](/nl/docs/ci-forges-and-business-apps/).

## DNS

`bind` leest het JSON-statistiekenkanaal (`statistics-channels { inet 127.0.0.1 port 8053; };`), anders `rndc status`. Metrieken: `bind.queries` per type, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` per zone, `bind.recursive_clients`.

Pi-hole, AdGuard Home en Unbound, evenals Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg en restic, hebben hun eigen pagina: [Netwerk, opslag en back-ups](/nl/docs/network-storage-backups/).

De Freebox en de Livebox (uitlezing van de router met alleen leesrechten) en de verdediging van de host (luisterpoorten, mislukte authenticaties, webprobing) hebben hun eigen pagina: [Routers en verdediging](/nl/docs/boxes-and-defense/).

## Mail

| Integratie | Bron | Metrieken en controles |
|---|---|---|
| `postfix` | `postqueue -j` en bezorglogboeken | `postfix.queue.size` per wachtrij (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokale pagina `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` per actie, `rspamd.connections` |
| `exchange` (Windows) | prestatiemeters | `exchange.queue.<state>` per transportdepot, `exchange.database.mounted` (en controle), `exchange.imap.connections`; controles voor poison-berichten en opgeschorte berichten |

Om mail van begin tot eind te controleren (SMTP-banner, IMAP, verzenden en daarna ophalen, SPF, DKIM, DMARC, blokkeerlijsten), zie de [synthetische mailtests](/nl/docs/synthetics/#mail).

## Beveiliging en toegang

- `openvpn`: statusbestanden (server: verbonden clients; client: doorvoer van de tunnel): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Een bestand dat 10 minuten stilstaat, zet `openvpn.can_connect` op kritiek.
- `fail2ban`: `fail2ban-client status`, elke 5 minuten gelezen: `fail2ban.banned`, `fail2ban.failed` per jail.
- Authenticatielogboeken: regels van `sshd`, `sudo`, `su` en `fail2ban` worden bij binnenkomst geanalyseerd (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Het sjabloon “SSH-brute-forceaanval” steunt daarop.
- `ssh`: beschikbaarheid en banner van SSH-servers, zonder authenticatie (de agent leest de banner, stuurt de zijne en sluit af; de server logt een verbinding die vóór de authenticatie is gesloten). Eén controle `ssh.can_connect` per doel: kritiek als de poort niet antwoordt of geen SSH spreekt, waarschuwing als de banner niet overeenkomt met `expect_banner` of protocol 1 aankondigt; metriek `ssh.response_time`. Niet actief zolang er geen doelen zijn opgegeven:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST-API van de Wazuh-manager (poort 55000), met een API-account met de rol `readonly` (`url`, `username`, `password`, `insecure: true` voor zijn zelfondertekende certificaat). Daemons van de manager (`wazuh.manager.daemons`: kritiek als analysisd, remoted, wazuh-db, modulesd… is gestopt), agents per verbindingsstatus (`wazuh.agents`, tag `status`), ontvangen, verwerkte en verworpen gebeurtenissen, geschreven alarmen, gebruik van de wachtrijen van analysisd en remoted, sessies en bytes van remoted.
- `suricata`: het bestand `eve.json` (standaard `/var/log/suricata/eve.json`), gevolgd terwijl het groeit: laatste record `stats` (vastgelegde en verworpen pakketten, aandeel verworpen pakketten `suricata.capture.drop_rate`, decodering, flows, TCP, detectie, flows per applicatieprotocol, geheugen) en alarmen geteld per ernst en actie (`suricata.alerts`). Controle `suricata.can_read`: kritiek als het laatste record `stats` ouder is dan `stale_after` (5 min; Suricata gestopt, of `stats` ontbreekt in de types van `eve-log`). Bij de eerste doorgang worden alleen de laatste 4 MiB van het bestand gelezen.

## Certificaten

`x509` bewaakt de certificaten die op de host zijn geïnstalleerd: `tls.cert.days_left` en de controle `tls.cert.expiry` (waarschuwing onder 21 dagen, kritiek onder 7 dagen), elk uur gelezen.

- Standaard gelezen paden: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Ontdekking (`discover`, standaard aan): de certificaten die door Apache, nginx, Postfix, Dovecot en HAProxy zijn gedeclareerd.
- Windows: het computerarchief (`stores: [My]`), zonder certificaten die door een nieuwer zijn vervangen of al meer dan 30 dagen zijn verlopen.

De pagina **Certificaten** van de interface verzamelt elk certificaat dat door agents en synthetische tests is verzameld, gesorteerd op vervaldatum.

## Hardware en systeem

| Integratie | Bron | Metrieken en controles |
|---|---|---|
| `smart` | `smartctl`, elke 30 min, zonder een slapende schijf wakker te maken | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` of `ntpq`; `w32tm` op Windows | `ntp.offset`, controle `ntp.in_sync` |
| `updates` | cache van de pakketbeheerder (geen `apt update`), elk uur gelezen | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: controle `windows.updates.pending` |
| `systemd_timers` | `systemctl` | controle `systemd.timer`: kritiek als de laatste uitvoering is mislukt, waarschuwing als een actieve timer twee perioden niet is uitgevoerd |
| `virtualbox` | `VirtualBox.xml` van de accounts en processen | `virtualbox.vms.running`, `.total`, controle `virtualbox.vm.running` voor VM’s met autostart |
| `btrfs` | `/sys/fs/btrfs` (foutenteller: kernel 5.14 en nieuwer, anders `btrfs device stats`) | per aangekoppeld bestandssysteem: `btrfs.allocated`, `.used`, `.usage` per type (`usage_type`) en profiel (`replication_type`), `btrfs.unallocated` en `.unallocated.pct`, `btrfs.device.errors`; controle `btrfs.health`: kritiek als een apparaat ontbreekt, waarschuwing als de foutentellers niet nul zijn |
| `nfs` | client: `/proc/1/mountstats`; server: `/proc/net/rpc/nfsd` | client, per koppeling: bewerkingen, gelezen en geschreven bytes, gemiddelde round-trip- en uitvoeringstijden, hertransmissies, time-outs, gebruik; controle `nfs.mount` (kritiek als `statfs` niet binnen `timeout`, 5 s, antwoordt: vastgelopen koppeling). Server: nfsd-threads, RPC-aanroepen en foute aanroepen, bytes, bewerkingen per versie, exports; controle `nfs.server` |

Een NFS-server in een container houdt zijn statistieken bij in zijn eigen netwerknaamruimte: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` beperkt de gevolgde koppelingen (patronen).

## Processen, poorten en pagina’s

Zonder enige specifieke integratie kan de agent ook controleren:

- of een proces aanwezig is (`checks.processes`): controle `process.up` en metriek `process.count`;
- een HTTP-pagina (`checks.http`) of een TCP-poort (`checks.tcp`), vanuit het netwerk van de host.

## Je eigen metrieken

De agent luistert naar StatsD in DogStatsD-formaat op `127.0.0.1:8125/udp`, aggregeert over 15 seconden en verstuurt alles als gewone metrieken:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Voor een applicatie die al OpenMetrics-metrieken publiceert, voor controlescripts of -programma’s (plug-ins) of voor logboeken die via syslog worden verstuurd, zie [Generieke verzameling](/nl/docs/generic-collection/).

Tellers (`c`) worden sommen, gauges (`g`) waarden, timers (`ms`, `h`) verdelingen (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Voor OpenTelemetry-metrieken, zie [Traces](/nl/docs/traces/).
