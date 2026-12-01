---
id: self-hosted-apps
path: /de/docs/self-hosted-apps/
title: "Selbst gehostete Apps: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Selbst gehostete Apps
section: Integrationen
order: 29
updated: 2026-11-21
description: "Die beliebtesten selbst gehosteten Anwendungen mit HYPHA überwachen: Nextcloud, Jellyfin, Syncthing, Immich, Gitea und Forgejo, Matrix Synapse, Home Assistant und Mastodon, über ihre API oder ihre Prometheus-Metriken."
lead: Acht Anwendungen, die man selbst hostet, über ihre native Schnittstelle ausgelesen, mit Zustand, Benutzern, Job-Queues, Speicher und Synchronisation, mit Monitor-Vorlagen und einem fertigen Dashboard für jede.
---
## Auf einen Blick

Jede Anwendung wird auf dem direktesten Weg gelesen, den sie bietet: über ihre API, wenn ihre Prometheus-Metriken das Wesentliche auslassen (Nextcloud, Jellyfin, Syncthing, Immich), sonst über ein Profil des [OpenMetrics-Readers](/de/docs/generic-collection/). Alles wurde gegen die echte Software getestet, die in einem Container in einer Testumgebung von S33D lief (letzte Spalte).

| Anwendung | Erfassung | Aktivierung | Namespace | Getestet auf |
|---|---|---|---|---|
| Nextcloud | Sonde: `status.php` und serverinfo-API | sobald `url` gesetzt ist | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | Sonde: `/health` und Server-API | auto auf `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | Sonde: REST-API | auto auf `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (zwei verbundene Geräte) |
| Immich | Sonde: Server-API | sobald `url` gesetzt ist | `immich.*` | Immich 3.4.2 |
| Gitea und Forgejo | Profil `gitea` oder `forgejo` (`/metrics`) | zu deklarieren | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | Profil `synapse` (`/_synapse/metrics`) | zu deklarieren | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | Profil `homeassistant` (`/api/prometheus`) | zu deklarieren | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | Profile `mastodon` und `mastodon_streaming` | zu deklarieren | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (Web, Sidekiq, Streaming) |

Die Sonden lesen nur: kein Schreiben, kein gestarteter Job, kein Aufruf, der die Anwendung veranlassen würde, einen externen Dienst zu kontaktieren. Schlüssel legen Sie am besten in einer Datei ab, die nur der Agent lesen kann (`api_key_file`, `token_file`), bei jeder Erfassung erneut gelesen: Ein geänderter Schlüssel wird ohne Neustart des Agents übernommen. `hypha-agent check-config` zeigt sie maskiert an.

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

Die vier Sonden akzeptieren `instances` (mehrere Nextcloud oder Syncthing auf einer Maschine, jede mit ihrem `name`, Tag `instance_name`).

## Nextcloud

Die Sonde liest `status.php` ohne Konto (installiert, Wartungsmodus, ausstehendes Datenbank-Upgrade, Version) und dann die API der App **serverinfo** (standardmäßig mitgeliefert und aktiviert). Am einfachsten ist ein eigener Token von serverinfo, der nur Zugriff auf diese Statistiken gibt:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Derselbe Token kommt in `token_file` (Header `NC-Token`). Andernfalls verwenden Sie ein Administratorkonto und ein App-Passwort (`username`, `password`).

