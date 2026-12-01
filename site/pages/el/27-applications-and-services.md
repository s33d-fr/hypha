---
id: applications
path: /el/docs/applications-and-services/
title: "Εφαρμογές και υπηρεσίες: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Εφαρμογές και υπηρεσίες
section: Ενσωματώσεις
order: 27
updated: 2026-11-20
description: "Ειδικοί ανιχνευτές του agent HYPHA για PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (έγκυρος διακομιστής και Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper και Ceph: ρυθμίσεις, δικαιώματα, μετρήσεις και έλεγχοι."
lead: Κάθε λογισμικό διαβάζεται μέσω της εγγενούς διεπαφής του (σελίδα κατάστασης, socket διαχείρισης, εντολή στατιστικών, REST API), μόνο ανάγνωση.
---
## Αρχή

Αυτοί οι ανιχνευτές ακολουθούν τους κανόνες των άλλων ενσωματώσεων ([Σύστημα, web και αλληλογραφία](/el/docs/integrations/)): σε λειτουργία `auto`, ένας ανιχνευτής του οποίου το λογισμικό απαντά στη συνηθισμένη διεύθυνσή του ενεργοποιείται μόνος του· όσοι χρειάζονται λογαριασμό, κλειδί ή διεύθυνση χωρίς προεπιλογή ξεκινούν μόνο όταν τους δοθεί. Μόλις το λογισμικό φανεί, ο έλεγχος `<name>.can_connect` γίνεται κρίσιμος αν σταματήσει να απαντά. Οι σωρευτικοί μετρητές γίνονται διαφορές ανά διάστημα. Περισσότεροι στόχοι ενός ανιχνευτή δηλώνονται με `instances` ([Ρυθμίσεις](/el/docs/configuration/)).

Κάθε ανιχνευτής έχει τα [πρότυπα monitors](/el/docs/monitors/) και τον έτοιμο πίνακα ελέγχου του (**Πίνακες ελέγχου › Κατάλογος**).

## PHP-FPM

Ο agent μιλά FastCGI απευθείας στο socket του pool και διαβάζει τη σελίδα κατάστασής του: δεν χρειάζεται να ανοίξει καμία σελίδα στον web server. Χωρίς ρυθμίσεις, διαβάζεται κάθε socket `/run/php/php*-fpm.sock` ή `/run/php-fpm/*.sock`, ένα pool ανά socket. Στη ρύθμιση κάθε pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Μετρήσεις (ετικέτα `pool`): ενεργές, αδρανείς και συνολικές διεργασίες, ποσοστό απασχόλησης (`php_fpm.processes.usage`), ουρά ακρόασης (`php_fpm.listen_queue.size`), αιτήματα που έγιναν δεκτά και αργά, επίτευξη του ορίου `pm.max_children` (`php_fpm.processes.max_reached`). Έλεγχοι `php_fpm.can_connect` και `php_fpm.can_ping`. Ένα pool που βρέθηκε χωρίς σελίδα κατάστασης μένει «ανενεργό» (το `hypha-agent status` το λέει), χωρίς ειδοποίηση.

## Gunicorn

Ο agent αναγνωρίζει τους master του Gunicorn στο `/proc` (τίτλος `gunicorn: master [name]` όταν είναι εγκατεστημένο το setproctitle, διαφορετικά το `--name` ή η ενότητα WSGI της γραμμής εντολών) και μετρά τους workers τους, απασχολημένους ή αδρανείς (`gunicorn.worker_processes`, ετικέτες `app` και `state`). Έλεγχος `gunicorn.is_running`: κρίσιμος αν μια εφαρμογή που έχει ήδη φανεί (ή αναφέρεται στο `apps`) δεν έχει πια master ή worker.

