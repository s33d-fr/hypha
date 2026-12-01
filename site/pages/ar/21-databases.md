---
id: databases
path: /ar/docs/databases/
title: قواعد البيانات والذاكرات المؤقتة والطوابير ومحركات البحث
nav: قواعد البيانات
section: التكاملات
order: 21
updated: 2026-11-20
description: PostgreSQL وأكثر استعلاماته كلفة (DBM)، وMySQL وMariaDB، وRedis وValkey، وMemcached، وMongoDB، وRabbitMQ، وOpenSearch وElasticsearch، وPgBouncer، وProxySQL، وClickHouse، وCouchDB، وCouchbase، وSQL Server: الإعدادات والصلاحيات والمقاييس.
lead: يقرأ كل تكامل البرنامج بحساب مراقبة للقراءة فقط، أو عبر المقبس المحلي كلما أمكن.
---
## PostgreSQL

مفعّل افتراضيًا إذا وُجد المقبس `/var/run/postgresql/.s.PGSQL.5432`. يتصل الوكيل عبر هذا المقبس بصفة مستخدم النظام `postgres` (مصادقة `peer`، دون كلمة مرور)، في جلسة للقراءة فقط.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

المقاييس: الاتصالات ونسبتها من الحد الأقصى، والمعاملات المثبَّتة والمتراجَع عنها، والصفوف المقروءة والمكتوبة، وأحجام قواعد البيانات، ونسبة إصابة الذاكرة المؤقتة، والأقفال، والاستعلامات المنتظرة، وأطول استعلام، والجلسات الخاملة داخل معاملة، والكاتب الخلفي، ودور الأساسي أو النسخة المتماثلة، وتأخر النسخ المتماثل (`postgresql.replication_delay` و`postgresql.replication.wal_lag_bytes`).

### أكثر الاستعلامات كلفة (DBM)

إذا وُجد الامتداد `pg_stat_statements` في قاعدة البيانات `postgres`، يرسل الوكيل أكثر 50 استعلامًا كلفة (الزمن الإجمالي) كل 5 دقائق، مع النص المطبَّع الذي تعيده PostgreSQL. وتصنّفها صفحة **قواعد البيانات** حسب الزمن الإجمالي أو عدد الاستدعاءات أو الزمن المتوسط، مع نسبة إصابة الذاكرة المؤقتة واتجاه كل استعلام.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

يتحقق الوكيل من وجود الامتداد مرة كل ساعة: وبعد إنشائه، أعد تشغيل `hypha-agent` لرؤيته فورًا.

## MySQL وMariaDB

دون إعدادات، يتصل الوكيل بصفة `root` عبر المقبس المحلي `/run/mysqld/mysqld.sock` (مصادقة المقبس في حزم Debian وUbuntu). وإلا فبحساب مراقبة:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

المقاييس: الاتصالات (الحالية، والحد الأقصى، والنسبة المستخدمة، والمرفوضة، والمجهَضة)، والاستعلامات والاستعلامات البطيئة، والأوامر حسب النوع، والخيوط الجارية، والجداول المؤقتة على القرص، ومجمّع ذاكرة InnoDB، وانتظارات أقفال الصفوف، وأحجام قواعد البيانات، وتأخر النسخ المتماثل وحالته (`mysql.replication`).

## Redis وValkey

الأمر `INFO`، على `127.0.0.1:6379` افتراضيًا، أو مقبس Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

المقاييس: العملاء المتصلون والمحجوبون، والذاكرة المستخدمة، والحد، والتجزؤ، ومعدل إصابة الذاكرة المؤقتة، والمفاتيح، والمفاتيح المنتهية والمطرودة، والأوامر، وإنتاجية الشبكة، والنسخ المتماثل والنسخ المتماثلة، والحفظ على القرص (`redis.persistence`).

## Memcached

الأمر `stats` على `127.0.0.1:11211`: البايتات والحد، ومعدل إصابة get، وعمليات الطرد، والاتصالات والاتصالات المرفوضة، والعناصر، والخيوط.

## MongoDB

عنوان اتصال (URI)، `mongodb://127.0.0.1:27017` افتراضيًا. وعند تفعيل المصادقة، حساب بالدور `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

المقاييس: الاتصالات الحالية والمتاحة، والعمليات، وطوابير القراءة والكتابة، وذاكرة WiredTiger المؤقتة، والذاكرة المقيمة، وأحجام قواعد البيانات، وحالة مجموعة النسخ المتماثل وتأخرها.

## RabbitMQ

واجهة الإدارة (`http://127.0.0.1:15672`)، بحساب يحمل الوسم `monitoring` (دون حساب: `guest`، الذي لا يقبله RabbitMQ إلا من الجهاز نفسه).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

المقاييس: الاتصالات، والقنوات، والمستهلكون، والطوابير، والرسائل الجاهزة وغير المقرّ بها، ومعدلات النشر والتسليم والإقرار، وإنذارات العقدة (الذاكرة، والقرص، والواصفات) عبر فحص `rabbitmq.node`، والرسائل لكل طابور.

## OpenSearch وElasticsearch

واجهة REST للعقدة المحلية: يجد الوكيل العنوان الذي يستمع عليه المنفذ 9200، أو يستخدم `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

المقاييس: سلامة العنقود (`opensearch.cluster_health`)، والعقد، والشظايا النشطة والمُهيَّأة وغير المعيَّنة، والمهام المعلقة، وكومة JVM وجمع المهملات، واستخدام القرص، والمستندات، والفهرسة والبحث (المعدل، وزمن الاستجابة)، وعمليات الكتابة والبحث المرفوضة، وقواطع الدارة المنفلتة.

## SQL Server

على Windows، عبر عدّادات الأداء، عند وجود SQL Server: `mssql.buffer_cache_hit_ratio` و`mssql.batch_requests_per_s` و`mssql.user_connections`.

## PgBouncer

وحدة تحكم الإدارة (قاعدة البيانات `pgbouncer`)، بحساب مدرج في `stats_users` في `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

