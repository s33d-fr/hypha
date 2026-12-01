---
id: ci-forges
path: /ar/docs/ci-forges-and-business-apps/
title: "CI والمنصات والسجلات (registries) وتطبيقات الأعمال: Jenkins وGitHub وZot وOdoo"
nav: CI والمنصات وتطبيقات الأعمال
section: التكاملات
order: 29
updated: 2026-11-21
description: تكاملات وكيل HYPHA مع Jenkins (واجهة JSON API)، وGitHub وGitHub Enterprise Cloud (موصّل للقراءة فقط)، وسجل Zot لـ OCI (امتداد المقاييس)، وOdoo (السلامة، والإصدار، والعمال): الإعدادات والصلاحيات والمقاييس والفحوص وقوالب المراقبين.
lead: عمليات البناء الفاشلة، والطوابير المتنامية، وسير العمل الأحمر، والسجل وبرنامج ERP، يقرؤها الوكيل للقراءة فقط.
---
## المبدأ

تتبع هذه التكاملات قواعد غيرها ([التطبيقات والخدمات](/ar/docs/applications-and-services/)): في الوضع `auto`، يُفعّل المجسّ نفسه إذا استجاب برنامجه على عنوانه المعتاد؛ وعنوان أو حساب مضبوط في الإعدادات يعبّر عن النية، وتُبلَّغ الإخفاقات منذ أول تشغيل. وبعد أن يُرى البرنامج، يصبح فحص `<name>.can_connect` الخاص به حرجًا إذا توقف عن الاستجابة. وتُصرَّح بعدة أهداف بـ `instances` ([الإعدادات](/ar/docs/configuration/)). لا يُكتب شيء أبدًا: لا عملية بناء تُبدأ، ولا سير عمل يُعاد تشغيله، ولا صورة تُدفع، ولا قاعدة بيانات Odoo تُفتح.

لكل تكامل [قوالب مراقبيه](/ar/docs/monitors/) (العائلات “CI et forges” و“Dépôts et registres” و“Applications métier”) ولوحة معلوماته الجاهزة (**لوحات المعلومات › الفهرس**).

## Jenkins

