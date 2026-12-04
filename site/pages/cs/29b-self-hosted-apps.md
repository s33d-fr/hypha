---
id: self-hosted-apps
path: /cs/docs/self-hosted-apps/
title: "Aplikace s vlastním hostováním: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplikace s vlastním hostováním
section: Integrace
order: 29
updated: 2026-11-21
description: "Sledujte nejoblíbenější aplikace s vlastním hostováním pomocí HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea a Forgejo, Matrix Synapse, Home Assistant a Mastodon, přes jejich API nebo metriky Prometheus."
lead: Osm aplikací, které si lidé provozují sami, čtených přes jejich nativní rozhraní: zdraví, uživatelé, fronty úloh, úložiště, synchronizace, s šablonami monitorů a hotovým řídicím panelem pro každou z nich.
---
## Přehled

Každá aplikace se čte tou nejpřímější cestou, kterou nabízí: přes své API, pokud její metriky Prometheus postrádají to podstatné (Nextcloud, Jellyfin, Syncthing, Immich), jinak profilem [čtečky OpenMetrics](/cs/docs/generic-collection/). Vše bylo vyzkoušeno na skutečném softwaru běžícím v kontejneru v testovacím prostředí S33D (poslední sloupec).

| Aplikace | Sběr | Aktivace | Jmenný prostor | Vyzkoušeno na |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` a API serverinfo | po nastavení `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` a API serveru | automaticky na `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: REST API | automaticky na `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dvě propojená zařízení) |
| Immich | sonda: API serveru | po nastavení `url` | `immich.*` | Immich 3.4.2 |
| Gitea a Forgejo | profil `gitea` nebo `forgejo` (`/metrics`) | deklarujte jej | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profil `synapse` (`/_synapse/metrics`) | deklarujte jej | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profil `homeassistant` (`/api/prometheus`) | deklarujte jej | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profily `mastodon` a `mastodon_streaming` | deklarujte jej | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Sondy pouze čtou: nic nezapisují, nespouštějí žádnou úlohu a nevyvolají žádné volání, kvůli kterému by aplikace kontaktovala vnější službu. Klíče je nejlepší uložit do souboru čitelného jen pro agenta (`api_key_file`, `token_file`); čtou se znovu při každém sběru, takže změněný klíč se převezme bez restartu agenta. `hypha-agent check-config` je zobrazí zamaskované.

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

Čtyři sondy přijímají `instances` (několik instancí Nextcloudu nebo Syncthingu na jednom stroji, každá s vlastním `name`, štítek `instance_name`).

## Nextcloud

Sonda čte `status.php` bez účtu (nainstalováno, režim údržby, čekající upgrade databáze, verze) a poté API aplikace **serverinfo** (dodávané a ve výchozím stavu zapnuté). Nejjednodušší je vlastní token aplikace serverinfo, který dává přístup pouze k těmto statistikám:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Stejný token se zapíše do `token_file` (hlavička `NC-Token`). Jinak účet správce a heslo aplikace (`username`, `password`).

- Kontroly: `nextcloud.can_connect`, `nextcloud.status` (kritická v režimu údržby, když databáze čeká na `occ upgrade` nebo když je instalace nedokončená; serverinfo se pak nedotazuje).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (štítek `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (štítek `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (volné místo datové složky), `nextcloud.database.size` (štítek `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Počty souborů a úložišť jsou ty, které serverinfo udržuje aktuální prostřednictvím své úlohy na pozadí (`occ serverinfo:update-storage-statistics` je obnoví). Aktualizace aplikací se nečtou: sonda ponechává výchozí hodnoty serverinfo (`skipApps`, `skipUpdate`), aby se Nextcloud nikdy nemusel dotazovat obchodu s aplikacemi.

Nextcloud 35 (viděný při testu) také publikuje `/metrics` ve formátu OpenMetrics (aktivní uživatelé, relace, úlohy na pozadí), ve výchozím stavu omezené na loopback (`openmetrics_allowed_clients` v `config.php`): čtečka ho přečte, ale sonda pokrývá to podstatné.

## Jellyfin

Bez klíče sonda čte `/health` (`Healthy`, `Degraded`, `Unhealthy`) a veřejnou verzi. S klíčem API (**Dashboard › API Keys**) čte také relace, knihovny a naplánované úlohy. Jellyfin 12.4 přijímá klíč pouze v hlavičce `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` a `?api_key=` odmítá): právě tu agent posílá.

