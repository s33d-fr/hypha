---
id: network-storage-backups
path: /ar/docs/network-storage-backups/
title: "الشبكة والتخزين والنسخ الاحتياطي المستضافة ذاتيًا: Pi-hole وAdGuard Home وUnbound وCaddy وMinIO وMosquitto وProxmox Backup Server وBorg وrestic"
nav: الشبكة والتخزين والنسخ الاحتياطي
section: التكاملات
order: 29
updated: 2026-11-21
description: "راقب خدمات الشبكة والبيانات المستضافة ذاتيًا بواسطة HYPHA: Pi-hole وAdGuard Home (ترشيح DNS)، وUnbound، وCaddy، وMinIO، ووسيط MQTT المسمى Mosquitto، وProxmox Backup Server، وBorg وrestic (عمر آخر نسخة احتياطية)."
lead: "استعلامات DNS وحجبها، والخوادم العليا (upstream)، وسعة تخزين الكائنات، وعملاء MQTT، وقبل كل شيء عمر آخر نسخة احتياطية وحالتها لكل مجموعة أو مستودع، للقراءة فقط."
---
## في لمحة

| البرنامج | الجمع | التفعيل | فضاء الأسماء | اختُبر على |
|---|---|---|---|---|
| Pi-hole | واجهة Pi-hole 6 REST (`/api`) | تلقائي إذا وُجد `/etc/pihole`، أو ضُبط `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | واجهة `/control` (حساب واجهة الويب) | بمجرد ضبط `username` و`password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | تلقائي إذا وُجد `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | واجهة الإدارة (`:2019`) + ملف OpenMetrics التعريفي `caddy` | المجسّ تلقائي على `127.0.0.1:2019`؛ والملف التعريفي يُصرَّح به | `caddy.*` | Caddy 2.11.9 |
| MinIO | ملفا OpenMetrics التعريفيان `minio` و`minio_bucket` | يُصرَّح بهما | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | مواضيع `$SYS` عبر MQTT 3.1.1 | تلقائي إذا وُجد `/etc/mosquitto`، أو ضُبط `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | واجهة API (`:8007`)، ورمز بدور Audit | بمجرد ضبط الرمز | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (و`borg info`) | بمجرد التصريح بمستودع | `borg.*` | Borg 1.4.4 (الخادم 1.4.0) |
| restic | `restic snapshots --json` (و`restic stats`) | بمجرد التصريح بمستودع | `restic.*` | restic 0.18.1، rest-server |

شُغّل كل برنامج في بيئة اختبار S33D، في حاوية، ببيانات حقيقية: استعلامات DNS حقيقية، ونسخ احتياطية حقيقية، ثم أعطال مُحدَثة (نسخة احتياطية مقاطَعة، وقطعة تالفة، وخادم علوي متوقف). وتقبل المجسّات **النُّسخ** (`instances:`، إدخال مسمّى لكل خادم إضافي) و**وسومًا ثابتة** (`tags:`) تُضاف إلى كل مقاييسها وفحوصها. ولا يُكتب أي شيء أبدًا إلى هذه البرامج.

## Pi-hole

تقدّم Pi-hole 6 واجهة REST على خادم الويب الخاص بها (المنفذان 80 و443 افتراضيًا). أنشئ **كلمة مرور تطبيق** (Settings › Web interface / API › Configure app password): فهي تتجاوز المصادقة الثنائية ويمكن إزالتها دون المساس بكلمة مرور الواجهة.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

يفتح الوكيل جلسة عند أول جمع، ويحتفظ بها ما دامت Pi-hole تقبلها ويغلقها عند التوقف: فتحدّ Pi-hole من عدد الجلسات المفتوحة. وتُقرأ Pi-hole دون كلمة مرور بلا `password`.