يقرأ الوكيل واجهة JSON API في Jenkins كل 60 ثانية: `/api/json` (المهام وآخر عمليات بنائها، والمجلدات ومشاريع multibranch حتى ثلاثة مستويات)، و`/queue/api/json` (طابور البناء)، و`/computer/api/json` (المنفِّذون والعقد)، وعند تثبيت إضافة Metrics، فحوص سلامتها. في الوضع `auto`، يُفعَّل المجسّ عندما يستجيب Jenkins على `127.0.0.1:8080` (ترويسة `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

صلاحيات الحساب (استراتيجية المصفوفة): **Overall/Read** و**Job/Read** و**Agent/ExtendedRead**. اختياريًا: **Metrics/HealthCheck** (إضافة Metrics) لفحوص سلامتها؛ و**Agent/Connect** للمساحة الحرة للعقد وزمن استجابتها، اللذين لا يعرضهما Jenkins إلا بهذه الصلاحية. وتتيح Agent/Connect أيضًا ربط عميل بناء: فلا تمنحها إلا إذا كانت مساحة قرص العقد أهم عندك من هذه المخاطرة.

| المقياس | المعنى |
|---|---|
| `jenkins.jobs.total` و`.failing` و`.unstable` و`.disabled` و`.building` | المهام المتتبَّعة، وآخر بناء فاشل، وغير مستقر، ومعطل، وجارٍ |
| `jenkins.job.health` (`job`) | سلامة المهمة (من 0 إلى 100، طقس Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | مدة آخر بناء مكتمل، بالثواني |
| `jenkins.job.last_success.age` (`job`) | الوقت منذ آخر بناء ناجح |
| `jenkins.queue.size` و`.blocked` و`.buildable` و`.stuck` و`.oldest_age` | طابور البناء: المنتظر، والمحجوب، والجاهز، والموسوم "عالقًا"، وانتظار الأقدم |
| `jenkins.executors.total` و`.busy` و`.idle` و`.usage` | المنفِّذون، والمشغولون، والخاملون، ونسبة الانشغال (%) |
| `jenkins.nodes.total` و`.offline`؛ `jenkins.node.offline` و`.executors` (`node`) | العقد والعقد غير المتصلة |
| `jenkins.node.disk_free` و`.disk_free_percent` و`.temp_free` و`.response_time` (`node`) | المساحة الحرة للعقدة وزمن استجابتها (صلاحية Agent/Connect) |
| `jenkins.health_check` (`check`) | فحوص إضافة Metrics (1 سليم، 0 فاشل) |
| `jenkins.quieting_down` | 1 أثناء الإعداد لإيقاف التشغيل |

الفحوص: `jenkins.can_connect`؛ و`jenkins.job.status` لكل مهمة (CRIT عند فشل آخر بناء، وWARN عند عدم الاستقرار أو الإجهاض؛ ولا يُحكَم على مهمة لم تُبنَ قط أو معطلة)؛ و`jenkins.node.status` لكل عقدة (CRIT غير متصلة، وWARN أخرجها مسؤول من الاتصال)؛ و`jenkins.queue` (WARN عندما يعلّم Jenkins عمليات بناء بأنها عالقة، مع السبب: “there are no nodes with the label…”)؛ و`jenkins.health` (CRIT عند فشل فحص في إضافة Metrics، وWARN أثناء إيقاف تشغيل مُعدّ).

القوالب: **Jenkins injoignable** و**Tâche Jenkins en échec** و**Nœud Jenkins hors ligne** و**Builds bloqués dans la file Jenkins** و**Attente dans la file Jenkins** و**Exécuteurs Jenkins saturés** و**Place libre d'un nœud Jenkins** و**Santé de Jenkins**. لوحة المعلومات الجاهزة: **Jenkins**.

اختُبر على Jenkins 2.580.2 LTS (صورة `jenkins/jenkins:lts-jdk21`، وإضافتا Folders وMetrics)، بحساب يملك الصلاحيات أعلاه: مهام ناجحة وفاشلة وغير مستقرة ومتداخلة، وبناء عالق لعدم وجود عقدة بتسميته، وعقدة لم تتصل قط (CRIT)، وJenkins متوقف (CRIT، ثم عودة إلى الأخضر).

## GitHub

موصّل للقراءة فقط إلى **github.com** أو **GitHub Enterprise Cloud** (`*.ghe.com`)، مبني مثل [الموصّلات السحابية](/ar/docs/cloud/): وكيل واحد يستعلم عنه، وتحمل مقاييسه اسم ذلك الوكيل. كل `interval` (5 دقائق افتراضيًا)، لكل مستودع مسمّى:

- الفرع الافتراضي (يُقرأ مجددًا كل 6 ساعات)؛
- آخر 100 تشغيل لـ GitHub Actions: آخر تشغيل مكتمل لكل سير عمل على الفرع الافتراضي (تُستبعد طلبات الدمج pull requests والوسوم)، والتشغيلات المنتظرة والجارية؛
- مع رمز يسمح بذلك: تنبيهات Dependabot وفحص الشيفرة وفحص الأسرار المفتوحة (100 على الأكثر لكل نوع)؛
- حصة API (`/rate_limit`، التي لا تُحتسب ضمن الحصة).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

دون رمز، لا يمكن قراءة إلا المستودعات العامة وتمنح GitHub **60 طلبًا في الساعة** للعنوان العام للجهاز (اثنان لكل مستودع ولكل استعلام): فيكون الفاصل حينئذ 5 دقائق على الأقل، ويحذّر الوكيل عندما تتجاوز المستودعات المسمّاة هذه الحصة. ومع رمز (5000 طلب في الساعة)، دقيقة على الأقل. الرمز الموصى به: **رمز دقيق الصلاحيات (fine-grained token)** مقيَّد بالمستودعات المتتبَّعة، للقراءة فقط: **Actions** و**Metadata**، وللتنبيهات **Dependabot alerts** و**Code scanning alerts** و**Secret scanning alerts**. ويُتجاهل نوع تنبيه لا يستطيع الرمز قراءته ويُذكر في رسالة `github.can_connect`.

| المقياس | المعنى |
|---|---|
| `github.workflows.failing` (`repo`) | سير العمل الذي فشل آخر تشغيل له على الفرع الافتراضي |
| `github.workflow.run.duration` (`repo`, `workflow`) | مدة آخر تشغيل مكتمل |
| `github.runs.queued` و`.in_progress` و`.queued.oldest_age` (`repo`) | التشغيلات المنتظرة، والجارية، وانتظار أقدم تشغيل منتظر (بالثواني) |
| `github.dependabot.alerts` و`github.code_scanning.alerts` (`repo`, `severity`) | التنبيهات المفتوحة حسب الخطورة (حرجة، وعالية، ومتوسطة، ومنخفضة) |
| `github.secret_scanning.alerts` (`repo`) | الأسرار المكشوفة، والتنبيهات المفتوحة |
| `github.rate_limit.limit` و`.remaining` و`.used_percent` | حصة API |

الفحوص: `github.can_connect`؛ و`github.workflow.status` لكل سير عمل (CRIT فشل أو انتهت المهلة، وWARN أُلغي أو ينتظر إجراءً)؛ و`github.security` لكل مستودع (CRIT عندما يكون تنبيه حرج أو سر مكشوف مفتوحًا، وWARN لتنبيه عالي الخطورة)؛ و`github.rate_limit` (WARN تحت 10 % من الحصة، وCRIT عند نفادها). وتُسمّى سير العمل الخاصة بـ GitHub نفسها (Dependabot ورسم التبعيات) بمسارها (`dependabot/update-graph`).

القوالب: **Connecteur GitHub en échec** و**Workflow GitHub Actions en échec** و**Exécutions GitHub Actions en file** و**Alertes de sécurité GitHub** و**Quota de l'API GitHub**. لوحة المعلومات الجاهزة: **GitHub**.

اختُبر على واجهة github.com العامة، دون رمز، بمستودع عام (سير عمل ناجحة، وسير عمل Dependabot الديناميكي). أما الرمز وتنبيهات الأمان وGitHub Enterprise Cloud فتتبع توثيق GitHub REST API (الإصدار 2022-11-28) وتنسيقات استجاباته، المستنسخة في اختبارات الوكيل؛ ولم تُقرأ بعد على حساب حقيقي.

## Zot

ينشر سجل [Zot](https://zotregistry.dev) لـ OCI مقاييسه بتنسيق Prometheus عبر امتداد `metrics` (الصورة الكاملة؛ والصورة "الدنيا" لا تملكه). في `config.json` الخاص بـ Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

ثم الملف التعريفي `zot` في [قارئ OpenMetrics](/ar/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| المقياس | المعنى |
|---|---|
| `zot.http.requests` (`code`, `method`) | الطلبات في الثانية |
| `zot.http.latency` (`method`) | زمن الاستجابة (مخطط تكراري: `.p50` و`.p95` و`.p99` و`.avg`) |
| `zot.repo.downloads` و`zot.repo.uploads` (`repo`) | تنزيلات الصور ورفعها في الثانية |
| `zot.repo.storage` (`repo`) | المساحة المستخدمة لكل مستودع، بالبايت |
| `zot.storage.lock_latency` (`locktype`) | انتظار قفل التخزين (مخطط تكراري) |
| `zot.gc.duration` | جمع مهملات التخزين (ملخص) |
| `zot.scheduler.queue` (`priority`) و`zot.scheduler.workers` (`state`) و`.workers_total` و`zot.scheduler.generators` | المهام الخلفية: الطابور، والعمال المشغولون أو الخاملون |

القوالب: **Zot injoignable** و**Tâches en retard dans Zot** و**Verrous du stockage Zot lents**. لوحة المعلومات الجاهزة: **Zot**.

اختُبر على Zot v2.1.23 (صورة `zot-linux-amd64`، في حاوية): صورة دُفعت ثم سُحبت، والسجل متوقف (`openmetrics.can_connect` CRIT، ثم عودة إلى الأخضر).

## Odoo

يقرأ الوكيل Odoo (17 وما بعده) كل 30 ثانية، دون حساب:

- `/web/health`؛ ومنذ Odoo 18، يتحقق `?db_server_status=1` أيضًا من استجابة خادم PostgreSQL: وفشله يعيد “fail”؛
- الإصدار عبر XML-RPC (`/xmlrpc/2/common`، الطريقة `version`)، مع الرجوع إلى `/web/webclient/version_info` عندما يكون XML-RPC معطلًا أو محذوفًا؛
- زمن استجابة كل منهما؛
- عندما يشير العنوان إلى الجهاز نفسه: عمليات Odoo في `/proc` (الخادم الرئيسي أو متعدد الخيوط، والعمال، وعملية gevent للإشعارات الحية) وذاكرتها المقيمة. ومع تثبيت `setproctitle`، يُميَّز بين عمال HTTP وcron؛ ودونه (الصورة الرسمية)، هم “worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| المقياس | المعنى |
|---|---|
| `odoo.response_time` (`endpoint`: `health` أو `xmlrpc` أو `version_info`) | زمن الاستجابة، بالميلي ثانية |
| `odoo.database.reachable` | 1 عندما يستجيب خادم PostgreSQL الخاص بـ Odoo (Odoo 18 وما بعده) |
| `odoo.processes` و`odoo.processes.memory` (`role`: `main` أو `worker` أو `http` أو `cron` أو `gevent`) | العمليات والذاكرة المقيمة لكل دور |
| `odoo.workers` | العمال الجارون (وضع متعدد العمليات، `workers` > 0) |

الفحوص: `odoo.can_connect` (مع الإصدار) و`odoo.health` (CRIT عندما يعيد `/web/health` “fail”). وتُتابَع PostgreSQL نفسها بـ [تكامل PostgreSQL](/ar/docs/databases/).

القوالب: **Odoo injoignable** و**Odoo en défaut** و**Odoo lent**. لوحة المعلومات الجاهزة: **Odoo**.

اختُبر على Odoo 19.0 (صورة `odoo:19` الرسمية، ووضع متعدد العمليات بعاملي HTTP وعامل cron واحد، وPostgreSQL 17): الإصدار مقروء عبر XML-RPC، وخمس عمليات مرئية (المدير، وثلاثة عمال، وgevent)، والاتصالات بقاعدة البيانات ممنوعة (`odoo.health` CRIT، ثم عودة إلى الأخضر)، وOdoo متوقف (CRIT).
