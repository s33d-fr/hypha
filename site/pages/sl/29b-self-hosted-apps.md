---
id: self-hosted-apps
path: /sl/docs/self-hosted-apps/
title: "Samostojno gostovane aplikacije: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Samostojno gostovane aplikacije
section: Integracije
order: 29
updated: 2026-11-21
description: "Nadzorujte najbolj priljubljene samostojno gostovane aplikacije s HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea in Forgejo, Matrix Synapse, Home Assistant in Mastodon prek njihovega API ali njihovih metrik Prometheus."
lead: "Osem aplikacij, ki jih ljudje gostijo sami, prebranih prek njihovega izvornega vmesnika: zdravje, uporabniki, čakalne vrste opravil, shramba, sinhronizacija, z monitorskimi predlogami in že pripravljeno nadzorno ploščo za vsako."
---
## Na kratko

Vsaka aplikacija se prebere na najbolj neposreden način, ki ga ponuja: prek svojega API, kadar njene metrike Prometheus ne pokrijejo bistvenega (Nextcloud, Jellyfin, Syncthing, Immich), sicer prek profila [bralnika OpenMetrics](/sl/docs/generic-collection/). Vse je bilo preizkušeno na pravi programski opremi, ki teče v vsebniku v preizkusnem okolju S33D (zadnji stolpec).

| Aplikacija | Zbiranje | Vklop | Imenski prostor | Preizkušeno na |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` in API serverinfo | ko je nastavljen `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` in API strežnika | samodejno na `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: API REST | samodejno na `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dve povezani napravi) |
| Immich | sonda: API strežnika | ko je nastavljen `url` | `immich.*` | Immich 3.4.2 |
| Gitea in Forgejo | profil `gitea` ali `forgejo` (`/metrics`) | za deklaracijo | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profil `synapse` (`/_synapse/metrics`) | za deklaracijo | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profil `homeassistant` (`/api/prometheus`) | za deklaracijo | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profila `mastodon` in `mastodon_streaming` | za deklaracijo | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (splet, Sidekiq, pretakanje) |

Sonde samo berejo: brez pisanja, brez zagnanega opravila, brez klica, zaradi katerega bi aplikacija stopila v stik z zunanjo storitvijo. Ključe je najbolje shraniti v datoteko, ki jo lahko bere samo agent (`api_key_file`, `token_file`); ob vsakem zbiranju se preberejo znova, zato se spremenjeni ključ upošteva brez ponovnega zagona agenta. `hypha-agent check-config` jih prikaže prekrite.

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

Štiri sonde sprejemajo `instances` (več strežnikov Nextcloud ali Syncthing na enem računalniku, vsak s svojim `name`, oznaka `instance_name`).

## Nextcloud

Sonda prebere `status.php` brez računa (nameščen, način vzdrževanja, čakajoča nadgradnja zbirke podatkov, različica), nato API aplikacije **serverinfo** (privzeto priložena in vklopljena). Najpreprostejši je žeton, ki pripada samo aplikaciji serverinfo in daje dostop le do teh statistik:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Isti žeton gre v `token_file` (glava `NC-Token`). Sicer uporabite račun skrbnika in geslo aplikacije (`username`, `password`).

- Preverjanja: `nextcloud.can_connect`, `nextcloud.status` (kritično v načinu vzdrževanja, ko zbirka podatkov čaka na `occ upgrade` ali ko namestitev ni dokončana; serverinfo se tedaj ne povpraša).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (oznaka `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (oznaka `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (prosti prostor podatkovne mape), `nextcloud.database.size` (oznaka `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Števila datotek in shramb so tista, ki jih serverinfo vzdržuje prek svojega opravila v ozadju (`occ serverinfo:update-storage-statistics` jih osveži). Posodobitve aplikacij se ne berejo: sonda obdrži privzete vrednosti serverinfo (`skipApps`, `skipUpdate`), da Nextcloud nikoli ne povprašuje trgovine z aplikacijami.

Nextcloud 35 (viden v preizkusu) prav tako objavlja `/metrics` v obliki OpenMetrics (dejavni uporabniki, seje, opravila v ozadju), privzeto omejen na povratno zanko (`openmetrics_allowed_clients` v `config.php`): splošni bralnik ga lahko bere, sonda pa pokrije bistveno.

## Jellyfin

Brez ključa sonda prebere `/health` (`Healthy`, `Degraded`, `Unhealthy`) in javno različico. S ključem API (**Dashboard › API Keys**) prebere tudi seje, knjižnice in načrtovana opravila. Jellyfin 12.4 sprejme ključ samo v glavi `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` in `?api_key=` zavrne): to pošilja agent.