Τα αιτήματα προέρχονται από το εγγενές StatsD του Gunicorn, που λαμβάνεται από τον agent:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Μετρήσεις StatsD του Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (μορφές Varnish 6.5 και νεότερες, καθώς και παλαιότερες), και υγεία των backends μέσω `varnishadm backend.list -j`. Για Varnish σε container ή επώνυμο στιγμιότυπο:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Μετρήσεις: αιτήματα πελατών, cache hits, passes και misses, ποσοστό επιτυχιών (`varnish.cache_hit_rate`), αντικείμενα, λήξεις και εκδιώξεις (`varnish.n_lru_nuked`), συνεδρίες που απορρίφθηκαν, νήματα workers, συνδέσεις, αιτήματα και αποτυχίες ανά backend, χρησιμοποιούμενος και ελεύθερος χώρος αποθήκευσης. Ένας έλεγχος `varnish.backend_healthy` ανά backend (κρίσιμος όταν αποτυγχάνει στους ελέγχους του). Χωρίς πρόσβαση στο μυστικό του `varnishadm`, η υγεία των backends δεν διαβάζεται και τα υπόλοιπα συνεχίζονται.

## Squid

Σελίδες cache manager που εξυπηρετούνται από το Squid στη δική του θύρα (`http://127.0.0.1:3128/squid-internal-mgr/counters` και `info`)· η προεπιλεγμένη ρύθμιση (`http_access allow localhost manager`) αρκεί από το ίδιο το μηχάνημα. Ένα `cachemgr_passwd` δίνεται ως `password`.

Μετρήσεις: αιτήματα πελατών, hits, σφάλματα, KiB που ανταλλάχθηκαν με πελάτες και διακομιστές, ποσοστό επιτυχιών (`squid.cachemgr.client_http.hit_rate`), ματαιωμένα αιτήματα, πελάτες, χρησιμοποιούμενοι και μέγιστοι file descriptors, αποθήκευση.

## Lighttpd

Σελίδα `mod_status` (`status.status-url = "/server-status"`), που διαβάζεται ως `?auto`. Εφόσον η θύρα 80 του host ανήκει συνήθως στο Apache ή στο nginx, η διεύθυνση δίνεται:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Μετρήσεις: αιτήματα και byte (σύνολα, ανά δευτερόλεπτο), ενεργές και αδρανείς συνδέσεις, χρόνος λειτουργίας.

## Supervisor

