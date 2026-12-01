---
id: applications
path: /ar/docs/applications-and-services/
title: "التطبيقات والخدمات: PHP-FPM وVarnish وSquid وGunicorn وPowerDNS وOpenLDAP وKeycloak وNexus وHarbor وCeph…"
nav: التطبيقات والخدمات
section: التكاملات
order: 27
updated: 2026-11-20
description: مجسّات مخصصة في وكيل HYPHA لـ PHP-FPM وGunicorn وVarnish وSquid وLighttpd وSupervisor وFluentd وPowerDNS (الخادم الموثوق وRecursor) وOpenLDAP وKeycloak وSonatype Nexus وHarbor وZooKeeper وCeph: الإعدادات والصلاحيات والمقاييس والفحوص.
lead: يُقرأ كل برنامج عبر واجهته الأصلية (صفحة حالة، أو مقبس إدارة، أو أمر إحصاءات، أو REST API)، للقراءة فقط.
---
## المبدأ

تتبع هذه المجسّات قواعد التكاملات الأخرى ([النظام والويب والبريد](/ar/docs/integrations/)): في الوضع `auto`، يُفعّل المجسّ نفسه إذا استجاب برنامجه على عنوانه المعتاد؛ أما التي تحتاج إلى حساب أو مفتاح أو عنوان بلا قيمة افتراضية فلا تبدأ إلا بعد أن تُعطاه. وبعد أن يُرى البرنامج، يصبح فحص `<name>.can_connect` الخاص به حرجًا إذا توقف عن الاستجابة. وتتحول العدّادات التراكمية إلى فروق لكل فاصل. وتُصرَّح بعدة أهداف لمجسّ واحد بـ `instances` ([الإعدادات](/ar/docs/configuration/)).

لكل مجسّ [قوالب مراقبيه](/ar/docs/monitors/) ولوحة معلوماته الجاهزة (**لوحات المعلومات › الفهرس**).

## PHP-FPM

يتحدث الوكيل FastCGI مباشرة مع مقبس المجمّع ويقرأ صفحة حالته: فلا توجد صفحة تُفتح في خادم الويب. دون إعدادات، يُقرأ كل مقبس `/run/php/php*-fpm.sock` أو `/run/php-fpm/*.sock`، مجمّع واحد لكل مقبس. في إعدادات كل مجمّع:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

المقاييس (الوسم `pool`): العمليات النشطة والخاملة والإجمالية، ونسبة الانشغال (`php_fpm.processes.usage`)، وطابور الاستماع (`php_fpm.listen_queue.size`)، والطلبات المقبولة والبطيئة، وبلوغ حد `pm.max_children` (`php_fpm.processes.max_reached`). الفحصان `php_fpm.can_connect` و`php_fpm.can_ping`. ويبقى مجمّع وُجد دون صفحة حالة "غير نشط" (يقول `hypha-agent status` ذلك)، دون تنبيه.

## Gunicorn

يتعرف الوكيل على مديري Gunicorn (master) في `/proc` (العنوان `gunicorn: master [name]` عند تثبيت setproctitle، وإلا `--name` أو وحدة WSGI في سطر الأوامر) ويحسب عمالهم (workers)، المشغولين أو الخاملين (`gunicorn.worker_processes`، والوسمان `app` و`state`). فحص `gunicorn.is_running`: حرج إذا لم يبقَ لتطبيق سبق رؤيته (أو مدرج في `apps`) مدير أو عامل.

تأتي الطلبات من StatsD الأصلي في Gunicorn، الذي يستقبله الوكيل:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