| المقياس | المعنى |
|---|---|
| `pihole.queries.total` و`.blocked` و`.cached` و`.forwarded` و`.unique_domains` | خلال آخر 24 ساعة (نافذة FTL المنزلقة) |
| `pihole.queries.percent_blocked` | نسبة الاستعلامات المحجوبة (%) |
| `pihole.queries.frequency` | استعلامات في الثانية (متوسط FTL الحديث) |
| `pihole.queries.by_status` (`status`) و`pihole.queries.by_reply` (`reply`) | الاستعلامات حسب المعالجة (gravity، والذاكرة المؤقتة، والمحوَّلة…) وحسب الرد |
| `pihole.clients.active` و`pihole.clients.total` | العملاء |
| `pihole.gravity.domains_blocked` و`pihole.gravity.age` | النطاقات المدرجة، والثواني منذ آخر تحديث للقوائم |
| `pihole.blocking.enabled` | 1 عندما يكون الحجب مفعّلًا |
| `pihole.messages` و`pihole.messages.by_type` | تحذيرات FTL (Tools › Diagnosis) |
| `pihole.updates_available` | المكوّنات (core وweb وFTL) التي تبلّغ Pi-hole عن إصدار أحدث لها |

الفحوص: `pihole.can_connect` و`pihole.blocking` (تحذير: الحجب معطل، مع الوقت المتبقي؛ حرج: فشل الحجب).

## AdGuard Home

يقرأ الوكيل `/control/status` و`/control/stats` و`/control/filtering/status` بحساب واجهة الويب، عبر المصادقة الأساسية. ولا يستدعي أبدًا `/control/version.json` (الذي يستعلم خوادم AdGuard) ولا أي مسار كتابة.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| المقياس | المعنى |
|---|---|
| `adguard.queries` و`.queries.blocked` و`.queries.percent_blocked` | خلال نافذة إحصاءات AdGuard Home (24 ساعة افتراضيًا) |
| `adguard.queries.safebrowsing` و`.safesearch` و`.parental` | الإجابات المستبدلة بالتصفح الآمن، والبحث الآمن، والرقابة الأبوية |
| `adguard.processing_time` | متوسط زمن المعالجة (ms) |
| `adguard.upstream.responses` و`adguard.upstream.avg_time` (`upstream`) | إجابات كل خادم علوي ومتوسط زمنها (ms) |
| `adguard.filter.rules` و`adguard.filter.age` (`filter`) | قواعد كل قائمة مفعّلة وعمرها (ثانية) |
| `adguard.filters.enabled` و`.rules` و`.empty` و`.oldest_update_age` | القوائم المفعّلة، وإجمالي القواعد، والقوائم الفارغة أو التي لم تُنزَّل قط، وأقدم تحديث |
| `adguard.running` و`adguard.protection_enabled` و`adguard.filtering.enabled` | 1/0 |

الفحوص: `adguard.can_connect` و`adguard.protection` (تحذير: الحماية معطلة؛ حرج: خادم DNS متوقف).

## Unbound

فعّل قناة التحكم (حزمة Debian تفعلها أصلًا، على مقبس Unix)، ويُفضَّل الإحصاءات الموسعة:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

ينفّذ الوكيل `unbound-control stats_noreset` كل 30 ثانية، دون صدفة (shell): فلا تُعاد العدّادات إلى الصفر. وتعطي العدّادات فرقًا لكل فاصل؛ وإذا قرأت أداة أخرى `stats` (الذي يعيد الضبط)، يضيع فاصل واحد.

- العدّادات: `unbound.num.queries` و`.cachehits` و`.cachemiss` و`.prefetch` و`.expired` و`.recursivereplies` و`unbound.num.answer.rcode` (`rcode`) و`unbound.num.query.type` (`query_type`) و`unbound.num.answer.secure` و`.bogus` و`unbound.num.rrset.bogus` و`unbound.requestlist.exceeded` و`.overwritten` و`unbound.unwanted.queries` و`.replies` و`unbound.num.query.tcp` و`.tls` و`.https` و`.ipv6`.
- المقاييس اللحظية: `unbound.cache.hit_rate` (%) و`unbound.requestlist.avg` و`.max` و`.current` و`unbound.recursion.time.avg` و`.median` (ثانية) و`unbound.time.up` و`unbound.mem.cache.rrset` و`.message` و`unbound.msg.cache.count` و`unbound.rrset.cache.count` و`unbound.infra.cache.count` و`unbound.key.cache.count`.

الفحص `unbound.can_connect`: حرج عندما يفشل `unbound-control` (Unbound متوقف، أو قناة التحكم معطلة، أو المفاتيح غير مقروءة).

## Caddy

