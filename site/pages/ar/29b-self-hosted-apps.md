---
id: self-hosted-apps
path: /ar/docs/self-hosted-apps/
title: "التطبيقات المستضافة ذاتيًا: Nextcloud وJellyfin وSyncthing وImmich وForgejo وMatrix وHome Assistant وMastodon"
nav: التطبيقات المستضافة ذاتيًا
section: التكاملات
order: 29
updated: 2026-11-21
description: راقب أشهر التطبيقات المستضافة ذاتيًا بواسطة HYPHA: Nextcloud وJellyfin وSyncthing وImmich وGitea وForgejo وMatrix Synapse وHome Assistant وMastodon، عبر واجهة API أو مقاييس Prometheus الخاصة بها.
lead: "ثمانية تطبيقات يستضيفها الناس بأنفسهم، تُقرأ عبر واجهتها الأصلية: السلامة، والمستخدمون، وطوابير المهام، والتخزين، والمزامنة، مع قوالب مراقبين ولوحة معلومات جاهزة لكل منها."
---
## في لمحة

يُقرأ كل تطبيق بأكثر الطرق مباشرة التي يتيحها: واجهة API الخاصة به عندما تفتقد مقاييس Prometheus فيه الأساسيات (Nextcloud وJellyfin وSyncthing وImmich)، وإلا ملف تعريفي في [قارئ OpenMetrics](/ar/docs/generic-collection/). واختُبر كل شيء على البرنامج الحقيقي العامل في حاوية في بيئة اختبار S33D (العمود الأخير).

| التطبيق | الجمع | التفعيل | فضاء الأسماء | اختُبر على |
|---|---|---|---|---|
| Nextcloud | مجسّ: `status.php` وواجهة serverinfo | بمجرد ضبط `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | مجسّ: `/health` وواجهة الخادم | تلقائي على `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | مجسّ: REST API | تلقائي على `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (جهازان مرتبطان) |
| Immich | مجسّ: واجهة الخادم | بمجرد ضبط `url` | `immich.*` | Immich 3.4.2 |
| Gitea وForgejo | الملف التعريفي `gitea` أو `forgejo` (`/metrics`) | يُصرَّح به | `gitea.*` | Gitea 28.4.0، Forgejo 13.0.5 |
| Matrix Synapse | الملف التعريفي `synapse` (`/_synapse/metrics`) | يُصرَّح به | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | الملف التعريفي `homeassistant` (`/api/prometheus`) | يُصرَّح به | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | الملفان التعريفيان `mastodon` و`mastodon_streaming` | يُصرَّح به | `mastodon.*` و`mastodon_streaming.*` | Mastodon 4.7.6 (web وSidekiq وstreaming) |

تقرأ المجسّات فقط: دون كتابة، ولا مهمة تُبدأ، ولا استدعاء يجعل التطبيق يتصل بخدمة خارجية. ويُفضَّل وضع المفاتيح في ملف لا يقرؤه إلا الوكيل (`api_key_file` و`token_file`)، يُعاد قراءته عند كل جمع: فيُلتقط المفتاح المتغيّر دون إعادة تشغيل الوكيل. ويعرضها `hypha-agent check-config` مخفية.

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

تقبل المجسّات الأربعة `instances` (عدة Nextcloud أو Syncthing على جهاز واحد، لكل منها `name` والوسم `instance_name`).

## Nextcloud

يقرأ المجسّ `status.php` دون حساب (مثبّت، ووضع الصيانة، وترقية قاعدة البيانات المعلقة، والإصدار)، ثم واجهة تطبيق **serverinfo** (المشحون والمفعّل افتراضيًا). والأبسط رمز خاص بـ serverinfo نفسه، لا يمنح وصولًا إلا إلى هذه الإحصاءات:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

يوضع الرمز نفسه في `token_file` (الترويسة `NC-Token`). وإلا فحساب مسؤول وكلمة مرور تطبيق (`username` و`password`).

- الفحوص: `nextcloud.can_connect`، و`nextcloud.status` (حرج في وضع الصيانة، أو عندما تنتظر قاعدة البيانات `occ upgrade` أو عندما لا يكتمل التثبيت؛ ولا يُستعلم serverinfo حينئذ).
- `nextcloud.maintenance` و`nextcloud.needs_db_upgrade` و`nextcloud.info` (الوسم `version`).
- `nextcloud.users` و`nextcloud.users.disabled` و`nextcloud.users.active` (الوسم `period`: `5m` و`1h` و`24h` و`7d` و`30d`) و`nextcloud.files` و`nextcloud.storages`.
- `nextcloud.shares` و`nextcloud.shares.by_type` (`user` و`group` و`link` و`mail` و`room` و`federated_sent` و`federated_received`) و`nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (المساحة الحرة لمجلد البيانات) و`nextcloud.database.size` (الوسم `db_type`).
- PHP: `nextcloud.php.memory_limit` و`nextcloud.php.opcache.hit_rate` و`.opcache.memory.used` و`.memory.free` و`.memory.wasted` و`nextcloud.php.opcache.full` و`nextcloud.php.opcache.oom_restarts` و`nextcloud.php.apcu.hit_rate` و`nextcloud.php.apcu.memory.available`.

