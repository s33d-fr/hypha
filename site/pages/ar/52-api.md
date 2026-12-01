---
id: api
path: /ar/docs/api/
title: واجهة HYPHA البرمجية (API)
nav: API
section: الإدارة
order: 52
updated: 2026-11-19
description: واجهة HYPHA البرمجية REST: المصادقة بالمفاتيح، وإدخال البيانات، وOpenTelemetry، وأحداث النشر، والمراقبون، وفترات الصيانة، والمقاييس، والسجلات، والإجراءات.
lead: كل ما تفعله الواجهة يمر عبر API بتنسيق JSON. ويكفي مفتاح تطبيق لأتمتته.
---
## المصادقة

| الاستخدام | المفتاح | الترويسة |
|---|---|---|
| القراءة والكتابة كما في الواجهة | تطبيق | `X-Hypha-App-Key: hph_…` |
| إرسال البيانات | استقبال | `X-Hypha-Api-Key: hph_…` (OTLP: وأيضًا `Authorization: Bearer hph_…`) |

تُنشأ المفاتيح في **الإعدادات › مفاتيح API** (انظر [الحسابات والأدوار](/ar/docs/accounts-and-roles/)). يعمل مفتاح التطبيق بدور صاحبه. العنوان الأساسي: `https://hypha.s33d.fr/api/v1` (وعند الاستضافة الذاتية، عنوانك الخاص).

## الاصطلاحات

- أجسام الطلبات والاستجابات بتنسيق JSON؛ والطوابع الزمنية بالميلي ثانية بتوقيت Unix (`ts` و`from` و`to`). وبدون `from` أو `to`، تكون آخر ساعة.
- الخطأ: حالة HTTP و`{"error": "short_code", "detail": "readable sentence"}`.
- تعيد القائمة الفارغة `[]`؛ ويعيد كائن خارج مساحة العمل الخطأ 404 `not_found`.
- التصفح: `limit` (100 افتراضيًا، و1000 على الأكثر) و`cursor` عندما يتطلب الحجم ذلك.
- يعيد بلوغ حد الخطة الخطأ 402 `plan_limit` مع التفصيل.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## القراءة

| المسار | ما يعيده |
|---|---|
| `GET /hosts` | المضيفات وحالتها وقيمها خلال آخر دقيقتين (`?q=` و`?tag=key:value`) |
| `GET /hosts/{id}` | مضيف ووكيله وأحدث فحوصه |
| `GET /problems` | المجموعات غير السليمة، مرتبة حسب الأولوية |
| `GET /monitors`، `GET /monitors/{id}/history` | المراقبون وسجل مراقب |
| `POST /metrics/query` | سلاسل استعلام واحد أو أكثر، مع صيغ |
| `GET /logs/search` و`/logs/facets` و`/logs/histogram` و`/logs/patterns` | البحث في السجلات |
| `GET /apm/services` و`/apm/traces` و`/apm/traces/{trace_id}` | الخدمات، والتتبعات، وتفاصيل التتبع |
| `GET /inventory`، `/inventory/packages?name=openssl&version_lt=3.5.2` | الجرد والبحث عن الحزم على مستوى الأسطول |
| `GET /certificates` | الشهادات المجموعة، مرتبة حسب الانتهاء |
| `GET /usage` | الاستخدام لكل يوم |

مثال على استعلام مقياس:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## الكتابة

| المسار | التأثير |
|---|---|
| `POST /monitors` و`PUT /monitors/{id}` و`DELETE /monitors/{id}` | المراقبون |
| `POST /monitors/from-template` | مراقب من قالب: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | كتم حتى `until` (ميلي ثانية) أو إلى أجل غير مسمى (`null`) |
| `POST /monitors/{id}/groups/ack` | الإقرار بمجموعة، مع تعليق |
| `POST /downtimes` | فترة صيانة؛ يبدأ `{"duration_s": 3600, "scope": {…}}` فورًا |
| `POST /incidents`، `POST /incidents/from-alert` | الحوادث |
| `POST /synthetics`، `POST /synthetics/{id}/run` | الاختبارات الاصطناعية، وتشغيل فوري |
| `POST /dashboards`، `POST /dashboards/import` | لوحات المعلومات |
| `POST /actions`، `POST /actions/{id}/approve` | اقتراح إجراء عن بُعد واعتماده |
| `POST /explain` | شرح بالذكاء الاصطناعي: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`؛ ويمكن أن يكون `kind` أيضًا `host` أو `log` أو `trace` أو `error` |

## الأحداث

يظهر الحدث على الخط الزمني، ويُعرض فوق المخططات ويمكنه إطلاق مراقب. مثال، في نهاية عملية نشر:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

تعرض مخططات APM وصفحة الخدمة أحداث `source:deploy` فوقها.

## إرسال البيانات

| المسار | المحتوى |
|---|---|
| `POST /api/v1/intake/metrics` و`/logs` و`/checks` و`/events` و`/host`… | بروتوكول الوكيل (جسم JSON، وgzip مقبول، و10 ميغابايت على الأكثر) |
| `POST /v1/traces` و`/v1/metrics` و`/v1/logs` | OpenTelemetry (OTLP/HTTP، بتنسيق protobuf أو JSON) |
| `POST /api/v1/intake/rum?token=…` | المتصفح (نص RUM البرمجي) |

لتطبيقاتك الخاصة، فضّل OpenTelemetry أو StatsD عبر الوكيل: انظر [التتبعات](/ar/docs/traces/) و[التكاملات](/ar/docs/integrations/). يقبل الخادم طوابع زمنية من 14 يومًا في الماضي إلى 10 دقائق في المستقبل.

استجابات الإدخال: `202 {"status":"ok","accepted":N,"dropped":M}`؛ 401 مفتاح مجهول؛ 403 مفتاح ملغى أو مفتاح تطبيق؛ 413 جسم كبير جدًا؛ 429 تجاوز المعدل؛ 402 حد الخطة.

## الصفحات العامة

- `GET /api/public/status/{slug}`: حالة صفحة حالة منشورة، دون مصادقة.
- `GET /api/public/dashboards/{token}`: لوحة معلومات مشاركة للقراءة فقط.