مقاييس StatsD في Gunicorn: `gunicorn.requests` و`gunicorn.request.duration` و`gunicorn.request.status.<code>` و`gunicorn.workers` و`gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (صيغ Varnish 6.5 وما بعده، والأقدم)، وسلامة الخوادم الخلفية عبر `varnishadm backend.list -j`. لـ Varnish في حاوية أو نسخة مسمّاة:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

المقاييس: طلبات العملاء، وإصابات الذاكرة المؤقتة، والتمريرات (passes) والإخفاقات، ومعدل الإصابة (`varnish.cache_hit_rate`)، والكائنات، وانتهاءات الصلاحية والطرد (`varnish.n_lru_nuked`)، والجلسات المُسقطة، وخيوط العمل، والاتصالات، والطلبات والإخفاقات لكل خادم خلفي، والتخزين المستخدم والحر. فحص `varnish.backend_healthy` واحد لكل خادم خلفي (حرج عندما يفشل في مجسّاته). ودون الوصول إلى سر `varnishadm`، لا تُقرأ سلامة الخوادم الخلفية ويستمر الباقي.

## Squid

صفحات مدير الذاكرة المؤقتة التي يقدّمها Squid على منفذه الخاص (`http://127.0.0.1:3128/squid-internal-mgr/counters` و`info`)؛ وتكفي الإعدادات الافتراضية (`http_access allow localhost manager`) من الجهاز نفسه. ويُعطى `cachemgr_passwd` على شكل `password`.

المقاييس: طلبات العملاء، والإصابات، والأخطاء، والكيبيبايت المتبادلة مع العملاء والخوادم، ومعدل الإصابة (`squid.cachemgr.client_http.hit_rate`)، والطلبات المجهَضة، والعملاء، وواصفات الملفات المستخدمة والقصوى، والتخزين.

## Lighttpd

صفحة `mod_status` (`status.status-url = "/server-status"`)، تُقرأ بصيغة `?auto`. ولأن المنفذ 80 في المضيف يعود عادة إلى Apache أو nginx، يُعطى العنوان:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

المقاييس: الطلبات والبايتات (الإجماليات، وفي الثانية)، والاتصالات النشطة والخاملة، ومدة التشغيل.

## Supervisor

واجهة XML-RPC في Supervisor، عبر مقبس Unix في `[unix_http_server]` (يُعثر عليه تلقائيًا في `/run/supervisor.sock` و`/var/run/supervisor.sock`…) أو `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2` و`username` و`password`). والمقبس تحت `/tmp` غير مرئي للوكيل (`PrivateTmp` في وحدة systemd الخاصة به): ضعه تحت `/run`.

فحص `supervisord.process.status` واحد لكل برنامج: RUNNING سليم، وSTARTING مجهول، وSTOPPED تحذير، وFATAL وEXITED وBACKOFF حرجة، مع السبب الذي يعطيه Supervisor. المقاييس: البرامج حسب الحالة، ومدة تشغيل كل منها.

## Fluentd

إضافة `monitor_agent` في Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

لكل إضافة (الوسوم `plugin_id` و`type` و`plugin_category`): القطع والبايتات في الطابور، والمساحة الحرة في المخزن المؤقت (`fluentd.buffer_available_buffer_space_ratios`)، وإعادات المحاولة، والسجلات المُصدَرة والمكتوبة، والتراجعات، وعمليات التفريغ البطيئة. سمِّ كل إضافة (`@id`): فبدونه يتغير معرّفها عند كل إعادة تشغيل لـ Fluentd.

## PowerDNS

