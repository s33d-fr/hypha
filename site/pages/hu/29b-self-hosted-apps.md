---
id: self-hosted-apps
path: /hu/docs/self-hosted-apps/
title: "Saját üzemeltetésű alkalmazások: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Saját üzemeltetésű alkalmazások
section: Integrációk
order: 29
updated: 2026-11-21
description: "Figyeld a legnépszerűbb saját üzemeltetésű alkalmazásokat a HYPHA-val: Nextcloud, Jellyfin, Syncthing, Immich, Gitea és Forgejo, Matrix Synapse, Home Assistant és Mastodon, az API-jukon vagy a Prometheus-metrikáikon keresztül."
lead: Nyolc alkalmazás, amelyet az emberek maguk üzemeltetnek, a natív felületükön olvasva: állapot, felhasználók, feladatsorok, tárolás, szinkronizálás, mindegyikhez monitorsablonokkal és kész irányítópulttal.
---
## Áttekintés

Minden alkalmazást a legközvetlenebb módon olvasunk, amelyet kínál: az API-ján át, ha a Prometheus-metrikái kihagyják a lényegeset (Nextcloud, Jellyfin, Syncthing, Immich), egyébként az [OpenMetrics-olvasó](/hu/docs/generic-collection/) egy profiljával. Mindent a valódi szoftveren teszteltünk, amely konténerben futott egy S33D tesztkörnyezetben (utolsó oszlop).

| Alkalmazás | Gyűjtés | Bekapcsolás | Névtér | Tesztelve ezen |
|---|---|---|---|---|
| Nextcloud | szonda: `status.php` és a serverinfo API | amint a `url` meg van adva | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | szonda: `/health` és a szerver API-ja | auto a `127.0.0.1:8096` címen | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | szonda: REST API | auto a `127.0.0.1:8384` címen | `syncthing.*` | Syncthing 2.1.7 (két összekapcsolt eszköz) |
| Immich | szonda: szerver API | amint a `url` meg van adva | `immich.*` | Immich 3.4.2 |
| Gitea és Forgejo | `gitea` vagy `forgejo` profil (`/metrics`) | deklarálni kell | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | `synapse` profil (`/_synapse/metrics`) | deklarálni kell | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | `homeassistant` profil (`/api/prometheus`) | deklarálni kell | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | `mastodon` és `mastodon_streaming` profilok | deklarálni kell | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

A szondák csak olvasnak: nincs írás, nem indul feladat, nincs olyan hívás, amely miatt az alkalmazás külső szolgáltatást keresne meg. A kulcsokat érdemes egy olyan fájlba tenni, amelyet csak az ügynök olvashat (`api_key_file`, `token_file`), és amelyet minden gyűjtéskor újra beolvas: a megváltoztatott kulcsot az ügynök újraindítása nélkül átveszi. A `hypha-agent check-config` maszkolva mutatja őket.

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

A négy szonda fogad `instances` listát (több Nextcloud vagy Syncthing egy gépen, mindegyik a saját `name` értékével, `instance_name` címkével).

## Nextcloud

A szonda fiók nélkül olvassa a `status.php` fájlt (telepítve, karbantartási mód, függőben lévő adatbázis-frissítés, verzió), majd a **serverinfo** alkalmazás API-ját (alapértelmezés szerint mellékelve és bekapcsolva). A legegyszerűbb a serverinfo saját tokenje, amely csak ezekhez a statisztikákhoz ad hozzáférést:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Ugyanez a token kerül a `token_file` beállításba (`NC-Token` fejléc). Különben egy rendszergazdai fiók és egy alkalmazásjelszó (`username`, `password`).

