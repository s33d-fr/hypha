---
id: network-storage-backups
path: /de/docs/network-storage-backups/
title: "Selbst gehostetes Netzwerk, Speicher und Backups: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Netzwerk, Speicher und Backups
section: Integrationen
order: 29
updated: 2026-11-21
description: Selbst gehostete Netzwerk- und Datendienste mit HYPHA überwachen - Pi-hole und AdGuard Home (DNS-Filterung), Unbound, Caddy, MinIO, den MQTT-Broker Mosquitto, Proxmox Backup Server, Borg und restic (Alter des letzten Backups).
lead: DNS-Anfragen und Blockierung, Upstream-Server, Kapazität des Objektspeichers, MQTT-Clients und vor allem Alter und Zustand des letzten Backups jeder Gruppe oder jedes Repositories, schreibgeschützt ausgelesen.
---
## Auf einen Blick

| Software | Erfassung | Aktivierung | Namespace | Getestet auf |
|---|---|---|---|---|
| Pi-hole | REST-API von Pi-hole 6 (`/api`) | auto, wenn `/etc/pihole` existiert, oder `password` gesetzt | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (Konto der Weboberfläche) | sobald `username` und `password` gesetzt sind | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto, wenn `/etc/unbound/unbound.conf` existiert | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | Admin-API (`:2019`) + OpenMetrics-Profil `caddy` | Sonde auto auf `127.0.0.1:2019`; Profil zu deklarieren | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics-Profile `minio` und `minio_bucket` | zu deklarieren | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS`-Topics über MQTT 3.1.1 | auto, wenn `/etc/mosquitto` existiert, oder `username` gesetzt | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), Token mit der Rolle Audit | sobald der Token gesetzt ist | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (und `borg info`) | sobald ein Repository deklariert ist | `borg.*` | Borg 1.4.4 (Server 1.4.0) |
| restic | `restic snapshots --json` (und `restic stats`) | sobald ein Repository deklariert ist | `restic.*` | restic 0.18.1, rest-server |

Jede Software lief in einer Testumgebung von S33D, in einem Container, mit echten Daten: echten DNS-Anfragen, echten Backups, danach provozierten Störungen (unterbrochenes Backup, beschädigter Chunk, gestoppter Upstream). Die Sonden akzeptieren **Instanzen** (`instances:`, ein benannter Eintrag pro zusätzlichem Server) und **feste Tags** (`tags:`), die an alle ihre Metriken und Prüfungen angehängt werden. In diese Software wird nie etwas geschrieben.

## Pi-hole

Pi-hole 6 stellt auf seinem Webserver eine REST-API bereit (standardmäßig Ports 80 und 443). Legen Sie ein **App-Passwort** an (Settings › Web interface / API › Configure app password): Es umgeht die Zwei-Faktor-Authentifizierung und lässt sich entfernen, ohne das Passwort der Oberfläche anzutasten.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Der Agent öffnet bei der ersten Erfassung eine Sitzung, behält sie, solange Pi-hole sie akzeptiert, und schließt sie beim Beenden: Pi-hole begrenzt die Zahl offener Sitzungen. Ein Pi-hole ohne Passwort wird ohne `password` gelesen.

| Metrik | Bedeutung |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | über die letzten 24 Stunden (gleitendes Fenster von FTL) |
| `pihole.queries.percent_blocked` | Anteil blockierter Anfragen (%) |
| `pihole.queries.frequency` | Anfragen pro Sekunde (jüngster FTL-Mittelwert) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | Anfragen nach Behandlung (Gravity, Cache, weitergeleitet …) und nach Antwort |
| `pihole.clients.active`, `pihole.clients.total` | Clients |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | gelistete Domains, Sekunden seit der letzten Listenaktualisierung |
| `pihole.blocking.enabled` | 1, wenn die Blockierung aktiv ist |
| `pihole.messages`, `pihole.messages.by_type` | FTL-Warnungen (Tools › Diagnosis) |
| `pihole.updates_available` | Komponenten (Core, Web, FTL), für die Pi-hole eine neuere Version meldet |

Prüfungen: `pihole.can_connect` und `pihole.blocking` (Warnung: Blockierung deaktiviert, mit der Restzeit; kritisch: Blockierung fehlgeschlagen).

## AdGuard Home

Der Agent liest `/control/status`, `/control/stats` und `/control/filtering/status` mit dem Konto der Weboberfläche über Basic-Authentifizierung. Er ruft nie `/control/version.json` auf (das die Server von AdGuard abfragt) und keine schreibende Route.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrik | Bedeutung |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | über das Statistikfenster von AdGuard Home (standardmäßig 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | durch Safe Browsing, Safe Search, Kindersicherung ersetzte Antworten |
| `adguard.processing_time` | mittlere Verarbeitungszeit (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | Antworten und mittlere Zeit (ms) jedes Upstream-Servers |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | Regeln und Alter (s) jeder aktivierten Liste |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | aktivierte Listen, Regeln insgesamt, leere oder nie heruntergeladene Listen, älteste Aktualisierung |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Prüfungen: `adguard.can_connect` und `adguard.protection` (Warnung: Schutz deaktiviert; kritisch: DNS-Server gestoppt).

## Unbound

Aktivieren Sie den Steuerkanal (das Debian-Paket tut dies bereits, auf einem Unix-Socket) und vorzugsweise erweiterte Statistiken:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

Der Agent führt `unbound-control stats_noreset` alle 30 Sekunden ohne Shell aus: Zähler werden nicht zurückgesetzt. Zähler ergeben ein Delta pro Intervall; liest ein anderes Werkzeug `stats` (das zurücksetzt), geht ein einzelnes Intervall verloren.

- Zähler: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Prüfung `unbound.can_connect`: kritisch, wenn `unbound-control` fehlschlägt (Unbound gestoppt, Steuerkanal deaktiviert, Schlüssel unlesbar).

## Caddy

Caddy stellt seine Prometheus-Metriken auf seiner Admin-API bereit (`/metrics`, Port 2019). Die Metriken des HTTP-Servers erfordern die globale Option `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (nach `server` und `handler`), `caddy.http.request.duration` (Histogramm: `.count` nach `code` = Antworten pro Code, `.p95` …), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 pro `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Die Sonde `caddy` liest nur (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) und `/reverse_proxy/upstreams` (`caddy.upstream.requests`: laufende Anfragen, `caddy.upstream.fails`: durch passive Health Checks gezählte Fehler, `caddy.upstreams`, `caddy.upstreams.failing`). Prüfung `caddy.can_connect`. Die Admin-API darf nie zum Netzwerk hin offen sein.

## MinIO

MinIO stellt seine Metriken unter `/minio/v2/metrics/cluster` (Cluster) und `/minio/v2/metrics/bucket` (pro Bucket) bereit. Erzeugen Sie den Prometheus-Token von MinIO und legen Sie dann den Wert `bearer_token` in einer Datei ab, die nur der Agent lesen kann:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

Ohne Token antwortet MinIO mit 403, außer bei `MINIO_PROMETHEUS_AUTH_TYPE=public`. In einem Cluster genügt ein Agent (der Cluster-Endpunkt aggregiert jeden Node; Tag `server`).

- Gesundheit: `minio.cluster.health.status` (1 = gesund), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapazität: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (Bytes).
- Belegung (nach dem ersten Durchlauf des MinIO-Scanners): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; pro Bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3-API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Nodes: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO veröffentlicht keine Images oder Binärdateien seiner freien Edition mehr: Die getestete Version wurde aus den offiziellen Quellen gebaut.

## Mosquitto

Der Agent verbindet sich über MQTT 3.1.1 mit dem Broker, abonniert `$SYS/broker/#` mit QoS 0, liest die Retained-Werte und trennt sich dann: Er veröffentlicht nie. Geben Sie ihm ein Konto, das nur `$SYS` liest:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- Gauges: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Zähler (Delta pro Intervall): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Prüfung `mosquitto.can_connect`: Konto abgelehnt (CONNACK 4 oder 5), Abonnement von der ACL abgelehnt oder kein `$SYS`-Topic empfangen (`sys_interval 0`).

