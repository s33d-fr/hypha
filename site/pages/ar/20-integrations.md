---
id: integrations
path: /ar/docs/integrations/
title: تكاملات النظام والويب والبريد
nav: النظام والويب والبريد
section: التكاملات
order: 20
updated: 2026-12-02
description: "تكاملات وكيل HYPHA: nginx وApache وHAProxy وIIS وBIND وPostfix وDovecot وrspamd وExchange وOpenVPN وfail2ban وSSH وWazuh وSuricata، والشهادات، وSMART، والحساسات، والساعة، والتحديثات، ومؤقتات systemd، وVirtualBox، وBtrfs، وNFS."
lead: يتعرف الوكيل على البرامج المثبتة ويجمع مقاييسها، بأسماء متوافقة مع Datadog. ومعظم التكاملات تُفعّل نفسها.
---
## كيف يعمل

- `enabled: auto`: يُفعَّل التكامل بعد أول قراءة ناجحة. وإذا كان البرنامج غائبًا: الحالة "غائب"، ولا فحص، ومحاولة جديدة كل 10 دقائق.
- يفرض `enabled: true` التكامل، ويعطّله `enabled: false`.
- ينشر كل تكامل فحص `<name>.can_connect` ولا يعطّل الوكيل أبدًا إذا غابت الأداة.
- وتظهر حالة كل منها في **الإعدادات › الوكلاء**.

تُضبط الإعدادات تحت `integrations.<name>` في [الإعدادات](/ar/docs/configuration/). ولقواعد البيانات صفحتها الخاصة: [قواعد البيانات](/ar/docs/databases/).

## خوادم الويب وموازنات الحمل

| التكامل | المصدر | أهم المقاييس | التفعيل |
|---|---|---|---|
| `nginx` | صفحة `stub_status` | `nginx.requests` و`nginx.connections.active` و`.reading` و`.writing` و`.waiting` | `enabled: true` و`url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits` و`.request_per_s` و`.bytes_per_s` و`apache.performance.busy_workers` و`.idle_workers` و`apache.conns_total` | تلقائي |
| `haproxy` | مقبس الإدارة (`show stat`) أو صفحة CSV | `haproxy.frontend.*` و`haproxy.backend.*` و`haproxy.server.*` و`haproxy.backend_up` و`haproxy.server.up` | تلقائي |
| `iis` (Windows) | عدّادات الأداء | `iis.requests_per_s` و`iis.current_connections` | تلقائي |

بالنسبة إلى nginx، افتح صفحة الحالة على الواجهة المحلية (loopback) فقط:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

تُحلَّل سجلات الوصول لـ nginx وApache وHAProxy عند الوصول: الطريقة، والمسار، ورمز HTTP، والمدة، وعنوان العميل. انظر [السجلات](/ar/docs/logs/).

لـ PHP-FPM وVarnish وSquid وLighttpd وGunicorn وSupervisor، وكذلك PowerDNS وOpenLDAP وKeycloak وNexus وHarbor وZooKeeper وCeph، مجسّاتها المخصصة: انظر [التطبيقات والخدمات](/ar/docs/applications-and-services/).

Jenkins وGitHub (وGitHub Enterprise Cloud) ومستودع Zot وOdoo: انظر [CI والمنصات وتطبيقات الأعمال](/ar/docs/ci-forges-and-business-apps/).

## DNS