أعداد الملفات والتخزين هي ما يحدّثه serverinfo عبر مهمته الخلفية (يحدّثها `occ serverinfo:update-storage-statistics`). ولا تُقرأ تحديثات التطبيقات: يحتفظ المجسّ بالقيم الافتراضية لـ serverinfo (`skipApps` و`skipUpdate`) حتى لا يُدفع Nextcloud أبدًا إلى الاستعلام من متجر التطبيقات.

ينشر Nextcloud 35 (المرصود في الاختبار) أيضًا `/metrics` بتنسيق OpenMetrics (المستخدمون النشطون، والجلسات، والمهام الخلفية)، مقيَّدًا افتراضيًا بالواجهة المحلية (`openmetrics_allowed_clients` في `config.php`): ويمكن للقارئ العام قراءته، ويغطي المجسّ الأساسيات.

## Jellyfin

دون مفتاح، يقرأ المجسّ `/health` (`Healthy` و`Degraded` و`Unhealthy`) والإصدار العام. ومع مفتاح API (**Dashboard › API Keys**)، يقرأ أيضًا الجلسات والمكتبات والمهام المجدولة. ولا يقبل Jellyfin 12.4 المفتاح إلا في ترويسة `Authorization: MediaBrowser Token="…"` (ويُرفض `X-Emby-Token` و`?api_key=`): وهذا ما يرسله الوكيل.

- الفحوص: `jellyfin.can_connect`، و`jellyfin.health` (تحذير إذا كان `Degraded`، وحرج إذا كان `Unhealthy`)، و`jellyfin.scheduled_tasks` (تحذير عندما يفشل آخر تشغيل لمهمة، مع اسمها ورسالتها).
- `jellyfin.healthy` و`jellyfin.info` (`version`) و`jellyfin.pending_restart` و`jellyfin.update_available`.
- الجلسات النشطة في آخر 16 دقيقة: `jellyfin.sessions.active` و`.sessions.playing` و`.sessions.paused` و`.sessions.transcoding`؛ و`jellyfin.streams` (الوسم `play_method`: `directplay` و`directstream` و`transcode`).
- `jellyfin.library.items` (الوسم `type`: `movie` و`series` و`episode` و`song` و`album` و`artist` و`book`…) و`jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed` و`jellyfin.scheduled_tasks.running`.

لا ينشر `/metrics` في Jellyfin (`EnableMetrics` في `system.xml`) إلا مقاييس بيئة .NET وطلبات HTTP: ويمكن للقارئ العام قراءته أيضًا.

## Syncthing

