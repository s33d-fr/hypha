---
id: generic-collection
path: /ar/docs/generic-collection/
title: الجمع العام: OpenMetrics والإضافات وsyslog
nav: OpenMetrics والإضافات وsyslog
section: التكاملات
order: 25
updated: 2026-11-23
description: قارئ OpenMetrics في وكيل HYPHA وملفاته التعريفية، والإضافات (نصوص الفحص وبرامجه) التي ينفذها الوكيل، واستقبال syslog من أجهزة الشبكة.
lead: ثلاثة محركات لمراقبة ما لا تكامل مخصص له: أي برنامج ينشر مقاييسه بتنسيق OpenMetrics، ونصوص الفحص والبرامج الخاصة بك، والسجلات المرسلة عبر syslog.
---
## قارئ OpenMetrics

يقرأ الوكيل صفحات `/metrics` بتنسيق عرض Prometheus (نص 0.0.4) أو OpenMetrics 1.0 (نص). إدخال واحد لكل هدف، تحت `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

تتراكم القوائم من عدة ملفات `conf.d`: ملف واحد لكل تطبيق. وتوضع الترويسات الأخرى في `headers`؛ ويعطي `username` و`password` مصادقة أساسية. ولا يعرض `hypha-agent check-config` أبدًا قيم الترويسات وكلمات المرور.

### كيف تُترجم المقاييس

| نوع Prometheus | ما تستقبله HYPHA |
|---|---|
| gauge، unknown | القيمة كما هي |
| counter | معدل في الثانية (`byte_per_second` لـ `_bytes`)، ولا شيء عند أول قراءة أو بعد إعادة الضبط |
| histogram | `<name>.count` و`<name>.sum` (معدلات)، و`<name>.avg`، والمئينات `<name>.p50` و`.p95` و`.p99` تُقدَّر مثل `histogram_quantile`؛ والدلاء مع `histogram_buckets: true` |
| summary | `<name>.count` و`<name>.sum` و`<name>.avg` وكل كمّي منشور (`0.5` → `p50`، `0.999` → `p99_9`) |

اسم HYPHA: `<namespace>.<name>` (يفقد counter لاحقته `_total`)، أو `<namespace>.<rename>`. وتُسقَط تسميات Prometheus خارج `labels`، و**تُجمع** السلاسل التي لا تختلف إلا بها (مثلًا `node_cpu_seconds_total` دون التسمية `cpu` يعطي زمن كل الأنوية). وتحمل كل سلسلة `instance_name` و`endpoint`.

### حارس عدد السلاسل (Cardinality)

بعد تجاوز `max_series` سلسلة لهدف (2000 افتراضيًا)، يحتفظ الوكيل بالأولى بالترتيب الأبجدي ويُسقط الباقي، ويذكر ذلك في حالة الوكيل وسجله، وينشر `openmetrics.series.dropped`. ويحذّر قالب المراقب "بلوغ حد سلاسل OpenMetrics" إذا طال ذلك.

### الملفات التعريفية المدمجة

يأتي الملف التعريفي بالمنفذ والمسار والمقاييس المختارة وأسمائها والتسميات المفيدة. وما يضيفه الإدخال (`metrics` و`rename` و`labels` و`tags`) يُكمل الملف التعريفي.

| الملف التعريفي | المنفذ | المقاييس (فضاء الأسماء) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1` و`node.cpu.seconds` حسب الوضع، و`node.memory.*`، و`node.filesystem.*` حسب نقطة التركيب، و`node.network.*` و`node.disk.*` حسب الجهاز، و`node.procs.*` و`node.filefd.*` و`node.hwmon.temperature` و`node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series` و`.tsdb.samples_appended` و`.http.requests` حسب الرمز، و`.http.request_duration.p95` و`.target.interval_length.p99` و`.rule.evaluation_failures` و`.notifications.dropped` و`.config.last_reload_successful` و`.process.resident_memory` |

تسعة وعشرون ملفًا تعريفيًا إضافيًا (Consul وVault وetcd وTraefik وKafka عبر مُصدِّر JMX وGitLab وArgo CD…) موصوفة في [البرامج التي تعرض Prometheus](/ar/docs/prometheus-software/).

### فحص الوكيل ومقاييسه

- `openmetrics.can_connect`: حرج عندما لا يستجيب الهدف، أو يستجيب بخطأ، أو يعيد عرضًا غير مقروء (لا يُقرأ تنسيق protobuf).
- `openmetrics.series` و`openmetrics.series.dropped` و`openmetrics.scrape.duration` لكل هدف.

## الإضافات (Plugins)

الإضافة برنامج أو نص فحص: يعيد رمز خروج (0 سليم، 1 تحذير، 2 حرج، 3 مجهول)، وسطر نص، وبعد `|`، بيانات الأداء. ينفّذه الوكيل على فاصل منتظم ويحوّله إلى فحص ومقاييس:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- رمز الخروج 0 أو 1 أو 2 أو 3: يصبح فحص `plugin.check` سليمًا أو تحذيرًا أو حرجًا أو مجهولًا، موسومًا بـ `plugin` (اسم الإدخال)، مع نص الإضافة. وأي رمز آخر يُحتسب مجهولًا، وانتهاء المهلة حرجًا.
- بيانات الأداء (`'label'=value[unit];warn;crit;min;max`): المقياس `plugin.perfdata` موسومًا بـ `perf_label`، بالإضافة إلى `plugin.perfdata.warn` و`.crit` و`.min` و`.max` عندما تعطيها الإضافة. الوحدات المحوَّلة: `s` و`ms` و`us` و`%` و`B` و`KB` و`MB` و`GB` و`TB` و`c`. ويعطّلها `perfdata: false`.
- `plugin.duration`: مدة كل تشغيل.