- Prüfungen: `nextcloud.can_connect`, `nextcloud.status` (kritisch im Wartungsmodus, wenn die Datenbank auf `occ upgrade` wartet oder die Installation unvollständig ist; serverinfo wird dann nicht abgefragt).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (Tag `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (Tag `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (freier Platz des Datenordners), `nextcloud.database.size` (Tag `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Die Anzahl von Dateien und Speichern entspricht dem, was serverinfo über seinen Hintergrundjob aktuell hält (`occ serverinfo:update-storage-statistics` aktualisiert sie). App-Updates werden nicht gelesen: Die Sonde behält die Standardwerte von serverinfo (`skipApps`, `skipUpdate`), damit Nextcloud nie dazu gebracht wird, den App Store abzufragen.

Nextcloud 35 (im Test gesehen) veröffentlicht außerdem `/metrics` im OpenMetrics-Format (aktive Benutzer, Sitzungen, Hintergrundjobs), standardmäßig auf das Loopback beschränkt (`openmetrics_allowed_clients` in `config.php`): Der generische Reader kann es lesen, die Sonde deckt das Wesentliche ab.

## Jellyfin

Ohne Schlüssel liest die Sonde `/health` (`Healthy`, `Degraded`, `Unhealthy`) und die öffentliche Version. Mit einem API-Schlüssel (**Dashboard › API Keys**) liest sie außerdem Sitzungen, Bibliotheken und geplante Tasks. Jellyfin 12.4 akzeptiert den Schlüssel nur im Header `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` und `?api_key=` werden abgelehnt): Genau den sendet der Agent.

- Prüfungen: `jellyfin.can_connect`, `jellyfin.health` (Warnung bei `Degraded`, kritisch bei `Unhealthy`), `jellyfin.scheduled_tasks` (Warnung, wenn der letzte Lauf eines Tasks fehlgeschlagen ist, mit seinem Namen und seiner Meldung).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- In den letzten 16 Minuten aktive Sitzungen: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (Tag `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (Tag `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book` …), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Das `/metrics` von Jellyfin (`EnableMetrics` in `system.xml`) veröffentlicht nur Metriken der .NET-Laufzeit und der HTTP-Anfragen: Der generische Reader kann es ebenfalls lesen.

## Syncthing

Ohne Schlüssel liest die Sonde `/rest/noauth/health`. Mit dem GUI-Schlüssel (**Actions › Settings › GUI › API Key**, Header `X-API-Key`) liest sie jede Minute Geräte, Verbindungen, Ordner und Fehler. Da `/rest/db/status` für Syncthing teuer ist, stellt die Sonde eine Anfrage pro Ordner und Minute und hört bei 100 Ordnern auf.

- Prüfungen: `syncthing.can_connect`; `syncthing.folder` pro Ordner (Tags `folder`, `folder_label`, `folder_type`): kritisch bei Fehler (fehlende Markierung `.stfolder`, Berechtigungen, Datenträger), Warnung, wenn Dateien nicht empfangen werden können oder der Änderungswächter ausfällt, OK, wenn pausiert; `syncthing.device` pro entferntem Gerät (Tags `device`, `device_id` auf 7 Zeichen): OK verbunden oder pausiert, Warnung getrennt, mit dem Datum der letzten Sichtung.
- Ordner: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (Tag `state`: `idle`, `scanning`, `syncing`, `error`, `paused` …).
- Geräte: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 solange verbunden), `syncthing.device.transfer.in` und `.transfer.out` (Bytes); `syncthing.devices` (Tag `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 veröffentlicht außerdem `/metrics` (Schlüssel erforderlich): Ordnerzustände und -volumen als Codes, ohne Fehler oder fehlende Geräte; die REST-Sonde liefert sie in Klartext.

## Immich

Ohne Schlüssel liest die Sonde `/api/server/ping` und die Version. Mit einem API-Schlüssel (**Account Settings › API Keys**), der die Berechtigungen `server.storage`, `server.statistics` und `job.read` besitzt (und sonst nichts), liest sie den Bibliotheks-Datenträger, die Anzahl der Fotos und Videos und die Job-Queues.

- Prüfungen: `immich.can_connect`, `immich.queues` (Warnung, wenn eine Queue pausiert ist oder fehlgeschlagene Jobs enthält, mit deren Namen).
- `immich.storage.size`, `.storage.used`, `.storage.available` (Bytes), `immich.storage.usage` (%).
- `immich.assets` und `immich.usage.by_type` (Tag `type`: `photo`, `video`), `immich.usage`, `immich.users`; pro Konto (Tag `user`): `immich.user.usage`, `immich.user.assets` und bei einem Kontingent `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (Tags `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion` … und `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Die Prometheus-Metriken von Immich (`IMMICH_TELEMETRY_INCLUDE=all`, Ports 8081 und 8082) liefern meist interne Dauern und Queue-Aktivität, ohne den Datenträger oder den Queue-Zustand: Der generische Reader kann sie ebenfalls lesen. Stolperfalle, auf Immich 3.4.2 gesehen: Mit der Standard-Lauschadresse (`::`) antworten beide Ports auf jede Anfrage mit „400 Bad Request“; mit `IMMICH_HOST=0.0.0.0` werden sie lesbar.

## Gitea und Forgejo

In `app.ini`: `[metrics] ENABLED = true` (oder `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` in einem Container). Mit `[metrics] TOKEN = …` kommt der Token in `bearer_token_file`. Forgejo veröffentlicht dieselben Familien `gitea_*` wie Gitea: Die Profile `gitea` und `forgejo` sind identisch und ergeben dieselben Namen `gitea.*`, also dieselben Dashboards und Monitore (`instance_name` unterscheidet sie).

- `gitea.repositories`, `gitea.users` (Tag `state`: `active`, `inactive` bei Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (Tag `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Das sind Zählungen aus der Datenbank (Gauges): Der Zustand der Forge wird über `openmetrics.can_connect` und einen HTTP-Synthetic-Test auf die Weboberfläche verfolgt.

## Matrix Synapse

In `homeserver.yaml`: `enable_metrics: true` und ein eigener Listener, gebunden an das Loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (Tags `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, Tag `name`: `federation_sender`, `appservice_sender` …).
- Föderation: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Benutzer: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (Wartezeit auf eine Datenbankverbindung), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Die öffentliche Gesundheit von Synapse wird ebenfalls durch einen HTTP-Synthetic-Test auf `/health` (Antwort `OK`) des Client-Listeners verfolgt.

## Home Assistant

In `configuration.yaml`: `prometheus:` (die native Prometheus-Integration). Ihre Route `/api/prometheus` verlangt einen langlebigen Zugriffstoken (**Profile › Security › Long-lived access tokens**), gesetzt in `bearer_token_file`.

- Pro Entität (Tags `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = nicht verfügbar), `homeassistant.entity.state_changes`.
- Sensoren: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (Tag `state`).
- Thermostate: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (Tag `action`).
- `homeassistant.update.available` (1 = ein Update wartet), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Ein Zuhause mit mehreren hundert Entitäten überschreitet die Grenze von 2.000 Serien eines Ziels (mindestens zwei Serien pro Entität): Erhöhen Sie `max_series` im Eintrag oder lassen Sie Domänen in der Konfiguration der Prometheus-Integration von Home Assistant aus (`filter`). Weitere Familien (`homeassistant_sensor_unit_*`, Update-Zeiten) lassen sich über `metrics` und `rename` ergänzen.

## Mastodon

Umgebungsvariablen von Mastodon (auf 4.7.6 gesehen): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` und entweder `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (Web und Sidekiq liefern je ihr eigenes `/metrics` auf `MASTODON_PROMETHEUS_EXPORTER_PORT`, standardmäßig 9394: ein Port pro Dienst, wenn sie auf derselben Maschine laufen) oder der Prozess `bin/prometheus_exporter`, der sie einsammelt. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` ergänzt die Sidekiq-Queues (Größe, Latenz), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` die HTTP-Anfragen. Der Streaming-Server veröffentlicht `/metrics` auf seinem Port (4000) ohne jede Einstellung.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detailliert): `mastodon.http.requests` (Tag `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (Summaries in s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (mit dem Header `X-Request-Start` des Reverse Proxys).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (Tag `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` und `.queue.latency` (s, pro `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (Tag `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` und `.messages_sent` (Tag `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Die Metriken zu Puma und zu den Sidekiq-Queues werden von Mastodon in Intervallen gesammelt: Direkt nach einem Neustart fehlen sie für kurze Zeit. Die öffentliche Gesundheit wird ebenfalls durch einen HTTP-Synthetic-Test auf `/health` (Antwort `OK`) und `/api/v1/streaming/health` verfolgt.

## Monitor-Vorlagen

Unter **Monitore › Neu › Aus einer Vorlage**, Familie **Applications auto-hébergées** (selbst gehostete Apps):

- **Nextcloud**: nicht erreichbar, außer Betrieb (Wartung, ausstehendes Upgrade), freier Platz (GiB), OPcache voll.
- **Jellyfin**: nicht erreichbar, nicht gesund, fehlgeschlagene geplante Tasks, gleichzeitige Transkodierungen.
- **Syncthing**: nicht erreichbar, Ordner gestört, Gerät getrennt, Gerät seit N Stunden abwesend, Ordner seit einer Stunde im Rückstand.
- **Immich**: nicht erreichbar, blockierte Job-Queues (pausiert, Fehler), Bibliotheks-Datenträger, wartende Jobs.
- **Gitea und Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: Ziel nicht erreichbar (nach `instance_name`); bei Synapse Verzug der Ereignisverarbeitung, Föderations-Queue und langsame Anfragen; bei Home Assistant nicht verfügbare Entität, schwache Batterie und verfügbares Update; bei Mastodon Sidekiq-Queues im Rückstand, zu wiederholende Jobs und in Puma wartende Anfragen.

## Fertige Dashboards

**Dashboards › Katalog**, Familie **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea und Forgejo, Matrix Synapse, Home Assistant, Mastodon (mit Streaming), mit einem Klick installiert und danach wie jedes Dashboard bearbeitbar.

## Was getestet wurde

Jede Anwendung lief in einem Container in der Testumgebung von S33D, mit Testkonten und eigens angelegten Daten. Der Agent las sie zunächst im Dry-Run-Modus aus, danach sendete der Agent 0.11 des Testhosts seine Metriken an HYPHA: Jede Prüfung und jede Metrik der fertigen Dashboards wurde dort gesehen, außer `synapse.push.processed` und `synapse.push.failed` (im Test gab es kein Push-Gateway).

Provozierte Störungen, gesehen und danach wieder normalisiert: Nextcloud im Wartungsmodus (`nextcloud.status` kritisch); Jellyfin, Home Assistant und Sidekiq von Mastodon gestoppt (kritisch); zweites Syncthing gestoppt (`syncthing.can_connect` kritisch und beim ersten Gerät getrennt als Warnung mit dem Datum der letzten Verbindung); Syncthing-Ordner ohne seine Markierung `.stfolder` (kritisch); Immich-Queue pausiert (Warnung).

Noch auf einer echten Installation zu sehen: Jellyfin-Transkodierung, Synapse-Pushes und Föderation zwischen zwei Matrix-Servern, ein Home-Assistant-Zuhause mit mehreren hundert Entitäten (der Test hatte 127), föderiertes Mastodon unter Last, Immich-Kontingente; fehlgeschlagene geplante Tasks bei Jellyfin und fehlgeschlagene Jobs bei Immich sind nur an in den Tests veränderten echten Antworten geprüft.
