---
id: self-hosted-apps
path: /hr/docs/self-hosted-apps/
title: "Samostalno hostirane aplikacije: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Samostalno hostirane aplikacije
section: Integracije
order: 29
updated: 2026-11-21
description: "Nadzirite najpopularnije samostalno hostirane aplikacije pomoću HYPHA-e: Nextcloud, Jellyfin, Syncthing, Immich, Gitea i Forgejo, Matrix Synapse, Home Assistant i Mastodon, preko njihova API-ja ili njihovih Prometheus metrika."
lead: "Osam aplikacija koje ljudi hostiraju sami, čitanih preko njihova izvornog sučelja: zdravlje, korisnici, redovi poslova, pohrana, sinkronizacija, s predlošcima monitora i gotovom nadzornom pločom za svaku."
---
## Ukratko

Svaka se aplikacija čita najizravnijim načinom koji nudi: preko svog API-ja kada njezine Prometheus metrike ne pokrivaju bitno (Nextcloud, Jellyfin, Syncthing, Immich), a inače preko profila [OpenMetrics čitača](/hr/docs/generic-collection/). Sve je testirano na pravom softveru koji radi u spremniku u testnom okruženju S33D (zadnji stupac).

| Aplikacija | Prikupljanje | Uključivanje | Imenski prostor | Testirano na |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` i serverinfo API | kad je postavljen `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` i API poslužitelja | automatski na `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: REST API | automatski na `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dva povezana uređaja) |
| Immich | sonda: API poslužitelja | kad je postavljen `url` | `immich.*` | Immich 3.4.2 |
| Gitea i Forgejo | profil `gitea` ili `forgejo` (`/metrics`) | za deklariranje | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profil `synapse` (`/_synapse/metrics`) | za deklariranje | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profil `homeassistant` (`/api/prometheus`) | za deklariranje | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profili `mastodon` i `mastodon_streaming` | za deklariranje | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Sonde samo čitaju: bez pisanja, bez pokrenutog posla, bez poziva zbog kojeg bi aplikacija kontaktirala vanjski servis. Ključeve je najbolje staviti u datoteku koju može čitati samo agent (`api_key_file`, `token_file`); pri svakom prikupljanju čitaju se ponovno, pa se promijenjeni ključ preuzima bez ponovnog pokretanja agenta. `hypha-agent check-config` prikazuje ih maskirane.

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

Četiri sonde prihvaćaju `instances` (više Nextcloud ili Syncthing poslužitelja na jednom računalu, svaki sa svojim `name`, oznaka `instance_name`).

## Nextcloud

Sonda čita `status.php` bez računa (instaliran, način održavanja, nadogradnja baze podataka na čekanju, verzija), zatim API aplikacije **serverinfo** (isporučuje se i uključena je prema zadanim postavkama). Najjednostavniji je token koji pripada samo aplikaciji serverinfo i daje pristup samo tim statistikama:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Isti token ide u `token_file` (zaglavlje `NC-Token`). Inače koristite administratorski račun i lozinku aplikacije (`username`, `password`).

- Provjere: `nextcloud.can_connect`, `nextcloud.status` (kritično u načinu održavanja, kad baza podataka čeka `occ upgrade` ili kad instalacija nije dovršena; serverinfo se tada ne upituje).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (oznaka `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (oznaka `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (slobodan prostor mape s podacima), `nextcloud.database.size` (oznaka `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Brojevi datoteka i pohrana su oni koje serverinfo održava preko svog pozadinskog posla (`occ serverinfo:update-storage-statistics` ih osvježava). Ažuriranja aplikacija ne čitaju se: sonda zadržava zadane vrijednosti aplikacije serverinfo (`skipApps`, `skipUpdate`) kako se Nextcloud nikad ne bi natjerao da upituje trgovinu aplikacija.

Nextcloud 35 (viđen u testu) također objavljuje `/metrics` u formatu OpenMetrics (aktivni korisnici, sesije, pozadinski poslovi), prema zadanim postavkama ograničen na loopback (`openmetrics_allowed_clients` u `config.php`): generički čitač može ga čitati, a sonda pokriva bitno.

## Jellyfin

Bez ključa sonda čita `/health` (`Healthy`, `Degraded`, `Unhealthy`) i javnu verziju. S API ključem (**Dashboard › API Keys**) čita i sesije, biblioteke i zakazane zadatke. Jellyfin 12.4 prihvaća ključ samo u zaglavlju `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` i `?api_key=` odbija): to agent šalje.

