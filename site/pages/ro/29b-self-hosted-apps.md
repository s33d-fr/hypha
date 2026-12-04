---
id: self-hosted-apps
path: /ro/docs/self-hosted-apps/
title: "Aplicații autogăzduite: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplicații autogăzduite
section: Integrări
order: 29
updated: 2026-11-21
description: "Monitorizează cele mai populare aplicații autogăzduite cu HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea și Forgejo, Matrix Synapse, Home Assistant și Mastodon, prin API-ul lor sau prin metricile lor Prometheus."
lead: Opt aplicații pe care oamenii le găzduiesc singuri, citite prin interfața lor nativă: sănătate, utilizatori, cozi de sarcini, stocare, sincronizare, cu șabloane de monitoare și un panou de control gata făcut pentru fiecare.
---
## Pe scurt

Fiecare aplicație este citită în cel mai direct mod pe care îl oferă: prin API-ul ei, când metricile ei Prometheus ratează esențialul (Nextcloud, Jellyfin, Syncthing, Immich), altfel printr-un profil al [cititorului OpenMetrics](/ro/docs/generic-collection/). Totul a fost testat pe software-ul real, rulat într-un container într-un mediu de test S33D (ultima coloană).

| Aplicație | Colectare | Activare | Spațiu de nume | Testat pe |
|---|---|---|---|---|
| Nextcloud | sondă: `status.php` și API-ul serverinfo | de îndată ce `url` este setat | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sondă: `/health` și API-ul serverului | auto pe `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sondă: API REST | auto pe `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (două dispozitive legate) |
| Immich | sondă: API-ul serverului | de îndată ce `url` este setat | `immich.*` | Immich 3.4.2 |
| Gitea și Forgejo | profilul `gitea` sau `forgejo` (`/metrics`) | se declară | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profilul `synapse` (`/_synapse/metrics`) | se declară | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profilul `homeassistant` (`/api/prometheus`) | se declară | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profilurile `mastodon` și `mastodon_streaming` | se declară | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Sondele doar citesc: nicio scriere, nicio sarcină pornită, niciun apel care ar face aplicația să contacteze un serviciu extern. Cheile se pun cel mai bine într-un fișier pe care îl poate citi doar agentul (`api_key_file`, `token_file`), recitit la fiecare colectare: o cheie schimbată este preluată fără repornirea agentului. `hypha-agent check-config` le arată mascate.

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

Cele patru sonde acceptă `instances` (mai multe Nextcloud sau Syncthing pe o mașină, fiecare cu `name`-ul său, eticheta `instance_name`).

## Nextcloud

Sonda citește `status.php` fără cont (instalat, mod de mentenanță, actualizare de bază de date în așteptare, versiune), apoi API-ul aplicației **serverinfo** (livrată și activată implicit). Cel mai simplu este un token propriu al serverinfo, care dă acces doar la aceste statistici:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Același token se pune în `token_file` (antetul `NC-Token`). Altfel, un cont de administrator și o parolă de aplicație (`username`, `password`).