دون مفتاح، يقرأ المجسّ `/rest/noauth/health`. ومع مفتاح الواجهة الرسومية (**Actions › Settings › GUI › API Key**، الترويسة `X-API-Key`)، يقرأ الأجهزة والاتصالات والمجلدات والأخطاء كل دقيقة. ولأن `/rest/db/status` مكلف لـ Syncthing، يرسل المجسّ طلبًا واحدًا لكل مجلد في الدقيقة، ويتوقف عند 100 مجلد.

- الفحوص: `syncthing.can_connect`؛ و`syncthing.folder` لكل مجلد (الوسوم `folder` و`folder_label` و`folder_type`): حرج عند الخطأ (غياب علامة `.stfolder`، أو الصلاحيات، أو القرص)، وتحذير عندما يتعذر استلام الملفات أو يفشل مراقب التغييرات، وسليم عندما يكون متوقفًا مؤقتًا؛ و`syncthing.device` لكل جهاز بعيد (الوسمان `device` و`device_id` على 7 أحرف): سليم متصل أو متوقف مؤقتًا، وتحذير غير متصل، مع تاريخ آخر مشاهدة.
- المجلدات: `syncthing.folder.need_files` و`.need_bytes` و`.global_files` و`.global_bytes` و`.local_files` و`.local_bytes` و`.completion` (%) و`.pull_errors` و`.error`؛ و`syncthing.folders` (الوسم `state`: `idle` و`scanning` و`syncing` و`error` و`paused`…).
- الأجهزة: `syncthing.device.connected` و`syncthing.device.last_seen_age` (ثانية، 0 أثناء الاتصال) و`syncthing.device.transfer.in` و`.transfer.out` (بايت)؛ و`syncthing.devices` (الوسم `state`: `connected` و`disconnected` و`paused`).
- `syncthing.transfer.in` و`syncthing.transfer.out` و`syncthing.uptime` و`syncthing.goroutines` و`syncthing.memory.alloc` و`syncthing.memory.sys` و`syncthing.system.errors` و`syncthing.listeners.errors` و`syncthing.discovery.errors` و`syncthing.info` (`version`).

ينشر Syncthing 2.1 أيضًا `/metrics` (يتطلب مفتاحًا): حالات المجلدات وأحجامها على شكل رموز، دون أخطاء أو أجهزة مفقودة؛ ويعطيها مجسّ REST بكلمات واضحة.

## Immich

دون مفتاح، يقرأ المجسّ `/api/server/ping` والإصدار. ومع مفتاح API (**Account Settings › API Keys**) يملك الصلاحيات `server.storage` و`server.statistics` و`job.read` (ولا شيء غيرها)، يقرأ قرص المكتبة، وعدد الصور ومقاطع الفيديو، وطوابير المهام.

- الفحوص: `immich.can_connect`، و`immich.queues` (تحذير عندما يكون طابور متوقفًا مؤقتًا أو يحمل مهامّ فاشلة، مع أسمائها).
- `immich.storage.size` و`.storage.used` و`.storage.available` (بايت) و`immich.storage.usage` (%).
- `immich.assets` و`immich.usage.by_type` (الوسم `type`: `photo` و`video`) و`immich.usage` و`immich.users`؛ ولكل حساب (الوسم `user`): `immich.user.usage` و`immich.user.assets`، ومع حصة `immich.user.quota` و`immich.user.quota_usage` (%).
- `immich.jobs` (الوسوم `queue`: `thumbnail_generation` و`metadata_extraction` و`video_conversion`… و`state`: `active` و`waiting` و`delayed` و`failed` و`paused`) و`immich.queue.paused` و`immich.info` (`version`).

