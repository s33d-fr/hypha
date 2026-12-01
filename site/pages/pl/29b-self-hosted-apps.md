---
id: self-hosted-apps
path: /pl/docs/self-hosted-apps/
title: "Aplikacje na własnym hostingu: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplikacje na własnym hostingu
section: Integracje
order: 29
updated: 2026-11-21
description: "Monitoruj z HYPHA najpopularniejsze aplikacje na własnym hostingu: Nextcloud, Jellyfin, Syncthing, Immich, Gitea i Forgejo, Matrix Synapse, Home Assistant i Mastodon, przez ich API lub metryki Prometheus."
lead: "Osiem aplikacji, które ludzie hostują samodzielnie, czytanych przez ich natywny interfejs: kondycja, użytkownicy, kolejki zadań, magazyn, synchronizacja, z szablonami monitorów i gotowym pulpitem dla każdej."
---
## W skrócie

Każda aplikacja jest czytana w najbardziej bezpośredni sposób, jaki oferuje: przez jej API, gdy jej metryki Prometheus pomijają rzeczy podstawowe (Nextcloud, Jellyfin, Syncthing, Immich), a w przeciwnym razie profilem [czytnika OpenMetrics](/pl/docs/generic-collection/). Wszystko przetestowano na prawdziwym oprogramowaniu działającym w kontenerze w środowisku testowym S33D (ostatnia kolumna).

| Aplikacja | Zbieranie | Aktywacja | Przestrzeń nazw | Przetestowano na |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` i API serverinfo | po ustawieniu `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` i API serwera | auto na `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: REST API | auto na `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dwa powiązane urządzenia) |
| Immich | sonda: API serwera | po ustawieniu `url` | `immich.*` | Immich 3.4.2 |
| Gitea i Forgejo | profil `gitea` lub `forgejo` (`/metrics`) | do zadeklarowania | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profil `synapse` (`/_synapse/metrics`) | do zadeklarowania | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profil `homeassistant` (`/api/prometheus`) | do zadeklarowania | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profile `mastodon` i `mastodon_streaming` | do zadeklarowania | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Sondy tylko czytają: żadnego zapisu, żadnego uruchamianego zadania, żadnego wywołania, które sprawiłoby, że aplikacja skontaktuje się z usługą zewnętrzną. Klucze najlepiej umieścić w pliku czytelnym tylko dla agenta (`api_key_file`, `token_file`), odczytywanym ponownie przy każdym zbieraniu: zmieniony klucz jest podchwytywany bez restartu agenta. `hypha-agent check-config` pokazuje je zamaskowane.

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

Cztery sondy akceptują `instances` (kilka Nextcloudów lub Syncthingów na jednej maszynie, każdy z własnym `name`, tag `instance_name`).

## Nextcloud

Sonda czyta `status.php` bez konta (zainstalowany, tryb konserwacji, oczekująca aktualizacja bazy danych, wersja), a następnie API aplikacji **serverinfo** (dostarczanej i domyślnie włączonej). Najprościej użyć własnego tokenu serverinfo, który daje dostęp wyłącznie do tych statystyk:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Ten sam token trafia do `token_file` (nagłówek `NC-Token`). W przeciwnym razie konto administratora i hasło aplikacji (`username`, `password`).

- Kontrole: `nextcloud.can_connect`, `nextcloud.status` (krytyczna w trybie konserwacji, gdy baza danych czeka na `occ upgrade` lub gdy instalacja jest niedokończona; serverinfo nie jest wtedy odpytywane).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (tag `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (tag `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (wolne miejsce w katalogu danych), `nextcloud.database.size` (tag `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Liczby plików i magazynów to te, które serverinfo utrzymuje przez swoje zadanie w tle (`occ serverinfo:update-storage-statistics` odświeża je). Aktualizacje aplikacji nie są czytane: sonda zachowuje domyślne ustawienia serverinfo (`skipApps`, `skipUpdate`), aby Nextcloud nigdy nie musiał odpytywać sklepu z aplikacjami.

Nextcloud 35 (widziany w teście) publikuje także `/metrics` w formacie OpenMetrics (aktywni użytkownicy, sesje, zadania w tle), domyślnie ograniczone do pętli zwrotnej (`openmetrics_allowed_clients` w `config.php`): czytnik ogólny może to odczytać, sonda obejmuje rzeczy podstawowe.

## Jellyfin

Bez klucza sonda czyta `/health` (`Healthy`, `Degraded`, `Unhealthy`) i publiczną wersję. Z kluczem API (**Dashboard › API Keys**) czyta także sesje, biblioteki i zaplanowane zadania. Jellyfin 12.4 przyjmuje klucz wyłącznie w nagłówku `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` i `?api_key=` są odrzucane): tak właśnie wysyła go agent.