API XML-RPC του Supervisor, μέσω του socket Unix `[unix_http_server]` (βρίσκεται μόνο του στα `/run/supervisor.sock`, `/var/run/supervisor.sock`…) ή του `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Ένα socket κάτω από το `/tmp` είναι αόρατο στον agent (`PrivateTmp` της μονάδας systemd του): βάλτε το κάτω από το `/run`.

Ένας έλεγχος `supervisord.process.status` ανά πρόγραμμα: RUNNING OK, STARTING UNKNOWN, STOPPED προειδοποίηση, FATAL, EXITED και BACKOFF κρίσιμο, με τον λόγο που δίνει το Supervisor. Μετρήσεις: προγράμματα ανά κατάσταση, χρόνος λειτουργίας του καθενός.

## Fluentd

Το plugin `monitor_agent` του Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Ανά plugin (ετικέτες `plugin_id`, `type`, `plugin_category`): chunks και byte σε ουρά, ελεύθερος χώρος buffer (`fluentd.buffer_available_buffer_space_ratios`), επαναλήψεις, εγγραφές που εκπέμφθηκαν και γράφτηκαν, rollbacks, αργές εκκαθαρίσεις. Δώστε όνομα σε κάθε plugin (`@id`): χωρίς αυτό, το αναγνωριστικό του αλλάζει σε κάθε επανεκκίνηση του Fluentd.

## PowerDNS

API του ενσωματωμένου web server, με το κλειδί API (`webserver=yes`, `api=yes`, `api-key=…`). Δύο ανιχνευτές: `powerdns` (έγκυρος διακομιστής, θύρα 8081) και `powerdns_recursor` (θύρα 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Έγκυρος διακομιστής: ερωτήματα UDP και TCP, απαντήσεις, καθυστέρηση, cache πακέτων και ερωτημάτων (ποσοστό επιτυχιών), SERVFAIL, λήξεις χρόνου, κατεστραμμένα πακέτα, ουρά, υπογραφές. Recursor: ερωτήσεις, εξερχόμενα ερωτήματα, απαντήσεις ανά κατηγορία καθυστέρησης, caches και ποσοστό επιτυχιών, SERVFAIL, NXDOMAIN, λήξεις χρόνου, ταυτόχρονα ερωτήματα, καθυστέρηση. Έλεγχοι `powerdns.authoritative.security_status` και `powerdns.recursor.security_status`: προειδοποίηση όταν το PowerDNS συνιστά αναβάθμιση, κρίσιμο όταν η έκδοση είναι ευάλωτη.

## OpenLDAP

Η βάση `cn=Monitor` του slapd: συνδέσεις, λειτουργίες που ξεκίνησαν και ολοκληρώθηκαν ανά τύπο, byte και εγγραφές που στάλθηκαν, νήματα (`openldap.threads`, ετικέτα `status`), αναμένοντες ανάγνωσης και εγγραφής, χρόνος λειτουργίας. Η βάση `monitor` πρέπει να δηλωθεί στο slapd με πρόσβαση ανάγνωσης για τον λογαριασμό του agent:

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

Υγεία στη θύρα διαχείρισης (`KC_HEALTH_ENABLED=true`, `/health/ready`, συμπεριλαμβανομένης της βάσης δεδομένων) και συνεδρίες μέσω του API διαχείρισης. Για τις συνεδρίες, ένας confidential client του realm `master` με «Service accounts roles», του οποίου ο λογαριασμός υπηρεσίας διαθέτει τα `view-realm` και `view-users` του client `<realm>-realm` κάθε realm που διαβάζεται:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Μετρήσεις: `keycloak.health.ready`, ενεργές και offline συνεδρίες ανά realm και ανά client, χρήστες ανά realm. Έλεγχοι `keycloak.can_connect` (DOWN: κρίσιμος, με τους ελέγχους που αποτυγχάνουν) και `keycloak.admin_api`. Οι μετρήσεις JVM και HTTP του Keycloak δημοσιεύονται μόνο στη μορφή Prometheus (`/metrics`): διαβάστε τες με τον [αναγνώστη OpenMetrics](/el/docs/generic-collection/).

## Sonatype Nexus

REST API: διαθεσιμότητα (`/service/rest/v1/status`) και δυνατότητα εγγραφής (`nexus.writable`, κρίσιμο όταν είναι μόνο ανάγνωσης) χωρίς λογαριασμό· με λογαριασμό του οποίου ο ρόλος διαθέτει τα `nx-metrics-all` και `nx-blobstores-read`: έλεγχοι υγείας του συστήματος (`nexus.health`, προειδοποίηση με τα ονόματα των ελέγχων που αποτυγχάνουν), JVM heap, νήματα, αιτήματα και απαντήσεις HTTP ανά κλάση, καθυστέρηση, μέγεθος και ελεύθερος χώρος των blob stores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: υγεία κάθε συνιστώσας (`harbor.component`, δεν χρειάζεται λογαριασμός) και του συνόλου (`harbor.status`), έκδοση και ένδειξη μόνο ανάγνωσης· με λογαριασμό διαχειριστή: έργα, αποθετήρια, χώρος αποθήκευσης που καταναλώνεται, δίσκος του registry (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Εντολές τεσσάρων γραμμάτων `mntr` και `ruok` στο `127.0.0.1:2181`. Από το ZooKeeper 3.5 πρέπει να αναφέρονται στο `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` στην επίσημη εικόνα Docker). Μετρήσεις: καθυστερήσεις, εκκρεμή αιτήματα, συνδέσεις, znodes, watches, ephemerals, μέγεθος δεδομένων, file descriptors, followers και συγχρονισμένοι followers (στον leader), πακέτα, ρόλος (`zookeeper.server_state`). Έλεγχοι `zookeeper.can_connect` και `zookeeper.ruok`.

## Ceph

`ceph status` και `ceph df` ως JSON, σε κόμβο του cluster με το εργαλείο `ceph` και αναγνώσιμο keyring· σε λειτουργία auto, μόνο όταν υπάρχει το `/etc/ceph/ceph.conf`. Αρκεί ένας client μόνο ανάγνωσης (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Μετρήσεις (ετικέτα `ceph_fsid`): monitors και απαρτία, OSDs up και in, placement groups ανά κατάσταση και ποσοστό active+clean, χωρητικότητα και χρήση, ρυθμός διέλευσης και λειτουργίες, χρήση και διαθέσιμος χώρος κάθε pool. Έλεγχος `ceph.overall_status`: HEALTH_WARN ως προειδοποίηση, HEALTH_ERR ως κρίσιμο, με τους ελέγχους υγείας που δεν έχουν σιγαστεί. Ένας agent ανά cluster αρκεί.
