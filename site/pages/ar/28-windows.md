---
id: windows
path: /ar/docs/windows/
title: "Windows: سجلات الأحداث والعدّادات وWMI وActive Directory وDNS"
nav: Windows
section: التكاملات
order: 28
updated: 2026-11-21
description: "راقب Windows وWindows Server بواسطة HYPHA: سجلات أحداث مرشَّحة حسب القناة والمستوى والمصدر ومعرّف الحدث، وعدّادات أداء واستعلامات WMI من اختيارك، ووحدات تحكم نطاق Active Directory وخوادم Microsoft DNS."
lead: "سجلات الأحداث التي تختارها، وعدّادات برامجك وفئات WMI الخاصة بها، ودوران من أدوار Windows Server يُراقبان جاهزين: Active Directory وDNS."
---
يعمل وكيل Windows ([التثبيت](/ar/docs/agent-windows/)) كخدمة بحساب النظام: فيقرأ كل السجلات، بما فيها Security، وعدّادات أداء المضيف. كل ما يلي للقراءة فقط.

## سجلات الأحداث

افتراضيًا يشحن الوكيل سجلي **System** و**Application**. وتقبل القائمة `logs.windows_eventlog` أسماء قنوات، أو كائنات بمرشحات:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| الإعداد | التأثير |
|---|---|
| `levels` | `critical` و`error` و`warning` و`information` و`verbose` و`audit_success` و`audit_failure`؛ فارغ = الكل |
| `event_ids` و`exclude_event_ids` | معرّفات (`4625`) أو نطاقات (`4624-4634`) يُحتفَظ بها أو تُستبعد |
| `local_event_ids` | معرّفات يقرؤها الوكيل لفحوصه الخاصة (حماية المضيف) ولا تُرسَل أبدًا؛ أدرجها أيضًا في `event_ids` إذا كانت هذه القائمة محدّدة |
| `providers` و`exclude_providers` | مصادر (providers) يُحتفَظ بها أو تُستبعد، دون مراعاة حالة الأحرف، وتُسمح الأنماط `*` و`?` |
| `service` | خدمة HYPHA لأسطر القناة (الافتراضي: اسم المصدر) |
| `tags` | وسوم تُضاف إلى أسطر القناة |

من دون إدخال `Security` في القائمة، يقرأ الوكيل افتراضيًا الحدثين 4624 و4625 من هذه القناة من أجل [حماية المضيف](/ar/docs/boxes-and-defense/)، على المضيف فقط: لا يُرسَل أي سطر منها. ويتقدّم إدخال `Security` في قائمتك، بمرشّحاته.

تدخل المستويات والمعرّفات المحتفَظ بها في استعلام XPath المرسل إلى Windows: فلا يُقرأ سجل Security لوحدة تحكم النطاق كاملًا. والحدث المستبعَد بالترشيح لا يُشحن، لكن موضع القراءة يتقدم: فلا يُعاد قراءة شيء بعد إعادة التشغيل. وتقع أحداث Security عند المستوى 0؛ فرشِّحها بـ `audit_success` و`audit_failure`، لا بـ `information`. وتُقرأ القناة المسمّاة (`…/Operational` و`…/Admin`) كأي قناة أخرى؛ ويسردها `wevtutil el`.

لكل سطر المصدر `eventlog` والسمات `@eventlog.channel` و`.event_id` و`.provider` و`.record_id` و`.level` (من 0 إلى 5) و`.level_name` (أسماء `levels` أعلاه) و`.audit` (`success` أو `failure`) و`.task` و`.opcode` و`.keywords`، والتسميات التي تعرضها Windows بلغتها الخاصة (`.level_text` و`.task_text` و`.opcode_text` و`.keywords_text`)، و`.user_sid` و`.pid` و`.computer` وبيانات الحدث (`@eventlog.data.TargetUserName`…). مثال بحث: `source:eventlog @eventlog.event_id:4625`.

يحصي المقياس `windows.eventlog.events` الأحداث المجموعة لكل قناة (`channel`) وحالة (`status`). قوالب المراقبين (عائلة **Windows** في الفهرس): حدث Windows حرج، وإيقاف غير متوقع (6008)، وإخفاقات تسجيل الدخول (4625، أضف قناة Security)، وحساب مقفل (4740)، وأخطاء لكل سجل. لوحة المعلومات الجاهزة: "Journaux d'événements Windows".

## عدّادات الأداء

عدّادات برنامجك، كما تختارها، في `integrations.perf_counters`: مجموعة واحدة لكل برنامج، تُقرأ معًا.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

تستخدم المسارات **الأسماء الإنجليزية** للكائنات والعدّادات، أيًا كانت لغة Windows (فتعرضها PowerShell مترجمة). القائمة الإنجليزية: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. يقرأ `(*)` كل نسخة (سلسلة لكل منها، مرشَّحة بـ `instances` و`exclude_instances`، أنماط glob)؛ وتعطي نسخة مسمّاة (`(_Total)`) سلسلة واحدة. وبدون `metric`، يأتي الاسم من العدّاد: `% Processor Time` → `processor_time_pct`، و`Lock Waits/sec` → `lock_waits_per_s`. وعدّادات "/sec" هي معدلات بالفعل.