- Kontrole: `jellyfin.can_connect`, `jellyfin.health` (ostrzeżenie, jeśli `Degraded`, stan krytyczny, jeśli `Unhealthy`), `jellyfin.scheduled_tasks` (ostrzeżenie, gdy ostatnie uruchomienie zadania się nie powiodło, z jego nazwą i komunikatem).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sesje aktywne w ostatnich 16 minutach: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (tag `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (tag `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

`/metrics` Jellyfina (`EnableMetrics` w `system.xml`) publikuje tylko metryki środowiska uruchomieniowego .NET i żądań HTTP: czytnik ogólny może je również odczytać.

## Syncthing

Bez klucza sonda czyta `/rest/noauth/health`. Z kluczem GUI (**Actions › Settings › GUI › API Key**, nagłówek `X-API-Key`) co minutę czyta urządzenia, połączenia, foldery i błędy. Ponieważ `/rest/db/status` jest kosztowne dla Syncthinga, sonda wykonuje jedno żądanie na folder na minutę i zatrzymuje się na 100 folderach.

- Kontrole: `syncthing.can_connect`; `syncthing.folder` dla każdego folderu (tagi `folder`, `folder_label`, `folder_type`): krytyczna przy błędzie (brak znacznika `.stfolder`, uprawnienia, dysk), ostrzeżenie, gdy plików nie można odebrać lub obserwator zmian zawodzi, OK, gdy wstrzymany; `syncthing.device` dla każdego urządzenia zdalnego (tagi `device`, `device_id` na 7 znakach): OK połączone lub wstrzymane, ostrzeżenie rozłączone, z datą ostatniego widzenia.
- Foldery: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (tag `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Urządzenia: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 przy połączeniu), `syncthing.device.transfer.in` i `.transfer.out` (bajty); `syncthing.devices` (tag `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 publikuje także `/metrics` (wymagany klucz): stany i wolumeny folderów jako kody, bez błędów i brakujących urządzeń; sonda REST podaje je prostymi słowami.

## Immich

Bez klucza sonda czyta `/api/server/ping` i wersję. Z kluczem API (**Account Settings › API Keys**) z uprawnieniami `server.storage`, `server.statistics` i `job.read` (i niczym więcej) czyta dysk biblioteki, liczbę zdjęć i filmów oraz kolejki zadań.

- Kontrole: `immich.can_connect`, `immich.queues` (ostrzeżenie, gdy kolejka jest wstrzymana lub zawiera nieudane zadania, z ich nazwami).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bajty), `immich.storage.usage` (%).
- `immich.assets` i `immich.usage.by_type` (tag `type`: `photo`, `video`), `immich.usage`, `immich.users`; dla każdego konta (tag `user`): `immich.user.usage`, `immich.user.assets`, a przy limicie `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (tagi `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… oraz `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Metryki Prometheus Immich (`IMMICH_TELEMETRY_INCLUDE=all`, porty 8081 i 8082) w większości podają wewnętrzne czasy trwania i aktywność kolejek, bez dysku i stanu kolejek: czytnik ogólny może je również odczytać. Pułapka widziana w Immich 3.4.2: przy domyślnym adresie nasłuchu (`::`) oba porty odpowiadają „400 Bad Request” na każde żądanie; ustawienie `IMMICH_HOST=0.0.0.0` czyni je czytelnymi.

## Gitea i Forgejo

W `app.ini`: `[metrics] ENABLED = true` (lub `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` w kontenerze). Przy `[metrics] TOKEN = …` token trafia do `bearer_token_file`. Forgejo publikuje te same rodziny `gitea_*` co Gitea: profile `gitea` i `forgejo` są identyczne i dają te same nazwy `gitea.*`, a więc te same pulpity i monitory (`instance_name` je rozróżnia).

- `gitea.repositories`, `gitea.users` (tag `state`: `active`, `inactive` w Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (tag `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Są to liczności z bazy danych (wskaźniki): kondycję forge śledzi się przez `openmetrics.can_connect` i syntetyczny test HTTP interfejsu WWW.

## Matrix Synapse

W `homeserver.yaml`: `enable_metrics: true` i dedykowany listener, związany z pętlą zwrotną.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (tagi `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, tag `name`: `federation_sender`, `appservice_sender`…).
- Federacja: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Użytkownicy: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (oczekiwanie na połączenie z bazą danych), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Publiczną kondycję Synapse śledzi się również syntetycznym testem HTTP na `/health` (odpowiedź `OK`) listenera klientów.

## Home Assistant

W `configuration.yaml`: `prometheus:` (natywna integracja Prometheus). Jej trasa `/api/prometheus` wymaga długotrwałego tokenu dostępu (**Profile › Security › Long-lived access tokens**), ustawianego w `bearer_token_file`.

- Dla każdej encji (tagi `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = niedostępna), `homeassistant.entity.state_changes`.
- Czujniki: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (tag `state`).
- Termostaty: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (tag `action`).
- `homeassistant.update.available` (1 = aktualizacja czeka), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Dom z kilkuset encjami przekracza limit 2000 serii celu (co najmniej dwie serie na encję): zwiększ `max_series` we wpisie albo pomiń domeny w konfiguracji integracji Prometheus Home Assistanta (`filter`). Pozostałe rodziny (`homeassistant_sensor_unit_*`, czasy aktualizacji) można dodać przez `metrics` i `rename`.

## Mastodon

Zmienne środowiskowe Mastodona (widziane w 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` oraz albo `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web i Sidekiq serwują każdy własny `/metrics` na `MASTODON_PROMETHEUS_EXPORTER_PORT`, domyślnie 9394: jeden port na usługę, gdy działają na tej samej maszynie), albo proces `bin/prometheus_exporter`, który je zbiera. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` dodaje kolejki Sidekiq (rozmiar, opóźnienie), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` żądania HTTP. Serwer streaming publikuje `/metrics` na swoim porcie (4000) bez żadnego ustawienia.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (szczegółowe): `mastodon.http.requests` (tag `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (summary w s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (z nagłówkiem `X-Request-Start` reverse proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (tag `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` i `.queue.latency` (s, według `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (tag `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` i `.messages_sent` (tag `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Metryki Puma i kolejek Sidekiq są zbierane przez Mastodona w odstępach: tuż po restarcie przez krótki czas ich brakuje. Publiczną kondycję śledzi się również syntetycznym testem HTTP na `/health` (odpowiedź `OK`) i `/api/v1/streaming/health`.

## Szablony monitorów

W **Monitory › Nowy › Z szablonu**, rodzina **Applications auto-hébergées** (aplikacje na własnym hostingu):

- **Nextcloud**: nieosiągalny, poza eksploatacją (konserwacja, oczekująca aktualizacja), wolne miejsce (GiB), OPcache pełny.
- **Jellyfin**: nieosiągalny, niezdrowy, nieudane zaplanowane zadania, jednoczesne transkodowania.
- **Syncthing**: nieosiągalny, folder w błędzie, urządzenie rozłączone, urządzenie nieobecne od N godzin, folder opóźniony od godziny.
- **Immich**: nieosiągalny, zablokowane kolejki zadań (wstrzymane, błędy), dysk biblioteki, oczekujące zadania.
- **Gitea i Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: cel nieosiągalny (według `instance_name`); opóźnienie przetwarzania zdarzeń, kolejka federacji i wolne żądania dla Synapse; encja niedostępna, niski poziom baterii i dostępna aktualizacja w Home Assistant; kolejki Sidekiq w opóźnieniu, zadania do ponowienia i żądania oczekujące w Puma dla Mastodona.

## Gotowe pulpity

**Pulpity › Katalog**, rodzina **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea i Forgejo, Matrix Synapse, Home Assistant, Mastodon (ze streamingiem), instalowane jednym kliknięciem, a następnie edytowalne jak każdy pulpit.

## Co przetestowano

Każda aplikacja działała w kontenerze w środowisku testowym S33D, z kontami testowymi i danymi utworzonymi na tę okazję. Agent najpierw odczytał ją w trybie dry-run, a następnie agent 0.11 hosta testowego wysłał jej metryki do HYPHA: widziano tam każdą kontrolę i każdą metrykę gotowych pulpitów, z wyjątkiem `synapse.push.processed` i `synapse.push.failed` (brak bramy push w teście).

Wywołane usterki, zaobserwowane, a następnie przywrócone do normy: Nextcloud w trybie konserwacji (`nextcloud.status` krytyczna); Jellyfin, Home Assistant i Sidekiq Mastodona zatrzymane (stan krytyczny); drugi Syncthing zatrzymany (`syncthing.can_connect` krytyczna, a na pierwszym urządzenie rozłączone jako ostrzeżenie z datą ostatniego połączenia); folder Syncthing bez znacznika `.stfolder` (stan krytyczny); kolejka Immich wstrzymana (ostrzeżenie).

Do zobaczenia jeszcze na prawdziwej instalacji: transkodowanie Jellyfin, pushe Synapse i federacja między dwoma serwerami Matrix, dom Home Assistant z kilkuset encjami (test miał 127), sfederowany Mastodon pod obciążeniem, limity Immich; nieudane zaplanowane zadania Jellyfin i nieudane zadania Immich są testowane wyłącznie na prawdziwych odpowiedziach zmodyfikowanych w testach.