- Ellenőrzések: `nextcloud.can_connect`, `nextcloud.status` (kritikus karbantartási módban, amikor az adatbázis az `occ upgrade` parancsra vár, vagy ha a telepítés befejezetlen; a serverinfo-t ilyenkor nem kérdezi le).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (`version` címke).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (`period` címke: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (az adatmappa szabad helye), `nextcloud.database.size` (`db_type` címke).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

A fájl- és tárolószámokat a serverinfo a háttérfeladatán át tartja naprakészen (az `occ serverinfo:update-storage-statistics` frissíti őket). Az alkalmazásfrissítéseket nem olvassa: a szonda megtartja a serverinfo alapértelmezéseit (`skipApps`, `skipUpdate`), hogy a Nextcloud-ot soha ne késztesse az alkalmazásbolt lekérdezésére.

A Nextcloud 35 (a tesztben látott) a `/metrics` címet is közzéteszi OpenMetrics-formátumban (aktív felhasználók, munkamenetek, háttérfeladatok), alapértelmezés szerint a loopbackre korlátozva (`openmetrics_allowed_clients` a `config.php` fájlban): az általános olvasó el tudja olvasni, a szonda a lényegeset lefedi.

## Jellyfin

Kulcs nélkül a szonda a `/health` címet (`Healthy`, `Degraded`, `Unhealthy`) és a nyilvános verziót olvassa. API-kulccsal (**Dashboard › API Keys**) a munkameneteket, a könyvtárakat és az ütemezett feladatokat is olvassa. A Jellyfin 12.4 a kulcsot csak az `Authorization: MediaBrowser Token="…"` fejlécben fogadja el (az `X-Emby-Token` és a `?api_key=` elutasítva): az ügynök ezt küldi.

- Ellenőrzések: `jellyfin.can_connect`, `jellyfin.health` (figyelmeztetés `Degraded` esetén, kritikus `Unhealthy` esetén), `jellyfin.scheduled_tasks` (figyelmeztetés, ha egy feladat utolsó futása hibás volt, a nevével és az üzenetével).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Az utolsó 16 percben aktív munkamenetek: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (`play_method` címke: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (`type` címke: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

A Jellyfin `/metrics` címe (`EnableMetrics` a `system.xml` fájlban) csak a .NET futtatókörnyezet és a HTTP-kérések metrikáit teszi közzé: az általános olvasó ezt is el tudja olvasni.

## Syncthing

Kulcs nélkül a szonda a `/rest/noauth/health` címet olvassa. A GUI kulcsával (**Actions › Settings › GUI › API Key**, `X-API-Key` fejléc) percenként olvassa az eszközöket, a kapcsolatokat, a mappákat és a hibákat. Mivel a `/rest/db/status` költséges a Syncthingnek, a szonda mappánként percenként egy kérést intéz, és 100 mappánál megáll.

- Ellenőrzések: `syncthing.can_connect`; `syncthing.folder` mappánként (`folder`, `folder_label`, `folder_type` címkék): kritikus hiba esetén (hiányzó `.stfolder` jelölő, jogosultságok, lemez), figyelmeztetés, ha fájlokat nem lehet fogadni vagy a változásfigyelő hibázik, OK, ha szüneteltetett; `syncthing.device` távoli eszközönként (`device`, `device_id` címkék, 7 karakteren): OK, ha csatlakozik vagy szünetel, figyelmeztetés, ha lecsatlakozott, az utolsó látás dátumával.
- Mappák: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (`state` címke: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Eszközök: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0, amíg csatlakozik), `syncthing.device.transfer.in` és `.transfer.out` (bájt); `syncthing.devices` (`state` címke: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

A Syncthing 2.1 a `/metrics` címet is közzéteszi (kulcs szükséges): a mappák állapotai és a mennyiségek kódokként, hibák és hiányzó eszközök nélkül; a REST-szonda ezeket szavakkal adja meg.

## Immich

Kulcs nélkül a szonda a `/api/server/ping` címet és a verziót olvassa. Egy API-kulccsal (**Account Settings › API Keys**), amely a `server.storage`, `server.statistics` és `job.read` jogosultsággal rendelkezik (és semmi mással), olvassa a könyvtár lemezét, a fotók és videók számát és a feladatsorokat.

- Ellenőrzések: `immich.can_connect`, `immich.queues` (figyelmeztetés, ha egy sor szünetel vagy sikertelen feladatokat tartalmaz, a nevükkel).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bájt), `immich.storage.usage` (%).
- `immich.assets` és `immich.usage.by_type` (`type` címke: `photo`, `video`), `immich.usage`, `immich.users`; fiókonként (`user` címke): `immich.user.usage`, `immich.user.assets`, és kvótával `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (`queue` címkék: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… és `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Az Immich Prometheus-metrikái (`IMMICH_TELEMETRY_INCLUDE=all`, 8081-es és 8082-es port) többnyire belső időtartamokat és sortevékenységet adnak, a lemez vagy a sor állapota nélkül: az általános olvasó ezeket is el tudja olvasni. Az Immich 3.4.2-n látott buktató: az alapértelmezett figyelőcímmel (`::`) mindkét port a 400-as hibakóddal válaszol minden kérésre; az `IMMICH_HOST=0.0.0.0` beállítás olvashatóvá teszi őket.

## Gitea és Forgejo

Az `app.ini` fájlban: `[metrics] ENABLED = true` (vagy `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` konténerben). A `[metrics] TOKEN = …` beállítással a token a `bearer_token_file` beállításba kerül. A Forgejo ugyanazokat a `gitea_*` családokat teszi közzé, mint a Gitea: a `gitea` és a `forgejo` profil azonos, és ugyanazokat a `gitea.*` neveket adja, ezért ugyanazokat az irányítópultokat és monitorokat (az `instance_name` különbözteti meg őket).

- `gitea.repositories`, `gitea.users` (`state` címke: `active`, `inactive` a Giteán), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (`version` címke), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Ezek adatbázis-darabszámok (mérők): a forge állapotát az `openmetrics.can_connect` és a webes felületen futtatott HTTP szintetikus teszt követi.

## Matrix Synapse

A `homeserver.yaml` fájlban: `enable_metrics: true` és egy dedikált figyelő, a loopbackhez kötve.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (`method`, `servlet` címkék), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, `name` címke: `federation_sender`, `appservice_sender`…).
- Föderáció: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Felhasználók: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (várakozás egy adatbázis-kapcsolatra), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

A Synapse nyilvános állapotát is követi egy HTTP szintetikus teszt a kliensfigyelő `/health` címén (a válasz `OK`).

## Home Assistant

A `configuration.yaml` fájlban: `prometheus:` (a natív Prometheus-integráció). A `/api/prometheus` útvonala hosszú élettartamú hozzáférési tokent igényel (**Profile › Security › Long-lived access tokens**), amelyet a `bearer_token_file` beállításba kell tenni.

- Entitásonként (`entity`, `domain`, `friendly_name` címkék): `homeassistant.entity.available` (0 = nem elérhető), `homeassistant.entity.state_changes`.
- Szenzorok: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (`state` címke).
- Termosztátok: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (`action` címke).
- `homeassistant.update.available` (1 = egy frissítés vár), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Egy több száz entitásos otthon túllépi egy célpont 2000 adatsoros plafonját (entitásonként legalább két adatsor): emeld meg a `max_series` értéket a bejegyzésben, vagy hagyj ki domaineket a Home Assistant Prometheus-integrációjának konfigurációjában (`filter`). Más családok (`homeassistant_sensor_unit_*`, frissítési időpontok) a `metrics` és a `rename` beállítással adhatók hozzá.

## Mastodon

A Mastodon környezeti változói (a 4.7.6-on látva): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, és vagy `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (a web és a Sidekiq mind a saját `/metrics` címét szolgáltatja a `MASTODON_PROMETHEUS_EXPORTER_PORT` porton, alapértelmezés szerint 9394: szolgáltatásonként egy port, ha ugyanazon a gépen futnak), vagy a `bin/prometheus_exporter` folyamat, amely összegyűjti őket. A `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` hozzáadja a Sidekiq-sorokat (méret, késleltetés), a `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` a HTTP-kéréseket. A streaming szerver a `/metrics` címet a saját portján (4000) teszi közzé, bármilyen beállítás nélkül.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (részletes): `mastodon.http.requests` (`status` címke), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (összegzések s-ban: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (a reverse proxy `X-Request-Start` fejlécével).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (`queue` címke), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` és `.queue.latency` (s, `queue` szerint), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (`type` címke), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` és `.messages_sent` (`type` címke: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

A Puma és a Sidekiq sormetrikáit a Mastodon időközönként gyűjti: közvetlenül egy újraindítás után rövid ideig hiányoznak. A nyilvános állapotot egy HTTP szintetikus teszt is követi a `/health` címen (a válasz `OK`) és az `/api/v1/streaming/health` címen.

## Monitorsablonok

A **Monitorok › Új monitor › Sablonból** menüben, az **Applications auto-hébergées** család (saját üzemeltetésű alkalmazások):

- **Nextcloud**: nem elérhető, üzemen kívül (karbantartás, függőben lévő frissítés), szabad hely (GiB), OPcache megtelt.
- **Jellyfin**: nem elérhető, nem egészséges, hibás ütemezett feladatok, egyidejű átkódolások.
- **Syncthing**: nem elérhető, hibás mappa, lecsatlakozott eszköz, N órája hiányzó eszköz, egy órája lemaradt mappa.
- **Immich**: nem elérhető, elakadt feladatsorok (szünetel, hibák), a könyvtár lemeze, várakozó feladatok.
- **Gitea és Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: a célpont nem elérhető (`instance_name` szerint); a Synapse-nál eseményfeldolgozási késés, föderációs sor és lassú kérések; a Home Assistantban nem elérhető entitás, lemerülőben lévő elem és elérhető frissítés; a Mastodonnál lemaradt Sidekiq-sorok, újrapróbálandó feladatok és a Pumában várakozó kérések.

## Kész irányítópultok

**Irányítópultok › Katalógus**, **Applications auto-hébergées** család: Nextcloud, Jellyfin, Syncthing, Immich, Gitea és Forgejo, Matrix Synapse, Home Assistant, Mastodon (streaminggel), egy kattintással telepítve, majd bármely irányítópulthoz hasonlóan szerkeszthető.

## Mit teszteltünk

Minden alkalmazás konténerben futott az S33D tesztkörnyezetében, az erre az alkalomra létrehozott tesztfiókokkal és tesztadatokkal. Az ügynök először próbafutásos (dry-run) módban olvasta, majd a tesztgazdagép 0.11-es ügynöke elküldte a metrikáit a HYPHA-ba: a kész irányítópultok minden ellenőrzését és metrikáját látták ott, kivéve a `synapse.push.processed` és a `synapse.push.failed` metrikát (a tesztben nem volt push gateway).

Előidézett hibák, látva, majd visszaállítva: a Nextcloud karbantartási módban (`nextcloud.status` kritikus); a Jellyfin, a Home Assistant és a Mastodon Sidekiq-ja leállítva (kritikus); a második Syncthing leállítva (`syncthing.can_connect` kritikus, az elsőn pedig a lecsatlakozott eszköz figyelmeztetésként, az utolsó kapcsolódás dátumával); `.stfolder` jelölő nélküli Syncthing-mappa (kritikus); szüneteltetett Immich-sor (figyelmeztetés).

Még látni kell valódi telepítésen: a Jellyfin átkódolását, a Synapse push-értesítéseit és a föderációt két Matrix-szerver között, egy több száz entitásos Home Assistant otthont (a teszten 127 volt), a terhelés alatt álló föderált Mastodont, az Immich kvótáit; a Jellyfin hibás ütemezett feladatait és az Immich hibás feladatait csak a tesztekben módosított valódi válaszokon teszteltük.
