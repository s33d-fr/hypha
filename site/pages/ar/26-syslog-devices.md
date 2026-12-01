---
id: syslog-devices
path: /ar/docs/syslog-devices/
title: أجهزة الشبكة والأمان (syslog)
nav: الأجهزة (syslog)
section: التكاملات
order: 26
updated: 2026-11-20
description: أرسل syslog جدار حماية أو موجّه (Fortinet وStormshield وpfSense وOPNsense وPalo Alto وCisco ASA وSonicWall وWatchGuard وCheck Point وMikroTik وUbiquiti) إلى وكيل HYPHA، واقرأ حالات الرفض والتهديدات وتسجيلات دخول المسؤولين وأحداث VPN.
lead: يرسل الجهاز سجلاته إلى وكيل على شبكتك؛ ويقسّمها الخادم بنموذج المصنّع ويستخلص سمات مشتركة بين كل الأجهزة.
---
## كيف يعمل

1. يرسل الجهاز syslog الخاص به (UDP أو TCP) إلى وكيل HYPHA على شبكته.
2. يستقبله الوكيل، ويفك ترميز ترويسة syslog، ويسجّل، من قاعدة `parsers` الخاصة به، أي نموذج تحليل ينطبق (السمة `syslog.parser`).
3. يقسّم الخادم الرسالة بهذا النموذج: إجراء جدار الحماية، والعناوين والمنافذ، والبروتوكول، والقاعدة، والمستخدم، والواجهة، وخطورة الجهاز نفسه، ونوع الحدث.

> **اختُبرت على عيّنات، لا على الأجهزة.** فُحص كل نموذج على أسطر مأخوذة من التوثيق العام للمصنّع (أو، عندما لا ينشر المصنّع شيئًا، من دليل تكامل عام أو من التنسيق الموثَّق)، وأُرسلت عبر UDP وTCP إلى وكيل اختبار. ولم يُوصَل أي من هذه الأجهزة فعليًا. والسطر الذي لا يتعرف عليه النموذج يحتفظ بنصه الكامل في الرسالة، دون إضافة أي سمة.

## تفعيل الاستقبال في وكيل

استقبال syslog معطل افتراضيًا. أضف ملف `conf.d/40-syslog.yaml` إلى الوكيل الذي سيستقبل السجلات:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- لا يحتاج منفذ أعلى من 1024 (هنا 5514) إلى صلاحيات إضافية للوكيل؛ والمنفذ 80 مرفوض.
- لا يمس الوكيل جدار حماية أبدًا: افتح المنفذ على المضيف للأجهزة المرسلة فقط.
- `match` عنوان، أو شبكة CIDR، أو نمط (`*` و`?`) على اسم المضيف في ترويسة syslog (وإلا العنوان). وتفوز أول قاعدة مطابقة.
- يحدّ `rate_limit` (2000 سطر/ثانية افتراضيًا) و`max_connections` (64) من الاستقبال؛ وتُحصى الأسطر المُسقطة في `syslog.dropped`.
- تحقق بـ `sudo hypha-agent check-config`، ثم أعد تشغيل الوكيل.

## النماذج

| الجهاز | `parser` | التنسيق المستلَم | العيّنات المستخدمة في الاختبارات |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | المصنّع: "Sample logs by log type" (FortiOS 7.0) وFortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | المصنّع (إنذار)، FortiSIEM (ترشيح) |
| pfSense | `pfsense` | CSV من `filterlog` | المصنّع ("Viewing the Firewall Log")؛ قواعد Netgate |
| OPNsense | `opnsense` | CSV من `filterlog` (التنسيق نفسه) | مبني على قواعد Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV من TRAFFIC وTHREAT وSYSTEM وCONFIG وGLOBALPROTECT | مبني على ترتيب حقول PAN-OS 10.2 |
| Cisco ASA وFTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | المصنّع (Cisco Security Center)؛ قوالب دليل الرسائل |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM، IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` ثم `Allow` أو `Deny …` | المصنّع (فهرس سجلات Fireware 12.12)؛ Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]` وCEF وLEEF | مبني على تنسيق دليل Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | المصنّع (صفحة "Log" في RouterOS) |
| Ubiquiti UniFi وEdgeOS | `ubiquiti` | سجلات النواة (`[RULE] IN=… SRC=…`)، وCEF من UniFi Network | Graylog (موقع المصنّع يرفض القراءة الآلية) |

