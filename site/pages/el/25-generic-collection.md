---
id: generic-collection
path: /el/docs/generic-collection/
title: "Γενική συλλογή: OpenMetrics, plugins και syslog"
nav: OpenMetrics, plugins, syslog
section: Ενσωματώσεις
order: 25
updated: 2026-11-23
description: Ο αναγνώστης OpenMetrics του agent HYPHA και τα προφίλ του, τα plugins (scripts και προγράμματα ελέγχου) που εκτελεί ο agent, λήψη syslog από συσκευές δικτύου.
lead: Τρεις μηχανές για να παρακολουθείτε ό,τι δεν έχει ειδική ενσωμάτωση: κάθε λογισμικό που δημοσιεύει τις μετρήσεις του σε μορφή OpenMetrics, τα scripts και τα προγράμματα ελέγχου σας, και τα αρχεία καταγραφής που αποστέλλονται μέσω syslog.
---
## Αναγνώστης OpenMetrics

Ο agent διαβάζει σελίδες `/metrics` στη μορφή έκθεσης Prometheus (text 0.0.4) ή OpenMetrics 1.0 (text). Μία καταχώριση ανά στόχο, κάτω από το `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

Οι λίστες από διάφορα αρχεία `conf.d` αθροίζονται: ένα αρχείο ανά εφαρμογή. Άλλες κεφαλίδες μπαίνουν στο `headers`· τα `username` και `password` δίνουν βασική ταυτοποίηση. Οι τιμές κεφαλίδων και οι κωδικοί δεν εμφανίζονται ποτέ από το `hypha-agent check-config`.

### Πώς μεταφράζονται οι μετρήσεις

| Τύπος Prometheus | Τι λαμβάνει το HYPHA |
|---|---|
| gauge, unknown | η τιμή ως έχει |
| counter | ρυθμός ανά δευτερόλεπτο (`byte_per_second` για τα `_bytes`), τίποτα στην πρώτη ανάγνωση ή μετά από μηδενισμό |
| histogram | `<name>.count` και `<name>.sum` (ρυθμοί), `<name>.avg`, εκατοστημόρια `<name>.p50`, `.p95`, `.p99` που εκτιμώνται όπως το `histogram_quantile`· buckets με `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` και κάθε δημοσιευμένο quantile (`0.5` → `p50`, `0.999` → `p99_9`) |

Όνομα στο HYPHA: `<namespace>.<name>` (ένας counter χάνει το επίθημα `_total`), ή `<namespace>.<rename>`. Οι ετικέτες Prometheus εκτός του `labels` απορρίπτονται και οι σειρές που διαφέρουν μόνο ως προς αυτές **αθροίζονται** (για παράδειγμα το `node_cpu_seconds_total` χωρίς την ετικέτα `cpu` δίνει τον χρόνο όλων των πυρήνων). Κάθε σειρά φέρει τα `instance_name` και `endpoint`.

### Προστασία από υψηλή πληθικότητα

Πέρα από `max_series` σειρές για έναν στόχο (2.000 από προεπιλογή), ο agent κρατά τις πρώτες με αλφαβητική σειρά, απορρίπτει τις υπόλοιπες, το αναφέρει στην κατάσταση και στο αρχείο καταγραφής του agent και δημοσιεύει το `openmetrics.series.dropped`. Το πρότυπο monitor «OpenMetrics series cap reached» προειδοποιεί όταν αυτό διαρκεί.

### Ενσωματωμένα προφίλ

Ένα προφίλ φέρνει τη θύρα, τη διαδρομή, τις επιλεγμένες μετρήσεις, τα ονόματά τους και τις χρήσιμες ετικέτες. Ό,τι προσθέτει η καταχώριση (`metrics`, `rename`, `labels`, `tags`) συμπληρώνει το προφίλ.

| Προφίλ | Θύρα | Μετρήσεις (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` ανά λειτουργία, `node.memory.*`, `node.filesystem.*` ανά σημείο προσάρτησης, `node.network.*` και `node.disk.*` ανά συσκευή, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` ανά κωδικό, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Άλλα είκοσι εννέα προφίλ (Consul, Vault, etcd, Traefik, Kafka μέσω του JMX exporter, GitLab, Argo CD…) περιγράφονται στο [Λογισμικό που εκθέτει Prometheus](/el/docs/prometheus-software/).

### Έλεγχος και μετρήσεις του agent

- `openmetrics.can_connect`: κρίσιμος όταν ο στόχος δεν απαντά, απαντά με σφάλμα ή επιστρέφει μη αναγνώσιμη έκθεση (η μορφή protobuf δεν διαβάζεται).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` ανά στόχο.

## Plugins

