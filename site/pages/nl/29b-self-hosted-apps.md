---
id: self-hosted-apps
path: /nl/docs/self-hosted-apps/
title: "Zelf gehoste apps: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Zelf gehoste apps
section: Integraties
order: 29
updated: 2026-11-21
description: "Monitor de populairste zelf gehoste applicaties met HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea en Forgejo, Matrix Synapse, Home Assistant en Mastodon, via hun API of hun Prometheus-metrieken."
lead: "Acht applicaties die mensen zelf hosten, gelezen via hun eigen interface: gezondheid, gebruikers, jobwachtrijen, opslag, synchronisatie, met voor elk monitorsjablonen en een kant-en-klaar dashboard."
---
## In één oogopslag

Elke applicatie wordt gelezen op de meest directe manier die ze biedt: via haar API wanneer haar Prometheus-metrieken het essentiële missen (Nextcloud, Jellyfin, Syncthing, Immich), anders via een profiel van de [OpenMetrics-lezer](/nl/docs/generic-collection/). Alles is getest met de echte software die in een container draaide in een S33D-testomgeving (laatste kolom).

| Applicatie | Verzameling | Activering | Naamruimte | Getest op |
|---|---|---|---|---|
| Nextcloud | probe: `status.php` en serverinfo-API | zodra `url` is ingesteld | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | probe: `/health` en server-API | auto op `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | probe: REST-API | auto op `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (twee gekoppelde apparaten) |
| Immich | probe: server-API | zodra `url` is ingesteld | `immich.*` | Immich 3.4.2 |
| Gitea en Forgejo | profiel `gitea` of `forgejo` (`/metrics`) | te declareren | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profiel `synapse` (`/_synapse/metrics`) | te declareren | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profiel `homeassistant` (`/api/prometheus`) | te declareren | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profielen `mastodon` en `mastodon_streaming` | te declareren | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

De probes lezen alleen: niets schrijven, geen job starten, geen aanroep waardoor de applicatie contact zou zoeken met een externe dienst. Sleutels zet je het best in een bestand dat alleen de agent kan lezen (`api_key_file`, `token_file`); het wordt bij elke verzameling opnieuw gelezen, zodat een gewijzigde sleutel wordt opgepikt zonder de agent te herstarten. `hypha-agent check-config` toont ze gemaskeerd.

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

De vier probes accepteren `instances` (meerdere Nextcloud- of Syncthing-installaties op één machine, elk met zijn `name`, tag `instance_name`).

## Nextcloud

De probe leest `status.php` zonder account (geïnstalleerd, onderhoudsmodus, databaseopwaardering in afwachting, versie) en daarna de API van de app **serverinfo** (standaard meegeleverd en ingeschakeld). Het eenvoudigst is een eigen token van serverinfo, dat alleen toegang geeft tot deze statistieken:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Hetzelfde token komt in `token_file` (header `NC-Token`). Anders gebruik je een beheerdersaccount en een app-wachtwoord (`username`, `password`).

