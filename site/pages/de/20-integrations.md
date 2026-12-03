---
id: integrations
path: /de/docs/integrations/
title: System-, Web- und Mail-Integrationen
nav: System, Web und Mail
section: Integrationen
order: 20
updated: 2026-12-02
description: "Integrationen des HYPHA-Agents: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, Zertifikate, SMART, Sensoren, Uhrzeit, Updates, systemd-Timer, VirtualBox, Btrfs, NFS."
lead: Der Agent erkennt installierte Software und erfasst ihre Metriken mit Datadog-kompatiblen Namen. Die meisten Integrationen schalten sich selbst ein.
---
## So funktioniert es

- `enabled: auto`: Die Integration schaltet sich nach dem ersten erfolgreichen Lesen ein. Fehlt die Software, lautet der Zustand „nicht vorhanden“, es gibt keine Prüfung, und alle 10 Minuten erfolgt ein neuer Versuch.
- `enabled: true` erzwingt die Integration, `enabled: false` schaltet sie ab.
- Jede Integration veröffentlicht eine Prüfung `<name>.can_connect` und stört den Agent nie, wenn das Werkzeug fehlt.
- Der Zustand jeder Integration wird unter **Einstellungen › Agents** angezeigt.

Die Einstellungen stehen unter `integrations.<name>` in [der Konfiguration](/de/docs/configuration/). Datenbanken haben eine eigene Seite: [Datenbanken](/de/docs/databases/).

## Webserver und Load Balancer

| Integration | Quelle | Wichtigste Metriken | Aktivierung |
|---|---|---|---|
| `nginx` | Seite `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` und `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | Admin-Socket (`show stat`) oder CSV-Seite | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | Leistungsindikatoren | `iis.requests_per_s`, `iis.current_connections` | auto |

Öffnen Sie bei nginx die Statusseite nur für das Loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Die Zugriffslogs von nginx, Apache und HAProxy werden beim Eintreffen geparst: Methode, Pfad, HTTP-Code, Dauer, Client-Adresse. Siehe [Logs](/de/docs/logs/#parsing-beim-eintreffen).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn und Supervisor sowie PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper und Ceph haben eigene Sonden: siehe [Anwendungen und Dienste](/de/docs/applications-and-services/).

Jenkins, GitHub (und GitHub Enterprise Cloud), die Zot-Registry und Odoo: siehe [CI, Forges und Business-Apps](/de/docs/ci-forges-and-business-apps/).

## DNS

`bind` liest den JSON-Statistikkanal (`statistics-channels { inet 127.0.0.1 port 8053; };`), andernfalls `rndc status`. Metriken: `bind.queries` nach Typ, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` pro Zone, `bind.recursive_clients`.

Pi-hole, AdGuard Home und Unbound sowie Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg und restic haben eine eigene Seite: [Netzwerk, Speicher und Backups](/de/docs/network-storage-backups/).

Freebox und Livebox (schreibgeschütztes Auslesen des Routers) sowie die Host-Abwehr (lauschende Ports, Authentifizierungsfehler, Web-Sondierungen) haben eine eigene Seite: [Router und Abwehr](/de/docs/boxes-and-defense/).

## Mail

