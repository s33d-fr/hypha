---
id: self-hosted-apps
path: /sk/docs/self-hosted-apps/
title: "Aplikácie s vlastným hostovaním: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplikácie s vlastným hostovaním
section: Integrácie
order: 29
updated: 2026-11-21
description: "Sledujte najobľúbenejšie aplikácie s vlastným hostovaním pomocou HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea a Forgejo, Matrix Synapse, Home Assistant a Mastodon, cez ich API alebo metriky Prometheus."
lead: Osem aplikácií, ktoré si ľudia prevádzkujú sami, čítaných cez ich natívne rozhranie: zdravie, používatelia, fronty úloh, úložisko, synchronizácia, so šablónami monitorov a hotovým prístrojovým panelom pre každú z nich.
---
## Prehľad

Každá aplikácia sa číta tou najpriamejšou cestou, ktorú ponúka: cez svoje API, ak jej metriky Prometheus postrádajú to podstatné (Nextcloud, Jellyfin, Syncthing, Immich), inak profilom [čítačky OpenMetrics](/sk/docs/generic-collection/). Všetko bolo vyskúšané na skutočnom softvéri bežiacom v kontajneri v testovacom prostredí S33D (posledný stĺpec).

| Aplikácia | Zber | Aktivácia | Menný priestor | Vyskúšané na |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` a API serverinfo | po nastavení `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` a API servera | automaticky na `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: REST API | automaticky na `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dve prepojené zariadenia) |
| Immich | sonda: API servera | po nastavení `url` | `immich.*` | Immich 3.4.2 |
| Gitea a Forgejo | profil `gitea` alebo `forgejo` (`/metrics`) | deklarujte ho | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profil `synapse` (`/_synapse/metrics`) | deklarujte ho | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profil `homeassistant` (`/api/prometheus`) | deklarujte ho | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profily `mastodon` a `mastodon_streaming` | deklarujte ho | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Sondy iba čítajú: nič nezapisujú, nespúšťajú žiadnu úlohu a nevyvolajú žiadne volanie, kvôli ktorému by aplikácia kontaktovala vonkajšiu službu. Kľúče je najlepšie uložiť do súboru čitateľného len pre agenta (`api_key_file`, `token_file`); čítajú sa znova pri každom zbere, takže zmenený kľúč sa prevezme bez reštartu agenta. `hypha-agent check-config` ich zobrazí zamaskované.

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

Štyri sondy prijímajú `instances` (niekoľko inštancií Nextcloudu alebo Syncthingu na jednom stroji, každá s vlastným `name`, štítok `instance_name`).

## Nextcloud

Sonda číta `status.php` bez účtu (nainštalované, režim údržby, čakajúci upgrade databázy, verzia) a potom API aplikácie **serverinfo** (dodávanej a predvolene zapnutej). Najjednoduchší je vlastný token aplikácie serverinfo, ktorý dáva prístup iba k týmto štatistikám:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Rovnaký token sa zapíše do `token_file` (hlavička `NC-Token`). Inak účet správcu a heslo aplikácie (`username`, `password`).

- Kontroly: `nextcloud.can_connect`, `nextcloud.status` (kritická v režime údržby, keď databáza čaká na `occ upgrade` alebo keď je inštalácia nedokončená; serverinfo sa potom nedopytuje).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (štítok `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (štítok `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (voľné miesto dátového priečinka), `nextcloud.database.size` (štítok `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Počty súborov a úložísk sú tie, ktoré serverinfo udržiava aktuálne prostredníctvom svojej úlohy na pozadí (`occ serverinfo:update-storage-statistics` ich obnoví). Aktualizácie aplikácií sa nečítajú: sonda ponecháva predvolené hodnoty serverinfo (`skipApps`, `skipUpdate`), aby sa Nextcloud nikdy nemusel dopytovať obchodu s aplikáciami.

Nextcloud 35 (videný pri teste) tiež publikuje `/metrics` vo formáte OpenMetrics (aktívni používatelia, relácie, úlohy na pozadí), predvolene obmedzené na loopback (`openmetrics_allowed_clients` v `config.php`): čítačka ho prečíta, ale sonda pokrýva to podstatné.

## Jellyfin

Bez kľúča sonda číta `/health` (`Healthy`, `Degraded`, `Unhealthy`) a verejnú verziu. S kľúčom API (**Dashboard › API Keys**) číta aj relácie, knižnice a naplánované úlohy. Jellyfin 12.4 prijíma kľúč iba v hlavičke `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` a `?api_key=` odmieta): práve tú agent posiela.

