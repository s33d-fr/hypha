---
id: agent-linux
path: /ar/docs/agent-linux/
title: تثبيت الوكيل على Linux
nav: Linux
section: تثبيت الوكيل
order: 10
updated: 2026-11-19
description: ثبّت hypha-agent على Linux بأمر واحد، أو من حزم .deb و.rpm؛ وتحقق منه وحدّثه وألغِ تثبيته.
lead: ملف تنفيذي واحد دون أي تبعية، لمعماريتي amd64 وarm64. يعمل كخدمة systemd ويستهلك أقل من واحد بالمئة من نواة.
---
## المتطلبات

- توزيعة بها systemd، على amd64 أو arm64 (Debian وUbuntu وRed Hat وRocky وAlma وFedora وRaspberry Pi OS بنظام 64 بت…).
- وصول HTTPS صادر إلى `hypha.s33d.fr`، مباشرة أو عبر وكيل وسيط (proxy). لا يفتح الوكيل أي منفذ على المضيف.
- مفتاح استقبال: **الإعدادات › مفاتيح API**، أو زر **إنشاء مفتاح وإدراجه** في صفحة **تثبيت الوكيل**.

## التثبيت بأمر واحد

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

ينزّل النص البرمجي الملف التنفيذي الخاص بمعماريتك، ويتحقق من مجموعه SHA-256، ويكتب `/etc/hypha/hypha.yaml` (بالصلاحية 600)، ويثبّت وحدة `hypha-agent.service` ويشغّلها. ولا يطرح أي سؤال ويمكن تشغيله مجددًا: فالإصدار نفسه لا يعيد تشغيل الخدمة.

المتغيرات المقبولة:

| المتغير | الغرض |
|---|---|
| `HYPHA_API_KEY` | مفتاح الاستقبال، مطلوب عند أول تثبيت |
| `HYPHA_URL` | الخادم المستهدف، `https://hypha.s33d.fr` افتراضيًا؛ وعنوانك الخاص عند الاستضافة الذاتية |
| `HYPHA_TAGS` | وسوم تُضاف إلى كل ما يرسله الوكيل: `env:prod,role:web` أو `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | اسم المضيف في HYPHA (اسم النظام افتراضيًا) |
| `HYPHA_LANG` | لغة السجل المحلي والسطر أوامر للوكيل (`en`, `de`, `ja`…)، تُحدَّد عند إنشاء الملف؛ الأمر المعروض في **الإعدادات › تثبيت الوكيل** يستخدم لغة الواجهة؛ `fr` افتراضيًا |
| `HYPHA_FORCE_CONF` | تعيد `1` كتابة `api_key` و`url` في إعدادات موجودة |
| `HYPHA_TLS_PIN` | خادم مستضاف ذاتيًا بشهادة موقّعة ذاتيًا أو من سلطة داخلية: بصمة `sha256//…` لمفتاحه العام، تظهر في **الإعدادات › تثبيت الوكيل**؛ وتتحقق منها التنزيلات وتحتفظ بها الإعدادات (`tls_pin`) |

لا يسري `HYPHA_TAGS` و`HYPHA_HOSTNAME` إلا عند إنشاء الملف: فلا تُعاد كتابة إعدادات موجودة أبدًا، باستثناء `api_key` و`url` مع `HYPHA_FORCE_CONF=1`.

## التثبيت من حزمة

تُنشر حزم `.deb` و`.rpm` إلى جانب الملف التنفيذي، تحت [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

تثبّت الحزمة ملف الإعدادات النموذجي. اضبط `api_key` في `/etc/hypha/hypha.yaml`، ثم:

```bash
sudo systemctl start hypha-agent
```

يُحدَّث الوكيل المثبَّت من حزمة بواسطة مدير الحزم؛ ويرفض النص البرمجي للتثبيت حينئذ استبداله.

## التحقق

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

يظهر المضيف في **البنية التحتية** خلال دقيقة. وتعرض **الإعدادات › الوكلاء** إصداره وحالة كل مُجمِّع وآخر خطأ.

## ما الذي يجمعه الوكيل افتراضيًا

- مقاييس النظام كل 15 ثانية: المعالج، والذاكرة، والتبديل swap، والأقراص، والإدخال/الإخراج، والشبكة، والحمل، والعمليات.
- سجل systemd (`journalctl`)، ويُستأنف بعد آخر إرسال ناجح.
- لقطة للعمليات واتصالات الشبكة كل دقيقة.
- حاويات Docker إذا وُجد `/var/run/docker.sock`.
- جرد العتاد والبرامج عند البدء، ثم كل 6 ساعات.
- وحدات systemd الفاشلة والمؤقتات المتأخرة، والتحديثات المعلقة، والساعة، والشهادات، والحساسات وأقراص SMART عند توفر الأدوات.
- البرامج المكتشفة: PostgreSQL وMySQL وRedis وnginx وHAProxy وPostfix و[التكاملات](/ar/docs/integrations/) الأخرى.

كل شيء يُضبط في `/etc/hypha/hypha.yaml` و`/etc/hypha/conf.d/*.yaml`: انظر [مرجع الإعدادات](/ar/docs/configuration/).

## الصلاحيات والاستهلاك

- يعمل الوكيل بصلاحية `root` ليقرأ كل السجلات و`/proc` الخاص بكل عملية.
- تقوّيه وحدة systemd: `/usr` و`/boot` و`/etc` للقراءة فقط بالنسبة إليه، و`/home` للقراءة فقط، و`/tmp` خاص، ولا رفع للصلاحيات؛ ولا يكتب إلا تحت `/var/lib/hypha`.
- أولوية منخفضة (`Nice=10`، وفئة إدخال/إخراج خاملة) وحدود في حالة الخروج عن السيطرة: 25% من نواة واحدة، و256 ميغابايت من الذاكرة.
- إذا تعذّر الوصول إلى الخادم، تنتظر الإرسالات في مخزن مؤقت على القرص (256 ميغابايت افتراضيًا)، ثم تخرج مجددًا.

## التحديث

- النص البرمجي: شغّل أمر التثبيت مجددًا؛ ولا يعيد تشغيل الخدمة إلا إصدار جديد.
- تلقائي: مع `auto_update: true`، يتبع الوكيل الإصدار المستهدف المحدد في **الإعدادات › الوكلاء** ويتحقق من توقيع كل ملف تنفيذي. انظر [الأسطول والتحديثات](/ar/docs/fleet/).
- الحزمة: `apt upgrade` أو `dnf upgrade` بعد تنزيل الحزمة الجديدة.

## إلغاء التثبيت

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

تُحفظ الإعدادات (`/etc/hypha`) والحالة (`/var/lib/hypha`). ولمسح كل شيء: `sudo rm -rf /etc/hypha /var/lib/hypha`. ويُزال الوكيل المثبَّت من حزمة بـ `apt remove hypha-agent` أو `dnf remove hypha-agent`.
