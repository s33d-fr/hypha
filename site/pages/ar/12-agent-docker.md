---
id: agent-docker
path: /ar/docs/agent-docker/
title: تشغيل الوكيل في حاوية Docker
nav: Docker
section: تثبيت الوكيل
order: 12
updated: 2026-11-19
description: شغّل hypha-agent في حاوية Docker تراقب المضيف وحاوياته؛ الأقراص، والصلاحيات، وملفات السجلات.
lead: تراقب صورة الوكيل المضيف الذي يشغّلها، وعملياته وشبكته وحاوياته.
---
## التشغيل

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

يعطي تبويب **Docker** في **الإعدادات › تثبيت الوكيل** الأمر مع الإصدار المنشور الحالي.

| الخيار | السبب |
|---|---|
| `--network host`، `--pid host` | رؤية شبكة المضيف وعملياته، لا شبكة الحاوية وعملياتها |
| `--cap-add SYS_PTRACE`، `apparmor=unconfined` | ربط كل اتصال بعمليته |
| `/proc` و`/sys` و`/` للقراءة فقط | مقاييس نظام المضيف وقرصه |
| `docker.sock` للقراءة فقط | قائمة الحاويات ومقاييسها |
| وحدة التخزين `hypha-agent` | هوية الوكيل ومخزن الإرسال المؤقت، محفوظان عبر إعادات التشغيل |

## متابعة ملفات السجلات

لا تقرأ الصورة سجل systemd الخاص بالمضيف: لذلك ثبّت الوكيل على المضيف ([Linux](/ar/docs/agent-linux/)). ولمتابعة الملفات، اربطها بالحاوية، ثم اربط إعدادات تصرّح بها:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

تتقدم `HYPHA_API_KEY` و`HYPHA_URL` الممرَّرتان بـ `-e` على الملف.

## ما الذي يتغير في الحاوية

- تأتي التحديثات مع الصورة (`docker pull` لإصدار جديد)، ولا تأتي أبدًا من الوكيل نفسه.
- الإجراءات عن بُعد على خدمات المضيف غير متاحة: فالصورة لا تحتوي على `systemctl`.
- تعمل الاختبارات الاصطناعية الخاصة وSNMP والجرد والتكاملات كما على مضيف؛ وتُربط إعداداتها في `/etc/hypha/conf.d/`.

## مرحّل OpenTelemetry وStatsD

مع `--network host`، تصل تطبيقات المضيف إلى مرحّل OTLP الخاص بالوكيل على `127.0.0.1:4318` وإلى StatsD على `127.0.0.1:8125/udp`. فعّل `otlp.enabled: true` في الإعدادات المربوطة. انظر [التتبعات](/ar/docs/traces/).
