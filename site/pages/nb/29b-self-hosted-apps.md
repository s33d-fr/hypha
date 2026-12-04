---
id: self-hosted-apps
path: /nb/docs/self-hosted-apps/
title: "Egendriftede apper: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Egendriftede apper
section: Integrasjoner
order: 29
updated: 2026-11-21
description: Overvåk de mest populære egendriftede applikasjonene med HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea og Forgejo, Matrix Synapse, Home Assistant og Mastodon, via API-et deres eller Prometheus-metrikkene deres.
lead: "Åtte applikasjoner folk drifter selv, lest gjennom sitt eget grensesnitt: helse, brukere, jobbkøer, lagring, synkronisering, med overvåkingsmaler og et ferdig dashbord for hver."
---
## Oversikt

Hver applikasjon leses på den mest direkte måten den tilbyr: via API-et når Prometheus-metrikkene mangler det vesentlige (Nextcloud, Jellyfin, Syncthing, Immich), ellers via en profil for [OpenMetrics-leseren](/nb/docs/generic-collection/). Alt er testet mot den ekte programvaren i en container i et S33D-testmiljø (siste kolonne).

| Applikasjon | Innsamling | Aktivering | Navnerom | Testet på |
|---|---|---|---|---|
| Nextcloud | probe: `status.php` og serverinfo-API-et | så snart `url` er satt | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | probe: `/health` og server-API-et | automatisk på `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | probe: REST-API-et | automatisk på `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (to koblede enheter) |
| Immich | probe: server-API-et | så snart `url` er satt | `immich.*` | Immich 3.4.2 |
| Gitea og Forgejo | profilen `gitea` eller `forgejo` (`/metrics`) | må deklareres | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profilen `synapse` (`/_synapse/metrics`) | må deklareres | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profilen `homeassistant` (`/api/prometheus`) | må deklareres | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profilene `mastodon` og `mastodon_streaming` | må deklareres | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Probene leser bare: ingen skriving, ingen jobb som startes, ingen kall som får applikasjonen til å kontakte en ekstern tjeneste. Nøkler legges best i en fil som bare agenten kan lese (`api_key_file`, `token_file`), og leses på nytt ved hver innsamling: en endret nøkkel plukkes opp uten å starte agenten på nytt. `hypha-agent check-config` viser dem maskert.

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

De fire probene godtar `instances` (flere Nextcloud eller Syncthing på én maskin, hver med sitt `name`, taggen `instance_name`).

## Nextcloud

Proben leser `status.php` uten konto (installert, vedlikeholdsmodus, databaseoppgradering venter, versjon), deretter API-et til appen **serverinfo** (levert og aktivert som standard). Det enkleste er en egen token for serverinfo, som bare gir tilgang til disse statistikkene:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Den samme tokenen legges i `token_file` (headeren `NC-Token`). Ellers brukes en administratorkonto og et appassord (`username`, `password`).