يقرأ `bind` قناة الإحصاءات بتنسيق JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`)، وإلا `rndc status`. المقاييس: `bind.queries` حسب النوع، و`bind.responses.nxdomain`، و`bind.responses.servfail`، و`bind.zone.serial` لكل منطقة، و`bind.recursive_clients`.

لـ Pi-hole وAdGuard Home وUnbound، وكذلك Caddy وMinIO وMosquitto وProxmox Backup Server وBorg وrestic، صفحتها الخاصة: [الشبكة والتخزين والنسخ الاحتياطي](/ar/docs/network-storage-backups/).

لـ Freebox وLivebox (قراءة الموجّه للقراءة فقط) ولحماية المضيف (المنافذ المستمعة، إخفاقات المصادقة، استطلاع الويب) صفحتها الخاصة: [الموجّهات والحماية](/ar/docs/boxes-and-defense/).

## البريد

| التكامل | المصدر | المقاييس والفحوص |
|---|---|---|
| `postfix` | `postqueue -j` وسجلات التسليم | `postfix.queue.size` لكل طابور (نشط، ومؤجل، ومحتجز، ووارد)، و`postfix.delivery.sent` و`.deferred` و`.bounced` |
| `dovecot` | `doveadm stats dump` و`doveadm who` | `dovecot.auth.success` و`.failures` و`dovecot.connections` |
| `rspamd` | صفحة `/stat` المحلية | `rspamd.messages.scanned` و`.learned` و`.spam` و`.ham` و`rspamd.actions` لكل إجراء، و`rspamd.connections` |
| `exchange` (Windows) | عدّادات الأداء | `exchange.queue.<state>` لكل مستودع نقل، و`exchange.database.mounted` (وفحص)، و`exchange.imap.connections`؛ وفحوص للرسائل السامة والمعلقة |

للتحقق من البريد من البداية إلى النهاية (ترحيب SMTP، وIMAP، والإرسال ثم الجلب، وSPF وDKIM وDMARC، وقوائم الحظر)، انظر [اختبارات البريد الاصطناعية](/ar/docs/synthetics/).

## الأمان والوصول

- `openvpn`: ملفات الحالة (الخادم: العملاء المتصلون؛ العميل: إنتاجية النفق): `openvpn.clients.connected` و`openvpn.client.bytes_in` و`.bytes_out`. ويجعل ملف متجمد لمدة 10 دقائق `openvpn.can_connect` حرجًا.
- `fail2ban`: `fail2ban-client status`، يُقرأ كل 5 دقائق: `fail2ban.banned` و`fail2ban.failed` لكل سجن (jail).
- سجلات المصادقة: تُحلَّل أسطر `sshd` و`sudo` و`su` و`fail2ban` عند الوصول (`evt.name` و`evt.outcome` و`usr.name` و`network.client.ip`). ويعتمد عليها قالب "هجوم القوة الغاشمة على SSH".
- `ssh`: توافر خوادم SSH وترحيبها، دون مصادقة (يقرأ الوكيل الترحيب ويرسل ترحيبه ويغلق؛ ويسجّل الخادم اتصالًا أُغلق قبل المصادقة). فحص `ssh.can_connect` واحد لكل هدف: حرج إذا لم يستجب المنفذ أو لم يتحدث SSH، وتحذير إذا لم يطابق الترحيب `expect_banner` أو أعلن البروتوكول 1؛ والمقياس `ssh.response_time`. غير نشط ما لم تُعطَ أهداف:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: واجهة REST لمدير Wazuh (المنفذ 55000)، بحساب API يملك الدور `readonly` (`url` و`username` و`password`، و`insecure: true` لشهادته الموقّعة ذاتيًا). عمليات المدير الخلفية (`wazuh.manager.daemons`: حرج إذا توقفت analysisd أو remoted أو wazuh-db أو modulesd…)، والوكلاء حسب حالة الاتصال (`wazuh.agents`، والوسم `status`)، والأحداث المستلمة والمعالَجة والمُسقطة، والتنبيهات المكتوبة، واستخدام طابور analysisd وremoted، وجلسات remoted وبايتاتها.
- `suricata`: ملف `eve.json` (الافتراضي `/var/log/suricata/eve.json`)، يُتابَع أثناء نموه: آخر سجل `stats` (الحزم الملتقطة والمُسقطة، ونسبة الإسقاط `suricata.capture.drop_rate`، وفك الترميز، والتدفقات، وTCP، والكشف، والتدفقات حسب بروتوكول التطبيق، والذاكرة) والتنبيهات المحسوبة حسب الخطورة والإجراء (`suricata.alerts`). فحص `suricata.can_read`: حرج إذا كان آخر سجل `stats` أقدم من `stale_after` (5 دقائق؛ Suricata متوقف، أو `stats` غائب عن أنواع `eve-log`). وفي أول دورة، لا تُقرأ إلا آخر 4 ميبيبايت من الملف.

## الشهادات

يراقب `x509` الشهادات المثبتة على المضيف: `tls.cert.days_left` وفحص `tls.cert.expiry` (تحذير تحت 21 يومًا، وحرج تحت 7 أيام)، يُقرأ كل ساعة.

- المسارات المقروءة افتراضيًا: `/etc/letsencrypt/live/*/cert.pem` و`/etc/ssl/*/fullchain.pem`.
- الاكتشاف (`discover`، مفعّل افتراضيًا): الشهادات التي تصرّح بها Apache وnginx وPostfix وDovecot وHAProxy.
- Windows: مخزن الحاسوب (`stores: [My]`)، دون الشهادات التي حلت محلها شهادة أحدث أو التي انتهت منذ أكثر من 30 يومًا.

تجمع صفحة **الشهادات** في الواجهة كل شهادة جمعتها الوكلاء والاختبارات الاصطناعية، مرتبة حسب الانتهاء.

## العتاد والنظام

| التكامل | المصدر | المقاييس والفحوص |
|---|---|---|
| `smart` | `smartctl`، كل 30 دقيقة، دون إيقاظ قرص نائم | `smart.health` و`.temperature` و`.reallocated_sectors` و`.power_on_hours` و`.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature` و`system.fan.rpm` |
| `ntp` | `chronyc` أو `timedatectl` أو `ntpq`؛ و`w32tm` على Windows | `ntp.offset`، وفحص `ntp.in_sync` |
| `updates` | ذاكرة مدير الحزم المؤقتة (دون `apt update`)، تُقرأ كل ساعة | `system.updates.pending` و`.security` و`system.reboot_required`؛ Windows: فحص `windows.updates.pending` |
| `systemd_timers` | `systemctl` | فحص `systemd.timer`: حرج إذا فشل آخر تشغيل، وتحذير إذا لم يعمل مؤقت نشط لفترتين |
| `virtualbox` | ملف `VirtualBox.xml` للحسابات والعمليات | `virtualbox.vms.running` و`.total`، وفحص `virtualbox.vm.running` للأجهزة الافتراضية ذات البدء التلقائي |
| `btrfs` | `/sys/fs/btrfs` (عدّادات الأخطاء: النواة 5.14 وما بعدها، وإلا `btrfs device stats`) | لكل نظام ملفات مركّب: `btrfs.allocated` و`.used` و`.usage` لكل نوع (`usage_type`) وملف تعريفي (`replication_type`)، و`btrfs.unallocated` و`.unallocated.pct`، و`btrfs.device.errors`؛ وفحص `btrfs.health`: حرج إذا فُقد جهاز، وتحذير إذا لم تكن عدّادات الأخطاء صفرًا |
| `nfs` | العميل: `/proc/1/mountstats`؛ الخادم: `/proc/net/rpc/nfsd` | العميل، لكل تركيب: العمليات، والبايتات المقروءة والمكتوبة، ومتوسط أزمنة الذهاب والإياب والتنفيذ، وإعادات الإرسال، والمهل، والاستخدام؛ وفحص `nfs.mount` (حرج إذا لم يستجب `statfs` خلال `timeout`، 5 ثوان: تركيب معلّق). الخادم: خيوط nfsd، واستدعاءات RPC والاستدعاءات السيئة، والبايتات، والعمليات حسب الإصدار، والتصديرات؛ وفحص `nfs.server` |

يحتفظ خادم NFS في حاوية بإحصاءاته في فضاء الشبكة الخاص به: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. ويقيّد `nfs.mounts` التركيبات المتابَعة (أنماط).

## العمليات والمنافذ والصفحات

دون أي تكامل محدد، يمكن للوكيل أيضًا التحقق من:

- وجود عملية (`checks.processes`): فحص `process.up` ومقياس `process.count`؛
- صفحة HTTP (`checks.http`) أو منفذ TCP (`checks.tcp`)، من شبكة المضيف.

## مقاييسك الخاصة

يستمع الوكيل إلى StatsD بتنسيق DogStatsD على `127.0.0.1:8125/udp`، ويجمّع على مدى 15 ثانية ويرسل كل شيء كمقاييس عادية:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

لتطبيق ينشر بالفعل مقاييس OpenMetrics، أو نصوص فحص أو برامج (إضافات plugins)، أو سجلات مرسلة عبر syslog، انظر [الجمع العام](/ar/docs/generic-collection/).

تتحول العدّادات (`c`) إلى مجاميع، والمقاييس اللحظية (`g`) إلى قيم، والمؤقتات (`ms` و`h`) إلى توزيعات (`.avg` و`.max` و`.p50` و`.p95` و`.p99` و`.count`). ولمقاييس OpenTelemetry، انظر [التتبعات](/ar/docs/traces/).