يقدّم Caddy مقاييس Prometheus على واجهة الإدارة الخاصة به (`/metrics`، المنفذ 2019). وتحتاج مقاييس خادم HTTP إلى الخيار العام `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

الملف التعريفي `caddy`: `caddy.http.requests` و`caddy.http.requests_in_flight` و`caddy.http.request_errors` (حسب `server` و`handler`) و`caddy.http.request.duration` (مخطط تكراري: `.count` حسب `code` = الاستجابات لكل رمز، و`.p95`…) و`caddy.http.response.duration` و`caddy.http.request.size` و`caddy.http.response.size` و`caddy.reverse_proxy.upstream.healthy` (1/0 لكل `upstream`) و`caddy.config.last_reload_successful` و`caddy.config.last_reload_success_timestamp` و`caddy.process.resident_memory` و`caddy.go.goroutines`.

لا يقرأ المجسّ `caddy` (GET) إلا `/config/apps/http/servers` (`caddy.servers` و`caddy.routes`) و`/reverse_proxy/upstreams` (`caddy.upstream.requests`: الطلبات الجارية، و`caddy.upstream.fails`: الإخفاقات المحسوبة بفحوص السلامة السلبية، و`caddy.upstreams` و`caddy.upstreams.failing`). الفحص `caddy.can_connect`. ويجب ألا تُفتح واجهة الإدارة على الشبكة أبدًا.

## MinIO

يقدّم MinIO مقاييسه على `/minio/v2/metrics/cluster` (العنقود) و`/minio/v2/metrics/bucket` (لكل bucket). أنشئ رمز Prometheus الخاص بـ MinIO، ثم خزّن قيمة `bearer_token` في ملف لا يقرؤه إلا الوكيل:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

دون رمز يجيب MinIO بـ 403، ما لم يكن `MINIO_PROMETHEUS_AUTH_TYPE=public`. وفي عنقود، يكفي وكيل واحد (فنقطة نهاية العنقود تجمّع كل العقد؛ الوسم `server`).

- السلامة: `minio.cluster.health.status` (1 = سليم) و`minio.cluster.nodes.online` و`.offline` و`minio.cluster.drives.online` و`.offline` و`.total` و`minio.cluster.erasure_set.healing_drives` و`.online_drives` و`.status` و`.write_quorum` (`pool` و`set`).
- السعة: `minio.cluster.capacity.usable.free` و`.total` و`minio.cluster.capacity.raw.free` و`.total` (بايت).
- الاستخدام (بعد أول مرور للماسح في MinIO): `minio.cluster.usage.objects` و`.bytes` و`.versions` و`minio.cluster.buckets`؛ ولكل bucket: `minio.bucket.usage.bytes` و`.objects` و`minio.bucket.requests` و`minio.bucket.traffic.received` و`.sent` (`bucket`).
- واجهة S3: `minio.s3.requests` (`api`) و`minio.s3.requests.errors` و`.4xx_errors` و`.5xx_errors` و`.inflight` و`.waiting` و`minio.s3.requests.rejected.auth` و`.invalid` و`.timestamp` و`.header` و`minio.s3.traffic.received` و`.sent`.
- العقد: `minio.node.uptime` و`minio.node.process.resident_memory` و`minio.node.fd.open` و`.limit`.

لم تعد MinIO تنشر صورًا أو ملفات تنفيذية لإصدارها المجاني: وبُني الإصدار المختبَر من مصادره الرسمية.

## Mosquitto

يتصل الوكيل بالوسيط عبر MQTT 3.1.1، ويشترك في `$SYS/broker/#` بجودة خدمة QoS 0، ويقرأ القيم المحتفَظ بها (retained)، ثم يقطع الاتصال: فلا ينشر أبدًا. أعطه حسابًا لا يقرأ إلا `$SYS`:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- المقاييس اللحظية: `mosquitto.clients.connected` و`.disconnected` و`.total` و`.expired` و`mosquitto.subscriptions` و`mosquitto.retained_messages` و`mosquitto.messages.stored` و`mosquitto.store.messages.count` و`.bytes` و`mosquitto.heap.current` و`.maximum` و`mosquitto.connections.sockets` و`mosquitto.uptime` و`mosquitto.load.connections.1min` و`mosquitto.load.messages.received.1min` و`.sent.1min`.
- العدّادات (فرق لكل فاصل): `mosquitto.messages.received` و`.sent` و`mosquitto.publish.messages.received` و`.sent` و`.dropped` و`mosquitto.publish.bytes.received` و`.sent` و`mosquitto.bytes.received` و`.sent`.