- Provjere: `jellyfin.can_connect`, `jellyfin.health` (upozorenje za `Degraded`, kritično za `Unhealthy`), `jellyfin.scheduled_tasks` (upozorenje kad je zadnje izvođenje zadatka propalo, s njegovim imenom i porukom).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sesije aktivne u zadnjih 16 minuta: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (oznaka `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (oznaka `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfinov `/metrics` (`EnableMetrics` u `system.xml`) objavljuje samo metrike .NET runtimea i HTTP zahtjeva: i njega može čitati generički čitač.

## Syncthing

Bez ključa sonda čita `/rest/noauth/health`. S ključem grafičkog sučelja (**Actions › Settings › GUI › API Key**, zaglavlje `X-API-Key`) svake minute čita uređaje, veze, mape i pogreške. Budući da je `/rest/db/status` za Syncthing skup, sonda šalje jedan zahtjev po mapi u minuti i staje na 100 mapa.

- Provjere: `syncthing.can_connect`; `syncthing.folder` po mapi (oznake `folder`, `folder_label`, `folder_type`): kritično pri pogrešci (nedostaje oznaka `.stfolder`, dozvole, disk), upozorenje kad se datoteke ne mogu primiti ili kad promatrač promjena zakaže, u redu kad je pauzirana; `syncthing.device` po udaljenom uređaju (oznake `device`, `device_id` na 7 znakova): u redu ako je povezan ili pauziran, upozorenje ako je prekinut, s datumom posljednjeg viđenja.
- Mape: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (oznaka `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Uređaji: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 dok je povezan), `syncthing.device.transfer.in` i `.transfer.out` (bajtovi); `syncthing.devices` (oznaka `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 također objavljuje `/metrics` (potreban je ključ): stanja i količine mapa kao kodove, bez pogrešaka i nedostajućih uređaja; REST sonda ih daje običnim riječima.

## Immich

Bez ključa sonda čita `/api/server/ping` i verziju. S API ključem (**Account Settings › API Keys**) koji ima dozvole `server.storage`, `server.statistics` i `job.read` (i ništa drugo) čita disk biblioteke, broj fotografija i videa te redove poslova.

- Provjere: `immich.can_connect`, `immich.queues` (upozorenje kad je red pauziran ili sadrži propale poslove, s njihovim imenima).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bajtovi), `immich.storage.usage` (%).
- `immich.assets` i `immich.usage.by_type` (oznaka `type`: `photo`, `video`), `immich.usage`, `immich.users`; po računu (oznaka `user`): `immich.user.usage`, `immich.user.assets`, a s kvotom `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (oznake `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… i `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Immichove Prometheus metrike (`IMMICH_TELEMETRY_INCLUDE=all`, portovi 8081 i 8082) uglavnom daju interna trajanja i aktivnost redova, bez diska i stanja redova: i njih može čitati generički čitač. Zamka viđena na Immich 3.4.2: sa zadanom adresom slušanja (`::`) oba porta na svaki zahtjev odgovaraju „400 Bad Request”; postavljanjem `IMMICH_HOST=0.0.0.0` postaju čitljivi.

## Gitea i Forgejo

U `app.ini`: `[metrics] ENABLED = true` (ili `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` u spremniku). S `[metrics] TOKEN = …` token ide u `bearer_token_file`. Forgejo objavljuje iste obitelji `gitea_*` kao Gitea: profili `gitea` i `forgejo` su identični i daju ista imena `gitea.*`, dakle iste nadzorne ploče i monitore (`instance_name` ih razlikuje).

- `gitea.repositories`, `gitea.users` (oznaka `state`: `active`, `inactive` na Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (oznaka `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

To su brojanja iz baze podataka (gauge): zdravlje forgea prati se preko `openmetrics.can_connect` i HTTP sintetičkog testa na web sučelju.

## Matrix Synapse

U `homeserver.yaml`: `enable_metrics: true` i namjenski listener, vezan na loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (oznake `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, oznaka `name`: `federation_sender`, `appservice_sender`…).
- Federacija: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Korisnici: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (čekanje na vezu s bazom podataka), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Javno zdravlje Synapsea prati se i HTTP sintetičkim testom na `/health` (odgovor `OK`) listenera za klijente.

## Home Assistant

U `configuration.yaml`: `prometheus:` (izvorna Prometheus integracija). Njezina ruta `/api/prometheus` zahtijeva dugotrajni pristupni token (**Profile › Security › Long-lived access tokens**), postavljen u `bearer_token_file`.

- Po entitetu (oznake `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = nedostupan), `homeassistant.entity.state_changes`.
- Senzori: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (oznaka `state`).
- Termostati: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (oznaka `action`).
- `homeassistant.update.available` (1 = ažuriranje čeka), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Dom sa stotinama entiteta prelazi ograničenje od 2000 serija po cilju (najmanje dvije serije po entitetu): povećajte `max_series` u unosu ili izostavite domene u konfiguraciji Prometheus integracije u Home Assistantu (`filter`). Druge obitelji (`homeassistant_sensor_unit_*`, vremena ažuriranja) mogu se dodati preko `metrics` i `rename`.

## Mastodon

Varijable okruženja Mastodona (viđene na 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` i ili `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web i Sidekiq svaki poslužuju svoj `/metrics` na `MASTODON_PROMETHEUS_EXPORTER_PORT`, prema zadanim postavkama 9394: jedan port po servisu kad rade na istom računalu), ili proces `bin/prometheus_exporter` koji ih skuplja. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` dodaje Sidekiq redove (veličina, latencija), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` HTTP zahtjeve. Streaming poslužitelj objavljuje `/metrics` na svom portu (4000) bez ikakve postavke.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detaljno): `mastodon.http.requests` (oznaka `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (sažeci u s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (sa zaglavljem `X-Request-Start` obrnutog proxyja).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (oznaka `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` i `.queue.latency` (s, po `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (oznaka `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` i `.messages_sent` (oznaka `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metrike Pume i Sidekiq redova Mastodon prikuplja u intervalima: odmah nakon ponovnog pokretanja nedostaju kratko vrijeme. Javno zdravlje prati se i HTTP sintetičkim testom na `/health` (odgovor `OK`) i `/api/v1/streaming/health`.

## Predlošci monitora

U **Monitori › Novi monitor › Iz predloška**, obitelj **Applications auto-hébergées** (samostalno hostirane aplikacije):

- **Nextcloud**: nedostupan, izvan pogona (održavanje, nadogradnja na čekanju), slobodan prostor (GiB), pun OPcache.
- **Jellyfin**: nedostupan, nezdrav, propali zakazani zadaci, istodobna transkodiranja.
- **Syncthing**: nedostupan, mapa s pogreškom, prekinut uređaj, uređaj koji nedostaje N sati, mapa koja kasni sat vremena.
- **Immich**: nedostupan, blokirani redovi poslova (pauza, pogreške), disk biblioteke, poslovi na čekanju.
- **Gitea i Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: nedostupan cilj (po `instance_name`); kašnjenje obrade događaja, red federacije i spori zahtjevi za Synapse; nedostupan entitet, slaba baterija i dostupno ažuriranje u Home Assistantu; Sidekiq redovi koji kasne, poslovi za ponovni pokušaj i zahtjevi koji čekaju u Pumi za Mastodon.

## Gotove nadzorne ploče

**Nadzorne ploče › Katalog**, obitelj **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea i Forgejo, Matrix Synapse, Home Assistant, Mastodon (sa streamingom), instalirane jednim klikom, zatim uredive kao svaka nadzorna ploča.

## Što je testirano

Svaka je aplikacija radila u spremniku u testnom okruženju S33D, s testnim računima i podacima stvorenima za tu priliku. Agent ju je najprije čitao u načinu probnog pokretanja (dry-run), zatim je agent 0.11 testnog hosta slao njezine metrike u HYPHA-u: tamo je viđena svaka provjera i svaka metrika gotovih nadzornih ploča, osim `synapse.push.processed` i `synapse.push.failed` (u testu nije bilo push gatewaya).

Izazvane greške, viđene, zatim opet normalno: Nextcloud u načinu održavanja (`nextcloud.status` kritično); zaustavljeni Jellyfin, Home Assistant i Sidekiq aplikacije Mastodon (kritično); zaustavljen drugi Syncthing (`syncthing.can_connect` kritično, a na prvom prekinut uređaj kao upozorenje s datumom zadnje veze); mapa Syncthing bez oznake `.stfolder` (kritično); red Immicha pauziran (upozorenje).

Još za vidjeti na pravoj instalaciji: Jellyfin transkodiranje, Synapse push obavijesti i federacija između dva Matrix poslužitelja, Home Assistant dom sa stotinama entiteta (test ih je imao 127), federirani Mastodon pod opterećenjem, Immich kvote; propali zakazani zadaci Jellyfina i propali poslovi Immicha testirani su samo na pravim odgovorima izmijenjenima u testovima.