- Kontroller: `nextcloud.can_connect`, `nextcloud.status` (kritisk i vedlikeholdsmodus, når databasen venter på `occ upgrade` eller når installasjonen er uferdig; serverinfo spørres da ikke).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (taggen `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (taggen `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (ledig plass i datamappen), `nextcloud.database.size` (taggen `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Antall filer og lagringsområder er de serverinfo holder oppdatert gjennom bakgrunnsjobben sin (`occ serverinfo:update-storage-statistics` oppdaterer dem). Appoppdateringer leses ikke: proben beholder standardverdiene til serverinfo (`skipApps`, `skipUpdate`), slik at Nextcloud aldri blir bedt om å spørre appbutikken.

Nextcloud 35 (sett i testen) publiserer også `/metrics` i OpenMetrics-format (aktive brukere, økter, bakgrunnsjobber), begrenset til loopback som standard (`openmetrics_allowed_clients` i `config.php`): den generiske leseren kan lese det, proben dekker det vesentlige.

## Jellyfin

Uten nøkkel leser proben `/health` (`Healthy`, `Degraded`, `Unhealthy`) og den offentlige versjonen. Med en API-nøkkel (**Dashboard › API Keys**) leser den også økter, biblioteker og planlagte oppgaver. Jellyfin 12.4 godtar bare nøkkelen i headeren `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` og `?api_key=` avvises): det er den agenten sender.

- Kontroller: `jellyfin.can_connect`, `jellyfin.health` (advarsel hvis `Degraded`, kritisk hvis `Unhealthy`), `jellyfin.scheduled_tasks` (advarsel når siste kjøring av en oppgave feilet, med navn og melding).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Økter aktive de siste 16 minuttene: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (taggen `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (taggen `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfins `/metrics` (`EnableMetrics` i `system.xml`) publiserer bare metrikker for .NET-kjøretiden og HTTP-forespørsler: den generiske leseren kan lese det også.

## Syncthing

Uten nøkkel leser proben `/rest/noauth/health`. Med GUI-nøkkelen (**Actions › Settings › GUI › API Key**, headeren `X-API-Key`) leser den enheter, tilkoblinger, mapper og feil hvert minutt. Siden `/rest/db/status` er kostbart for Syncthing, sender proben én forespørsel per mappe per minutt, og stopper ved 100 mapper.

- Kontroller: `syncthing.can_connect`; `syncthing.folder` per mappe (taggene `folder`, `folder_label`, `folder_type`): kritisk ved feil (manglende markør `.stfolder`, tillatelser, disk), advarsel når filer ikke kan mottas eller endringsovervåkeren svikter, OK når den er satt på pause; `syncthing.device` per ekstern enhet (taggene `device`, `device_id` på 7 tegn): OK tilkoblet eller satt på pause, advarsel frakoblet, med datoen den sist ble sett.
- Mapper: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (taggen `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Enheter: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 mens den er tilkoblet), `syncthing.device.transfer.in` og `.transfer.out` (byte); `syncthing.devices` (taggen `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 publiserer også `/metrics` (nøkkel kreves): tilstander og volumer for mapper som koder, uten feil eller manglende enheter; REST-proben gir dem i klartekst.

## Immich

Uten nøkkel leser proben `/api/server/ping` og versjonen. Med en API-nøkkel (**Account Settings › API Keys**) som har tillatelsene `server.storage`, `server.statistics` og `job.read` (og ingenting annet), leser den bibliotekets disk, antall bilder og videoer og jobbkøene.

- Kontroller: `immich.can_connect`, `immich.queues` (advarsel når en kø er satt på pause eller har mislykkede jobber, med navnene deres).
- `immich.storage.size`, `.storage.used`, `.storage.available` (byte), `immich.storage.usage` (%).
- `immich.assets` og `immich.usage.by_type` (taggen `type`: `photo`, `video`), `immich.usage`, `immich.users`; per konto (taggen `user`): `immich.user.usage`, `immich.user.assets`, og med kvote `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (taggene `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… og `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Immichs Prometheus-metrikker (`IMMICH_TELEMETRY_INCLUDE=all`, portene 8081 og 8082) gir for det meste interne varigheter og køaktivitet, uten disken eller køtilstanden: den generiske leseren kan lese dem også. Felle sett på Immich 3.4.2: med standard lytteadresse (`::`) svarer begge portene «400 Bad Request» på alle forespørsler; med `IMMICH_HOST=0.0.0.0` blir de lesbare.

## Gitea og Forgejo

I `app.ini`: `[metrics] ENABLED = true` (eller `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` i en container). Med `[metrics] TOKEN = …` legges tokenen i `bearer_token_file`. Forgejo publiserer de samme `gitea_*`-familiene som Gitea: profilene `gitea` og `forgejo` er identiske og gir de samme `gitea.*`-navnene, dermed de samme dashbordene og overvåkerne (`instance_name` skiller dem).

- `gitea.repositories`, `gitea.users` (taggen `state`: `active`, `inactive` på Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (taggen `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Dette er tellinger fra databasen (gauges): kodelagerets helse følges gjennom `openmetrics.can_connect` og en syntetisk HTTP-test på webgrensesnittet.

## Matrix Synapse

I `homeserver.yaml`: `enable_metrics: true` og en egen lytter, bundet til loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (taggene `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, taggen `name`: `federation_sender`, `appservice_sender`…).
- Føderering: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Brukere: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (venting på en databasetilkobling), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Synapses offentlige helse følges også av en syntetisk HTTP-test på `/health` (svaret `OK`) til klientlytteren.

## Home Assistant

I `configuration.yaml`: `prometheus:` (den innebygde Prometheus-integrasjonen). Ruten `/api/prometheus` krever en langvarig tilgangstoken (**Profile › Security › Long-lived access tokens**), som legges i `bearer_token_file`.

- Per entitet (taggene `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = utilgjengelig), `homeassistant.entity.state_changes`.
- Sensorer: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (taggen `state`).
- Termostater: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (taggen `action`).
- `homeassistant.update.available` (1 = en oppdatering venter), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Et hjem med flere hundre entiteter går over taket på 2 000 serier for et mål (minst to serier per entitet): øk `max_series` i oppføringen, eller utelat domener i konfigurasjonen av Home Assistants Prometheus-integrasjon (`filter`). Andre familier (`homeassistant_sensor_unit_*`, oppdateringstider) kan legges til gjennom `metrics` og `rename`.

## Mastodon

Miljøvariabler i Mastodon (sett på 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, og enten `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web og Sidekiq serverer hver sin `/metrics` på `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 som standard: én port per tjeneste når de kjører på samme maskin), eller prosessen `bin/prometheus_exporter` som samler dem. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` legger til Sidekiq-køene (størrelse, ventetid), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` HTTP-forespørslene. Streaming-serveren publiserer `/metrics` på sin port (4000) uten noen innstilling.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detaljert): `mastodon.http.requests` (taggen `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (oppsummeringer i s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (med headeren `X-Request-Start` fra reverse proxyen).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (taggen `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` og `.queue.latency` (s, per `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (taggen `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` og `.messages_sent` (taggen `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metrikkene for Puma og Sidekiq-køene samles av Mastodon med mellomrom: rett etter en omstart mangler de en kort stund. Offentlig helse følges også av en syntetisk HTTP-test på `/health` (svaret `OK`) og `/api/v1/streaming/health`.

## Overvåkingsmaler

I **Overvåkere › Ny overvåker › Fra en mal**, familien **Applications auto-hébergées** (egendriftede apper):

- **Nextcloud**: utilgjengelig, ute av drift (vedlikehold, oppgradering venter), ledig plass (GiB), OPcache full.
- **Jellyfin**: utilgjengelig, dårlig helsetilstand, mislykkede planlagte oppgaver, samtidige transkodinger.
- **Syncthing**: utilgjengelig, mappe med feil, enhet frakoblet, enhet borte i N timer, mappe på etterskudd i en time.
- **Immich**: utilgjengelig, blokkerte jobbkøer (pause, feil), bibliotekets disk, ventende jobber.
- **Gitea og Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: mål utilgjengelig (etter `instance_name`); forsinkelse i hendelsesbehandlingen, føderasjonskø og trege forespørsler for Synapse; utilgjengelig entitet, lavt batteri og tilgjengelig oppdatering i Home Assistant; Sidekiq-køer på etterskudd, jobber som skal prøves på nytt og forespørsler som venter i Puma for Mastodon.

## Ferdige dashbord

**Dashbord › Katalog**, familien **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea og Forgejo, Matrix Synapse, Home Assistant, Mastodon (med streaming), installert med ett klikk og deretter redigerbart som alle andre dashbord.

## Hva som ble testet

Hver applikasjon kjørte i en container i S33D-testmiljøet, med testkontoer og data opprettet til anledningen. Agenten leste den først i tørrkjøringsmodus, deretter sendte agent 0.11 på testverten metrikkene sine til HYPHA: hver kontroll og hver metrikk i de ferdige dashbordene ble sett der, unntatt `synapse.push.processed` og `synapse.push.failed` (ingen push-gateway i testen).

Feil fremprovosert, sett, så tilbake til normalt: Nextcloud i vedlikeholdsmodus (`nextcloud.status` kritisk); Jellyfin, Home Assistant og Mastodons Sidekiq stoppet (kritisk); andre Syncthing stoppet (`syncthing.can_connect` kritisk, og på den første, enhet frakoblet som advarsel med datoen for siste tilkobling); Syncthing-mappe uten markøren `.stfolder` (kritisk); Immich-kø satt på pause (advarsel).

Gjenstår å se på en ekte installasjon: Jellyfin-transkoding, Synapse-push og føderering mellom to Matrix-servere, et Home Assistant-hjem med flere hundre entiteter (testen hadde 127), føderert Mastodon under last, Immich-kvoter; mislykkede planlagte oppgaver i Jellyfin og mislykkede jobber i Immich er bare testet på ekte svar som er endret i testene.
