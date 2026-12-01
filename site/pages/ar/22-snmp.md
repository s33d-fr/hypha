---
id: snmp
path: /ar/docs/snmp/
title: أجهزة الشبكة عبر SNMP
nav: SNMP
section: التكاملات
order: 22
updated: 2026-11-19
description: راقب المبدلات والموجّهات وأجهزة NAS والطابعات وأجهزة UPS عبر SNMP v1 وv2c وv3 انطلاقًا من وكيل HYPHA، دون تثبيت أي شيء على الجهاز.
lead: يستعلم وكيل عن أجهزة شبكته وينشرها كمضيفات كاملة. ولا تغادر أسرار SNMP الوكيل أبدًا.
---
## التصريح بجهاز

في إعدادات وكيل يصل إلى الجهاز، ويُفضَّل في ملف `conf.d/20-snmp.yaml` (بالصلاحية 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

إعدادات أخرى لكل جهاز: `port` (161)، و`timeout` (5 ثوان)، و`retries`، و`context`، و`interfaces_exclude` (أنماط)، و`interface_down`.

نصائح:

- فضّل SNMPv3 مع `authPriv`، بحساب للقراءة فقط مقيَّد بعنوان الوكيل؛
- عطّل المجتمع `public` في الجهاز قبل تفعيل SNMP؛
- تحقق بـ `sudo hypha-agent check-config`، ثم أعد تشغيل الوكيل.

## الملفات التعريفية

يقرأ `profile: auto` قيمة `sysObjectID` ويختار الملف التعريفي:

| الملف التعريفي | ما الذي يضيفه |
|---|---|
| `generic` | MIB-II وIF-MIB وHOST-RESOURCES-MIB: الواجهات، والمعالج، والذاكرة، والتخزين |
| `mikrotik` | معالج RouterOS، ودرجات الحرارة، والمراوح، ومصادر الطاقة |
| `synology` | حالة الأقراص والوحدات وRAID |
| ASUSTOR (يُكتشف) | درجات الحرارة، والمراوح، وحالة الأقراص ودرجة حرارتها، وحالة الوحدات واستخدامها؛ وفحصا `snmp.disk.health` و`snmp.volume.health` |
| `printer` | حالة الطابعة ومستويات المستلزمات |
| `ups` | UPS-MIB: شحن البطارية، ومدة التشغيل، وحمل الخرج |

## المقاييس والفحوص

| المقياس | الوحدة |
|---|---|
| `snmp.ifBandwidthIn`، `.ifBandwidthOut` | بايت في الثانية |
| `snmp.ifBandwidthInUsage`، `.OutUsage` | نسبة مئوية من سرعة الواجهة |
| `snmp.ifInErrors`، `.ifOutErrors`، `.ifInDiscards`، `.ifOutDiscards` | حزم في الثانية |
| `snmp.ifOperStatus`، `snmp.ifAdminStatus` | حالة |
| `snmp.cpu.usage`، `snmp.memory.usage`، `snmp.storage.usage` | نسبة مئوية |
| `snmp.temperature`، `snmp.fan.speed`، `snmp.psu.status` | درجات، دورة في الدقيقة، حالة |
| `snmp.ups.battery.charge`، `.runtime`، `.load` | نسبة مئوية، ثوان |
| `snmp.sysUpTimeInstance`، `snmp.poll.duration` | ثوان، ميلي ثانية |

الفحوص:

- `snmp.can_poll`: حرج عندما يتوقف الجهاز عن الاستجابة؛
- `snmp.interface.status`: حرج لواجهة مفعّلة إداريًا لكنها معطلة فعليًا. ومع `interface_down: seen` (الافتراضي)، لا تُحتسب إلا واجهة سبق أن شوهدت تعمل: فيبقى منفذ المبدل الحر سليمًا. أما `always` فتطبّق القاعدة على كل واجهة مفعّلة.

## الفخاخ (Traps)

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

يتحول كل فخ v1 أو v2c مستلم إلى حدث (`source:snmp type:snmp_trap`)، بحد أقصى 60 في الدقيقة. ويمكن لمراقب "حدث" أن يُنبّه عليها.

## في الواجهة

- تُرشِّح **البنية التحتية** حسب النوع (الخوادم أو أجهزة الشبكة). وتعرض صفحة الجهاز هويته وواجهاته في جدول: الاسم، والاسم المستعار، والحالة، والسرعة، والإنتاجية، والأخطاء، مع مخططات صغيرة.
- تسرد **الإعدادات › الأجهزة** الأجهزة المرصودة، والوكيل الذي يستعلم عنها، وآخر اتصال لها.
- تعرض خريطة الشبكة الأجهزة على شكل عُقد.

قوالب الفهرس (عائلة **الشبكة**): واجهة شبكة معطلة، وجهاز لا يمكن الوصول إليه.