الإضافات المكتوبة أصلًا لأدوات مراقبة أخرى تتبع هذه الاصطلاحات وتعمل دون تعديل. الحزم المعتادة: `monitoring-plugins` (Debian وUbuntu)، و`nagios-plugins-all` (EPEL)، ومستودع `centreon-plugins` المفتوح (Perl، مع `libjson-xs-perl`).

### الأمان

- تأتي الأوامر **حصرًا** من ملفات إعدادات المضيف. ولا يمكن لخادم HYPHA إرسالها ولا تغييرها.
- على Linux، يرفض الوكيل تنفيذ أي شيء إذا كان ملف يصرّح بإضافات، أو الملف التنفيذي نفسه، لا يعود إلى root أو يبقى قابلًا للكتابة من مجموعته أو من الجميع (ويقول فحص مجهول ذلك).
- تنفيذ مباشر، دون صدفة (shell): تبقى `$` و`*` و`|` و`;` أحرفًا عادية. ويُبحث عن اسم إضافة مجرد في `/usr/lib/hypha/plugins`، ثم في المجلدات التي تثبّت فيها الحزم المذكورة أعلاه (`/usr/lib/nagios/plugins` و`/usr/lib64/nagios/plugins` و`/usr/lib/monitoring-plugins` و`/usr/local/nagios/libexec` و`/usr/lib/centreon/plugins`)، ولا يُبحث أبدًا في `PATH`.
- بيئة مخفَّضة (`PATH` النظام، و`LANG=C`)، دون متغيرات الوكيل؛ والمخرجات محدودة بـ 64 KiB؛ وعند انتهاء المهلة، تُوقف الإضافة وفروعها؛ وأربع إضافات على الأكثر في الوقت نفسه.
- على Windows: المسار المطلق مطلوب؛ احمِ مجلد إعدادات الوكيل بصلاحياته (المسؤولون فقط).

كانت الوكلاء السابقة للإصدار 0.14.0 تقرأ هذه الإدخالات تحت المفتاح `integrations.nagios`؛ ولا يزال الوكيل يقرؤه ويخزّن الخادم نتائجها تحت الأسماء المذكورة أعلاه.

## استقبال syslog

يمكن للوكيل استقبال السجلات من أجهزتك (جدران الحماية، والمبدلات، والموجّهات، وأجهزة NAS، والطابعات) وخوادمك. **معطل افتراضيًا.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- التنسيقات: RFC 3164 (BSD) وRFC 5424، والطوابع الزمنية ISO 8601 لـ rsyslog؛ وعبر TCP، إطارات مسبوقة بالطول (octet counting، RFC 6587) أو منتهية بسطر جديد. والسطر الذي لا يطابق أي تنسيق يحتفظ بكل نصه.
- لا يفتح الوكيل أي جدار حماية: اسمح بالمنفذ بنفسك، ولأجهزتك فقط. المنفذ 80 مرفوض.
- يصبح كل سطر سجلًا في HYPHA: المصدر `syslog`، والخدمة = اسم التطبيق (وإلا `syslog`)، والحالة من الخطورة (0 `emergency` … 7 `debug`)، والوسم `syslog_host` = اسم المضيف في الترويسة، وإلا عنوان المرسل. السمات: `syslog.facility` و`syslog.severity` و`syslog.hostname` و`syslog.appname` و`syslog.procid` و`syslog.msgid` و`syslog.timestamp` و`syslog.structured_data` و`network.client.ip`. والوقت المحتفَظ به هو وقت الاستلام (فساعة الجهاز قد تكون خاطئة).
- نماذج التحليل: يحدد `parsers`، حسب العنوان أو الشبكة أو اسم المضيف، النموذج الذي يطبّقه الخادم عند الوصول (السمة `syslog.parser`). المشحون: `kv`، الذي يقسّم أزواج `key=value` (يصبح `action=deny srcip=203.0.113.9` على شكل `@action` و`@srcip`). وتُطبَّق المحلّلات المعتادة (sshd وsudo ووصول HTTP) أيضًا.
- المقاييس: `syslog.messages` حسب `syslog_host` (0 لمرسل شوهد خلال آخر 24 ساعة ثم صمت)، و`syslog.dropped` حسب السبب، و`syslog.connections`؛ والفحص `syslog.can_receive`.

تُبحث السجلات المستلمة كغيرها: `source:syslog @syslog.hostname:fw01`، `source:syslog status:error`.

نماذج جدران الحماية والموجّهات (Fortinet وStormshield وpfSense وOPNsense وPalo Alto وCisco ASA وSonicWall وWatchGuard وCheck Point وMikroTik وUbiquiti): انظر [أجهزة الشبكة والأمان (syslog)](/ar/docs/syslog-devices/).

## قوالب المراقبين ولوحات المعلومات

عائلة **Collecte générique** (الجمع العام) في فهرس المراقبين: هدف OpenMetrics لا يمكن الوصول إليه، وبلوغ حد السلاسل، وتنبيه من إضافة، وفشل استقبال syslog، وجهاز syslog صامت، وأسطر syslog مُسقطة، وأخطاء جسيمة مستلمة عبر syslog.

يقدّم [فهرس لوحات المعلومات](/ar/docs/metrics/) "Cibles OpenMetrics" و"node_exporter (système Linux)" و"Serveur Prometheus" و"Greffons" و"Journaux reçus par syslog".
