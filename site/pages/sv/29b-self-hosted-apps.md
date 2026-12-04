---
id: self-hosted-apps
path: /sv/docs/self-hosted-apps/
title: "Egendriftade appar: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Egendriftade appar
section: Integrationer
order: 29
updated: 2026-11-21
description: "Övervaka de mest populära egendriftade applikationerna med HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea och Forgejo, Matrix Synapse, Home Assistant och Mastodon, via deras API eller deras Prometheus-mätvärden."
lead: "Åtta applikationer som folk driftar själva, lästa genom sitt eget gränssnitt: hälsa, användare, jobbköer, lagring, synkronisering, med övervakarmallar och en färdig instrumentpanel för var och en."
---
## Överblick

Varje applikation läses på det mest direkta sätt den erbjuder: via sitt API när dess Prometheus-mätvärden saknar det väsentliga (Nextcloud, Jellyfin, Syncthing, Immich), annars via en profil i [OpenMetrics-läsaren](/sv/docs/generic-collection/). Allt har testats mot den riktiga programvaran som kördes i en container i en testmiljö hos S33D (sista kolumnen).

| Applikation | Insamling | Aktivering | Namnrymd | Testad på |
|---|---|---|---|---|
| Nextcloud | sond: `status.php` och serverinfo-API | så snart `url` är angiven | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sond: `/health` och server-API | auto på `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sond: REST-API | auto på `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (två länkade enheter) |
| Immich | sond: server-API | så snart `url` är angiven | `immich.*` | Immich 3.4.2 |
| Gitea och Forgejo | profilen `gitea` eller `forgejo` (`/metrics`) | ska deklareras | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profilen `synapse` (`/_synapse/metrics`) | ska deklareras | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profilen `homeassistant` (`/api/prometheus`) | ska deklareras | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profilerna `mastodon` och `mastodon_streaming` | ska deklareras | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (webb, Sidekiq, streaming) |

Sonderna läser bara: ingen skrivning, inget jobb startas, inget anrop som skulle få applikationen att kontakta en extern tjänst. Nycklar läggs bäst i en fil som bara agenten kan läsa (`api_key_file`, `token_file`), som läses på nytt vid varje insamling: en ändrad nyckel upptäcks utan att agenten startas om. `hypha-agent check-config` visar dem maskerade.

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

De fyra sonderna accepterar `instances` (flera Nextcloud- eller Syncthing-installationer på en maskin, var och en med sitt `name`, taggen `instance_name`).

## Nextcloud

Sonden läser `status.php` utan konto (installerad, underhållsläge, databasuppgradering väntar, version) och därefter API:et för appen **serverinfo** (medföljer och är aktiverad som standard). Enklast är en egen token för serverinfo, som bara ger tillgång till dessa statistikuppgifter:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Samma token läggs i `token_file` (rubriken `NC-Token`). Annars används ett administratörskonto och ett applösenord (`username`, `password`).