- Kontroly: `jellyfin.can_connect`, `jellyfin.health` (upozornenie pri `Degraded`, kritická pri `Unhealthy`), `jellyfin.scheduled_tasks` (upozornenie, keď posledný beh úlohy zlyhal, s jej názvom a správou).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Relácie aktívne za posledných 16 minút: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (štítok `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (štítok `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

`/metrics` Jellyfinu (`EnableMetrics` v `system.xml`) publikuje iba metriky behového prostredia .NET a požiadaviek HTTP: čítačka ho prečíta tiež.

## Syncthing

Bez kľúča sonda číta `/rest/noauth/health`. S kľúčom GUI (**Actions › Settings › GUI › API Key**, hlavička `X-API-Key`) číta zariadenia, spojenia, priečinky a chyby každú minútu. Keďže `/rest/db/status` je pre Syncthing nákladný, sonda posiela jednu požiadavku na priečinok za minútu a zastaví sa pri 100 priečinkoch.

- Kontroly: `syncthing.can_connect`; `syncthing.folder` pre každý priečinok (štítky `folder`, `folder_label`, `folder_type`): kritická pri chybe (chýbajúca značka `.stfolder`, oprávnenia, disk), upozornenie, keď nemožno prijímať súbory alebo zlyhá sledovanie zmien, OK pri pozastavení; `syncthing.device` pre každé vzdialené zariadenie (štítky `device`, `device_id` na 7 znakoch): OK pri pripojení alebo pozastavení, upozornenie pri odpojení, s dátumom posledného zbadania.
- Priečinky: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (štítok `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Zariadenia: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 pri pripojení), `syncthing.device.transfer.in` a `.transfer.out` (bajty); `syncthing.devices` (štítok `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 tiež publikuje `/metrics` (vyžaduje kľúč): stavy a objemy priečinkov ako kódy, bez chýb a chýbajúcich zariadení; sonda REST ich podáva jednoduchými slovami.

## Immich

Bez kľúča sonda číta `/api/server/ping` a verziu. S kľúčom API (**Account Settings › API Keys**) s oprávneniami `server.storage`, `server.statistics` a `job.read` (a žiadnymi ďalšími) číta disk knižnice, počet fotografií a videí a fronty úloh.

- Kontroly: `immich.can_connect`, `immich.queues` (upozornenie, keď je fronta pozastavená alebo obsahuje neúspešné úlohy, s ich názvami).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bajty), `immich.storage.usage` (%).
- `immich.assets` a `immich.usage.by_type` (štítok `type`: `photo`, `video`), `immich.usage`, `immich.users`; pre každý účet (štítok `user`): `immich.user.usage`, `immich.user.assets` a s kvótou `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (štítky `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… a `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Metriky Prometheus Immichu (`IMMICH_TELEMETRY_INCLUDE=all`, porty 8081 a 8082) podávajú väčšinou vnútorné doby trvania a aktivitu front, bez disku a stavu front: čítačka ich prečíta tiež. Úskalie zistené na Immichu 3.4.2: s predvolenou adresou počúvania (`::`) oba porty odpovedajú „400 Bad Request“ na každú požiadavku; nastavenie `IMMICH_HOST=0.0.0.0` ich sprístupní na čítanie.

## Gitea a Forgejo

V `app.ini`: `[metrics] ENABLED = true` (alebo `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` v kontajneri). S `[metrics] TOKEN = …` sa token zapíše do `bearer_token_file`. Forgejo publikuje rovnaké rodiny `gitea_*` ako Gitea: profily `gitea` a `forgejo` sú totožné a dávajú rovnaké názvy `gitea.*`, teda rovnaké prístrojové panely a monitory (`instance_name` ich rozlíši).

- `gitea.repositories`, `gitea.users` (štítok `state`: `active`, `inactive` na Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (štítok `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Ide o počty z databázy (meradlá): zdravie forgea sa sleduje cez `openmetrics.can_connect` a syntetický test HTTP na webové rozhranie.

## Matrix Synapse

V `homeserver.yaml`: `enable_metrics: true` a vyhradený poslucháč viazaný na loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (štítky `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, štítok `name`: `federation_sender`, `appservice_sender`…).
- Federácia: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Používatelia: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (čakanie na pripojenie k databáze), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Verejné zdravie Synapse sa sleduje aj syntetickým testom HTTP na `/health` (odpoveď `OK`) klientskeho poslucháča.

## Home Assistant

V `configuration.yaml`: `prometheus:` (natívna integrácia Prometheus). Jej cesta `/api/prometheus` vyžaduje dlhodobý prístupový token (**Profile › Security › Long-lived access tokens**), zadaný v `bearer_token_file`.

- Pre každú entitu (štítky `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = nedostupná), `homeassistant.entity.state_changes`.
- Senzory: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (štítok `state`).
- Termostaty: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (štítok `action`).
- `homeassistant.update.available` (1 = čaká aktualizácia), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Domácnosť s niekoľkými stovkami entít prekročí strop 2 000 radov na cieľ (aspoň dva rady na entitu): zvýšte `max_series` vo vstupe alebo vynechajte domény v konfigurácii integrácie Prometheus v Home Assistante (`filter`). Ďalšie rodiny (`homeassistant_sensor_unit_*`, časy aktualizácií) možno pridať cez `metrics` a `rename`.

## Mastodon

Premenné prostredia Mastodonu (videné na 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` a buď `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web a Sidekiq vždy poskytujú vlastné `/metrics` na `MASTODON_PROMETHEUS_EXPORTER_PORT`, predvolene 9394: jeden port na službu, ak bežia na rovnakom stroji), alebo proces `bin/prometheus_exporter`, ktorý ich združuje. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` pridá fronty Sidekiq (veľkosť, latencia), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` požiadavky HTTP. Streamovací server publikuje `/metrics` na svojom porte (4000) bez akéhokoľvek nastavenia.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (podrobné): `mastodon.http.requests` (štítok `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (súhrny v s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (s hlavičkou `X-Request-Start` reverznej proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (štítok `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` a `.queue.latency` (s, pre každú `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (štítok `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` a `.messages_sent` (štítok `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metriky Pumy a front Sidekiq Mastodon zhromažďuje v intervaloch: hneď po reštarte na krátky čas chýbajú. Verejné zdravie sa sleduje aj syntetickým testom HTTP na `/health` (odpoveď `OK`) a `/api/v1/streaming/health`.

## Šablóny monitorov

V **Monitory › Nový monitor › Zo šablóny**, rodina **Applications auto-hébergées** (aplikácie s vlastným hostovaním):

- **Nextcloud**: nedostupný, mimo prevádzky (údržba, čakajúci upgrade), voľné miesto (GiB), plná OPcache.
- **Jellyfin**: nedostupný, nezdravý, neúspešné naplánované úlohy, súbežné prekódovania.
- **Syncthing**: nedostupný, chybný priečinok, odpojené zariadenie, zariadenie chýbajúce N hodín, priečinok pozadu o hodinu.
- **Immich**: nedostupný, zablokované fronty úloh (pozastavenie, zlyhania), disk knižnice, čakajúce úlohy.
- **Gitea a Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: nedostupný cieľ (podľa `instance_name`); oneskorenie spracovania udalostí, fronta federácie a pomalé požiadavky pri Synapse; nedostupná entita, slabá batéria a dostupná aktualizácia v Home Assistante; oneskorené fronty Sidekiq, úlohy na opakovanie a požiadavky čakajúce v Pume pri Mastodone.

## Hotové prístrojové panely

**Prístrojové panely › Katalóg**, rodina **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea a Forgejo, Matrix Synapse, Home Assistant, Mastodon (so streamingom), nainštalované jedným kliknutím a potom upraviteľné ako každý prístrojový panel.

## Čo bolo otestované

Každá aplikácia bežala v kontajneri v testovacom prostredí S33D, s testovacími účtami a dátami vytvorenými pre túto príležitosť. Agent ju najprv prečítal v režime dry-run, potom agent 0.11 testovacieho hostiteľa odoslal svoje metriky do HYPHA: bola tam videná každá kontrola a každá metrika hotových prístrojových panelov, okrem `synapse.push.processed` a `synapse.push.failed` (v teste nebola push brána).

Vyvolané poruchy, pozorované a potom vrátené do normálu: Nextcloud v režime údržby (`nextcloud.status` kritická); zastavený Jellyfin, Home Assistant a Sidekiq Mastodonu (kritická); zastavený druhý Syncthing (`syncthing.can_connect` kritická a na prvom odpojené zariadenie ako upozornenie s dátumom posledného pripojenia); priečinok Syncthingu bez značky `.stfolder` (kritická); pozastavená fronta Immichu (upozornenie).

Zostáva vidieť na skutočnej inštalácii: prekódovanie v Jellyfine, push oznámenia Synapse a federáciu medzi dvoma servermi Matrix, domácnosť Home Assistant s niekoľkými stovkami entít (test ich mal 127), federovaný Mastodon pod záťažou, kvóty Immichu; neúspešné naplánované úlohy Jellyfinu a neúspešné úlohy Immichu sú vyskúšané len na skutočných odpovediach upravených v testoch.