المقاييس: العملاء النشطون والمنتظرون، واتصالات الخادم النشطة والخاملة والمستخدمة والمختبَرة وقيد تسجيل الدخول، وأطول انتظار (`pgbouncer.pools.maxwait`) لكل قاعدة بيانات ومستخدم؛ والاستعلامات والمعاملات والبايتات المستلمة والمرسلة، ومتوسط أزمنة الاستعلام والمعاملة لكل قاعدة بيانات؛ والاتصالات وحجم المجمّع لكل قاعدة بيانات. فحصا `pgbouncer.can_connect` و`pgbouncer.database` (تحذير لقاعدة بيانات متوقفة مؤقتًا أو معطلة).

## ProxySQL

واجهة الإدارة (المنفذ 6032)، بحساب `admin-stats_credentials` (يقرأ جداول `stats` فقط):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

المقاييس: المعاملات النشطة، واتصالات العميل والخادم (المفتوحة، والمنشأة، والمجهَضة)، والاستعلامات والاستعلامات البطيئة، وزمن المعالجة، وذاكرة المخازن المؤقتة، وذاكرة الاستعلامات المؤقتة (معدل الإصابة)، والوصول المرفوض؛ ولكل خادم MySQL خلف ProxySQL (الوسمان `hostgroup` و`backend`): الاتصالات المستخدمة والحرة، والاتصالات الناجحة والفاشلة، والاستعلامات، والبايتات، وزمن الاستجابة. وفحص `proxysql.backend.status` واحد لكل خادم: ONLINE سليم، وOFFLINE_SOFT تحذير، وSHUNNED وOFFLINE_HARD حرج.

## ClickHouse

واجهة HTTP (`http://127.0.0.1:8123`)، والجداول `system.metrics` و`system.events` و`system.asynchronous_metrics`. يكفي حساب للقراءة فقط (`readonly = 1`)؛ ودون حساب، المستخدم `default`. وتنتقل الهوية في الترويستين `X-ClickHouse-User` و`X-ClickHouse-Key`، لا في العنوان أبدًا.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

المقاييس: الاستعلامات الجارية والمحسوبة والفاشلة (SELECT وINSERT منفصلان)، والمدة المتوسطة، والصفوف والبايتات المدرجة والمقروءة، وعمليات الإدراج المؤجلة والمرفوضة، وعمليات الدمج والتحوير، والاتصالات لكل بروتوكول، والذاكرة المتتبَّعة والمقيمة، والأجزاء لكل قسم (`clickhouse.part.max_per_partition`)، والنسخ المتماثلة للقراءة فقط، وتأخر النسخة المتماثلة وطابورها، وعدد قواعد البيانات والجداول والأجزاء، ومدة التشغيل.

## CouchDB

واجهة REST للعقدة (`/_node/_local/_stats` و`/_system` و`/_active_tasks`). يقصر CouchDB 3 هذه الصفحات على مسؤول الخادم: ويتوقع المسبار هذا الحساب.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

المقاييس: طلبات HTTP (بما فيها الطلبات المجمّعة وقراءات العروض)، والاستجابات لكل فئة حالة، وزمن الاستجابة (المتوسط وp95 وp99 والأقصى)، وقراءات المستندات وكتاباتها، وقواعد البيانات والملفات المفتوحة، والنسخ المتماثل الجاري والمعلق والمتعطل (`couchdb.couch_replicator.jobs.crashed`)، والمهام النشطة لكل نوع، وذاكرة Erlang وطابور التشغيل.

## Couchbase

واجهة REST للعنقود (المنفذ 8091)، بحساب "Read-Only Admin":

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

المقاييس: ذاكرة RAM وقرص العنقود (الإجماليات، والمستخدم، والحصص)، والعقد النشطة، والتوازن؛ ولكل عقدة: المعالج، والذاكرة، والعمليات، والعناصر؛ ولكل bucket: العمليات في الثانية، والعناصر، والذاكرة، والقرص، وحصة RAM المستخدمة (`couchbase.by_bucket.quota_percent_used`). وفحص `couchbase.node.health` واحد لكل عقدة: حرج إذا كانت خارج العنقود أو غير سليمة، وتحذير أثناء الإحماء.

## قوالب المراقبين

عائلات **قواعد البيانات** و**طوابير الرسائل** و**البحث** في الفهرس: لا يمكن الوصول إليها، ونسخ متماثل متوقف أو متأخر، واتصالات تكاد تشبع، وذاكرة Redis تكاد تمتلئ، وفشل حفظ Redis، وطابور RabbitMQ متنامٍ، وإنذار عقدة RabbitMQ، وعنقود OpenSearch متدهور، وكومة JVM مشبعة، وقرص عند العلامة العليا (watermark)، وعمليات كتابة مرفوضة؛ وعملاء PgBouncer منتظرون وانتظار طويل جدًا، وخادم MySQL أقصاه ProxySQL، وأجزاء ClickHouse كثيرة جدًا، ونسخة ClickHouse متماثلة للقراءة فقط، وفشل نسخ CouchDB المتماثل، وعقدة Couchbase متوقفة، وbucket في Couchbase يكاد يمتلئ.