- Kontroller: `nextcloud.can_connect`, `nextcloud.status` (kritisk i underhållsläge, när databasen väntar på `occ upgrade` eller när installationen inte är klar; serverinfo frågas då inte).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (taggen `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (taggen `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (ledigt utrymme i datamappen), `nextcloud.database.size` (taggen `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Antalet filer och lagringsutrymmen är de som serverinfo håller uppdaterade via sitt bakgrundsjobb (`occ serverinfo:update-storage-statistics` uppdaterar dem). Appuppdateringar läses inte: sonden behåller serverinfos standardvärden (`skipApps`, `skipUpdate`) så att Nextcloud aldrig tvingas fråga appbutiken.

Nextcloud 35 (sett i testet) publicerar också `/metrics` i OpenMetrics-format (aktiva användare, sessioner, bakgrundsjobb), som som standard är begränsat till loopback (`openmetrics_allowed_clients` i `config.php`): den generiska läsaren kan läsa det, sonden täcker det väsentliga.

## Jellyfin

Utan nyckel läser sonden `/health` (`Healthy`, `Degraded`, `Unhealthy`) och den publika versionen. Med en API-nyckel (**Dashboard › API Keys**) läser den även sessioner, bibliotek och schemalagda uppgifter. Jellyfin 12.4 godtar bara nyckeln i rubriken `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` och `?api_key=` nekas): det är vad agenten skickar.

- Kontroller: `jellyfin.can_connect`, `jellyfin.health` (varning vid `Degraded`, kritisk vid `Unhealthy`), `jellyfin.scheduled_tasks` (varning när en uppgifts senaste körning misslyckades, med dess namn och meddelande).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sessioner som varit aktiva de senaste 16 minuterna: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (taggen `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (taggen `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfins `/metrics` (`EnableMetrics` i `system.xml`) publicerar bara mätvärden för .NET-körmiljön och för HTTP-förfrågningar: den generiska läsaren kan läsa dem också.

## Syncthing

Utan nyckel läser sonden `/rest/noauth/health`. Med GUI-nyckeln (**Actions › Settings › GUI › API Key**, rubriken `X-API-Key`) läser den enheter, anslutningar, mappar och fel varje minut. Eftersom `/rest/db/status` är kostsam för Syncthing gör sonden en förfrågan per mapp och minut och stannar vid 100 mappar.

- Kontroller: `syncthing.can_connect`; `syncthing.folder` per mapp (taggarna `folder`, `folder_label`, `folder_type`): kritisk vid fel (saknad markör `.stfolder`, behörigheter, disk), varning när filer inte kan tas emot eller ändringsbevakningen fallerar, OK när mappen är pausad; `syncthing.device` per fjärrenhet (taggarna `device`, `device_id` på 7 tecken): OK ansluten eller pausad, varning frånkopplad, med datumet då den sågs senast.
- Mappar: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (taggen `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Enheter: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 så länge den är ansluten), `syncthing.device.transfer.in` och `.transfer.out` (byte); `syncthing.devices` (taggen `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 publicerar också `/metrics` (nyckel krävs): mapparnas tillstånd och volymer som koder, utan fel eller saknade enheter; REST-sonden ger dem i klartext.

## Immich

Utan nyckel läser sonden `/api/server/ping` och versionen. Med en API-nyckel (**Account Settings › API Keys**) som har behörigheterna `server.storage`, `server.statistics` och `job.read` (och inget annat) läser den biblioteksdisken, antalet foton och videor samt jobbköerna.

- Kontroller: `immich.can_connect`, `immich.queues` (varning när en kö är pausad eller innehåller misslyckade jobb, med deras namn).
- `immich.storage.size`, `.storage.used`, `.storage.available` (byte), `immich.storage.usage` (%).
- `immich.assets` och `immich.usage.by_type` (taggen `type`: `photo`, `video`), `immich.usage`, `immich.users`; per konto (taggen `user`): `immich.user.usage`, `immich.user.assets` och, med en kvot, `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (taggarna `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… och `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Immichs Prometheus-mätvärden (`IMMICH_TELEMETRY_INCLUDE=all`, portarna 8081 och 8082) ger mest interna tider och köaktivitet, utan disken eller köernas tillstånd: den generiska läsaren kan läsa dem också. En fallgrop som setts på Immich 3.4.2: med standardlyssningsadressen (`::`) svarar båda portarna ”400 Bad Request” på varje förfrågan; med `IMMICH_HOST=0.0.0.0` blir de läsbara.

## Gitea och Forgejo

I `app.ini`: `[metrics] ENABLED = true` (eller `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` i en container). Med `[metrics] TOKEN = …` läggs token i `bearer_token_file`. Forgejo publicerar samma `gitea_*`-familjer som Gitea: profilerna `gitea` och `forgejo` är identiska och ger samma `gitea.*`-namn, alltså samma instrumentpaneler och övervakare (`instance_name` skiljer dem åt).

- `gitea.repositories`, `gitea.users` (taggen `state`: `active`, `inactive` på Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (taggen `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Det här är räkningar ur databasen (gauges): forgens hälsa följer du via `openmetrics.can_connect` och ett syntetiskt HTTP-test mot webbgränssnittet.

## Matrix Synapse

I `homeserver.yaml`: `enable_metrics: true` och en egen lyssnare, bunden till loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (taggarna `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, taggen `name`: `federation_sender`, `appservice_sender`…).
- Federation: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Användare: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (väntan på en databasanslutning), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Synapses publika hälsa följs också av ett syntetiskt HTTP-test mot `/health` (svar `OK`) på klientlyssnaren.

## Home Assistant

I `configuration.yaml`: `prometheus:` (den inbyggda Prometheus-integrationen). Dess väg `/api/prometheus` kräver en långlivad åtkomsttoken (**Profile › Security › Long-lived access tokens**), som anges i `bearer_token_file`.

- Per entitet (taggarna `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = otillgänglig), `homeassistant.entity.state_changes`.
- Sensorer: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (taggen `state`).
- Termostater: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (taggen `action`).
- `homeassistant.update.available` (1 = en uppdatering väntar), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Ett hem med flera hundra entiteter överskrider taket på 2 000 serier per mål (minst två serier per entitet): höj `max_series` i posten, eller utelämna domäner i konfigurationen av Home Assistants Prometheus-integration (`filter`). Andra familjer (`homeassistant_sensor_unit_*`, uppdateringstider) kan läggas till via `metrics` och `rename`.

## Mastodon

Mastodons miljövariabler (sett på 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, och antingen `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (webb och Sidekiq serverar var sin `/metrics` på `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 som standard: en port per tjänst när de körs på samma maskin), eller processen `bin/prometheus_exporter` som samlar dem. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` lägger till Sidekiq-köerna (storlek, latens), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` HTTP-förfrågningarna. Streamingservern publicerar `/metrics` på sin port (4000) utan någon inställning.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detaljerad): `mastodon.http.requests` (taggen `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (sammanfattningar i s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (med omvänd proxys rubrik `X-Request-Start`).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (taggen `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` och `.queue.latency` (s, per `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (taggen `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` och `.messages_sent` (taggen `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Mätvärdena för Puma och Sidekiq-köerna samlas av Mastodon med intervall: direkt efter en omstart saknas de en kort stund. Den publika hälsan följs också av ett syntetiskt HTTP-test mot `/health` (svar `OK`) och `/api/v1/streaming/health`.

## Övervakarmallar

I **Övervakare › Ny övervakare › Från en mall**, familjen **Applications auto-hébergées** (egendriftade appar):

- **Nextcloud**: onåbar, ur drift (underhåll, uppgradering väntar), ledigt utrymme (GiB), OPcache full.
- **Jellyfin**: onåbar, inte frisk, misslyckade schemalagda uppgifter, samtidiga omkodningar.
- **Syncthing**: onåbar, mapp med fel, enhet frånkopplad, enhet borta i N timmar, mapp en timme efter.
- **Immich**: onåbar, blockerade jobbköer (pausade, fel), biblioteksdisk, väntande jobb.
- **Gitea och Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: målet onåbart (per `instance_name`); fördröjning i händelsehanteringen, federationskö och långsamma förfrågningar för Synapse; otillgänglig entitet, svagt batteri och tillgänglig uppdatering i Home Assistant; Sidekiq-köer som ligger efter, jobb att försöka igen och väntande förfrågningar i Puma för Mastodon.

## Färdiga instrumentpaneler

**Instrumentpaneler › Katalog**, familjen **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea och Forgejo, Matrix Synapse, Home Assistant, Mastodon (med streaming), installeras med ett klick och kan sedan redigeras som vilken instrumentpanel som helst.

## Vad som testades

Varje applikation kördes i en container i S33D:s testmiljö, med testkonton och data som skapats för tillfället. Agenten läste först den i dry-run-läge, därefter skickade testvärdens 0.11-agent sina mätvärden till HYPHA: varje kontroll och varje mätvärde i de färdiga instrumentpanelerna sågs där, utom `synapse.push.processed` och `synapse.push.failed` (ingen push-gateway i testet).

Framkallade fel, sedda och sedan återställda: Nextcloud i underhållsläge (`nextcloud.status` kritisk); Jellyfin, Home Assistant och Mastodons Sidekiq stoppade (kritisk); andra Syncthing stoppad (`syncthing.can_connect` kritisk, och på den första en frånkopplad enhet som varning med datumet för senaste anslutning); Syncthing-mapp utan sin markör `.stfolder` (kritisk); Immich-kö pausad (varning).

Återstår att se på en riktig installation: Jellyfin-omkodning, Synapse-push och federation mellan två Matrix-servrar, ett Home Assistant-hem med flera hundra entiteter (testet hade 127), federerad Mastodon under belastning, Immich-kvoter; Jellyfins misslyckade schemalagda uppgifter och Immichs misslyckade jobb är bara testade på riktiga svar som ändrats i testerna.