يبقى النموذج `kv` (الموجة 1) متاحًا لأي جهاز آخر يكتب أزواج `key=value`: يصبح كل مفتاح سمة، دون تطبيع.

## السمات المنتَجة

نفسها لكل نموذج، عندما يوفرها الجهاز:

| السمة | القيم |
|---|---|
| `evt.category` | `traffic` و`threat` و`vpn` و`admin` و`system` |
| `evt.name` | اسم الحدث لدى المصنّع (النوع الفرعي، ورقم الرسالة، و`admin_login`…) |
| `evt.outcome` | `success` و`failure` (تسجيلات الدخول، وVPN) |
| `fw.action` | `allow` و`deny` |
| `fw.rule` | اسم القاعدة أو السياسة أو قائمة التحكم بالوصول أو رقمها |
| `network.source.ip` و`network.source.port` | مصدر التدفق |
| `network.destination.ip` و`network.destination.port` | وجهة التدفق |
| `network.protocol` و`network.interface.in` و`network.interface.out` | البروتوكول والواجهات |
| `usr.name` | المستخدم أو المسؤول |
| `threat.name` و`threat.type` | التوقيع، والفيروس، ونوع التهديد |
| `vpn.tunnel` و`vpn.peer` و`vpn.status` | النفق، والطرف البعيد، و`up` أو `down` |
| `device.vendor` و`device.product` و`device.name` و`device.severity` | الجهاز والخطورة التي يبلّغ عنها |

تبقى الحقول الخام للمصنّع تحت بادئته (`fortinet.*` و`stormshield.*` و`filterlog.*` و`paloalto.*` و`cisco.asa.*` و`sonicwall.*` و`watchguard.*` و`checkpoint.*` و`mikrotik.*` و`ubiquiti.*`). ويبقى `network.client.ip` عنوان الجهاز المرسل.

تُرفع حالة السطر ولا تُخفَّض أبدًا: تهديد → `warning` (و`error` عندما يصنفه الجهاز عاليًا أو حرجًا)؛ فشل تسجيل دخول مسؤول، أو فشل VPN، أو نفق معطل → `warning`.

أمثلة بحث: `source:syslog @fw.action:deny` و`@evt.category:threat` و`@evt.category:admin @evt.outcome:failure` و`@syslog.parser:cisco-asa @vpn.status:down`.

## إعداد الإرسال على الجهاز

استبدل `192.0.2.50` بعنوان الوكيل و`5514` بمنفذه. تتغير القوائم بين الإصدارات: راجع توثيق إصدارك.