- Verificări: `nextcloud.can_connect`, `nextcloud.status` (critic în mod de mentenanță, când baza de date așteaptă `occ upgrade` sau când instalarea este neterminată; serverinfo nu este atunci interogat).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (eticheta `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (eticheta `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (spațiul liber al folderului de date), `nextcloud.database.size` (eticheta `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Numărul de fișiere și de stocări este cel pe care serverinfo îl ține la zi prin sarcina sa de fundal (`occ serverinfo:update-storage-statistics` le reîmprospătează). Actualizările aplicațiilor nu sunt citite: sonda păstrează valorile implicite ale serverinfo (`skipApps`, `skipUpdate`), pentru ca Nextcloud să nu fie niciodată făcut să interogheze magazinul de aplicații.

Nextcloud 35 (văzut în test) publică și `/metrics` în format OpenMetrics (utilizatori activi, sesiuni, sarcini de fundal), limitat implicit la bucla locală (`openmetrics_allowed_clients` în `config.php`): cititorul generic îl poate citi, sonda acoperă esențialul.

## Jellyfin

Fără cheie, sonda citește `/health` (`Healthy`, `Degraded`, `Unhealthy`) și versiunea publică. Cu o cheie API (**Dashboard › API Keys**), citește și sesiunile, bibliotecile și sarcinile programate. Jellyfin 12.4 acceptă cheia doar în antetul `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` și `?api_key=` sunt refuzate): asta trimite agentul.

- Verificări: `jellyfin.can_connect`, `jellyfin.health` (avertisment dacă `Degraded`, critic dacă `Unhealthy`), `jellyfin.scheduled_tasks` (avertisment când ultima rulare a unei sarcini a eșuat, cu numele și mesajul ei).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sesiuni active în ultimele 16 minute: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (eticheta `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (eticheta `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

`/metrics` al Jellyfin (`EnableMetrics` în `system.xml`) publică doar metrici ale runtime-ului .NET și ale cererilor HTTP: cititorul generic îl poate citi și pe acesta.

## Syncthing

Fără cheie, sonda citește `/rest/noauth/health`. Cu cheia GUI (**Actions › Settings › GUI › API Key**, antetul `X-API-Key`), citește în fiecare minut dispozitivele, conexiunile, folderele și erorile. Cum `/rest/db/status` este costisitor pentru Syncthing, sonda face o cerere pe folder pe minut și se oprește la 100 de foldere.

- Verificări: `syncthing.can_connect`; `syncthing.folder` pe folder (etichetele `folder`, `folder_label`, `folder_type`): critic la eroare (marcaj `.stfolder` lipsă, permisiuni, disc), avertisment când fișierele nu pot fi primite sau când observatorul de modificări eșuează, OK când este în pauză; `syncthing.device` pe dispozitiv îndepărtat (etichetele `device`, `device_id` pe 7 caractere): OK conectat sau în pauză, avertisment deconectat, cu data ultimei apariții.
- Foldere: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (eticheta `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Dispozitive: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 cât timp este conectat), `syncthing.device.transfer.in` și `.transfer.out` (octeți); `syncthing.devices` (eticheta `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 publică și `/metrics` (cheie necesară): stările și volumele folderelor ca coduri, fără erori sau dispozitive lipsă; sonda REST le dă în cuvinte simple.

## Immich

Fără cheie, sonda citește `/api/server/ping` și versiunea. Cu o cheie API (**Account Settings › API Keys**) care deține permisiunile `server.storage`, `server.statistics` și `job.read` (și nimic altceva), citește discul bibliotecii, numărul de fotografii și de videoclipuri și cozile de sarcini.

- Verificări: `immich.can_connect`, `immich.queues` (avertisment când o coadă este în pauză sau conține sarcini eșuate, cu numele lor).
- `immich.storage.size`, `.storage.used`, `.storage.available` (octeți), `immich.storage.usage` (%).
- `immich.assets` și `immich.usage.by_type` (eticheta `type`: `photo`, `video`), `immich.usage`, `immich.users`; pe cont (eticheta `user`): `immich.user.usage`, `immich.user.assets` și, cu o cotă, `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (etichetele `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… și `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Metricile Prometheus ale Immich (`IMMICH_TELEMETRY_INCLUDE=all`, porturile 8081 și 8082) dau mai ales durate interne și activitatea cozilor, fără discul sau starea cozilor: cititorul generic le poate citi și pe acestea. Capcană văzută pe Immich 3.4.2: cu adresa de ascultare implicită (`::`), ambele porturi răspund cu eroarea 400 la fiecare cerere; setarea `IMMICH_HOST=0.0.0.0` le face lizibile.

## Gitea și Forgejo

În `app.ini`: `[metrics] ENABLED = true` (sau `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` într-un container). Cu `[metrics] TOKEN = …`, tokenul se pune în `bearer_token_file`. Forgejo publică aceleași familii `gitea_*` ca Gitea: profilurile `gitea` și `forgejo` sunt identice și dau aceleași nume `gitea.*`, deci aceleași panouri de control și monitoare (`instance_name` le deosebește).

- `gitea.repositories`, `gitea.users` (eticheta `state`: `active`, `inactive` pe Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (eticheta `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Acestea sunt numărători din baza de date (gauge-uri): sănătatea forge-ului este urmărită prin `openmetrics.can_connect` și printr-un test sintetic HTTP pe interfața web.

## Matrix Synapse

În `homeserver.yaml`: `enable_metrics: true` și un listener dedicat, legat de bucla locală.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (etichetele `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, eticheta `name`: `federation_sender`, `appservice_sender`…).
- Federație: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Utilizatori: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (așteptarea unei conexiuni la baza de date), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Sănătatea publică a Synapse este urmărită și printr-un test sintetic HTTP pe `/health` (răspuns `OK`) al listener-ului de clienți.

## Home Assistant

În `configuration.yaml`: `prometheus:` (integrarea Prometheus nativă). Ruta ei `/api/prometheus` cere un token de acces cu durată lungă de viață (**Profile › Security › Long-lived access tokens**), pus în `bearer_token_file`.

- Pe entitate (etichetele `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = indisponibilă), `homeassistant.entity.state_changes`.
- Senzori: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (eticheta `state`).
- Termostate: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (eticheta `action`).
- `homeassistant.update.available` (1 = o actualizare așteaptă), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

O locuință cu câteva sute de entități depășește plafonul de 2 000 de serii al unei ținte (cel puțin două serii pe entitate): mărește `max_series` în intrare sau exclude domenii în configurația integrării Prometheus din Home Assistant (`filter`). Alte familii (`homeassistant_sensor_unit_*`, momentele actualizărilor) pot fi adăugate prin `metrics` și `rename`.

## Mastodon

Variabilele de mediu Mastodon (văzute pe 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` și fie `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web și Sidekiq își expun fiecare propriul `/metrics` pe `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 implicit: un port pe serviciu când rulează pe aceeași mașină), fie procesul `bin/prometheus_exporter` care le adună. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` adaugă cozile Sidekiq (dimensiune, latență), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` cererile HTTP. Serverul de streaming publică `/metrics` pe portul său (4000) fără nicio setare.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detaliat): `mastodon.http.requests` (eticheta `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (rezumate în s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (cu antetul `X-Request-Start` al reverse proxy-ului).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (eticheta `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` și `.queue.latency` (s, pe `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (eticheta `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` și `.messages_sent` (eticheta `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metricile cozilor Puma și Sidekiq sunt adunate de Mastodon la intervale: imediat după o repornire, lipsesc un scurt timp. Sănătatea publică este urmărită și printr-un test sintetic HTTP pe `/health` (răspuns `OK`) și pe `/api/v1/streaming/health`.

## Șabloane de monitoare

În **Monitoare › Monitor nou › Dintr-un șablon**, familia **Applications auto-hébergées** (aplicații autogăzduite):

- **Nextcloud**: inaccesibil, scos din funcțiune (mentenanță, actualizare în așteptare), spațiu liber (GiB), OPcache plin.
- **Jellyfin**: inaccesibil, nesănătos, sarcini programate eșuate, transcodări simultane.
- **Syncthing**: inaccesibil, folder în defecțiune, dispozitiv deconectat, dispozitiv lipsă de N ore, folder rămas în urmă de o oră.
- **Immich**: inaccesibil, cozi de sarcini blocate (pauză, eșecuri), discul bibliotecii, sarcini în așteptare.
- **Gitea și Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: țintă inaccesibilă (pe `instance_name`); la Synapse, întârziere de procesare a evenimentelor, coadă de federație și cereri lente; la Home Assistant, entitate indisponibilă, baterie descărcată și actualizare disponibilă; la Mastodon, cozi Sidekiq rămase în urmă, sarcini de reluat și cereri în așteptare în Puma.

## Panouri de control gata făcute

**Panouri de control › Catalog**, familia **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea și Forgejo, Matrix Synapse, Home Assistant, Mastodon (cu streaming), instalate dintr-un clic, apoi editabile ca orice panou de control.

## Ce a fost testat

Fiecare aplicație a rulat într-un container în mediul de test S33D, cu conturi și date de test create pentru ocazie. Agentul a citit-o mai întâi în mod dry-run, apoi agentul 0.11 al gazdei de test și-a trimis metricile către HYPHA: fiecare verificare și fiecare metrică din panourile gata făcute a fost văzută acolo, cu excepția `synapse.push.processed` și `synapse.push.failed` (fără push gateway în test).

Defecte provocate, văzute, apoi readuse la normal: Nextcloud în mod de mentenanță (`nextcloud.status` critic); Jellyfin, Home Assistant și Sidekiq-ul Mastodon oprite (critic); al doilea Syncthing oprit (`syncthing.can_connect` critic și, pe primul, dispozitiv deconectat ca avertisment, cu data ultimei conectări); folder Syncthing fără marcajul `.stfolder` (critic); coadă Immich în pauză (avertisment).

Rămâne de văzut pe o instalare reală: transcodarea Jellyfin, notificările push Synapse și federația între două servere Matrix, o locuință Home Assistant cu câteva sute de entități (testul avea 127), Mastodon federat sub sarcină, cotele Immich; sarcinile programate eșuate ale Jellyfin și sarcinile eșuate ale Immich sunt testate doar pe răspunsuri reale modificate în teste.
