---
id: agent-macos
path: /ar/docs/agent-macos/
title: تثبيت الوكيل على macOS
nav: macOS
section: تثبيت الوكيل
order: 11
updated: 2026-12-04
description: ثبّت hypha-agent على macOS بأمر واحد، كخدمة خلفية (daemon) تابعة لـ launchd؛ ما الذي يجمعه، وتحقق منه وحدّثه وألغِ تثبيته.
lead: الوكيل نفسه، كخدمة خلفية تابعة لـ launchd، لأجهزة Mac بشريحة Apple وأجهزة Mac بمعالج Intel.
---
## المتطلبات

- جهاز Mac بشريحة Apple (arm64) أو بمعالج Intel (amd64). وتحت Rosetta، يختار النص البرمجي رغم ذلك الملف التنفيذي arm64.
- حساب مسؤول (`sudo`).
- اتصال HTTPS صادر إلى `hypha.s33d.fr`. لا يفتح الوكيل أي منفذ شبكي.
- مفتاح استقبال: **الإعدادات › مفاتيح API**، أو زر **إنشاء مفتاح وإدراجه** في صفحة **تثبيت الوكيل**.

## التثبيت بأمر واحد

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

ينزّل النص البرمجي الملف التنفيذي، ويتحقق من مجموعه SHA-256، ويكتب `/etc/hypha/hypha.yaml` (بالصلاحية 600)، ويثبّت الخدمة الخلفية `fr.s33d.hypha-agent` في `/Library/LaunchDaemons`، ثم يشغّلها. وتعمل `HYPHA_URL` و`HYPHA_TAGS` و`HYPHA_HOSTNAME` و`HYPHA_LANG` و`HYPHA_FORCE_CONF` و`HYPHA_TLS_PIN` كما في [Linux](/ar/docs/agent-linux/).

| المسار | المحتوى |
|---|---|
| `/usr/local/bin/hypha-agent` | الملف التنفيذي |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | الإعدادات |
| `/var/lib/hypha` | الحالة ومخزن الإرسال المؤقت |
| `/var/log/hypha-agent.log` | سجل الوكيل، الذي يدوّره بنفسه عند 10 ميغابايت |

بما أن الملف التنفيذي يُنزَّل عبر `curl`، فإنه لا يحمل سمة الحجر (quarantine): لا يوقفه Gatekeeper.

## التحقق

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## ما الذي يجمعه الوكيل على macOS

- مقاييس النظام كل 15 ثانية: المعالج، والذاكرة، والتبديل swap، ووحدات التخزين، والإدخال/الإخراج، والشبكة، والحمل، والعمليات، والواصفات المفتوحة. يُقرأ استخدام القرص على `/System/Volumes/Data`: وتُستبعد وحدات التخزين التي يركّبها macOS لنفسه (النظام المختوم، وVM، وPreboot…).
- لقطة للعمليات واتصالات الشبكة كل دقيقة.
- جرد عند البدء، ثم كل 6 ساعات: الطراز، والرقم التسلسلي، والبرنامج الثابت، والشريحة، والذاكرة، وأقراص NVMe وSATA (`system_profiler`)، وإصدار macOS، وصيغ Homebrew (formulae) وcasks، والتطبيقات في `/Applications`.
- التحديثات المعلّقة: القائمة التي يحتفظ بها macOS بعد تحققه الخاص. لا يستعلم الوكيل من Apple أبدًا.
- الخدمات الخلفية لـ launchd: خدمة خلفية تابعة لطرف ثالث في `/Library/LaunchDaemons` يجب أن تبقى قيد التشغيل (`KeepAlive`) وتوجد متوقفة في قراءتين متتاليتين تضع الفحص `launchd.job` في حالة حرجة. يضيف `checks.launchd_jobs` خدمات خلفية يُبلَّغ عن حالتها عند كل قراءة. ولا تُراقَب الخدمات الخلفية الخاصة بـ Apple.
- المنافذ المُصغية على الشبكة (الفحص `defense.listeners`) والبرامج المكتشفة، كما في Linux.

ما لا يراه الوكيل على macOS: السجل الموحّد (لا جمع لسجلات النظام، ولا إحصاء لإخفاقات المصادقة)، وانتظار القرص (`iowait`)، وما إذا كانت إعادة التشغيل لازمة بعد تحديث، وهو ما لا ينشره macOS. ولا توجد الإجراءات عن بُعد (إعادة تشغيل خدمة) مع launchd.

## التحديث

- النص البرمجي: شغّل أمر التثبيت مجددًا؛ ولا يعيد تشغيل الخدمة الخلفية إلا إصدار جديد.
- تلقائي: مع `auto_update: true`، يتبع الوكيل الإصدار المستهدف المحدد في **الإعدادات › الوكلاء**، ويتحقق من توقيع الملف التنفيذي، ويستبدله ثم يخرج؛ ويشغّل launchd الملف الجديد. انظر [الأسطول والتحديثات](/ar/docs/fleet/).

## إلغاء التثبيت

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

تُزال الخدمة الخلفية والملف التنفيذي؛ وتبقى الإعدادات والحالة والسجل. ولمسح كل شيء: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
