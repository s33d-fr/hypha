---
id: self-hosted-apps
path: /tr/docs/self-hosted-apps/
title: "Kendi sunucunuzda barındırılan uygulamalar: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Kendi sunucunuzdaki uygulamalar
section: Entegrasyonlar
order: 29
updated: 2026-11-21
description: "Kendi sunucunuzda barındırılan en popüler uygulamaları HYPHA ile izleyin: Nextcloud, Jellyfin, Syncthing, Immich, Gitea ve Forgejo, Matrix Synapse, Home Assistant ve Mastodon, API'leri veya Prometheus metrikleri üzerinden."
lead: "İnsanların kendi barındırdığı sekiz uygulama, kendi yerel arayüzleri üzerinden okunur: sağlık, kullanıcılar, iş kuyrukları, depolama, eşitleme; her biri için izleyici şablonları ve hazır bir pano ile."
---
## Bir bakışta

Her uygulama sunduğu en doğrudan yoldan okunur: Prometheus metrikleri gerekli olanı vermiyorsa API'si üzerinden (Nextcloud, Jellyfin, Syncthing, Immich), aksi halde [OpenMetrics okuyucusunun](/tr/docs/generic-collection/) bir profiliyle. Her şey, S33D test ortamında bir kapsayıcıda çalışan gerçek yazılımla denendi (son sütun).

| Uygulama | Toplama | Etkinleştirme | Ad alanı | Denendiği sürüm |
|---|---|---|---|---|
| Nextcloud | prob: `status.php` ve serverinfo API'si | `url` verilir verilmez | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | prob: `/health` ve sunucu API'si | `127.0.0.1:8096` üzerinde otomatik | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | prob: REST API'si | `127.0.0.1:8384` üzerinde otomatik | `syncthing.*` | Syncthing 2.1.7 (birbirine bağlı iki cihaz) |
| Immich | prob: sunucu API'si | `url` verilir verilmez | `immich.*` | Immich 3.4.2 |
| Gitea ve Forgejo | `gitea` veya `forgejo` profili (`/metrics`) | bildirilmesi gerekir | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | `synapse` profili (`/_synapse/metrics`) | bildirilmesi gerekir | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | `homeassistant` profili (`/api/prometheus`) | bildirilmesi gerekir | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | `mastodon` ve `mastodon_streaming` profilleri | bildirilmesi gerekir | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Problar yalnızca okur: yazma yok, başlatılan iş yok, uygulamanın dış bir hizmetle iletişim kurmasına yol açacak çağrı yok. Anahtarları yalnızca ajanın okuyabileceği bir dosyaya koymak en iyisidir (`api_key_file`, `token_file`); her toplamada yeniden okunur: değiştirilen bir anahtar ajanı yeniden başlatmadan alınır. `hypha-agent check-config` bunları maskelenmiş gösterir.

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

Dört prob `instances` kabul eder (aynı makinede birden çok Nextcloud veya Syncthing; her biri kendi `name` değeriyle, `instance_name` etiketiyle).

## Nextcloud

Prob, `status.php` dosyasını hesapsız okur (kurulu mu, bakım modu, bekleyen veritabanı yükseltmesi, sürüm), ardından **serverinfo** uygulamasının API'sini okur (varsayılan olarak gelir ve etkindir). En basit yol, yalnızca bu istatistiklere erişim veren, serverinfo'ya özel bir belirteçtir:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Aynı belirteç `token_file` içine konur (`NC-Token` başlığı). Aksi halde bir yönetici hesabı ve bir uygulama parolası kullanılır (`username`, `password`).