- Kontroly: `jellyfin.can_connect`, `jellyfin.health` (upozornění při `Degraded`, kritická při `Unhealthy`), `jellyfin.scheduled_tasks` (upozornění, když poslední běh úlohy selhal, s jejím názvem a zprávou).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Relace aktivní v posledních 16 minutách: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (štítek `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (štítek `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

`/metrics` Jellyfinu (`EnableMetrics` v `system.xml`) publikuje jen metriky běhového prostředí .NET a požadavků HTTP: čtečka ho přečte také.

## Syncthing

Bez klíče sonda čte `/rest/noauth/health`. S klíčem GUI (**Actions › Settings › GUI › API Key**, hlavička `X-API-Key`) čte zařízení, spojení, složky a chyby každou minutu. Protože `/rest/db/status` je pro Syncthing nákladný, sonda posílá jeden požadavek na složku za minutu a zastaví se u 100 složek.

- Kontroly: `syncthing.can_connect`; `syncthing.folder` pro každou složku (štítky `folder`, `folder_label`, `folder_type`): kritická při chybě (chybějící značka `.stfolder`, oprávnění, disk), upozornění, když nelze přijímat soubory nebo selže sledování změn, OK při pozastavení; `syncthing.device` pro každé vzdálené zařízení (štítky `device`, `device_id` na 7 znacích): OK při připojení nebo pozastavení, upozornění při odpojení, s datem posledního spatření.
- Složky: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (štítek `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Zařízení: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 při připojení), `syncthing.device.transfer.in` a `.transfer.out` (bajty); `syncthing.devices` (štítek `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 také publikuje `/metrics` (vyžaduje klíč): stavy a objemy složek jako kódy, bez chyb a chybějících zařízení; sonda REST je podává prostými slovy.

## Immich

Bez klíče sonda čte `/api/server/ping` a verzi. S klíčem API (**Account Settings › API Keys**) s oprávněními `server.storage`, `server.statistics` a `job.read` (a žádnými dalšími) čte disk knihovny, počet fotografií a videí a fronty úloh.

- Kontroly: `immich.can_connect`, `immich.queues` (upozornění, když je fronta pozastavená nebo obsahuje neúspěšné úlohy, s jejich názvy).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bajty), `immich.storage.usage` (%).
- `immich.assets` a `immich.usage.by_type` (štítek `type`: `photo`, `video`), `immich.usage`, `immich.users`; pro každý účet (štítek `user`): `immich.user.usage`, `immich.user.assets` a s kvótou `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (štítky `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… a `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Metriky Prometheus Immichu (`IMMICH_TELEMETRY_INCLUDE=all`, porty 8081 a 8082) podávají většinou vnitřní doby trvání a aktivitu front, bez disku a stavu front: čtečka je přečte také. Úskalí zjištěné na Immichu 3.4.2: s výchozí adresou naslouchání (`::`) oba porty odpovídají „400 Bad Request“ na každý požadavek; nastavení `IMMICH_HOST=0.0.0.0` je zpřístupní ke čtení.

## Gitea a Forgejo

V `app.ini`: `[metrics] ENABLED = true` (nebo `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` v kontejneru). S `[metrics] TOKEN = …` se token zapíše do `bearer_token_file`. Forgejo publikuje stejné rodiny `gitea_*` jako Gitea: profily `gitea` a `forgejo` jsou totožné a dávají stejné názvy `gitea.*`, tedy stejné řídicí panely a monitory (`instance_name` je rozliší).

- `gitea.repositories`, `gitea.users` (štítek `state`: `active`, `inactive` na Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (štítek `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Jde o počty z databáze (měřidla): zdraví forgea se sleduje přes `openmetrics.can_connect` a syntetický test HTTP na webové rozhraní.

## Matrix Synapse

V `homeserver.yaml`: `enable_metrics: true` a vyhrazený posluchač vázaný na loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (štítky `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, štítek `name`: `federation_sender`, `appservice_sender`…).
- Federace: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Uživatelé: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (čekání na připojení k databázi), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Veřejné zdraví Synapse se sleduje také syntetickým testem HTTP na `/health` (odpověď `OK`) klientského posluchače.

## Home Assistant

V `configuration.yaml`: `prometheus:` (nativní integrace Prometheus). Její cesta `/api/prometheus` vyžaduje dlouhodobý přístupový token (**Profile › Security › Long-lived access tokens**), zadaný v `bearer_token_file`.

- Pro každou entitu (štítky `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = nedostupná), `homeassistant.entity.state_changes`.
- Senzory: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (štítek `state`).
- Termostaty: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (štítek `action`).
- `homeassistant.update.available` (1 = čeká aktualizace), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Domácnost s několika stovkami entit překročí strop 2 000 řad na cíl (alespoň dvě řady na entitu): zvyšte `max_series` ve vstupu nebo vynechte domény v konfiguraci integrace Prometheus v Home Assistantu (`filter`). Další rodiny (`homeassistant_sensor_unit_*`, časy aktualizací) lze přidat přes `metrics` a `rename`.

## Mastodon

Proměnné prostředí Mastodonu (viděné na 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` a buď `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web a Sidekiq vždy poskytují vlastní `/metrics` na `MASTODON_PROMETHEUS_EXPORTER_PORT`, ve výchozím stavu 9394: jeden port na službu, běží-li na stejném stroji), nebo proces `bin/prometheus_exporter`, který je sdružuje. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` přidá fronty Sidekiq (velikost, latence), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` požadavky HTTP. Streamovací server publikuje `/metrics` na svém portu (4000) bez jakéhokoli nastavení.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (podrobné): `mastodon.http.requests` (štítek `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (souhrny v s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (s hlavičkou `X-Request-Start` reverzní proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (štítek `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` a `.queue.latency` (s, pro každou `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (štítek `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` a `.messages_sent` (štítek `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metriky Puma a front Sidekiq Mastodon shromažďuje v intervalech: hned po restartu chybějí na krátkou dobu. Veřejné zdraví se sleduje také syntetickým testem HTTP na `/health` (odpověď `OK`) a `/api/v1/streaming/health`.

## Šablony monitorů

V **Monitory › Nový monitor › Ze šablony**, rodina **Applications auto-hébergées** (aplikace s vlastním hostováním):

- **Nextcloud**: nedostupný, mimo provoz (údržba, čekající upgrade), volné místo (GiB), plná OPcache.
- **Jellyfin**: nedostupný, nezdravý, neúspěšné naplánované úlohy, souběžná překódování.
- **Syncthing**: nedostupný, vadná složka, odpojené zařízení, zařízení chybějící N hodin, složka pozadu o hodinu.
- **Immich**: nedostupný, zablokované fronty úloh (pozastavení, selhání), disk knihovny, čekající úlohy.
- **Gitea a Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: nedostupný cíl (podle `instance_name`); zpoždění zpracování událostí, fronta federace a pomalé požadavky u Synapse; nedostupná entita, slabá baterie a dostupná aktualizace v Home Assistantu; zpožděné fronty Sidekiq, úlohy k opakování a požadavky čekající v Pumě u Mastodonu.

## Hotové řídicí panely

**Řídicí panely › Katalog**, rodina **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea a Forgejo, Matrix Synapse, Home Assistant, Mastodon (se streamingem), nainstalované jedním kliknutím a poté upravitelné jako každý řídicí panel.

## Co bylo otestováno

Každá aplikace běžela v kontejneru v testovacím prostředí S33D, s testovacími účty a daty vytvořenými pro tuto příležitost. Agent ji nejprve přečetl v režimu dry-run, poté agent 0.11 testovacího hostitele odeslal své metriky do HYPHA: byla tam vidět každá kontrola a každá metrika hotových řídicích panelů, kromě `synapse.push.processed` a `synapse.push.failed` (v testu nebyla push brána).

Vyvolané poruchy, pozorované a poté vrácené do normálu: Nextcloud v režimu údržby (`nextcloud.status` kritická); zastavený Jellyfin, Home Assistant a Sidekiq Mastodonu (kritická); zastavený druhý Syncthing (`syncthing.can_connect` kritická a na prvním odpojené zařízení jako upozornění s datem posledního připojení); složka Syncthingu bez značky `.stfolder` (kritická); pozastavená fronta Immichu (upozornění).

Zbývá vidět na skutečné instalaci: překódování v Jellyfinu, push oznámení Synapse a federaci mezi dvěma servery Matrix, domácnost Home Assistant s několika sty entit (test jich měl 127), federovaný Mastodon pod zátěží, kvóty Immichu; neúspěšné naplánované úlohy Jellyfinu a neúspěšné úlohy Immichu jsou vyzkoušeny jen na skutečných odpovědích upravených v testech.
