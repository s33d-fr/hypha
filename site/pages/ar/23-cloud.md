---
id: cloud
path: /ar/docs/cloud/
title: AWS وAzure وGoogle Cloud وOVHcloud وScaleway
nav: السحابات
section: التكاملات
order: 23
updated: 2026-11-19
description: موصّلات HYPHA السحابية للقراءة فقط: نُسخ AWS EC2 وأقراص EBS وإنذارات CloudWatch، والأجهزة الافتراضية في Azure وResource Health، وCompute Engine، وخوادم OVHcloud، ونُسخ Scaleway وElastic Metal.
lead: يقرأ وكيل واجهة API الخاصة بالمزوّد بحساب للقراءة فقط. وتصبح النُّسخ موارد في HYPHA، إلى جانب مضيفاتك.
---
## كيف يعمل

- يعمل الموصّل في وكيل من اختيارك: ولا يحتاج إلا إلى وصول صادر إلى واجهة API الخاصة بالمزوّد.
- يُفعَّل بمجرد ضبط بيانات اعتماده. احتفظ بها في ملف `conf.d` مخصص لـ root (600).
- تصبح كل نسخة أو خادم **مورد سحابة**: مضيفًا دون وكيل، مرتبطًا بالوكيل الذي يستعلم عنه، مع حالته لدى المزوّد وفحوصه.
- إذا كان وكيل HYPHA يعمل أيضًا داخل النسخة، فإن HYPHA تطابق الاثنين (الرقم التسلسلي نفسه، أو العنوان العام نفسه) وتعرض سطرًا واحدًا. وتعرض صفحة المضيف حينئذ "مرصود بواسطة الموصّلات".
- عدة حسابات أو مشاريع: قائمة `instances` (انظر [الإعدادات](/ar/docs/configuration/)).
- ينشر كل موصّل `<name>.can_connect`. ويتضمن فهرس المراقبين قالب "فشل الموصّل" لكل مزوّد.

## AWS

يقرأ EC2 وEBS وإنذارات CloudWatch وهوية الحساب، عبر سياسة IAM للقراءة فقط:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["ec2:DescribeInstances", "ec2:DescribeInstanceStatus", "ec2:DescribeVolumes",
               "cloudwatch:DescribeAlarms", "sts:GetCallerIdentity"],
    "Resource": "*"
  }]
}
```

```yaml
integrations:
  aws:
    access_key_id: AKIA…
    secret_access_key: "…"
    regions: [eu-west-3, eu-central-1]
    interval: 5m
    metrics: false
```

- النُّسخ: الحالة، والنوع، والعناوين، وفحوص حالة EC2 والأحداث المجدولة (`aws.ec2.status`).
- أقراص EBS المعطوبة (`aws.ebs.volume`)، وإنذارات CloudWatch في حالة إنذار (`aws.cloudwatch.alarm`).
- يضيف `metrics: true` معالج النسخ عبر `cloudwatch:GetMetricData` (أضفه إلى السياسة). وتفوتر AWS هذا الاستدعاء على حسابك: لذلك يبقى معطلًا افتراضيًا.

## Azure

كيان خدمة (service principal) بالدور **Reader** على كل اشتراك مراقَب:

```bash
az ad sp create-for-rbac --name hypha-lecture --role Reader --scopes /subscriptions/<subscription-id>
```

```yaml
integrations:
  azure:
    tenant_id: "…"
    client_id: "…"
    client_secret: "…"
    subscriptions: ["<subscription-id>"]
```

- الأجهزة الافتراضية: الحجم، والنظام، وحالة التشغيل، والعناوين (الواجهات وعناوين IP العامة).
- السلامة كما تراها Azure (Resource Health): فحص `azure.vm.health`. والجهاز الافتراضي الذي ألغى مالكه تخصيصه ليس عطلًا.
- تنبيهات Azure Monitor المُطلَقة: فحص واحد لكل اشتراك، ويعود أخضر فور عدم وجود أي تنبيه نشط.

## Google Cloud

حساب خدمة بالدور **Compute Viewer** (`roles/compute.viewer`) ومفتاحه JSON، في ملف منفصل:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

النُّسخ في كل منطقة من المشروع: الحالة، والنوع، والعناوين (`gcp.instance.status`). وتصبح النسخة التي تصلحها Google (`REPAIRING`) حرجة.

## OVHcloud

تطبيق API من OVHcloud ومفتاح "consumer" مقيَّد بالقراءة: صلاحيات `GET` على `/dedicated/server*` و`/ip*` و`/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

ما لا يستطيع وكيل الجهاز رؤيته:

- حالة كل خادم مخصص كما تراها OVHcloud (`ovh.dedicated_server.state`)؛
- عناوين IP المحظورة بسبب البريد المزعج (`ovh.ip.spam`) أو الاختراق (`ovh.ip.antihack`)؛
- عمليات التخفيف الجارية من DDoS (`ovh.ip.mitigation`)؛
- انتهاء صلاحية الخدمات والنطاقات (`ovh.service.renewal` و`ovh.service.days_left`)، وتُقرأ كل 6 ساعات؛
- تدخلات OVHcloud ومهامها على خوادمك، كأحداث.

لا تصدر إلا طلبات `GET`، بفاصل 200 ملّي ثانية؛ و5 دقائق على الأقل بين دورتين.

## Scaleway

مفتاح API لعضو IAM بالصلاحيتين `InstancesReadOnly` و`ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

لكل منطقة: النُّسخ (الحالة، والقفل، والصيانة المجدولة) وخوادم Elastic Metal (الحالة، واستجابة ping من Scaleway).

## الكلفة

- لدى المزوّد: قراءات EC2 وSTS وAzure Resource Manager وCompute Engine غير مفوترة؛ وفي AWS، يدخل `DescribeAlarms` ضمن حجم طلبات CloudWatch الشهري المجاني، أما `metrics: true` فمفوتر. راجع شروط مزوّدك.
- لدى HYPHA: يُحتسب كل مورد يقرؤه موصّل كجهاز. انظر [الأسعار](/ar/pricing/).