- Preverjanja: `jellyfin.can_connect`, `jellyfin.health` (opozorilo ob `Degraded`, kritično ob `Unhealthy`), `jellyfin.scheduled_tasks` (opozorilo, kadar je zadnji zagon opravila spodletel, z njegovim imenom in sporočilom).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Seje, dejavne v zadnjih 16 minutah: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (oznaka `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (oznaka `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfinov `/metrics` (`EnableMetrics` v `system.xml`) objavlja samo metrike izvajalnega okolja .NET in zahtev HTTP: tudi tega lahko bere splošni bralnik.

## Syncthing

Brez ključa sonda prebere `/rest/noauth/health`. S ključem grafičnega vmesnika (**Actions › Settings › GUI › API Key**, glava `X-API-Key`) vsako minuto prebere naprave, povezave, mape in napake. Ker je `/rest/db/status` za Syncthing drag, sonda pošlje eno zahtevo na mapo na minuto in se ustavi pri 100 mapah.

- Preverjanja: `syncthing.can_connect`; `syncthing.folder` za vsako mapo (oznake `folder`, `folder_label`, `folder_type`): kritično ob napaki (manjkajoči označevalnik `.stfolder`, dovoljenja, disk), opozorilo, kadar datotek ni mogoče prejeti ali ko opazovalec sprememb odpove, v redu, kadar je v premoru; `syncthing.device` za vsako oddaljeno napravo (oznaki `device`, `device_id` na 7 znakih): v redu, če je povezana ali v premoru, opozorilo, če je prekinjena, z datumom zadnje vidnosti.
- Mape: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (oznaka `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Naprave: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 med povezavo), `syncthing.device.transfer.in` in `.transfer.out` (bajti); `syncthing.devices` (oznaka `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 prav tako objavlja `/metrics` (potreben je ključ): stanja in količine map kot kode, brez napak in manjkajočih naprav; sonda REST jih poda z navadnimi besedami.

## Immich

Brez ključa sonda prebere `/api/server/ping` in različico. S ključem API (**Account Settings › API Keys**), ki ima dovoljenja `server.storage`, `server.statistics` in `job.read` (in nič drugega), prebere disk knjižnice, število fotografij in videov ter čakalne vrste opravil.

- Preverjanja: `immich.can_connect`, `immich.queues` (opozorilo, kadar je čakalna vrsta v premoru ali vsebuje spodletela opravila, z njihovimi imeni).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bajti), `immich.storage.usage` (%).
- `immich.assets` in `immich.usage.by_type` (oznaka `type`: `photo`, `video`), `immich.usage`, `immich.users`; za vsak račun (oznaka `user`): `immich.user.usage`, `immich.user.assets` in pri kvoti `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (oznaki `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… in `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Metrike Prometheus aplikacije Immich (`IMMICH_TELEMETRY_INCLUDE=all`, vrata 8081 in 8082) večinoma podajajo notranja trajanja in dejavnost čakalnih vrst, brez diska in stanja čakalnih vrst: tudi te lahko bere splošni bralnik. Past, opažena pri Immich 3.4.2: s privzetim naslovom poslušanja (`::`) obe vratih na vsako zahtevo odgovorita „400 Bad Request“; z nastavitvijo `IMMICH_HOST=0.0.0.0` postaneta berljivi.

## Gitea in Forgejo

V `app.ini`: `[metrics] ENABLED = true` (ali `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` v vsebniku). Z `[metrics] TOKEN = …` gre žeton v `bearer_token_file`. Forgejo objavlja iste družine `gitea_*` kot Gitea: profila `gitea` in `forgejo` sta enaka in dajeta ista imena `gitea.*`, torej iste nadzorne plošče in monitorje (`instance_name` ju razlikuje).

- `gitea.repositories`, `gitea.users` (oznaka `state`: `active`, `inactive` pri Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (oznaka `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

To so štetja iz zbirke podatkov (merilniki): zdravje forge spremljate prek `openmetrics.can_connect` in sintetičnega testa HTTP na spletnem vmesniku.

## Matrix Synapse

V `homeserver.yaml`: `enable_metrics: true` in namenski poslušalec, vezan na povratno zanko.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (oznaki `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, oznaka `name`: `federation_sender`, `appservice_sender`…).
- Federacija: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Uporabniki: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (čakanje na povezavo z zbirko podatkov), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Javno zdravje Synapse spremljate tudi s sintetičnim testom HTTP na `/health` (odgovor `OK`) poslušalca za odjemalce.

## Home Assistant

V `configuration.yaml`: `prometheus:` (izvorna integracija Prometheus). Njena pot `/api/prometheus` zahteva dolgoživi dostopni žeton (**Profile › Security › Long-lived access tokens**), ki se nastavi v `bearer_token_file`.

- Za vsak subjekt (oznake `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = nedosegljiv), `homeassistant.entity.state_changes`.
- Senzorji: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (oznaka `state`).
- Termostati: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (oznaka `action`).
- `homeassistant.update.available` (1 = čaka posodobitev), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Dom z več sto subjekti preseže omejitev 2000 serij na cilj (vsaj dve seriji na subjekt): povečajte `max_series` v vnosu ali izpustite domene v nastavitvi integracije Prometheus v Home Assistant (`filter`). Druge družine (`homeassistant_sensor_unit_*`, časi posodobitev) je mogoče dodati prek `metrics` in `rename`.

## Mastodon

Spremenljivke okolja Mastodon (videne pri 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` in bodisi `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (splet in Sidekiq vsak postreže svoj `/metrics` na `MASTODON_PROMETHEUS_EXPORTER_PORT`, privzeto 9394: ena vrata na storitev, kadar tečeta na istem računalniku) bodisi proces `bin/prometheus_exporter`, ki ju zbere. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` doda čakalne vrste Sidekiq (velikost, zakasnitev), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` pa zahteve HTTP. Strežnik za pretakanje objavlja `/metrics` na svojih vratih (4000) brez kakršne koli nastavitve.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (podrobno): `mastodon.http.requests` (oznaka `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (povzetki v s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (z glavo `X-Request-Start` povratnega posrednika).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (oznaka `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` in `.queue.latency` (s, za vsako `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (oznaka `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Pretakanje: `mastodon_streaming.clients` in `.messages_sent` (oznaka `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metrike Puma in čakalnih vrst Sidekiq Mastodon zbira v presledkih: tik po ponovnem zagonu za kratek čas manjkajo. Javno zdravje spremljate tudi s sintetičnim testom HTTP na `/health` (odgovor `OK`) in `/api/v1/streaming/health`.

## Predloge monitorjev

V **Monitorji › Nov monitor › Iz predloge**, družina **Applications auto-hébergées** (samostojno gostovane aplikacije):

- **Nextcloud**: nedosegljiv, izven delovanja (vzdrževanje, čakajoča nadgradnja), prosti prostor (GiB), poln OPcache.
- **Jellyfin**: nedosegljiv, nezdrav, spodletela načrtovana opravila, istočasna transkodiranja.
- **Syncthing**: nedosegljiv, mapa z napako, prekinjena naprava, naprava, ki je N ur ni, mapa, ki zaostaja eno uro.
- **Immich**: nedosegljiv, blokirane čakalne vrste opravil (premor, napake), disk knjižnice, čakajoča opravila.
- **Gitea in Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: nedosegljiv cilj (po `instance_name`); zakasnitev obdelave dogodkov, čakalna vrsta federacije in počasne zahteve pri Synapse; nedosegljiv subjekt, šibka baterija in razpoložljiva posodobitev pri Home Assistant; zaostajajoče čakalne vrste Sidekiq, opravila za ponovni poskus in zahteve, ki čakajo v Puma, pri Mastodon.

## Že pripravljene nadzorne plošče

**Nadzorne plošče › Katalog**, družina **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea in Forgejo, Matrix Synapse, Home Assistant, Mastodon (s pretakanjem), nameščene z enim klikom, nato urejljive kot vsaka nadzorna plošča.

## Kaj je bilo preizkušeno

Vsaka aplikacija je tekla v vsebniku v preizkusnem okolju S33D, s preizkusnimi računi in podatki, ustvarjenimi za to priložnost. Agent jo je najprej prebral v načinu poskusnega zagona (dry-run), nato je agent 0.11 preizkusnega gostitelja poslal njene metrike v HYPHA: tam sta bila vidna vsako preverjanje in vsaka metrika že pripravljenih nadzornih plošč, razen `synapse.push.processed` in `synapse.push.failed` (v preizkusu ni bilo prehoda za potisna obvestila).

Izzvane napake, videne, nato spet normalno: Nextcloud v načinu vzdrževanja (`nextcloud.status` kritično); ustavljeni Jellyfin, Home Assistant in Sidekiq aplikacije Mastodon (kritično); ustavljen drugi Syncthing (`syncthing.can_connect` kritično, na prvem pa prekinjena naprava kot opozorilo z datumom zadnje povezave); mapa Syncthing brez označevalnika `.stfolder` (kritično); čakalna vrsta Immich v premoru (opozorilo).

Še za videti na pravi namestitvi: transkodiranje Jellyfin, potisna obvestila in federacija Synapse med dvema strežnikoma Matrix, dom Home Assistant z več sto subjekti (preizkus jih je imel 127), federiran Mastodon pod obremenitvijo, kvote Immich; spodletela načrtovana opravila Jellyfin in spodletela opravila Immich so preizkušena samo na pravih odgovorih, spremenjenih v preizkusih.