- Kontroller: `nextcloud.can_connect`, `nextcloud.status` (bakım modunda, veritabanı `occ upgrade` beklerken veya kurulum bitmemişken kritik; serverinfo bu durumda sorgulanmaz).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (`version` etiketi).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (`period` etiketi: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (veri klasörünün boş alanı), `nextcloud.database.size` (`db_type` etiketi).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Dosya ve depolama sayıları, serverinfo'nun arka plan işiyle güncel tuttuğu sayılardır (`occ serverinfo:update-storage-statistics` bunları yeniler). Uygulama güncellemeleri okunmaz: prob, Nextcloud'un uygulama mağazasını hiçbir zaman sorgulamaması için serverinfo'nun varsayılanlarını (`skipApps`, `skipUpdate`) korur.

Nextcloud 35 (testte görüldü) ayrıca OpenMetrics biçiminde `/metrics` yayımlar (etkin kullanıcılar, oturumlar, arka plan işleri); varsayılan olarak yalnızca loopback ile sınırlıdır (`config.php` içinde `openmetrics_allowed_clients`): genel okuyucu bunu okuyabilir, prob ise gerekli olanı kapsar.

## Jellyfin

Anahtar olmadan prob `/health` (`Healthy`, `Degraded`, `Unhealthy`) ve herkese açık sürümü okur. Bir API anahtarıyla (**Dashboard › API Keys**) oturumları, kitaplıkları ve zamanlanmış görevleri de okur. Jellyfin 12.4 anahtarı yalnızca `Authorization: MediaBrowser Token="…"` başlığında kabul eder (`X-Emby-Token` ve `?api_key=` reddedilir): ajanın gönderdiği budur.

- Kontroller: `jellyfin.can_connect`, `jellyfin.health` (`Degraded` ise uyarı, `Unhealthy` ise kritik), `jellyfin.scheduled_tasks` (bir görevin son çalıştırması başarısız olduğunda uyarı, adı ve iletisiyle).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Son 16 dakikada etkin oturumlar: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (`play_method` etiketi: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (`type` etiketi: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfin'in `/metrics` ucu (`system.xml` içinde `EnableMetrics`) yalnızca .NET çalışma zamanı ve HTTP istek metriklerini yayımlar: genel okuyucu bunu da okuyabilir.

## Syncthing

Anahtar olmadan prob `/rest/noauth/health` ucunu okur. GUI anahtarıyla (**Actions › Settings › GUI › API Key**, `X-API-Key` başlığı) cihazları, bağlantıları, klasörleri ve hataları dakikada bir okur. `/rest/db/status` Syncthing için maliyetli olduğundan prob klasör başına dakikada bir istek yapar ve 100 klasörde durur.

- Kontroller: `syncthing.can_connect`; klasör başına `syncthing.folder` (`folder`, `folder_label`, `folder_type` etiketleri): hata durumunda kritik (eksik `.stfolder` işareti, izinler, disk), dosyalar alınamadığında veya değişiklik izleyici başarısız olduğunda uyarı, duraklatıldığında OK; uzak cihaz başına `syncthing.device` (`device` etiketi, 7 karakterlik `device_id` etiketi): bağlıyken veya duraklatılmışken OK, bağlantı kesikken uyarı, en son görüldüğü tarihle birlikte.
- Klasörler: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (`state` etiketi: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Cihazlar: `syncthing.device.connected`, `syncthing.device.last_seen_age` (sn, bağlıyken 0), `syncthing.device.transfer.in` ve `.transfer.out` (bayt); `syncthing.devices` (`state` etiketi: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 ayrıca `/metrics` yayımlar (anahtar gerekir): klasör durumları ve hacimleri kod olarak gelir, hatalar veya eksik cihazlar yoktur; REST probu bunları düz sözcüklerle verir.

## Immich

Anahtar olmadan prob `/api/server/ping` ucunu ve sürümü okur. `server.storage`, `server.statistics` ve `job.read` izinlerine (başka hiçbirine değil) sahip bir API anahtarıyla (**Account Settings › API Keys**) kitaplık diskini, fotoğraf ve video sayısını ve iş kuyruklarını okur.

- Kontroller: `immich.can_connect`, `immich.queues` (bir kuyruk duraklatıldığında veya başarısız işler içerdiğinde uyarı, adlarıyla birlikte).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bayt), `immich.storage.usage` (%).
- `immich.assets` ve `immich.usage.by_type` (`type` etiketi: `photo`, `video`), `immich.usage`, `immich.users`; hesap başına (`user` etiketi): `immich.user.usage`, `immich.user.assets`, kota varsa `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (`queue` etiketleri: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… ve `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Immich'in Prometheus metrikleri (`IMMICH_TELEMETRY_INCLUDE=all`, 8081 ve 8082 numaralı bağlantı noktaları) çoğunlukla iç süreleri ve kuyruk etkinliğini verir; disk veya kuyruk durumunu vermez: genel okuyucu bunları da okuyabilir. Immich 3.4.2'de görülen tuzak: varsayılan dinleme adresiyle (`::`) iki bağlantı noktası da her isteğe “400 Bad Request” yanıtı verir; `IMMICH_HOST=0.0.0.0` ayarı bunları okunabilir yapar.

## Gitea ve Forgejo

`app.ini` içinde: `[metrics] ENABLED = true` (kapsayıcıda `GITEA__metrics__ENABLED=true` veya `FORGEJO__metrics__ENABLED=true`). `[metrics] TOKEN = …` ile belirteç `bearer_token_file` içine konur. Forgejo, Gitea ile aynı `gitea_*` ailelerini yayımlar: `gitea` ve `forgejo` profilleri özdeştir ve aynı `gitea.*` adlarını verir, dolayısıyla aynı panoları ve izleyicileri (`instance_name` ikisini ayırt eder).

- `gitea.repositories`, `gitea.users` (`state` etiketi: Gitea'da `active`, `inactive`), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (`version` etiketi), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Bunlar veritabanı sayımlarıdır (gauge): forjun sağlığı `openmetrics.can_connect` ve web arayüzü üzerindeki bir HTTP sentetik testiyle izlenir.

## Matrix Synapse

`homeserver.yaml` içinde: `enable_metrics: true` ve loopback'e bağlı, ayrılmış bir dinleyici.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (`method`, `servlet` etiketleri), `synapse.http.responses` (`code`), `synapse.http.response_time` (sn, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, `name` etiketi: `federation_sender`, `appservice_sender`…).
- Federasyon: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Kullanıcılar: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (bir veritabanı bağlantısı için bekleme), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Synapse'ın herkese açık sağlığı ayrıca istemci dinleyicisinin `/health` ucu üzerindeki bir HTTP sentetik testiyle (`OK` yanıtı) izlenir.

## Home Assistant

`configuration.yaml` içinde: `prometheus:` (yerel Prometheus entegrasyonu). `/api/prometheus` yolu, uzun ömürlü bir erişim belirteci gerektirir (**Profile › Security › Long-lived access tokens**); bu belirteç `bearer_token_file` içine konur.

- Varlık başına (`entity`, `domain`, `friendly_name` etiketleri): `homeassistant.entity.available` (0 = kullanılamıyor), `homeassistant.entity.state_changes`.
- Sensörler: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (`state` etiketi).
- Termostatlar: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (`action` etiketi).
- `homeassistant.update.available` (1 = bir güncelleme bekliyor), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Birkaç yüz varlığı olan bir ev, bir hedefin 2.000 seri sınırını aşar (varlık başına en az iki seri): girişte `max_series` değerini artırın veya Home Assistant'ın Prometheus entegrasyonunun yapılandırmasında alanları dışarıda bırakın (`filter`). Diğer aileler (`homeassistant_sensor_unit_*`, güncelleme süreleri) `metrics` ve `rename` ile eklenebilir.

## Mastodon

Mastodon ortam değişkenleri (4.7.6'da görüldü): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` ve ya `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web ve Sidekiq her biri kendi `/metrics` ucunu `MASTODON_PROMETHEUS_EXPORTER_PORT` üzerinde sunar, varsayılan 9394: aynı makinede çalışırlarsa hizmet başına bir bağlantı noktası) ya da bunları toplayan `bin/prometheus_exporter` süreci. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` Sidekiq kuyruklarını (boyut, gecikme), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` HTTP isteklerini ekler. Streaming sunucusu, hiçbir ayar olmadan kendi bağlantı noktasında (4000) `/metrics` yayımlar.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (ayrıntılı): `mastodon.http.requests` (`status` etiketi), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (sn cinsinden özetler: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (ters vekil sunucunun `X-Request-Start` başlığıyla).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (`queue` etiketi), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` ve `.queue.latency` (sn, `queue` başına), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (`type` etiketi), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` ve `.messages_sent` (`type` etiketi: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Puma ve Sidekiq kuyruk metrikleri Mastodon tarafından aralıklarla toplanır: yeniden başlatmanın hemen ardından kısa bir süre eksik olurlar. Herkese açık sağlık ayrıca `/health` (`OK` yanıtı) ve `/api/v1/streaming/health` uçları üzerindeki bir HTTP sentetik testiyle izlenir.

## İzleyici şablonları

**İzleyiciler › Yeni izleyici › Şablondan** altında, **Applications auto-hébergées** ailesi (kendi sunucunuzda barındırılan uygulamalar):

- **Nextcloud**: erişilemiyor, hizmet dışı (bakım, bekleyen yükseltme), boş alan (GiB), OPcache dolu.
- **Jellyfin**: erişilemiyor, sağlıksız, başarısız zamanlanmış görevler, eşzamanlı kod dönüştürmeler.
- **Syncthing**: erişilemiyor, hatalı klasör, bağlantısı kesik cihaz, N saattir görünmeyen cihaz, bir saattir geride kalan klasör.
- **Immich**: erişilemiyor, tıkanmış iş kuyrukları (duraklatma, hatalar), kitaplık diski, bekleyen işler.
- **Gitea ve Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: hedefe erişilemiyor (`instance_name` ile); Synapse için olay işleme gecikmesi, federasyon kuyruğu ve yavaş istekler; Home Assistant için kullanılamayan varlık, düşük pil ve mevcut güncelleme; Mastodon için geride kalan Sidekiq kuyrukları, yeniden denenecek işler ve Puma'da bekleyen istekler.

## Hazır panolar

**Panolar › Katalog**, **Applications auto-hébergées** ailesi: Nextcloud, Jellyfin, Syncthing, Immich, Gitea ve Forgejo, Matrix Synapse, Home Assistant, Mastodon (streaming ile); tek tıkla kurulur, ardından diğer panolar gibi düzenlenebilir.

## Neler denendi

Her uygulama, S33D test ortamında bir kapsayıcıda çalıştı; test hesapları ve verileri bu amaçla oluşturuldu. Ajan önce uygulamayı dry-run kipinde okudu, ardından test ana makinesindeki 0.11 ajanı metriklerini HYPHA'ya gönderdi: hazır panolardaki her kontrol ve her metrik orada görüldü; yalnızca `synapse.push.processed` ve `synapse.push.failed` hariç (testte push ağ geçidi yoktu).

Oluşturulan arızalar, görüldü, ardından normale döndü: bakım modundaki Nextcloud (`nextcloud.status` kritik); durdurulan Jellyfin, Home Assistant ve Mastodon'un Sidekiq'i (kritik); durdurulan ikinci Syncthing (`syncthing.can_connect` kritik, birincide ise son bağlantı tarihiyle birlikte uyarı olarak bağlantısı kesik cihaz); `.stfolder` işareti olmayan Syncthing klasörü (kritik); duraklatılan Immich kuyruğu (uyarı).

Gerçek bir kurulumda hâlâ görülmesi gerekenler: Jellyfin kod dönüştürme, Synapse push'ları ve iki Matrix sunucusu arasındaki federasyon, birkaç yüz varlığı olan bir Home Assistant evi (testte 127 vardı), yük altında federe Mastodon, Immich kotaları; Jellyfin'in başarısız zamanlanmış görevleri ve Immich'in başarısız işleri yalnızca testlerde değiştirilmiş gerçek yanıtlar üzerinde denendi.