Ένα plugin είναι ένα πρόγραμμα ή script ελέγχου: επιστρέφει έναν κωδικό εξόδου (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), μια γραμμή κειμένου και, μετά το `|`, δεδομένα επιδόσεων. Ο agent το εκτελεί σε τακτά διαστήματα και το μετατρέπει σε έλεγχο και μετρήσεις:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Κωδικός εξόδου 0, 1, 2, 3: έλεγχος `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, με ετικέτα `plugin` (το όνομα της καταχώρισης), με το κείμενο του plugin. Οποιοσδήποτε άλλος κωδικός μετρά ως UNKNOWN, μια λήξη χρόνου ως CRITICAL.
- Δεδομένα επιδόσεων (`'label'=value[unit];warn;crit;min;max`): μέτρηση `plugin.perfdata` με ετικέτα `perf_label`, καθώς και `plugin.perfdata.warn`, `.crit`, `.min`, `.max` όταν τα δίνει το plugin. Μονάδες που μετατρέπονται: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. Το `perfdata: false` τα απενεργοποιεί.
- `plugin.duration`: διάρκεια κάθε εκτέλεσης.

Τα plugins που έχουν ήδη γραφτεί για άλλα εργαλεία παρακολούθησης ακολουθούν αυτή τη σύμβαση και εκτελούνται αυτούσια. Συνηθισμένα πακέτα: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), το ανοιχτό αποθετήριο `centreon-plugins` (Perl, με `libjson-xs-perl`).

### Ασφάλεια

- Οι εντολές προέρχονται **μόνο** από τα αρχεία ρυθμίσεων του host. Ο διακομιστής HYPHA δεν μπορεί ούτε να τις στείλει ούτε να τις αλλάξει.
- Σε Linux, ο agent αρνείται να εκτελέσει οτιδήποτε αν ένα αρχείο που δηλώνει plugins, ή το ίδιο το εκτελέσιμο, δεν ανήκει στον root ή παραμένει εγγράψιμο από την ομάδα του ή από όλους (ένας έλεγχος UNKNOWN το αναφέρει).
- Άμεση εκτέλεση, χωρίς shell: τα `$`, `*`, `|` ή `;` μένουν απλοί χαρακτήρες. Ένα γυμνό όνομα plugin αναζητείται στο `/usr/lib/hypha/plugins` και μετά στους φακέλους όπου τα εγκαθιστούν τα παραπάνω πακέτα (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), ποτέ στο `PATH`.
- Περιορισμένο περιβάλλον (`PATH` συστήματος, `LANG=C`), χωρίς τις μεταβλητές του agent· έξοδος περιορισμένη στα 64 KiB· σε λήξη χρόνου, το plugin και τα παιδιά του σταματούν· το πολύ τέσσερα plugins ταυτόχρονα.
- Σε Windows: απαιτείται απόλυτη διαδρομή· προστατέψτε τον φάκελο ρυθμίσεων του agent με τα δικαιώματά του (μόνο διαχειριστές).

Οι agents πριν από την 0.14.0 διάβαζαν αυτές τις καταχωρίσεις κάτω από το κλειδί `integrations.nagios`· ο agent το διαβάζει ακόμη και ο διακομιστής αποθηκεύει τα αποτελέσματά τους με τα παραπάνω ονόματα.

## Λήψη syslog

Ο agent μπορεί να λαμβάνει αρχεία καταγραφής από τις συσκευές σας (firewalls, switches, routers, NAS, εκτυπωτές) και από διακομιστές. **Απενεργοποιημένη από προεπιλογή.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Μορφές: RFC 3164 (BSD) και RFC 5424, χρονοσημάνσεις ISO 8601 του rsyslog· πάνω από TCP, πλαίσια με πρόθεμα μήκους (octet counting, RFC 6587) ή τερματιζόμενα με αλλαγή γραμμής. Μια γραμμή που δεν ταιριάζει με καμία μορφή διατηρεί ολόκληρο το κείμενό της.
- Ο agent δεν ανοίγει κανένα firewall: επιτρέψτε εσείς τη θύρα, και μόνο από τις συσκευές σας. Η θύρα 80 απορρίπτεται.
- Κάθε γραμμή γίνεται αρχείο καταγραφής του HYPHA: πηγή `syslog`, υπηρεσία = όνομα εφαρμογής (διαφορετικά `syslog`), κατάσταση από τη σοβαρότητα (0 `emergency` … 7 `debug`), ετικέτα `syslog_host` = όνομα host της κεφαλίδας, διαφορετικά η διεύθυνση του αποστολέα. Χαρακτηριστικά: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Η ώρα που διατηρείται είναι η ώρα λήψης (το ρολόι μιας συσκευής μπορεί να είναι λάθος).
- Μοντέλα ανάλυσης: το `parsers` υποδεικνύει, με διεύθυνση, δίκτυο ή όνομα host, το μοντέλο που εφαρμόζει ο διακομιστής κατά την άφιξη (χαρακτηριστικό `syslog.parser`). Παρέχεται: `kv`, που χωρίζει ζεύγη `key=value` (το `action=deny srcip=203.0.113.9` γίνεται `@action`, `@srcip`). Εφαρμόζονται επίσης οι συνηθισμένοι αναλυτές (sshd, sudo, πρόσβαση HTTP).
- Μετρήσεις: `syslog.messages` ανά `syslog_host` (0 για αποστολέα που φάνηκε τις τελευταίες 24 ώρες και σώπασε), `syslog.dropped` ανά λόγο, `syslog.connections`· έλεγχος `syslog.can_receive`.

Τα αρχεία καταγραφής που λαμβάνονται αναζητούνται όπως τα υπόλοιπα: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Μοντέλα για firewalls και routers (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): δείτε [Συσκευές δικτύου και ασφάλειας (syslog)](/el/docs/syslog-devices/).

## Πρότυπα monitors και πίνακες ελέγχου

Οικογένεια **Collecte générique** του καταλόγου monitors: στόχος OpenMetrics μη προσβάσιμος, όριο σειρών που επιτεύχθηκε, plugin που ειδοποιεί, λήψη syslog που αποτυγχάνει, σιωπηλή συσκευή syslog, γραμμές syslog που απορρίφθηκαν, σοβαρά σφάλματα που λήφθηκαν μέσω syslog.

Ο [κατάλογος πινάκων ελέγχου](/el/docs/metrics/) προσφέρει «Cibles OpenMetrics», «node_exporter (système Linux)», «Serveur Prometheus», «Greffons» και «Journaux reçus par syslog».