| Integration | Quelle | Metriken und Prüfungen |
|---|---|---|
| `postfix` | `postqueue -j` und Zustellungslogs | `postfix.queue.size` pro Queue (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | lokale Seite `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` pro Aktion, `rspamd.connections` |
| `exchange` (Windows) | Leistungsindikatoren | `exchange.queue.<state>` pro Transport-Warteschlange, `exchange.database.mounted` (und Prüfung), `exchange.imap.connections`; Prüfungen auf giftige und angehaltene Nachrichten |

Um Mail Ende zu Ende zu prüfen (SMTP-Banner, IMAP, Senden und anschließendes Abrufen, SPF, DKIM, DMARC, Sperrlisten), siehe [Mail-Synthetic-Tests](/de/docs/synthetics/#mail).

## Sicherheit und Zugriff

- `openvpn`: Statusdateien (Server: verbundene Clients; Client: Durchsatz des Tunnels): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Eine seit 10 Minuten eingefrorene Datei setzt `openvpn.can_connect` auf kritisch.
- `fail2ban`: `fail2ban-client status`, alle 5 Minuten gelesen: `fail2ban.banned`, `fail2ban.failed` pro Jail.
- Authentifizierungslogs: Zeilen von `sshd`, `sudo`, `su` und `fail2ban` werden beim Eintreffen analysiert (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Die Vorlage „SSH-Brute-Force-Angriff“ stützt sich darauf.
- `ssh`: Verfügbarkeit und Banner von SSH-Servern, ohne Authentifizierung (der Agent liest das Banner, sendet sein eigenes und schließt; der Server protokolliert eine vor der Authentifizierung beendete Verbindung). Eine Prüfung `ssh.can_connect` pro Ziel: kritisch, wenn der Port nicht antwortet oder nicht SSH spricht, Warnung, wenn das Banner nicht zu `expect_banner` passt oder Protokoll 1 meldet; Metrik `ssh.response_time`. Inaktiv, bis Ziele angegeben sind:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST-API des Wazuh-Managers (Port 55000) mit einem API-Konto, das die Rolle `readonly` besitzt (`url`, `username`, `password`, `insecure: true` für sein selbstsigniertes Zertifikat). Manager-Daemons (`wazuh.manager.daemons`: kritisch, wenn analysisd, remoted, wazuh-db, modulesd … gestoppt ist), Agents nach Verbindungsstatus (`wazuh.agents`, Tag `status`), empfangene, verarbeitete und verworfene Ereignisse, geschriebene Alarme, Queue-Auslastung von analysisd und remoted, remoted-Sitzungen und Bytes.
- `suricata`: die Datei `eve.json` (standardmäßig `/var/log/suricata/eve.json`), während des Wachsens verfolgt: letzter `stats`-Datensatz (erfasste und verworfene Pakete, Verwerfungsanteil `suricata.capture.drop_rate`, Dekodierung, Flows, TCP, Erkennung, Flows pro Anwendungsprotokoll, Speicher) und Alarme, gezählt nach Schweregrad und Aktion (`suricata.alerts`). Prüfung `suricata.can_read`: kritisch, wenn der letzte `stats`-Datensatz älter als `stale_after` ist (5 Min.; Suricata gestoppt oder `stats` fehlt in den `eve-log`-Typen). Beim ersten Durchlauf werden nur die letzten 4 MiB der Datei gelesen.

## Zertifikate

`x509` überwacht die auf dem Host installierten Zertifikate: `tls.cert.days_left` und die Prüfung `tls.cert.expiry` (Warnung unter 21 Tagen, kritisch unter 7 Tagen), stündlich gelesen.

- Standardmäßig gelesene Pfade: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Erkennung (`discover`, standardmäßig an): die von Apache, nginx, Postfix, Dovecot und HAProxy deklarierten Zertifikate.
- Windows: der Computerspeicher (`stores: [My]`), ohne durch ein neueres ersetzte oder seit mehr als 30 Tagen abgelaufene Zertifikate.

Die Seite **Zertifikate** der Oberfläche versammelt alle von Agents und Synthetic-Tests erfassten Zertifikate, nach Ablauf sortiert.

## Hardware und System

| Integration | Quelle | Metriken und Prüfungen |
|---|---|---|
| `smart` | `smartctl`, alle 30 Min., ohne einen ruhenden Datenträger zu wecken | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` oder `ntpq`; `w32tm` unter Windows | `ntp.offset`, Prüfung `ntp.in_sync` |
| `updates` | Cache des Paketmanagers (kein `apt update`), stündlich gelesen | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: Prüfung `windows.updates.pending` |
| `systemd_timers` | `systemctl` | Prüfung `systemd.timer`: kritisch, wenn der letzte Lauf fehlgeschlagen ist, Warnung, wenn ein aktiver Timer seit zwei Perioden nicht gelaufen ist |
| `virtualbox` | `VirtualBox.xml` der Konten und Prozesse | `virtualbox.vms.running`, `.total`, Prüfung `virtualbox.vm.running` für VMs mit Autostart |
| `btrfs` | `/sys/fs/btrfs` (Fehlerzähler: Kernel 5.14 und neuer, sonst `btrfs device stats`) | pro eingehängtem Dateisystem: `btrfs.allocated`, `.used`, `.usage` pro Typ (`usage_type`) und Profil (`replication_type`), `btrfs.unallocated` und `.unallocated.pct`, `btrfs.device.errors`; Prüfung `btrfs.health`: kritisch, wenn ein Gerät fehlt, Warnung, wenn Fehlerzähler nicht null sind |
| `nfs` | Client: `/proc/1/mountstats`; Server: `/proc/net/rpc/nfsd` | Client, pro Mount: Operationen, gelesene und geschriebene Bytes, mittlere Round-Trip- und Ausführungszeiten, Wiederholungen, Timeouts, Nutzung; Prüfung `nfs.mount` (kritisch, wenn `statfs` nicht innerhalb von `timeout`, 5 s, antwortet: hängender Mount). Server: nfsd-Threads, RPC-Aufrufe und fehlerhafte Aufrufe, Bytes, Operationen pro Version, Exporte; Prüfung `nfs.server` |

Ein NFS-Server in einem Container hält seine Statistiken in seinem eigenen Netzwerk-Namespace: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` beschränkt die verfolgten Mounts (Muster).

## Prozesse, Ports und Seiten

Auch ohne spezifische Integration kann der Agent prüfen:

- ob ein Prozess vorhanden ist (`checks.processes`): Prüfung `process.up` und Metrik `process.count`;
- eine HTTP-Seite (`checks.http`) oder einen TCP-Port (`checks.tcp`), aus dem Netzwerk des Hosts.

## Ihre eigenen Metriken

Der Agent lauscht auf StatsD im DogStatsD-Format unter `127.0.0.1:8125/udp`, aggregiert über 15 Sekunden und sendet alles als reguläre Metriken:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Für eine Anwendung, die bereits OpenMetrics-Metriken veröffentlicht, für Prüfskripte oder -programme (Plugins) oder für über Syslog gesendete Logs siehe [Generische Erfassung](/de/docs/generic-collection/).

Zähler (`c`) werden zu Summen, Gauges (`g`) zu Werten, Timer (`ms`, `h`) zu Verteilungen (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Für OpenTelemetry-Metriken siehe [Traces](/de/docs/traces/).