الفحص `mosquitto.can_connect`: حساب مرفوض (CONNACK 4 أو 5)، أو اشتراك رفضته ACL، أو لا موضوع `$SYS` مستلم (`sys_interval 0`).

## Proxmox Backup Server

أنشئ مستخدمًا ورمز API بدور **Audit**، على المسار `/`، للمستخدم وللرمز معًا (فصلاحيات الرمز هي تقاطع الاثنين):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

لا يُقرأ الاشتراك أبدًا. عند كل جمع:

- مخازن البيانات: `proxmox_backup.datastore.total` و`.used` و`.avail` و`.usage` (%) و`.days_until_full` (تقدير PBS) و`.chunks` و`.bad_chunks` و`.gc_pending` و`.dedup_factor` و`.groups` و`.last_backup.age` (`datastore`).
- مجموعات النسخ الاحتياطي (جهاز افتراضي، حاوية، مضيف؛ كل فضاءات الأسماء): `proxmox_backup.group.last_backup.age` (الثواني منذ آخر نسخة احتياطية) و`proxmox_backup.group.snapshots`، والوسوم `datastore` و`backup_type` و`backup_id` و`pbs_namespace`.
- عمليات التحقق (كل 15 دقيقة): `proxmox_backup.datastore.snapshots` و`.snapshots.verify_failed` و`.snapshots.unverified`.
- المهام الفاشلة منذ الجمع السابق: `proxmox_backup.tasks.failed` (`pbs_task`) وحدث واحد لكل مهمة.
- الخادم: `proxmox_backup.node.cpu` و`.memory.used` و`.memory.total` و`.root.used` و`.root.total` و`.uptime` و`.load.1`.

الفحوص: `proxmox_backup.can_connect` و`proxmox_backup.datastore` (حرج: مخزن بيانات في حالة خطأ) و`proxmox_backup.job` (آخر تشغيل لكل مهمة تحقق وتقليم ومزامنة وجمع مهملات؛ حرج عند الفشل) و`proxmox_backup.backup` (آخر مهمة نسخ احتياطي لكل مجموعة على مدى 7 أيام، تُعاد قراءتها كل 5 دقائق: حرج عند الفشل، ويُمحى فور نجاح التالية).

## Borg وrestic

ينفّذ الوكيل الأداة المثبتة على الجهاز، دون صدفة (shell) و**دون قفل**: `borg --bypass-lock` و`restic --no-lock`. فلا تعيق المراقبة أبدًا نسخة احتياطية أو تقليمًا أو فحصًا جاريًا ولا تؤخره. ويُعاد قراءة كل مستودع كل 15 دقيقة.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- لا تذهب عبارة المرور أبدًا إلى سطر الأوامر ولا إلى متغير بيئة مرئي: يأخذها Borg من دخله القياسي (`BORG_PASSPHRASE_FD=0`)، ويقرأ restic ملف `--password-file` بنفسه. ويُرفض ملف عبارة مرور أو كلمة مرور أو عنوان مفتوح للمجموعة أو للجميع، أو لا يعود إلى root.
- يمرّر `env:` متغيرات دون أسرار (مثل `AWS_SHARED_CREDENTIALS_FILE` الذي يشير إلى ملف لـ root فقط)؛ وتُرفض كلمة مرور داخل عنوان مستودع (استخدم `repository_file`).
- تحت systemd، تعمل الأداة في وحدتها المحدودة الخاصة (512 ميبيبايت، ونصف نواة، وأولوية إدخال/إخراج منخفضة، ومقيَّدة بـ `timeout`): فلا يثقل مستودع كبير على الوكيل. ويحتفظ Borg بمجلد عمله في `/var/lib/hypha/borg`.
- يعيد restic المحاولة عدة دقائق مع خادم لا يمكن الوصول إليه: فيتوقف الجمع عند `timeout` ويصبح الفحص حرجًا.