- Controles: `nextcloud.can_connect`, `nextcloud.status` (kritiek in onderhoudsmodus, wanneer de database wacht op `occ upgrade` of wanneer de installatie onvoltooid is; serverinfo wordt dan niet bevraagd).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (tag `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (tag `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (vrije ruimte van de gegevensmap), `nextcloud.database.size` (tag `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

De aantallen bestanden en opslagruimtes zijn die welke serverinfo via zijn achtergrondtaak bijhoudt (`occ serverinfo:update-storage-statistics` ververst ze). App-updates worden niet gelezen: de probe behoudt de standaardwaarden van serverinfo (`skipApps`, `skipUpdate`), zodat Nextcloud nooit de app store hoeft te bevragen.

Nextcloud 35 (gezien in de test) publiceert ook `/metrics` in OpenMetrics-formaat (actieve gebruikers, sessies, achtergrondtaken), standaard beperkt tot de loopback (`openmetrics_allowed_clients` in `config.php`): de generieke lezer kan het lezen, de probe dekt het essentiële.

## Jellyfin

Zonder sleutel leest de probe `/health` (`Healthy`, `Degraded`, `Unhealthy`) en de openbare versie. Met een API-sleutel (**Dashboard › API Keys**) leest hij ook sessies, bibliotheken en geplande taken. Jellyfin 12.4 accepteert de sleutel alleen in de header `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` en `?api_key=` worden geweigerd): dat is wat de agent verstuurt.

- Controles: `jellyfin.can_connect`, `jellyfin.health` (waarschuwing bij `Degraded`, kritiek bij `Unhealthy`), `jellyfin.scheduled_tasks` (waarschuwing wanneer de laatste run van een taak mislukte, met zijn naam en bericht).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sessies die in de laatste 16 minuten actief waren: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (tag `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (tag `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

De `/metrics` van Jellyfin (`EnableMetrics` in `system.xml`) publiceert alleen metrieken van de .NET-runtime en van HTTP-verzoeken: de generieke lezer kan ze ook lezen.

## Syncthing

Zonder sleutel leest de probe `/rest/noauth/health`. Met de GUI-sleutel (**Actions › Settings › GUI › API Key**, header `X-API-Key`) leest hij elke minuut apparaten, verbindingen, mappen en fouten. Omdat `/rest/db/status` duur is voor Syncthing, doet de probe één verzoek per map per minuut en stopt hij bij 100 mappen.

- Controles: `syncthing.can_connect`; `syncthing.folder` per map (tags `folder`, `folder_label`, `folder_type`): kritiek bij een fout (ontbrekende markering `.stfolder`, rechten, schijf), waarschuwing wanneer bestanden niet kunnen worden ontvangen of de wijzigingsbewaker uitvalt, OK wanneer gepauzeerd; `syncthing.device` per extern apparaat (tags `device`, `device_id` op 7 tekens): OK verbonden of gepauzeerd, waarschuwing losgekoppeld, met de datum waarop het voor het laatst werd gezien.
- Mappen: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (tag `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Apparaten: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 zolang verbonden), `syncthing.device.transfer.in` en `.transfer.out` (bytes); `syncthing.devices` (tag `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 publiceert ook `/metrics` (sleutel vereist): statussen en volumes van mappen als codes, zonder fouten of ontbrekende apparaten; de REST-probe geeft ze in gewone woorden.

## Immich

Zonder sleutel leest de probe `/api/server/ping` en de versie. Met een API-sleutel (**Account Settings › API Keys**) met de rechten `server.storage`, `server.statistics` en `job.read` (en niets anders) leest hij de bibliotheekschijf, het aantal foto’s en video’s en de jobwachtrijen.

- Controles: `immich.can_connect`, `immich.queues` (waarschuwing wanneer een wachtrij gepauzeerd is of mislukte jobs bevat, met hun namen).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bytes), `immich.storage.usage` (%).
- `immich.assets` en `immich.usage.by_type` (tag `type`: `photo`, `video`), `immich.usage`, `immich.users`; per account (tag `user`): `immich.user.usage`, `immich.user.assets` en, met een quotum, `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (tags `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… en `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

De Prometheus-metrieken van Immich (`IMMICH_TELEMETRY_INCLUDE=all`, poorten 8081 en 8082) geven vooral interne duren en wachtrijactiviteit, zonder de schijf of de wachtrijstatus: de generieke lezer kan ze ook lezen. Valkuil gezien op Immich 3.4.2: met het standaard luisteradres (`::`) antwoorden beide poorten op elk verzoek met "400 Bad Request"; met `IMMICH_HOST=0.0.0.0` zijn ze weer leesbaar.

## Gitea en Forgejo

In `app.ini`: `[metrics] ENABLED = true` (of `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` in een container). Met `[metrics] TOKEN = …` komt het token in `bearer_token_file`. Forgejo publiceert dezelfde `gitea_*`-families als Gitea: de profielen `gitea` en `forgejo` zijn identiek en geven dezelfde `gitea.*`-namen, dus ook dezelfde dashboards en monitoren (`instance_name` maakt het onderscheid).

- `gitea.repositories`, `gitea.users` (tag `state`: `active`, `inactive` op Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (tag `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Dit zijn tellingen uit de database (gauges): de gezondheid van de forge volg je via `openmetrics.can_connect` en een synthetische HTTP-test op de webinterface.

## Matrix Synapse

In `homeserver.yaml`: `enable_metrics: true` en een eigen listener, gebonden aan de loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (tags `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, tag `name`: `federation_sender`, `appservice_sender`…).
- Federatie: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Gebruikers: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (wachten op een databaseverbinding), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

De openbare gezondheid van Synapse volg je ook met een synthetische HTTP-test op `/health` (antwoord `OK`) van de clientlistener.

## Home Assistant

In `configuration.yaml`: `prometheus:` (de ingebouwde Prometheus-integratie). Haar route `/api/prometheus` vereist een langlevend toegangstoken (**Profile › Security › Long-lived access tokens**), dat je instelt in `bearer_token_file`.

- Per entiteit (tags `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = niet beschikbaar), `homeassistant.entity.state_changes`.
- Sensoren: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (tag `state`).
- Thermostaten: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (tag `action`).
- `homeassistant.update.available` (1 = er wacht een update), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Een huis met enkele honderden entiteiten gaat voorbij aan het plafond van 2.000 reeksen per doel (minstens twee reeksen per entiteit): verhoog `max_series` in de vermelding, of laat domeinen weg in de configuratie van de Prometheus-integratie van Home Assistant (`filter`). Andere families (`homeassistant_sensor_unit_*`, updatetijden) kunnen worden toegevoegd via `metrics` en `rename`.

## Mastodon

Omgevingsvariabelen van Mastodon (gezien op 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, en ofwel `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web en Sidekiq serveren elk hun eigen `/metrics` op `MASTODON_PROMETHEUS_EXPORTER_PORT`, standaard 9394: één poort per dienst wanneer ze op dezelfde machine draaien), ofwel het proces `bin/prometheus_exporter` dat ze verzamelt. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` voegt de Sidekiq-wachtrijen toe (grootte, latentie), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` de HTTP-verzoeken. De streamingserver publiceert `/metrics` op zijn poort (4000) zonder enige instelling.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (gedetailleerd): `mastodon.http.requests` (tag `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (samenvattingen in s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (met de header `X-Request-Start` van de reverse proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (tag `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` en `.queue.latency` (s, per `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (tag `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` en `.messages_sent` (tag `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

De metrieken van Puma en van de Sidekiq-wachtrijen worden door Mastodon met tussenpozen verzameld: direct na een herstart ontbreken ze een korte tijd. De openbare gezondheid volg je ook met een synthetische HTTP-test op `/health` (antwoord `OK`) en `/api/v1/streaming/health`.

## Monitorsjablonen

In **Monitoren › Nieuwe monitor › Vanuit een sjabloon**, familie **Applications auto-hébergées** (zelf gehoste apps):

- **Nextcloud**: onbereikbaar, buiten bedrijf (onderhoud, opwaardering in afwachting), vrije ruimte (GiB), OPcache vol.
- **Jellyfin**: onbereikbaar, niet gezond, mislukte geplande taken, gelijktijdige transcodeersessies.
- **Syncthing**: onbereikbaar, map met fout, apparaat losgekoppeld, apparaat al N uur afwezig, map een uur achter.
- **Immich**: onbereikbaar, geblokkeerde jobwachtrijen (gepauzeerd, fouten), bibliotheekschijf, wachtende jobs.
- **Gitea en Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: doel onbereikbaar (per `instance_name`); vertraging in de gebeurtenisverwerking, federatiewachtrij en trage verzoeken voor Synapse; niet-beschikbare entiteit, lage batterij en beschikbare update in Home Assistant; achterlopende Sidekiq-wachtrijen, opnieuw te proberen jobs en wachtende verzoeken in Puma voor Mastodon.

## Kant-en-klare dashboards

**Dashboards › Catalogus**, familie **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea en Forgejo, Matrix Synapse, Home Assistant, Mastodon (met streaming), met één klik geïnstalleerd en daarna bewerkbaar zoals elk dashboard.

## Wat is getest

Elke applicatie draaide in een container in de S33D-testomgeving, met testaccounts en voor de gelegenheid aangemaakte gegevens. De agent las ze eerst in dry-run-modus; daarna stuurde de 0.11-agent van de testhost zijn metrieken naar HYPHA: elke controle en elke metriek van de kant-en-klare dashboards is daar gezien, behalve `synapse.push.processed` en `synapse.push.failed` (geen push-gateway in de test).

Uitgelokte storingen, gezien en daarna weer hersteld: Nextcloud in onderhoudsmodus (`nextcloud.status` kritiek); Jellyfin, Home Assistant en de Sidekiq van Mastodon gestopt (kritiek); tweede Syncthing gestopt (`syncthing.can_connect` kritiek, en op de eerste een losgekoppeld apparaat als waarschuwing met de datum van de laatste verbinding); Syncthing-map zonder zijn markering `.stfolder` (kritiek); Immich-wachtrij gepauzeerd (waarschuwing).

Nog te zien op een echte installatie: Jellyfin-transcodering, Synapse-pushes en federatie tussen twee Matrix-servers, een Home Assistant-huis met enkele honderden entiteiten (de test had er 127), gefedereerde Mastodon onder belasting, Immich-quota’s; de mislukte geplande taken van Jellyfin en de mislukte jobs van Immich zijn alleen getest op echte antwoorden die in de tests zijn aangepast.