تعطي مقاييس Prometheus في Immich (`IMMICH_TELEMETRY_INCLUDE=all`، المنفذان 8081 و8082) في معظمها مددًا داخلية ونشاط الطوابير، دون القرص أو حالة الطابور: ويمكن للقارئ العام قراءتها أيضًا. فخ رُصد على Immich 3.4.2: مع عنوان الاستماع الافتراضي (`::`)، يجيب المنفذان "400 Bad Request" عن كل طلب؛ ويجعلهما ضبط `IMMICH_HOST=0.0.0.0` مقروءين.

## Gitea وForgejo

في `app.ini`: `[metrics] ENABLED = true` (أو `GITEA__metrics__ENABLED=true` و`FORGEJO__metrics__ENABLED=true` في حاوية). ومع `[metrics] TOKEN = …`، يوضع الرمز في `bearer_token_file`. ينشر Forgejo عائلات `gitea_*` نفسها كما Gitea: فالملفان التعريفيان `gitea` و`forgejo` متطابقان ويعطيان أسماء `gitea.*` نفسها، ومن ثم لوحات المعلومات والمراقبين نفسها (ويميّز `instance_name` بينهما).

- `gitea.repositories` و`gitea.users` (الوسم `state`: `active` و`inactive` على Gitea) و`gitea.organizations` و`gitea.teams` و`gitea.issues` و`gitea.issues.open` و`gitea.issues.closed` و`gitea.milestones` و`gitea.labels` و`gitea.comments` و`gitea.releases` و`gitea.mirrors` و`gitea.stars` و`gitea.watches` و`gitea.follows` و`gitea.webhooks` و`gitea.hook_tasks` و`gitea.public_keys` و`gitea.oauth_apps` و`gitea.login_sources` و`gitea.projects` و`gitea.projects.boards` و`gitea.attachments` و`gitea.accesses` و`gitea.update_tasks`.
- `gitea.build_info` (الوسم `version`) و`gitea.process.resident_memory` و`gitea.process.cpu_seconds` و`gitea.process.open_fds` و`gitea.go.goroutines`.

هذه أعداد من قاعدة البيانات (مقاييس لحظية): وتُتابَع سلامة المنصة عبر `openmetrics.can_connect` واختبار HTTP اصطناعي على واجهة الويب.

## Matrix Synapse

في `homeserver.yaml`: `enable_metrics: true` ومستمع مخصص، مربوط بالواجهة المحلية.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (الوسمان `method` و`servlet`) و`synapse.http.responses` (`code`) و`synapse.http.response_time` (ثانية، `.p50` و`.p95` و`.p99` و`.count`) و`synapse.http.in_flight`.
- `synapse.events.persisted` و`synapse.event_processing.lag` (ميلي ثانية، الوسم `name`: `federation_sender` و`appservice_sender`…).
- الاتحاد (Federation): `synapse.federation.pending_pdus` و`.pending_edus` و`.pending_destinations` و`.sent_transactions` و`.received_pdus` و`.staged_pdus` و`.oldest_staged_pdu` و`.known_servers`.
- المستخدمون: `synapse.users.mau` و`.mau_max` و`.daily_active` و`.non_deactivated` و`.registrations` و`.logins`.
- `synapse.db.schedule_time` (انتظار اتصال بقاعدة البيانات) و`synapse.push.processed` و`synapse.push.failed` و`synapse.rate_limit.rejected` و`synapse.rate_limit.slept` و`synapse.pushers` و`synapse.notifier.rooms` و`.users` و`.listeners` و`synapse.threadpool.working` و`synapse.background_update.status` و`synapse.background_processes.in_flight` و`synapse.scheduler.running_tasks` و`synapse.appservice.failed_transactions` و`synapse.build_info` (`version`) و`synapse.process.resident_memory` و`.cpu_seconds` و`.open_fds`.

وتُتابَع السلامة العامة لـ Synapse أيضًا باختبار HTTP اصطناعي على `/health` (الإجابة `OK`) في مستمع العملاء.

## Home Assistant