واجهة API في خادم الويب المدمج، مع مفتاح API (`webserver=yes` و`api=yes` و`api-key=…`). مجسّان: `powerdns` (الخادم الموثوق، المنفذ 8081) و`powerdns_recursor` (المنفذ 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

الخادم الموثوق: استعلامات UDP وTCP، والإجابات، وزمن الاستجابة، وذاكرتا الحزم والاستعلامات المؤقتتان (معدل الإصابة)، وSERVFAIL، والمهل، والحزم التالفة، والطابور، والتوقيعات. Recursor: الأسئلة، والاستعلامات الصادرة، والإجابات حسب دلو زمن الاستجابة، والذاكرات المؤقتة ومعدل الإصابة، وSERVFAIL، وNXDOMAIN، والمهل، والاستعلامات المتزامنة، وزمن الاستجابة. الفحصان `powerdns.authoritative.security_status` و`powerdns.recursor.security_status`: تحذير عندما توصي PowerDNS بالترقية، وحرج عندما يكون الإصدار ضعيفًا.

## OpenLDAP

قاعدة `cn=Monitor` في slapd: الاتصالات، والعمليات المبدوءة والمكتملة لكل نوع، والبايتات والإدخالات المرسلة، والخيوط (`openldap.threads`، والوسم `status`)، وطالبو القراءة والكتابة المنتظرون، ومدة التشغيل. يجب التصريح بقاعدة `monitor` في slapd مع وصول للقراءة لحساب الوكيل:

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

السلامة على منفذ الإدارة (`KC_HEALTH_ENABLED=true` و`/health/ready`، بما فيها قاعدة البيانات) والجلسات عبر واجهة API الإدارية. وللجلسات، عميل سري (confidential) في نطاق `master` مع "Service accounts roles"، يملك حساب خدمته `view-realm` و`view-users` للعميل `<realm>-realm` في كل نطاق مقروء:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

المقاييس: `keycloak.health.ready`، والجلسات النشطة وغير المتصلة (offline) لكل نطاق ولكل عميل، والمستخدمون لكل نطاق. الفحصان `keycloak.can_connect` (DOWN: حرج، مع الفحوص الفاشلة) و`keycloak.admin_api`. ولا تُنشر مقاييس JVM وHTTP الخاصة بـ Keycloak إلا بتنسيق Prometheus (`/metrics`): اقرأها بـ [قارئ OpenMetrics](/ar/docs/generic-collection/).

## Sonatype Nexus

واجهة REST: التوافر (`/service/rest/v1/status`) وإمكانية الكتابة (`nexus.writable`، حرج عندما يكون للقراءة فقط) دون حساب؛ ومع حساب يملك دوره `nx-metrics-all` و`nx-blobstores-read`: فحوص سلامة النظام (`nexus.health`، تحذير مع أسماء الفحوص الفاشلة)، وكومة JVM، والخيوط، وطلبات HTTP والاستجابات لكل فئة، وزمن الاستجابة، وحجم مخازن blob ومساحتها الحرة.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: سلامة كل مكوّن (`harbor.component`، دون حاجة إلى حساب) والكل (`harbor.status`)، والإصدار وعلم القراءة فقط؛ ومع حساب مسؤول: المشاريع، والمستودعات، والتخزين المستهلك، وقرص السجل registry (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

أوامر الأحرف الأربعة `mntr` و`ruok` على `127.0.0.1:2181`. ومنذ ZooKeeper 3.5 يجب إدراجها في `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` في صورة Docker الرسمية). المقاييس: أزمنة الاستجابة، والطلبات المعلقة، والاتصالات، وznodes، والمراقبات (watches)، والمؤقتة (ephemerals)، وحجم البيانات، وواصفات الملفات، والتابعون والتابعون المتزامنون (على القائد)، والحزم، والدور (`zookeeper.server_state`). الفحصان `zookeeper.can_connect` و`zookeeper.ruok`.

## Ceph

`ceph status` و`ceph df` بتنسيق JSON، على عقدة من العنقود مع أداة `ceph` وحلقة مفاتيح مقروءة؛ وفي الوضع التلقائي، فقط عند وجود `/etc/ceph/ceph.conf`. ويكفي عميل للقراءة فقط (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

المقاييس (الوسم `ceph_fsid`): المراقِبات (monitors) والنصاب، وOSDs العاملة والمشمولة، ومجموعات التوزيع (placement groups) حسب الحالة ونسبة active+clean، والسعة والاستخدام، والإنتاجية والعمليات، واستخدام كل مجمّع (pool) ومساحته المتاحة. فحص `ceph.overall_status`: HEALTH_WARN تحذير، وHEALTH_ERR حرج، مع فحوص السلامة غير المكتومة. ويكفي وكيل واحد لكل عنقود.
