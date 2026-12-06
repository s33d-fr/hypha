---
id: agent-windows
path: /ar/docs/agent-windows/
title: تثبيت الوكيل على Windows
nav: Windows
section: تثبيت الوكيل
order: 11
updated: 2026-11-19
description: ثبّت hypha-agent على Windows وWindows Server بأمر PowerShell واحد؛ الخدمة، وسجلات الأحداث، والتحديث، وإلغاء التثبيت.
lead: خدمة Windows باسم "Hypha Agent" تقرأ عدّادات الأداء وسجلات الأحداث والخدمات.
---
## المتطلبات

- Windows Server 2016 أو أحدث، أو Windows 10 و11، بنظام 64 بت (amd64).
- PowerShell مشغَّل **كمسؤول**.
- وصول HTTPS صادر إلى `hypha.s33d.fr`. لا يفتح الوكيل أي منفذ.
- مفتاح استقبال (**الإعدادات › مفاتيح API**).

## التثبيت بأمر واحد

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

يفعّل بدء السطر TLS 1.2، الذي لا يتوفر افتراضيًا في PowerShell 5.1 على Windows Server 2016 و2019. وتعطي صفحة **الإعدادات › تثبيت الوكيل** هذا الأمر جاهزًا للصق.

ينزّل النص البرمجي `hypha-agent.exe` إلى `C:\Program Files\Hypha`، ويتحقق من مجموعه SHA-256، ويكتب `C:\ProgramData\Hypha\hypha.yaml`، ثم يثبّت خدمة **Hypha Agent** (الاسم المختصر `HyphaAgent`) ويشغّلها، بتشغيل تلقائي وحساب LocalSystem، وتُعاد عند الفشل.

تعمل المتغيرات `HYPHA_URL` و`HYPHA_TAGS` و`HYPHA_HOSTNAME` و`HYPHA_LANG` و`HYPHA_FORCE_CONF` و`HYPHA_TLS_PIN` (عبر `curl.exe`، على Windows Server 2019 وما بعده) كما على [Linux](/ar/docs/agent-linux/).

## التحقق

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## ما الذي يجمعه الوكيل افتراضيًا

- المعالج، والذاكرة (بما فيها الذاكرة الملتزم بها)، وملف الصفحات، والأقراص، والإدخال/الإخراج، والشبكة، والعمليات.
- سجلا الأحداث **System** و**Application** (تُحدَّد القائمة وتُرشَّح بـ `logs.windows_eventlog`، انظر [Windows](/ar/docs/windows/)).
- عدّادات الأداء واستعلامات WMI التي تختارها، ووحدات تحكم نطاق Active Directory وخوادم DNS: انظر [Windows](/ar/docs/windows/).
- الخدمات: يُبلَّغ عن الخدمة التلقائية المتوقفة على Windows Server. وتُستثنى خدمات التحديث المعروفة بتوقفها من تلقاء نفسها؛ أضف خدماتك في `checks.windows_services_exclude`.
- تحديثات Windows المعلقة، والساعة (`w32tm`)، وشهادات مخزن الحاسوب.
- IIS وSQL Server وExchange وHyper-V عند وجودها. انظر [التكاملات](/ar/docs/integrations/) و[المحاكاة الافتراضية](/ar/docs/virtualization/).

في إصدار سطح المكتب، لا يُبلَّغ افتراضيًا عن الخدمات المتوقفة: اضبط `checks.windows_auto_services: always` لمتابعتها.

## برامج مكافحة الفيروسات

تحتجز بعض منتجات مكافحة الفيروسات أول تشغيل لملف تنفيذي لا تعرفه أو ترفضه. إذا فشل تثبيت أو تحديث برسالة "Access denied"، فاسمح بـ `C:\Program Files\Hypha\hypha-agent.exe`. وأثناء التحديث التلقائي، ينتظر الوكيل حتى 3 دقائق ليستجيب الملف التنفيذي الجديد؛ وإلا يحتفظ بالقديم ويعيد المحاولة بعد ساعة، ثلاث مرات على الأكثر.

## التحديث

شغّل أمر التثبيت مجددًا، أو دع الأسطول يحدّث نفسه بـ `auto_update: true`: انظر [الأسطول والتحديثات](/ar/docs/fleet/).

## إلغاء التثبيت

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

تُزال الخدمة والملف التنفيذي. ويبقى `C:\ProgramData\Hypha` (الإعدادات والحالة) في مكانه.