في `configuration.yaml`: `prometheus:` (تكامل Prometheus الأصلي). ويتطلب مساره `/api/prometheus` رمز وصول طويل الأمد (**Profile › Security › Long-lived access tokens**)، يوضع في `bearer_token_file`.

- لكل كيان (الوسوم `entity` و`domain` و`friendly_name`): `homeassistant.entity.available` (0 = غير متاح) و`homeassistant.entity.state_changes`.
- الحساسات: `homeassistant.sensor.temperature` (°C) و`.sensor.humidity` (%) و`.sensor.battery` (%) و`.sensor.power` (واط) و`.sensor.energy` (كيلوواط ساعة) و`.sensor.co2` (ppm)؛ و`homeassistant.binary_sensor.state` و`homeassistant.switch.state` و`homeassistant.light.brightness` و`homeassistant.cover.position` و`homeassistant.lock.state` و`homeassistant.input_boolean.state` و`homeassistant.device_tracker.state` و`homeassistant.alarm.state` (الوسم `state`).
- منظمات الحرارة: `homeassistant.climate.current_temperature` و`.climate.target_temperature` و`.climate.action` (الوسم `action`).
- `homeassistant.update.available` (1 = يوجد تحديث ينتظر) و`homeassistant.process.resident_memory` و`.cpu_seconds` و`.open_fds`.

منزل بعدة مئات من الكيانات يتجاوز حد 2000 سلسلة للهدف (سلسلتان على الأقل لكل كيان): ارفع `max_series` في الإدخال، أو استبعد نطاقات في إعدادات تكامل Prometheus في Home Assistant (`filter`). ويمكن إضافة عائلات أخرى (`homeassistant_sensor_unit_*` وأزمنة التحديث) عبر `metrics` و`rename`.

## Mastodon

