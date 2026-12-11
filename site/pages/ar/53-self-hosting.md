---
id: self-hosting
path: /ar/docs/self-hosting/
title: الاستضافة الذاتية
nav: الاستضافة الذاتية
section: الإدارة
order: 53
updated: 2026-11-21
description: ثبّت HYPHA على خادمك الخاص بواسطة Docker Compose (خطة Libre): المتطلبات، والتثبيت، والحسابات، والذكاء الاصطناعي المحلي، والتحديث، والنسخ الاحتياطي. تبقى بياناتك عندك.
lead: البرنامج نفسه الذي يشغّل hypha.s33d.fr، على جهازك، مجانًا ودون حدود. تبقى مقاييسك وسجلاتك وتتبعاتك في قاعدة بيانات PostgreSQL الخاصة بك.
---
## المتطلبات

- خادم Linux بنظام 64 بت (amd64 أو arm64) مع Docker وDocker Compose.
- ذاكرة وقرص بحسب عدد المضيفات المراقبة ومدة الاحتفاظ بالسجلات.
- اسم DNS وشهادة TLS الخاصة به (`fullchain.pem` و`privkey.pem`)، أو، للتجربة، شهادة موقّعة ذاتيًا (انظر قسم «تجربة على شبكة محلية» أدناه). ولا يُنشر إلا منفذ HTTPS.

## التثبيت

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

املأ `.env`. القيم الأربع المطلوبة:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

ثبّت الشهادة، ثم ابدأ:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

عند أول بدء، تنشئ HYPHA قاعدة البيانات والمؤسسة (`HYPHA_ORG_NAME`) وحساب الإدارة (`HYPHA_ADMIN_LOGIN`، و`admin` افتراضيًا) وستة مراقبين أساسيين. افتح `HYPHA_PUBLIC_URL` وسجّل الدخول.

ثم ثبّت الوكلاء من **الإعدادات › تثبيت الوكيل**: ينزّل الأمر الوكيل من خادمك ويربطه به (`HYPHA_URL`).

## تجربة على شبكة محلية

دون اسم DNS أو سلطة شهادات، تكفي شهادة موقّعة ذاتيًا لعنوان الخادم (هنا `192.0.2.20`، استبدله بعنوانك):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

يصبح `HYPHA_PUBLIC_URL` حينئذ `https://192.0.2.20`. وسينبّه متصفحك إلى هذه الشهادة عند أول زيارة. وتتعرف عليها صفحة **الإعدادات › تثبيت الوكيل**: فتثبّت أوامرها المفتاح العام لخادمك (`HYPHA_TLS_PIN`)، ويتحقق منه المثبِّت ثم الوكيل عند كل اتصال. وعلى Windows، ينزّل الأمر بواسطة `curl.exe`، المضمَّن منذ Windows Server 2019 وWindows 10 1803.

لتجديد هذه الشهادة دون المساس بالوكلاء، احتفظ بالمفتاح نفسه: `-key certs/privkey.pem` بدل `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`، ثم `docker compose restart nginx`.

## ما الذي تحتويه الحزمة

| الخدمة | الدور |
|---|---|
| `db` | PostgreSQL 18؛ البيانات في وحدة التخزين `hypha-db` |
| `migrate` | يحدّث المخطط، ثم يتوقف |
| `api` | واجهة HYPHA البرمجية واستقبال بيانات الوكلاء |
| `worker` | المراقبون، والاختبارات الاصطناعية، والإشعارات، وأقسام قاعدة البيانات |
| `nginx` | الواجهة، والملفات التنفيذية الموقّعة للوكلاء، والمنفذ الوحيد المنشور (HTTPS) |

الصور العامة: `registre-vm.s33d.fr/hypha/server` و`registre-vm.s33d.fr/hypha/web`، لمعماريتي amd64 وarm64.

## إعدادات مفيدة

| المتغير | الغرض |
|---|---|
| `HYPHA_SMTP_HOST` و`_PORT` و`_USER` و`_PASSWORD` و`_FROM` و`_SECURITY` | إرسال التنبيهات بالبريد الإلكتروني |
| `HYPHA_OIDC_ISSUER` و`_CLIENT_ID` و`_CLIENT_SECRET` | تسجيل الدخول عبر OpenID Connect، بالإضافة إلى الحسابات المحلية؛ ولا يدخل إلا الحسابات المدعوة |
| `HYPHA_VAPID_PRIVATE_KEY` و`HYPHA_VAPID_SUBJECT` | الإشعارات الفورية إلى الهواتف والحواسيب: مفتاح يُولَّد بـ `docker compose exec api python -m hypha vapid-key` (انظر [تطبيق الجوال](/ar/docs/mobile-app/))؛ وإن كان فارغًا، تُعطَّل القناة |
| `HYPHA_PUSH_RELAY` | إشعارات تطبيقات HYPHA على iPhone وAndroid: القيمة `https://hypha.s33d.fr` تمرّرها عبر مُرحِّل S33D، الذي يتلقّى تذكرة جهاز وإشعارًا مشفّرًا من طرف إلى طرف لا يستطيع قراءته؛ إذا تُرك فارغًا (الافتراضي) تتوقف هذه الإشعارات، ويبقى تسجيل الدخول والتصفح من التطبيقات متاحين |
| `HYPHA_LLM_URL` و`HYPHA_LLM_MODEL` | خادم النماذج الخاص بك من طراز Ollama، الذي يمكن الوصول إليه من حاوية `api`، واسم النموذج عليه، لشرح الأعطال وتحليلات ما بعد الحادث؛ وإن كان فارغًا، تُعطَّل الميزة |
| `HYPHA_LLM_TIMEOUT_S` | أقصى انتظار لإجابة النموذج، بالثواني (90 افتراضيًا)؛ ومن دون GPU، يستغرق نموذج صغير عدة دقائق لقراءة سياق عطل: 600 (و900 على الأكثر خلف nginx الحزمة) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | السماح للاختبارات الاصطناعية وwebhooks بالتوجه إلى عناوين داخلية |
| `HYPHA_LOG_LEVEL` | مستوى سجل الخادم |
| `HYPHA_OTEL_ENDPOINT` و`HYPHA_OTEL_SAMPLE` | تتبعات الخادم نفسه، عبر مرحّل OTLP لوكيل |

## الحسابات

عند الاستضافة الذاتية، تكون الحسابات محلية. أضفها من **الإعدادات › الأعضاء**، أو من سطر الأوامر:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## التحديث

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

تشغّل الخدمة `migrate` عمليات الترحيل قبل إعادة تشغيل API. وتقدّم الحزمة الملفات التنفيذية الموقّعة للوكلاء وتوقيعها: فتتحدّث وكلاؤك من خادمك (انظر [الأسطول والتحديثات](/ar/docs/fleet/)).

## النسخ الاحتياطي

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## التراخيص

يُوزَّع الخادم والواجهة بترخيص **AGPL v3**، والوكيل بترخيص **Apache 2.0**. لا حد في خطة Libre ولا فوترة. والدعم بأزمنة استجابة مضمونة جزء من خطة Entreprise للخدمة المستضافة.