| المقياس | المعنى |
|---|---|
| `borg.last_archive.age` | الثواني منذ بدء آخر أرشيف مكتمل |
| `borg.archives` و`borg.checkpoints` | الأرشيفات المكتملة، ونقاط التحقق (`.checkpoint`) |
| `borg.repository.last_modified.age` | الثواني منذ آخر كتابة في المستودع |
| `borg.repository.unique_csize` و`.unique_size` و`.total_size` | مع `stats: true`: الحجم المخزَّن (بعد إزالة التكرار والضغط)، وبعد إزالة التكرار، والإجمالي |
| `restic.last_snapshot.age` | الثواني منذ آخر لقطة |
| `restic.snapshots` و`restic.host.last_snapshot.age` (`restic_host`) | اللقطات، وعمر آخر لقطة لكل جهاز |
| `restic.last_snapshot.files` و`.bytes` و`.added` و`.duration` | آخر لقطة (restic 0.17 أو أحدث) |
| `restic.repository.size` و`.uncompressed_size` و`.compression_ratio` | مع `stats: true` |

الوسم `repository` (اسم المستودع `name`). الفحوص: `borg.can_connect` و`restic.can_connect` (المستودع مقروء، وإلا حرج: خادم لا يمكن الوصول إليه، أو عبارة مرور مرفوضة، أو ملف سيئ الحماية)، و`borg.backup` (تحذير: توقفت آخر نسخة احتياطية في منتصفها، أي نقطة تحقق أحدث من آخر أرشيف مكتمل؛ حرج: لا أرشيف) و`restic.backup` (حرج: لا لقطة).

## قوالب المراقبين

- **DNS**: Pi-hole لا يمكن الوصول إليه، وحجب Pi-hole معطل، وقوائم حجب Pi-hole قديمة، وتحذيرات Pi-hole، وAdGuard Home لا يمكن الوصول إليه، وحماية AdGuard Home معطلة، وقوائم ترشيح قديمة أو فارغة، وUnbound لا يمكن الوصول إليه، وإجابات SERVFAIL من Unbound، واستعلامات أسقطتها Unbound، وإجابات DNSSEC غير صالحة.
- **الويب**: واجهة إدارة Caddy لا يمكن الوصول إليها، وخادم علوي في Caddy متوقف، وفشل إعادة تحميل إعدادات Caddy، واستجابات 5xx من Caddy.
- **التخزين**: عنقود MinIO غير سليم، وأقراص أو عقد MinIO غير متصلة، وأقراص قيد الإصلاح (healing)، ومساحة حرة منخفضة في MinIO، وأخطاء 5xx في واجهة S3.
- **طوابير الرسائل**: Mosquitto لا يمكن الوصول إليه، ورسائل MQTT مُسقطة، وعملاء MQTT مفقودون.
- **النسخ الاحتياطي**: Proxmox Backup Server لا يمكن الوصول إليه، ومخزن بيانات غير متاح أو يكاد يمتلئ، وفشل نسخة احتياطية في PBS، وفشل مهمة في PBS، ولقطات تفشل في التحقق، ومستودع Borg أو restic غير مقروء، وآخر نسخة احتياطية في Borg مقاطَعة، ومستودع restic بلا لقطات، و**آخر نسخة احتياطية قديمة جدًا** لـ PBS (لكل مجموعة) وBorg وrestic (لكل مستودع)، بعتبات بالساعات (48 ساعة حرج، و26 ساعة تحذير افتراضيًا).

## لوحات المعلومات الجاهزة

**لوحات المعلومات › الفهرس**: Pi-hole وAdGuard Home وUnbound (عائلة **DNS**)، وCaddy (**الويب**)، وMinIO (**التخزين**)، وMosquitto (**طوابير الرسائل**)، وProxmox Backup Server وBorg وrestic (**النسخ الاحتياطي**).

## ما لم يُختبر

- عنقود MinIO متعدد العقد (اختُبر على عقدة واحدة وقرص واحد) وإصلاح الأقراص.
- Proxmox Backup Server: المزامنة بين خادمين، والأشرطة، ومخازن البيانات القابلة للإزالة وفضاءات الأسماء (تُقرأ عبر API، دون اختبار حقيقي).
- Pi-hole 6 عبر HTTPS والمصادقة الثنائية؛ وAdGuard Home خلف وكيل عكسي.
- Mosquitto عبر TLS (`mqtts://`)؛ ووسطاء MQTT الآخرون (EMQX وHiveMQ: مواضيع `$SYS` لديهم مختلفة).
- Borg 2 (التنسيق والأوامر الجديدة)؛ ومستودعات restic على S3 أو SFTP.