متغيرات بيئة Mastodon (المرصودة على 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`، وإما `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (يقدّم web وSidekiq كل منهما `/metrics` الخاص به على `MASTODON_PROMETHEUS_EXPORTER_PORT`، و9394 افتراضيًا: منفذ لكل خدمة عندما تعمل على الجهاز نفسه)، أو عملية `bin/prometheus_exporter` التي تجمعها. ويضيف `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` طوابير Sidekiq (الحجم، وزمن الاستجابة)، و`MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` طلبات HTTP. وينشر خادم streaming الأمر `/metrics` على منفذه (4000) دون أي إعداد.

- Puma: `mastodon.puma.workers` و`.booted_workers` و`.running_threads` و`.busy_threads` و`.thread_pool_capacity` و`.max_threads` و`.request_backlog`.
- HTTP (مفصّل): `mastodon.http.requests` (الوسم `status`) و`mastodon.http.request_duration` و`.sql_duration` و`.redis_duration` (ملخصات بالثواني: `.avg` و`.p50` و`.p90` و`.p99`) و`mastodon.http.queue_duration` (مع ترويسة `X-Request-Start` من الوكيل العكسي).
- Sidekiq: `mastodon.sidekiq.jobs` و`.failed_jobs` و`.dead_jobs` و`.restarted_jobs` (الوسم `queue`) و`mastodon.sidekiq.job_duration` و`mastodon.sidekiq.queue.backlog` و`.queue.latency` (ثانية، لكل `queue`) و`mastodon.sidekiq.process.busy` و`.process.concurrency` و`mastodon.sidekiq.stats.enqueued` و`.retry` و`.dead` و`.scheduled` و`.failed` و`.processed` و`.processes` و`.workers`.
- `mastodon.db_pool.busy` و`.size` و`.waiting` و`.dead` و`mastodon.process.rss` (الوسم `type`) و`mastodon.ruby.heap_live_slots` و`mastodon.ruby.major_gc` و`mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` و`.messages_sent` (الوسم `type`: `websocket` و`eventsource`) و`.channels` و`.redis.subscriptions` و`.redis.messages_received` و`.pg_pool.total` و`.pg_pool.idle` و`.pg_pool.waiting` و`.eventloop.lag` و`.eventloop.lag_p99` و`.process.resident_memory`.

تجمع Mastodon مقاييس Puma وطوابير Sidekiq على فترات: فبعد إعادة التشغيل مباشرة، تغيب لفترة قصيرة. وتُتابَع السلامة العامة أيضًا باختبار HTTP اصطناعي على `/health` (الإجابة `OK`) و`/api/v1/streaming/health`.

## قوالب المراقبين

في **المراقبون › جديد › من قالب**، عائلة **Applications auto-hébergées** (التطبيقات المستضافة ذاتيًا):

- **Nextcloud**: لا يمكن الوصول إليه، وخارج الخدمة (صيانة، وترقية معلقة)، والمساحة الحرة (GiB)، وOPcache ممتلئ.
- **Jellyfin**: لا يمكن الوصول إليه، وغير سليم، ومهام مجدولة فاشلة، وعمليات تحويل ترميز متزامنة.
- **Syncthing**: لا يمكن الوصول إليه، ومجلد معطوب، وجهاز غير متصل، وجهاز غائب منذ N ساعات، ومجلد متأخر منذ ساعة.
- **Immich**: لا يمكن الوصول إليه، وطوابير مهام محجوبة (متوقفة مؤقتًا، وإخفاقات)، وقرص المكتبة، ومهام منتظرة.
- **Gitea وForgejo** و**Synapse** و**Home Assistant** و**Mastodon**: هدف لا يمكن الوصول إليه (حسب `instance_name`)؛ وتأخر معالجة الأحداث، وطابور الاتحاد، والطلبات البطيئة في Synapse؛ وكيان غير متاح، وبطارية منخفضة، وتحديث متاح في Home Assistant؛ وطوابير Sidekiq المتأخرة، ومهام تنتظر إعادة المحاولة، وطلبات منتظرة في Puma في Mastodon.

## لوحات المعلومات الجاهزة

**لوحات المعلومات › الفهرس**، عائلة **Applications auto-hébergées**: Nextcloud وJellyfin وSyncthing وImmich وGitea وForgejo وMatrix Synapse وHome Assistant وMastodon (مع streaming)، تُثبَّت بنقرة واحدة ثم تُحرَّر كأي لوحة.

## ما الذي اختُبر

عمل كل تطبيق في حاوية في بيئة اختبار S33D، بحسابات وبيانات اختبار أُنشئت لهذه المناسبة. قرأه الوكيل أولًا في وضع التجربة الجافة (dry-run)، ثم أرسل الوكيل 0.11 على مضيف الاختبار مقاييسه إلى HYPHA: ورُصد هناك كل فحص وكل مقياس في لوحات المعلومات الجاهزة، عدا `synapse.push.processed` و`synapse.push.failed` (لا بوابة دفع في الاختبار).

أعطال أُحدثت، ورُصدت، ثم عاد كل شيء إلى طبيعته: Nextcloud في وضع الصيانة (`nextcloud.status` حرج)؛ وإيقاف Jellyfin وHome Assistant وSidekiq في Mastodon (حرج)؛ وإيقاف Syncthing الثاني (`syncthing.can_connect` حرج، وعلى الأول، جهاز غير متصل كتحذير مع تاريخ آخر اتصال)؛ ومجلد Syncthing دون علامة `.stfolder` (حرج)؛ وطابور Immich متوقف مؤقتًا (تحذير).

ما يبقى للرصد على تثبيت حقيقي: تحويل ترميز Jellyfin، ودفعات Synapse والاتحاد بين خادمي Matrix، ومنزل Home Assistant بعدة مئات من الكيانات (كان في الاختبار 127)، وMastodon المتحد تحت الحمل، وحصص Immich؛ والمهام المجدولة الفاشلة في Jellyfin والمهام الفاشلة في Immich لم تُختبر إلا على استجابات حقيقية عُدّلت في الاختبارات.
