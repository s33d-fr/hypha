---
id: databases
path: /tr/docs/databases/
title: Veritabanları, önbellekler, kuyruklar ve arama motorları
nav: Veritabanları
section: Entegrasyonlar
order: 21
updated: 2026-11-20
description: PostgreSQL ve en maliyetli sorguları (DBM), MySQL ve MariaDB, Redis ve Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch ve Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: ayarlar, izinler ve metrikler.
lead: Her entegrasyon yazılımı salt okunur bir izleme hesabıyla veya mümkünse yerel soket üzerinden okur.
---
## PostgreSQL

`/var/run/postgresql/.s.PGSQL.5432` soketi varsa varsayılan olarak açıktır. Ajan bu sokete `postgres` sistem kullanıcısı olarak (`peer` kimlik doğrulaması, parolasız), salt okunur bir oturumda bağlanır.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Metrikler: bağlantılar ve azami sayıdaki payları, onaylanan ve geri alınan işlemler, okunan ve yazılan satırlar, veritabanı boyutları, önbellek isabet oranı, kilitler, bekleyen sorgular, en uzun sorgu, işlem içinde boşta bekleyen oturumlar, background writer, birincil veya yineleme rolü, çoğaltma gecikmesi (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### En maliyetli sorgular (DBM)

`pg_stat_statements` uzantısı `postgres` veritabanında varsa ajan, en maliyetli 50 sorguyu (toplam süre) her 5 dakikada bir, PostgreSQL'in döndürdüğü normalleştirilmiş metinle gönderir. **Veritabanları** sayfası bunları toplam süreye, çağrı sayısına veya ortalama süreye göre sıralar; önbellek isabet oranını ve her sorgunun eğilimini gösterir.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Ajan uzantıyı saatte bir yeniden kontrol eder: oluşturduktan sonra hemen görmek için `hypha-agent` hizmetini yeniden başlatın.

## MySQL ve MariaDB

Ayar yapılmadığında ajan, yerel `/run/mysqld/mysqld.sock` soketi üzerinden `root` olarak bağlanır (Debian ve Ubuntu paketlerinin soket kimlik doğrulaması). Aksi halde bir izleme hesabı:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Metrikler: bağlantılar (mevcut, azami, kullanılan pay, reddedilen, yarıda kesilen), sorgular ve yavaş sorgular, türe göre komutlar, çalışan iş parçacıkları, diskteki geçici tablolar, InnoDB buffer pool, satır kilidi beklemeleri, veritabanı boyutları, çoğaltma gecikmesi ve durumu (`mysql.replication`).

## Redis ve Valkey

`INFO` komutu, varsayılan olarak `127.0.0.1:6379` üzerinde veya bir Unix soketi üzerinden.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Metrikler: bağlı ve engellenmiş istemciler, kullanılan bellek, sınır, parçalanma, önbellek isabet oranı, anahtarlar, süresi dolan ve tahliye edilen anahtarlar, komutlar, ağ verimi, çoğaltma ve yinelemeler, diske kalıcılık (`redis.persistence`).

## Memcached

`127.0.0.1:11211` üzerindeki `stats` komutu: bayt ve sınır, get isabet oranı, tahliyeler, bağlantılar ve reddedilen bağlantılar, öğeler, iş parçacıkları.

## MongoDB

Bir bağlantı URI'si, varsayılan olarak `mongodb://127.0.0.1:27017`. Kimlik doğrulama açıksa `clusterMonitor` rolüne sahip bir hesapla:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Metrikler: mevcut ve kullanılabilir bağlantılar, işlemler, okuma ve yazma kuyrukları, WiredTiger önbelleği, kalıcı bellek, veritabanı boyutları, replica set durumu ve gecikmesi.

## RabbitMQ

Yönetim API'si (`http://127.0.0.1:15672`), `monitoring` etiketine sahip bir hesapla (hesap yoksa: yalnızca makinenin kendisinden kabul edilen `guest`).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Metrikler: bağlantılar, kanallar, tüketiciler, kuyruklar, hazır ve onaylanmamış iletiler, yayımlama, teslim ve ack oranları, `rabbitmq.node` kontrolü üzerinden düğüm alarmları (bellek, disk, tanımlayıcılar), kuyruk başına iletiler.

## OpenSearch ve Elasticsearch

Yerel düğümün REST API'si: ajan, 9200 numaralı bağlantı noktasının dinlediği adresi bulur veya `url` kullanır.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Metrikler: küme sağlığı (`opensearch.cluster_health`), düğümler, etkin, başlatılan ve atanmamış parçalar (shard), bekleyen görevler, JVM yığını ve çöp toplama, disk kullanımı, belgeler, dizinleme ve arama (oran, gecikme), reddedilen yazma ve aramalar, devreye giren devre kesiciler (circuit breaker).

## SQL Server

Windows'ta, SQL Server mevcutsa performans sayaçları üzerinden: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Yönetim konsolu (`pgbouncer` veritabanı), `pgbouncer.ini` dosyasındaki `stats_users` içinde listelenen bir hesapla:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Metrikler: etkin ve bekleyen istemciler, etkin, boşta, kullanılan, test edilen ve oturum açan sunucu bağlantıları, veritabanı ve kullanıcı başına en uzun bekleme (`pgbouncer.pools.maxwait`); sorgular, işlemler, alınan ve gönderilen bayt, veritabanı başına ortalama sorgu ve işlem süreleri; veritabanı başına bağlantılar ve havuz boyutu. `pgbouncer.can_connect` ve `pgbouncer.database` kontrolleri (duraklatılmış veya devre dışı bir veritabanı için uyarı).

## ProxySQL

Yönetim arayüzü (6032 bağlantı noktası), `admin-stats_credentials` hesabıyla (yalnızca `stats` tablolarını okur):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Metrikler: etkin işlemler, istemci ve sunucu bağlantıları (açık, oluşturulan, yarıda kesilen), sorgular ve yavaş sorgular, işleme süresi, arabellek belleği, sorgu önbelleği (isabet oranı), reddedilen erişimler; ProxySQL'in arkasındaki her MySQL sunucusu için (`hostgroup`, `backend` etiketleri): kullanılan ve boş bağlantılar, başarılı ve başarısız bağlantılar, sorgular, bayt, gecikme. Sunucu başına bir `proxysql.backend.status` kontrolü: ONLINE OK, OFFLINE_SOFT uyarı, SHUNNED ve OFFLINE_HARD kritik.

## ClickHouse

HTTP arayüzü (`http://127.0.0.1:8123`), `system.metrics`, `system.events` ve `system.asynchronous_metrics` tabloları. Salt okunur bir hesap yeterlidir (`readonly = 1`); hesap yoksa `default` kullanıcısı. Kimlik bilgisi URL'de değil, `X-ClickHouse-User` ve `X-ClickHouse-Key` başlıklarında taşınır.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Metrikler: çalışan, sayılan ve başarısız sorgular (SELECT ve INSERT ayrı), ortalama süre, eklenen ve okunan satır ve bayt, geciken ve reddedilen eklemeler, birleştirmeler ve mutasyonlar, protokol başına bağlantılar, izlenen ve kalıcı bellek, bölüm başına parça sayısı (`clickhouse.part.max_per_partition`), salt okunur yinelemeler, yineleme gecikmesi ve kuyruğu, veritabanı, tablo ve parça sayısı, çalışma süresi.

## CouchDB

Düğüm REST API'si (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). CouchDB 3 bu sayfaları bir sunucu yöneticisine kısıtlar: prob bu hesabı bekler.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Metrikler: HTTP istekleri (toplu istekler ve görünüm okumaları dahil), durum sınıfına göre yanıtlar, yanıt süresi (ortalama, p95, p99, azami), belge okuma ve yazmaları, açık veritabanları ve dosyalar, çalışan, bekleyen ve çöken çoğaltmalar (`couchdb.couch_replicator.jobs.crashed`), türe göre etkin görevler, Erlang belleği ve çalıştırma kuyruğu.

## Couchbase

Küme REST API'si (8091 bağlantı noktası), “Read-Only Admin” hesabıyla:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Metrikler: kümenin RAM'i ve diski (toplamlar, kullanılan, kotalar), etkin düğümler, dengeleme; düğüm başına: CPU, bellek, işlemler, öğeler; bucket başına: saniyedeki işlemler, öğeler, bellek, disk, kullanılan RAM kotası (`couchbase.by_bucket.quota_percent_used`). Düğüm başına bir `couchbase.node.health` kontrolü: kümenin dışındaysa veya sağlıksızsa kritik, ısınırken uyarı.

## İzleyici şablonları

Kataloğun **Veritabanları**, **İleti kuyrukları** ve **Arama** aileleri: erişilemez, çoğaltma durmuş veya gecikmiş, bağlantılar neredeyse doygun, Redis belleği neredeyse dolu, Redis kalıcılığı başarısız, büyüyen RabbitMQ kuyruğu, RabbitMQ düğüm alarmı, bozulmuş OpenSearch kümesi, doygun JVM yığını, disk eşik düzeyinde, reddedilen yazmalar; bekleyen PgBouncer istemcileri ve çok uzun bekleme, ProxySQL tarafından dışlanan MySQL sunucusu, çok fazla ClickHouse parçası, salt okunur ClickHouse yinelemesi, başarısız CouchDB çoğaltması, çöken Couchbase düğümü, neredeyse dolu Couchbase bucket'ı.