- **Fortinet**: `config log syslogd setting`، و`set status enable`، و`set server "192.0.2.50"`، و`set port 5514`، و`set mode udp` (أو `reliable` لـ TCP)، و`set format default`؛ ثم فعّل التسجيل على السياسات المطلوبة.
- **Stormshield**: وحدة *Logs - Syslog - IPFIX*، تبويب *Syslog*: ملف تعريف نحو الوكيل (UDP أو TCP، والمنفذ، وتنسيق RFC 5424)، مع تحديد عائلات السجلات (الترشيح، والإنذارات، وVPN، والإدارة).
- **pfSense**: *Status > System Logs > Settings*، و*Enable Remote Logging*، والخادم `192.0.2.50:5514`، والمحتوى *Firewall Events* و*System Events*. ولا ترسل pfSense إلا عبر UDP.
- **OPNsense**: *System > Settings > Logging*، تبويب الوجهات البعيدة: نقل UDP أو TCP، والتطبيقان `filter` (filterlog) و`audit`، والمنفذ.
- **Palo Alto**: *Device > Server Profiles > Syslog* (الخادم، وUDP أو TCP، والمنفذ، وتنسيق BSD أو IETF)، ثم ملف *Log Forwarding* على القواعد (حركة المرور، والتهديدات) و*Device > Log Settings* (النظام، والإعدادات، وGlobalProtect). وتنسيق CSV الافتراضي هو ما يتوقعه النموذج.
- **Cisco ASA**: `logging enable` و`logging timestamp` و`logging trap informational` و`logging host inside 192.0.2.50 udp/5514` (أو `tcp/5514`؛ ومع TCP أضف `logging permit-hostdown`، وإلا يحجب ASA حركة المرور عندما يتوقف خادم syslog عن الاستجابة).
- **SonicWall**: *Device > Log > Syslog*، أضف الخادم (العنوان، والمنفذ)، والتنسيق *Default*.
- **WatchGuard**: *System > Logging*، تبويب *Syslog Server*: العنوان، والمنفذ، وتنسيق *Syslog*.
- **Check Point**: على خادم السجلات، `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`، ثم `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`، ثم `/system logging add topics=firewall action=hypha` و`/system logging add topics=account action=hypha` و`/system logging add topics=critical action=hypha`. ولا يقول RouterOS ما فعلته قاعدة التسجيل: اضبط `log=yes log-prefix="drop"` على قواعد الإسقاط حتى يكون `fw.action` هو `deny`.
- **Ubiquiti**: UniFi Network 9 وما بعده، *Settings > Control Plane > Integrations > Activity Logging*، خادم SIEM (CEF)؛ مع تفعيل التسجيل على قواعد جدار الحماية المطلوبة. وEdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` و`log enable` على القواعد.

## مراقبون ولوحات معلومات جاهزة

عائلة *أجهزة الشبكة والأمان* في [فهرس المراقبين](/ar/docs/monitors/)، كل منها مجمَّع حسب الجهاز المرسل ومقيَّد اختياريًا بنموذج واحد (المتغير `parser`):

- **ارتفاع مفاجئ في حالات رفض جدار الحماية** (`fw.action:deny`، 5 دقائق)؛
- **تهديدات رصدها جهاز** (`evt.category:threat`)؛
- **تسجيلات دخول مسؤولين فاشلة على جهاز** (10 دقائق)؛
- **نفق VPN معطل** (`vpn.status:down`) و**إخفاقات VPN المتكررة** (15 دقيقة).

وللاستقبال نفسه مراقبوه: *فشل استقبال syslog*، و*جهاز syslog صامت*، و*أسطر syslog مُسقطة*.

يقدّم فهرس لوحات المعلومات لوحة لكل نموذج (*Fortinet FortiGate (syslog)* و*Cisco ASA et FTD (syslog)*…): الأسطر المستلمة لكل جهاز، والأسطر المُسقطة، ثم حركة المرور المرفوضة، والتهديدات، والإدارة، وVPN، والأخطاء، قابلة للترشيح حسب الوكيل والجهاز.

## ما الذي اختُبر

على جهاز اختبار، استقبل وكيل على منفذ غير مميّز، عبر UDP ثم TCP، كل سطر عيّنة من النماذج الأحد عشر، وأُرسل كل نموذج من عنوانه الخاص؛ وقُرئت السمات المحلَّلة مجددًا في HYPHA. وأسطر العيّنات ومصادرها في `server/tests/test_equipements.py`. لم يُختبر: سلوك الأجهزة الحقيقية (التنسيقات الخاصة بكل إصدار، والحقول المفقودة، والأحجام)، ورسائل الإدارة وVPN التي لا ينشرها المصنّعون كعيّنات (Stormshield وSonicWall وCheck Point وUniFi). وإذا لم يُتعرَّف على سجل من جهازك، فإن السطر يحتفظ بكل نصه: أرسل إلينا عيّنة مجهولة الهوية.
