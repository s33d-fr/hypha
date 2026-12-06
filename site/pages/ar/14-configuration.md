---
id: configuration
path: /ar/docs/configuration/
title: مرجع إعدادات الوكيل
nav: إعدادات الوكيل
section: تثبيت الوكيل
order: 14
updated: 2026-12-04
description: كل مفاتيح hypha.yaml وconf.d: المفتاح، والخادم، والوسوم، والسجلات، والعمليات، والشبكة، والفحوص، والتكاملات، وSNMP، والإجراءات، والتحديثات.
lead: ملف رئيسي واحد، وإضافات في conf.d، وأمر يتحقق من كل شيء قبل إعادة التشغيل.
---
## أين توجد الإعدادات

| النظام | الملف الرئيسي | الإضافات |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` في الحاوية | `/etc/hypha/conf.d/` المربوط |

قواعد القراءة:

- تُقرأ ملفات `conf.d/*.yaml` بعد الملف الرئيسي، بالترتيب الأبجدي، وتُدمج مفتاحًا بمفتاح: يُدمج الكائن، وتحل القائمة محل القائمة، ويحتفظ المفتاح المفقود بقيمته.
- تتقدم المتغيرات `HYPHA_API_KEY` و`HYPHA_URL` على الملفات.
- يوقف ملف غير قابل للقراءة أو غير صالح الوكيل: فلا توجد أبدًا إعدادات مقروءة جزئيًا. أما المفتاح المجهول فهو مجرد تحذير.

قبل كل إعادة تشغيل:

```bash
sudo hypha-agent check-config
```

يعرض الأمر الإعدادات المدمجة، والأسرار مخفية، ويسمّي الملف المصدر لكل خطأ.

## المفاتيح العامة

| المفتاح | الافتراضي | الغرض |
|---|---|---|
| `api_key` | (مطلوب) | مفتاح الاستقبال، `hph_` يليه 40 حرفًا |
| `url` | `https://hypha.s33d.fr` | خادم الاستقبال؛ وعنوانك الخاص عند الاستضافة الذاتية |
| `hostname` | اسم النظام | اسم المضيف في HYPHA |
| `language` | `fr` | لغة السجل المحلي و`hypha-agent status` والأوامر الأخرى: أحد رموز الواجهة الـ 22 (`en`، `de`، `ja`…)؛ `HYPHA_LANG` تتجاوزها. النصوص المرسلة إلى HYPHA تتبع لغة كل مستخدم |
| `tags` | `{}` | وسوم تُضاف إلى كل ما يرسله الوكيل؛ المفاتيح `a-z 0-9 _ . - /` |
| `interval` | `15s` | فاصل المقاييس والفحوص (ثانية واحدة كحد أدنى) |
| `tls_skip_verify` | `false` | لا تعطّل فحص الشهادات إلا لخادم مستضاف ذاتيًا بشهادة داخلية |
| `proxy` | (فارغ) | وكيل HTTP وسيط؛ فارغ = المتغيران `HTTPS_PROXY` و`NO_PROXY` |
| `buffer.dir`، `buffer.max_mb` | `/var/lib/hypha/buffer`، `256` | مخزن مؤقت على القرص للإرسالات الفاشلة؛ وتُسقط الأقدم عند تجاوز الحد |

## السجلات

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

يُفك ترميز سطر JSON: يصبح `message` أو `msg` الرسالة، و`level` أو `severity` الحالة، ويذهب الباقي إلى السمات. وتُقتطع الرسالة عند 32 كيبيبايت. ولتقليل الحجم من جهة الخادم، انظر أيضًا [مرشحات الاستبعاد](/ar/docs/logs/).

## العمليات والشبكة والحاويات

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## الفحوص

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

تنطلق فحوص HTTP وTCP من المضيف: فهي ترى العناوين الداخلية. وللاختبارات المجدولة مع السجل التاريخي والتأكيدات، انظر [الاختبارات الاصطناعية](/ar/docs/synthetics/).

## التكاملات

يُفعّل كل تكامل نفسه عند اكتشاف برنامجه (`enabled: auto`)، أو يُفرض (`true`) أو يُعطَّل (`false`). وتظهر حالته في **الإعدادات › الوكلاء**: سليم، أو غائب، أو معطل، أو الخطأ المصادَف. ويوصف كل منها في صفحات [التكاملات](/ar/docs/integrations/) و[قواعد البيانات](/ar/docs/databases/) و[SNMP](/ar/docs/snmp/) و[السحابات](/ar/docs/cloud/) و[المحاكاة الافتراضية](/ar/docs/virtualization/) و[Kubernetes](/ar/docs/kubernetes/) و[الذكاء الاصطناعي وGPU](/ar/docs/ai-and-gpu/) و[الجمع العام](/ar/docs/generic-collection/) (`integrations.openmetrics` و`integrations.plugins`: قائمتان، تتراكمان أيضًا عبر ملفات `conf.d`).

### عدة نُسخ (instances)

لقراءة عدة أهداف لتكامل واحد (ovhcloud وmysql وredis وmemcached وrabbitmq وmongodb وopensearch وkubernetes وlibvirt وproxmox وaws وscaleway وazure وgcp وollama وphpfpm وvarnish وsquid وlighttpd وsupervisord وpgbouncer وproxysql وclickhouse وcouchdb وcouchbase وzookeeper وceph وopenldap وpowerdns وpowerdns_recursor وkeycloak وnexus وharbor وfluentd وwazuh وsuricata)، أعطِ قائمة `instances`. لكل إدخال `name` (أحرف صغيرة وأرقام و`-` و`_`)، وينطلق من القيم الافتراضية للتكامل، ويتراكم عبر ملفات `conf.d`. وتحمل بياناته الوسم `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## مقاييس التطبيقات وتتبعاتها

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

يُصدر الاستماع خارج الواجهة المحلية (loopback) تحذيرًا: فهو يفتح المنفذ على الشبكة.

يوصف استقبال syslog (`syslog:`، معطل افتراضيًا) في [الجمع العام](/ar/docs/generic-collection/).

## قناة التحكم والتحديثات والإجراءات

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

الإجراءات معطلة افتراضيًا. ولا تُمَس خدمة الوكيل نفسه أبدًا، أيًا كانت القائمة. ويجب أن يكون للنص البرمجي المسمّى مسار مطلق، وأن يعود إلى root، وألا تكون الكتابة عليه مسموحة للمجموعة ولا للآخرين؛ وينفَّذ دون معاملات ومخرجاته محدودة بـ 64 KiB. انظر [الشرح والإصلاح](/ar/docs/explain-and-repair/) و[الأسطول والتحديثات](/ar/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

الإصدارات والملفات التعريفية وإعدادات SNMPv3 في صفحة [SNMP](/ar/docs/snmp/). وتبقى أسرار SNMP في إعدادات الوكيل: فلا تذهب أبدًا إلى الخادم.