ضمانات: بعد `max_series`، تُسقط السلاسل الإضافية؛ وتُترك القراءة التي تتجاوز `timeout`، ولا تبدأ أي قراءة أخرى حتى تعود. ويتحول فحص `perf_counters.can_collect` إلى تحذير عندما لا يوجد عدّاد على المضيف أو تُسقط سلاسل، وإلى حرج عندما لا يمكن قراءة شيء. مقاييس القراءة: `perf_counters.series` و`.series.dropped` و`.duration`.

## استعلامات WMI

لما لا تقوله العدّادات (الحالات، والأحجام، والفئات الخاصة بالبرامج)، ينفّذ `integrations.wmi` استعلامات WQL للقراءة فقط:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

تصبح كل خاصية رقمية في كل صف سلسلة `<namespace>.<metric>` (الافتراضي: اسم الخاصية، `FreePhysicalMemory` → `free_physical_memory`)، موسومة بـ `tag_by` (`FriendlyName` → `friendly_name`). وتُحوَّل الأعداد الصحيحة 64 بت، التي تعيدها WMI كنص؛ ويُبلَّغ عن الخاصية غير الرقمية (ضعها في `tag_by`). الفاصل من 15 ثانية إلى ساعة (دقيقة افتراضيًا)، بضمانات `timeout` و`max_series` نفسها كالعدّادات. ويتحول فحص `wmi.can_query` إلى تحذير عندما لا يعيد الاستعلام أي صف، وإلى حرج عندما يفشل. المقاييس: `wmi.rows` و`wmi.series` و`wmi.series.dropped` و`wmi.duration`. وللمعدل، فضّل عدّاد الأداء: فقراءة فئة `Win32_PerfFormattedData_*` بين الحين والآخر تعطي متوسطات غير موثوقة.

تتراكم قائمتا `perf_counters` و`wmi` من عدة ملفات `conf.d`. قوالب المراقبين (عائلة **Collecte générique**): عدّادات أداء غير مقروءة، واستعلام WMI فاشل. لوحة المعلومات الجاهزة: "Compteurs de performance et WMI".

## Active Directory

على وحدة تحكم نطاق (وجود خدمة NTDS) يُفعّل الوكيل نفسه: `integrations.active_directory: {enabled: auto}` (`false` لتعطيله).

- **كل 30 ثانية**، العدّادات: جلسات LDAP، وعمليات البحث والكتابة والربط ومدتها (`active_directory.ldap.*`)، وقراءات الدليل وكتاباته وعمليات البحث فيه (`.ds.*`)، والنسخ المتماثل الوارد والصادر والعمليات المعلقة (`.dra.*`)، وطابور ATQ، ومصادقات Kerberos وNTLM (`.kerberos.*` و`.ntlm.authentications`)، وإشارات Netlogon (semaphores)، واختناق مصادقة NTLM (`.netlogon.*`).
- **كل 30 ثانية**، فحص `active_directory.service` لخدمات الدور الموجودة: NTDS وNetlogon وKdc وADWS وDFSR وIsmServ وW32Time وLanmanServer وDNS (تُتجاهل الخدمة المعطلة)؛ و`active_directory.can_connect` حرج عندما تتوقف NTDS أو لا تُقرأ عدّاداتها.
- **كل 5 دقائق**، عبر PowerShell (وحدة ActiveDirectory، تخدمها ADWS): شركاء النسخ المتماثل الوارد، وفحص `active_directory.replication` لكل شريك وقسم (تحذير عند الفشل، وحرج دون نجاح خلال 24 ساعة أو دون أي نجاح)، وعمر آخر نجاح (`.replication.age`)، وأدوار FSMO المحتفَظ بها (`.fsmo_roles`، وفي رسالة `can_connect`)، وفحص `active_directory.sysvol` (المشاركتان SYSVOL وNETLOGON).
- يُضاف سجلا **Directory Service** و**DFS Replication** إلى الجمع (`logs: false` لاستبعادهما؛ ويتقدم إدخال للقناة نفسها في `logs.windows_eventlog`، مع مرشحاته).

قوالب المراقبين (عائلة **Active Directory**): وحدة تحكم نطاق متوقفة، وخدمة دور متوقفة، وفشل النسخ المتماثل، وSYSVOL أو NETLOGON غير مشارَكين، وعمليات ربط LDAP بطيئة، واختناق Netlogon (NTLM). لوحة المعلومات الجاهزة: "Active Directory". وبالنسبة إلى إخفاقات تسجيل الدخول والحسابات المقفلة، أضف قناة Security (انظر أعلاه).

## Microsoft DNS