## Proxmox Backup Server

Legen Sie einen Benutzer und einen API-Token mit der Rolle **Audit** auf dem Pfad `/` an, für den Benutzer UND für den Token (die Rechte eines Tokens sind die Schnittmenge beider):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

Das Abonnement wird nie gelesen. Bei jeder Erfassung:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (Schätzung von PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Backup-Gruppen (VM, Container, Host; alle Namespaces): `proxmox_backup.group.last_backup.age` (Sekunden seit dem letzten Backup) und `proxmox_backup.group.snapshots`, Tags `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verifizierungen (alle 15 Min.): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Seit der vorherigen Erfassung fehlgeschlagene Tasks: `proxmox_backup.tasks.failed` (`pbs_task`) und ein Ereignis pro Task.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Prüfungen: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritisch: Datastore im Fehlerzustand), `proxmox_backup.job` (letzter Lauf jedes Verify-, Prune-, Sync- und Garbage-Collection-Jobs; kritisch bei Fehler), `proxmox_backup.backup` (letzter Backup-Task jeder Gruppe über 7 Tage, alle 5 Min. neu gelesen: kritisch bei Fehler, behoben, sobald das nächste gelingt).

## Borg und restic

Der Agent führt das auf der Maschine installierte Werkzeug ohne Shell und **ohne Sperre** aus: `borg --bypass-lock`, `restic --no-lock`. Ein laufendes Backup, Prune oder eine laufende Prüfung wird durch das Monitoring nie behindert oder verzögert. Jedes Repository wird alle 15 Minuten neu gelesen.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- Die Passphrase gelangt nie in die Befehlszeile oder in eine sichtbare Umgebungsvariable: Borg erhält sie über seine Standardeingabe (`BORG_PASSPHRASE_FD=0`), restic liest seine `--password-file` selbst. Eine Datei mit Passphrase, Passwort oder Adresse, die für die Gruppe oder für alle offen ist oder nicht root gehört, wird abgelehnt.
- `env:` übergibt Variablen ohne Secrets (zum Beispiel `AWS_SHARED_CREDENTIALS_FILE`, das auf eine nur für root lesbare Datei zeigt); ein Passwort innerhalb einer Repository-Adresse wird abgelehnt (verwenden Sie `repository_file`).
- Unter systemd läuft das Werkzeug in einer eigenen, begrenzten Unit (512 MiB, ein halber Kern, niedrige E/A-Priorität, auf `timeout` begrenzt): Ein großes Repository belastet den Agent nicht. Borg hält sein Arbeitsverzeichnis in `/var/lib/hypha/borg`.
- restic wiederholt Versuche mehrere Minuten lang gegen einen nicht erreichbaren Server: Die Erfassung stoppt bei `timeout`, und die Prüfung wird kritisch.

| Metrik | Bedeutung |
|---|---|
| `borg.last_archive.age` | Sekunden seit dem Beginn des letzten vollständigen Archivs |
| `borg.archives`, `borg.checkpoints` | vollständige Archive, Checkpoints (`.checkpoint`) |
| `borg.repository.last_modified.age` | Sekunden seit dem letzten Schreibzugriff auf das Repository |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | mit `stats: true`: gespeicherte Größe (dedupliziert und komprimiert), dedupliziert, gesamt |
| `restic.last_snapshot.age` | Sekunden seit dem letzten Snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | Snapshots, Alter des letzten pro Maschine |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | letzter Snapshot (restic 0.17 oder neuer) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | mit `stats: true` |

Tag `repository` (der `name` des Repositories). Prüfungen: `borg.can_connect` und `restic.can_connect` (Repository lesbar, andernfalls kritisch: Server nicht erreichbar, Passphrase abgelehnt, schlecht geschützte Datei), `borg.backup` (Warnung: Das letzte Backup brach auf halbem Weg ab, ein Checkpoint ist neuer als das letzte vollständige Archiv; kritisch: kein Archiv) und `restic.backup` (kritisch: kein Snapshot).

## Monitor-Vorlagen

- **DNS**: Pi-hole nicht erreichbar, Pi-hole-Blockierung deaktiviert, alte Pi-hole-Blocklisten, Pi-hole-Warnungen, AdGuard Home nicht erreichbar, AdGuard-Home-Schutz deaktiviert, alte oder leere Filterlisten, Unbound nicht erreichbar, SERVFAIL-Antworten von Unbound, von Unbound verworfene Anfragen, ungültige DNSSEC-Antworten.
- **Web**: Caddy-Admin-API nicht erreichbar, Caddy-Upstream ausgefallen, Neuladen der Caddy-Konfiguration fehlgeschlagen, Caddy-5xx-Antworten.
- **Speicher**: fehlerhafter MinIO-Cluster, MinIO-Laufwerke oder -Nodes offline, sich heilende Laufwerke, wenig freier Platz bei MinIO, 5xx-Fehler der S3-API.
- **Message Queues**: Mosquitto nicht erreichbar, verworfene MQTT-Nachrichten, fehlende MQTT-Clients.
- **Backups**: Proxmox Backup Server nicht erreichbar, Datastore nicht verfügbar oder fast voll, fehlgeschlagenes PBS-Backup, fehlgeschlagener PBS-Job, Snapshots mit fehlgeschlagener Verifizierung, unlesbares Borg- oder restic-Repository, unterbrochenes letztes Borg-Backup, restic-Repository ohne Snapshots und **letztes Backup zu alt** für PBS (pro Gruppe), Borg und restic (pro Repository), Schwellenwerte in Stunden (standardmäßig 48 h kritisch, 26 h Warnung).

## Fertige Dashboards

**Dashboards › Katalog**: Pi-hole, AdGuard Home und Unbound (Familie **DNS**), Caddy (**Web**), MinIO (**Speicher**), Mosquitto (**Message Queues**), Proxmox Backup Server, Borg und restic (**Backups**).

## Nicht getestet

- MinIO-Cluster mit mehreren Nodes (getestet auf einem Node und einem Laufwerk) und das Heilen von Laufwerken.
- Proxmox Backup Server: Sync zwischen zwei Servern, Bänder, Wechsel-Datastores und Namespaces (über die API gelesen, ohne echten Test).
- Pi-hole 6 über HTTPS und Zwei-Faktor-Authentifizierung; AdGuard Home hinter einem Reverse Proxy.
- Mosquitto über TLS (`mqtts://`); andere MQTT-Broker (EMQX, HiveMQ: ihre `$SYS`-Topics unterscheiden sich).
- Borg 2 (neues Format und neue Befehle); restic-Repositories auf S3 oder SFTP.
