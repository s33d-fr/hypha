---
id: databases
path: /el/docs/databases/
title: Βάσεις δεδομένων, caches, ουρές και μηχανές αναζήτησης
nav: Βάσεις δεδομένων
section: Ενσωματώσεις
order: 21
updated: 2026-11-20
description: "PostgreSQL και τα πιο δαπανηρά ερωτήματά της (DBM), MySQL και MariaDB, Redis και Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch και Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: ρυθμίσεις, δικαιώματα και μετρήσεις."
lead: Κάθε ενσωμάτωση διαβάζει το λογισμικό με λογαριασμό παρακολούθησης μόνο ανάγνωσης ή, όταν είναι δυνατό, μέσω του τοπικού socket.
---
## PostgreSQL

Ενεργή από προεπιλογή αν υπάρχει το socket `/var/run/postgresql/.s.PGSQL.5432`. Ο agent συνδέεται μέσω αυτού του socket ως ο χρήστης συστήματος `postgres` (ταυτοποίηση `peer`, χωρίς κωδικό), σε συνεδρία μόνο ανάγνωσης.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Μετρήσεις: συνδέσεις και το μερίδιό τους επί του μέγιστου, συναλλαγές που επικυρώθηκαν και ακυρώθηκαν, γραμμές που διαβάστηκαν και γράφτηκαν, μεγέθη βάσεων, ποσοστό επιτυχιών cache, κλειδώματα, ερωτήματα σε αναμονή, μακρύτερο ερώτημα, συνεδρίες idle-in-transaction, background writer, ρόλος primary ή replica, καθυστέρηση αναπαραγωγής (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Τα πιο δαπανηρά ερωτήματα (DBM)

Αν η επέκταση `pg_stat_statements` υπάρχει στη βάση `postgres`, ο agent στέλνει κάθε 5 λεπτά τα 50 πιο δαπανηρά ερωτήματα (συνολικός χρόνος), με το κανονικοποιημένο κείμενο που επιστρέφει η PostgreSQL. Η σελίδα **Βάσεις δεδομένων** τα κατατάσσει κατά συνολικό χρόνο, κλήσεις ή μέσο χρόνο, με το ποσοστό επιτυχιών cache και την τάση κάθε ερωτήματος.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

Ο agent ελέγχει ξανά για την επέκταση μία φορά την ώρα: μετά τη δημιουργία της, επανεκκινήστε το `hypha-agent` για να τη δείτε αμέσως.

## MySQL και MariaDB

Χωρίς ρυθμίσεις, ο agent συνδέεται ως `root` μέσω του τοπικού socket `/run/mysqld/mysqld.sock` (ταυτοποίηση socket των πακέτων Debian και Ubuntu). Διαφορετικά, με λογαριασμό παρακολούθησης:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Μετρήσεις: συνδέσεις (τρέχουσες, μέγιστες, ποσοστό χρήσης, απορριφθείσες, ματαιωμένες), ερωτήματα και αργά ερωτήματα, εντολές ανά τύπο, νήματα σε εκτέλεση, προσωρινοί πίνακες στον δίσκο, buffer pool του InnoDB, αναμονές κλειδωμάτων γραμμής, μεγέθη βάσεων, καθυστέρηση και κατάσταση αναπαραγωγής (`mysql.replication`).

## Redis και Valkey

Η εντολή `INFO`, από προεπιλογή στο `127.0.0.1:6379`, ή ένα socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Μετρήσεις: συνδεδεμένοι και μπλοκαρισμένοι πελάτες, χρησιμοποιούμενη μνήμη, όριο, κατακερματισμός, ποσοστό επιτυχιών cache, κλειδιά, κλειδιά που έληξαν και εκδιώχθηκαν, εντολές, ρυθμός διέλευσης δικτύου, αναπαραγωγή και replicas, διατήρηση στον δίσκο (`redis.persistence`).

## Memcached

Η εντολή `stats` στο `127.0.0.1:11211`: byte και όριο, ποσοστό επιτυχιών get, εκδιώξεις, συνδέσεις και απορριφθείσες συνδέσεις, αντικείμενα, νήματα.

## MongoDB

Ένα URI σύνδεσης, από προεπιλογή `mongodb://127.0.0.1:27017`. Με ενεργή ταυτοποίηση, ένας λογαριασμός με τον ρόλο `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Μετρήσεις: τρέχουσες και διαθέσιμες συνδέσεις, λειτουργίες, ουρές ανάγνωσης και εγγραφής, cache WiredTiger, resident μνήμη, μεγέθη βάσεων, κατάσταση και καθυστέρηση του replica set.

## RabbitMQ

Το API διαχείρισης (`http://127.0.0.1:15672`), με λογαριασμό που διαθέτει την ετικέτα `monitoring` (χωρίς λογαριασμό: `guest`, τον οποίο το RabbitMQ δέχεται μόνο από το ίδιο το μηχάνημα).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Μετρήσεις: συνδέσεις, κανάλια, καταναλωτές, ουρές, έτοιμα και μη επιβεβαιωμένα μηνύματα, ρυθμοί publish, deliver και ack, συναγερμοί κόμβου (μνήμη, δίσκος, descriptors) μέσω του ελέγχου `rabbitmq.node`, μηνύματα ανά ουρά.

## OpenSearch και Elasticsearch

Το REST API του τοπικού κόμβου: ο agent βρίσκει τη διεύθυνση στην οποία ακούει η θύρα 9200 ή χρησιμοποιεί το `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Μετρήσεις: υγεία του cluster (`opensearch.cluster_health`), κόμβοι, ενεργά, αρχικοποιούμενα και μη ανατεθειμένα shards, εκκρεμείς εργασίες, JVM heap και garbage collection, χρήση δίσκου, έγγραφα, ευρετηρίαση και αναζήτηση (ρυθμός, καθυστέρηση), απορριφθείσες εγγραφές και αναζητήσεις, circuit breakers που ενεργοποιήθηκαν.

## SQL Server

Σε Windows, μέσω μετρητών επιδόσεων, όταν υπάρχει ο SQL Server: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Κονσόλα διαχείρισης (βάση `pgbouncer`), με λογαριασμό που αναφέρεται στο `stats_users` του `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Μετρήσεις: ενεργοί και αναμένοντες πελάτες, ενεργές, αδρανείς, χρησιμοποιημένες, δοκιμασμένες και υπό σύνδεση συνδέσεις διακομιστή, μακρύτερη αναμονή (`pgbouncer.pools.maxwait`) ανά βάση και χρήστη· ερωτήματα, συναλλαγές, byte που ελήφθησαν και στάλθηκαν, μέσοι χρόνοι ερωτημάτων και συναλλαγών ανά βάση· συνδέσεις και μέγεθος pool ανά βάση. Έλεγχοι `pgbouncer.can_connect` και `pgbouncer.database` (προειδοποίηση για βάση σε παύση ή απενεργοποιημένη).

## ProxySQL

Διεπαφή διαχείρισης (θύρα 6032), με τον λογαριασμό `admin-stats_credentials` (διαβάζει μόνο τους πίνακες `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Μετρήσεις: ενεργές συναλλαγές, συνδέσεις πελατών και διακομιστών (ανοιχτές, δημιουργημένες, ματαιωμένες), ερωτήματα και αργά ερωτήματα, χρόνος επεξεργασίας, μνήμη buffer, cache ερωτημάτων (ποσοστό επιτυχιών), απορριφθείσες προσβάσεις· ανά διακομιστή MySQL πίσω από το ProxySQL (ετικέτες `hostgroup`, `backend`): χρησιμοποιούμενες και ελεύθερες συνδέσεις, επιτυχείς και αποτυχημένες συνδέσεις, ερωτήματα, byte, καθυστέρηση. Ένας έλεγχος `proxysql.backend.status` ανά διακομιστή: ONLINE OK, OFFLINE_SOFT προειδοποίηση, SHUNNED και OFFLINE_HARD κρίσιμο.

## ClickHouse

Διεπαφή HTTP (`http://127.0.0.1:8123`), πίνακες `system.metrics`, `system.events` και `system.asynchronous_metrics`. Αρκεί ένας λογαριασμός μόνο ανάγνωσης (`readonly = 1`)· χωρίς λογαριασμό, ο χρήστης `default`. Η ταυτότητα ταξιδεύει στις κεφαλίδες `X-ClickHouse-User` και `X-ClickHouse-Key`, ποτέ στο URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Μετρήσεις: ερωτήματα σε εκτέλεση, μετρημένα και αποτυχημένα (χωριστά τα SELECT και INSERT), μέση διάρκεια, γραμμές και byte που εισήχθησαν και διαβάστηκαν, καθυστερημένες και απορριφθείσες εισαγωγές, συγχωνεύσεις και μεταλλάξεις, συνδέσεις ανά πρωτόκολλο, παρακολουθούμενη και resident μνήμη, parts ανά partition (`clickhouse.part.max_per_partition`), replicas μόνο ανάγνωσης, καθυστέρηση και ουρά των replicas, αριθμός βάσεων, πινάκων και parts, χρόνος λειτουργίας.

## CouchDB

REST API κόμβου (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). Το CouchDB 3 περιορίζει αυτές τις σελίδες σε διαχειριστή διακομιστή: ο ανιχνευτής περιμένει αυτόν τον λογαριασμό.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Μετρήσεις: αιτήματα HTTP (συμπεριλαμβανομένων των μαζικών αιτημάτων και των αναγνώσεων προβολών), απαντήσεις ανά κλάση κατάστασης, χρόνος απόκρισης (μέσος, p95, p99, μέγιστος), αναγνώσεις και εγγραφές εγγράφων, ανοιχτές βάσεις και αρχεία, αναπαραγωγές σε εκτέλεση, σε αναμονή και κρασαρισμένες (`couchdb.couch_replicator.jobs.crashed`), ενεργές εργασίες ανά τύπο, μνήμη Erlang και run queue.

## Couchbase

REST API του cluster (θύρα 8091), με λογαριασμό «Read-Only Admin»:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Μετρήσεις: RAM και δίσκος του cluster (σύνολα, χρησιμοποιούμενα, quotas), ενεργοί κόμβοι, ισορροπία· ανά κόμβο: CPU, μνήμη, λειτουργίες, αντικείμενα· ανά bucket: λειτουργίες ανά δευτερόλεπτο, αντικείμενα, μνήμη, δίσκος, χρησιμοποιούμενο quota RAM (`couchbase.by_bucket.quota_percent_used`). Ένας έλεγχος `couchbase.node.health` ανά κόμβο: κρίσιμος αν είναι εκτός cluster ή μη υγιής, προειδοποίηση κατά τη διάρκεια της προθέρμανσης.

## Πρότυπα monitors

Οι οικογένειες **Βάσεις δεδομένων**, **Ουρές μηνυμάτων** και **Αναζήτηση** του καταλόγου: μη προσβάσιμο, αναπαραγωγή σταματημένη ή με καθυστέρηση, συνδέσεις σχεδόν κορεσμένες, μνήμη Redis σχεδόν γεμάτη, διατήρηση Redis που αποτυγχάνει, ουρά RabbitMQ που μεγαλώνει, συναγερμός κόμβου RabbitMQ, υποβαθμισμένο cluster OpenSearch, κορεσμένο JVM heap, δίσκος στο watermark, απορριφθείσες εγγραφές· πελάτες PgBouncer σε αναμονή και υπερβολικά μεγάλη αναμονή, διακομιστής MySQL σε shunned από το ProxySQL, υπερβολικά πολλά parts ClickHouse, replica ClickHouse μόνο ανάγνωσης, αναπαραγωγή CouchDB που αποτυγχάνει, κόμβος Couchbase εκτός λειτουργίας, bucket Couchbase σχεδόν γεμάτο.