على خادم DNS في Windows (وجود خدمة DNS)، المبدأ نفسه: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **كل 30 ثانية**: الاستعلامات المستلمة (UDP وTCP والمُسقطة)، والإجابات، والاستعلامات العودية وإخفاقاتها ومهلها، والتحديثات الديناميكية (`windows_dns.*`)؛ والتحديثات المرفوضة، والتحديثات الآمنة الفاشلة، ونقل المناطق الناجح والفاشل، محسوبة بين قراءتين؛ وذاكرة الذاكرة المؤقتة وقاعدة البيانات.
- **كل 30 ثانية**، يطرح الوكيل على الخادم سؤال SOA حقيقيًا: `windows_dns.can_connect` حرج عندما تتوقف الخدمة، أو لا تجيب، أو تجيب بخطأ (REFUSED وSERVFAIL…) أو دون سلطة؛ وزمن الاستجابة `windows_dns.response_time`.
- **كل 5 دقائق**، عبر PowerShell (وحدة DnsServer): فحص `windows_dns.zone` لكل منطقة (تحذير عندما تكون متوقفة مؤقتًا أو عندما فشل آخر نقل لمنطقة ثانوية، وحرج عندما تكون مغلقة أو منتهية)، والرقم التسلسلي للمناطق الأساسية (`windows_dns.zone.serial`)، وعمر آخر نقل ناجح للمناطق الثانوية.
- يُضاف سجل **DNS Server** إلى الجمع. وتغييرات السجلات في القناة `Microsoft-Windows-DNSServer/Audit`؛ أضفها إلى `logs.windows_eventlog` إذا أردت الاحتفاظ بها (كبيرة مع كثرة التحديثات الديناميكية).

قوالب المراقبين (عائلة **DNS Microsoft**): خادم DNS صامت، ومنطقة فاشلة، وإخفاقات العودية. لوحة المعلومات الجاهزة: "DNS Microsoft".

## WSUS

المجسّ **معطل افتراضيًا**: لا يبدأ إلا بقرار صريح، على خادم WSUS نفسه (`integrations.wsus.enabled: true`). يقرأ واجهة إدارة WSUS (PowerShell، وتجميعة `Microsoft.UpdateServices.Administration`، المثبّتة مع وحدة تحكم الدور)، للقراءة فقط: فلا يُعتمد شيء ولا يُرفض ولا يُزامَن ولا يُنظَّف.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **كل 60 ثانية**: خدمات الدور (`WsusService` وIIS `W3SVC` وقاعدة البيانات الداخلية `MSSQL$MICROSOFT##WID`)، وفحص `wsus.service` لكل خدمة.
- **كل 5 دقائق**، وكل دقيقة ما دام عطل مرئيًا: الحواسيب (`wsus.computers` و`.needing_updates` و`.with_errors` و`.stale`)، والتحديثات (`wsus.updates.total` و`.approved` و`.declined` و`.expired` و`.not_approved` و`.critical_not_approved` و`.needing_files` و`.with_client_errors` و`.with_server_errors`)، والمزامنة (`wsus.sync.age` منذ آخر مزامنة ناجحة، و`wsus.sync.duration` و`wsus.sync.failed`)، وحجم SUSDB (القاعدة الداخلية) والمساحة الحرة لمجلد المحتوى (`wsus.database.size` و`wsus.content.free`).
- الفحوص: `wsus.can_connect` (خدمة متوقفة أو API فاشل: CRIT)، و`wsus.sync` (فشل آخر مزامنة: CRIT، مع رسالة WSUS؛ ولا مزامنة ناجحة، أو أقدم من `sync_max_age`، أو ملغاة: WARN؛ وجارية: OK)، و`wsus.app_pool` (مجمّع IIS `WsusPool` متوقف: CRIT).

قوالب المراقبين: **WSUS injoignable** و**Synchronisation WSUS en échec** و**Service du rôle WSUS arrêté** و**Pool d'applications WsusPool arrêté** و**Ordinateurs en défaut dans WSUS** و**Place libre du contenu WSUS**. لوحة المعلومات الجاهزة: **WSUS**.

اختُبر على خادم WSUS تجريبي (Windows Server 2025 بالفرنسية، وقاعدة بيانات داخلية WID)، ورُصد في HYPHA: لم يُزامَن قط (WARN)، وأول مزامنة مع Microsoft Update جارية (OK)، وتوقف WsusService ومجمّع WsusPool (CRIT، ثم OK عند العودة)، وفشل مزامنة سببه وكيل وسيط غير موجود (CRIT، مع رسالة WSUS). لم يُرصد بعد على خادم حقيقي: مزامنة ناجحة (استغرقت أول مزامنة للفئات أكثر من ساعة على جهاز الاختبار) وحواسيب عملاء تبلّغ عن نفسها.

## التوافق

Windows Server 2016 وما بعده، بالإضافة إلى Windows 10 و11 للسجلات والعدّادات وWMI. أُثبت على Windows Server 2025 بالفرنسية، وحدة تحكم النطاق الوحيدة لنطاق مع DNS مدمج في الدليل: النسخ المتماثل بين عدة وحدات تحكم والمناطق الثانوية تُقرأ لكن لم تُثبت بعد على خادم حقيقي.
