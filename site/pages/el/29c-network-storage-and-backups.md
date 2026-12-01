---
id: network-storage-backups
path: /el/docs/network-storage-backups/
title: "Αυτοφιλοξενούμενο δίκτυο, αποθήκευση και αντίγραφα ασφαλείας: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Δίκτυο, αποθήκευση και αντίγραφα ασφαλείας
section: Ενσωματώσεις
order: 29
updated: 2026-11-21
description: Παρακολουθήστε αυτοφιλοξενούμενες υπηρεσίες δικτύου και δεδομένων με το HYPHA - Pi-hole και AdGuard Home (φιλτράρισμα DNS), Unbound, Caddy, MinIO, ο broker MQTT Mosquitto, Proxmox Backup Server, Borg και restic (ηλικία του τελευταίου αντιγράφου ασφαλείας).
lead: Ερωτήματα DNS και αποκλεισμοί, διακομιστές upstream, χωρητικότητα αποθήκευσης αντικειμένων, πελάτες MQTT, και πάνω απ' όλα η ηλικία και η κατάσταση του τελευταίου αντιγράφου ασφαλείας κάθε ομάδας ή αποθετηρίου, μόνο ανάγνωση.
---
## Με μια ματιά

| Λογισμικό | Συλλογή | Ενεργοποίηση | Namespace | Δοκιμάστηκε σε |
|---|---|---|---|---|
| Pi-hole | REST API του Pi-hole 6 (`/api`) | auto αν υπάρχει το `/etc/pihole`, ή ορίζεται `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (λογαριασμός της διεπαφής web) | μόλις οριστούν τα `username` και `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto αν υπάρχει το `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API διαχείρισης (`:2019`) + προφίλ OpenMetrics `caddy` | ανιχνευτής auto στο `127.0.0.1:2019`· το προφίλ να δηλωθεί | `caddy.*` | Caddy 2.11.9 |
| MinIO | προφίλ OpenMetrics `minio` και `minio_bucket` | να δηλωθεί | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | θέματα `$SYS` μέσω MQTT 3.1.1 | auto αν υπάρχει το `/etc/mosquitto`, ή ορίζεται `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token με τον ρόλο Audit | μόλις οριστεί το token | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (και `borg info`) | μόλις δηλωθεί ένα αποθετήριο | `borg.*` | Borg 1.4.4 (διακομιστής 1.4.0) |
| restic | `restic snapshots --json` (και `restic stats`) | μόλις δηλωθεί ένα αποθετήριο | `restic.*` | restic 0.18.1, rest-server |

Κάθε λογισμικό εκτελέστηκε σε περιβάλλον δοκιμών της S33D, σε container, με πραγματικά δεδομένα: πραγματικά ερωτήματα DNS, πραγματικά αντίγραφα ασφαλείας και μετά προκλητές βλάβες (διακοπή αντιγράφου, κατεστραμμένο chunk, σταματημένο upstream). Οι ανιχνευτές δέχονται **στιγμιότυπα** (`instances:`, μία επώνυμη καταχώριση ανά πρόσθετο διακομιστή) και **σταθερές ετικέτες** (`tags:`) που προστίθενται σε όλες τις μετρήσεις και τους ελέγχους τους. Τίποτα δεν γράφεται ποτέ σε αυτό το λογισμικό.

## Pi-hole

Το Pi-hole 6 εξυπηρετεί ένα REST API στον web server του (θύρες 80 και 443 από προεπιλογή). Δημιουργήστε έναν **κωδικό εφαρμογής** (Settings › Web interface / API › Configure app password): παρακάμπτει την ταυτοποίηση δύο παραγόντων και μπορεί να αφαιρεθεί χωρίς να αγγίξετε τον κωδικό της διεπαφής.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Ο agent ανοίγει μια συνεδρία στην πρώτη συλλογή, την κρατά όσο την δέχεται το Pi-hole και την κλείνει όταν σταματά: το Pi-hole περιορίζει τον αριθμό των ανοιχτών συνεδριών. Ένα Pi-hole χωρίς κωδικό διαβάζεται χωρίς `password`.

| Μέτρηση | Σημασία |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | τις τελευταίες 24 ώρες (κινούμενο παράθυρο του FTL) |
| `pihole.queries.percent_blocked` | ποσοστό αποκλεισμένων ερωτημάτων (%) |
| `pihole.queries.frequency` | ερωτήματα ανά δευτερόλεπτο (πρόσφατος μέσος όρος του FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | ερωτήματα ανά χειρισμό (gravity, cache, forwarded…) και ανά απάντηση |
| `pihole.clients.active`, `pihole.clients.total` | πελάτες |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | καταχωρισμένα domains, δευτερόλεπτα από την τελευταία ενημέρωση λιστών |
| `pihole.blocking.enabled` | 1 όταν ο αποκλεισμός είναι ενεργός |
| `pihole.messages`, `pihole.messages.by_type` | προειδοποιήσεις του FTL (Tools › Diagnosis) |
| `pihole.updates_available` | συνιστώσες (core, web, FTL) για τις οποίες το Pi-hole αναφέρει νεότερη έκδοση |

Έλεγχοι: `pihole.can_connect` και `pihole.blocking` (προειδοποίηση: αποκλεισμός απενεργοποιημένος, με τον χρόνο που απομένει· κρίσιμος: ο αποκλεισμός απέτυχε).

## AdGuard Home

Ο agent διαβάζει τα `/control/status`, `/control/stats` και `/control/filtering/status` με τον λογαριασμό της διεπαφής web, μέσω βασικής ταυτοποίησης. Δεν καλεί ποτέ το `/control/version.json` (που ερωτά τους διακομιστές της AdGuard) ούτε οποιαδήποτε διαδρομή εγγραφής.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Μέτρηση | Σημασία |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | στο παράθυρο στατιστικών του AdGuard Home (24 ώρες από προεπιλογή) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | απαντήσεις που αντικαταστάθηκαν από safe browsing, safe search, γονικό έλεγχο |
| `adguard.processing_time` | μέσος χρόνος επεξεργασίας (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | απαντήσεις και μέσος χρόνος (ms) κάθε διακομιστή upstream |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | κανόνες και ηλικία (s) κάθε ενεργής λίστας |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | ενεργές λίστες, συνολικοί κανόνες, κενές ή ποτέ μη ληφθείσες λίστες, παλαιότερη ενημέρωση |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Έλεγχοι: `adguard.can_connect` και `adguard.protection` (προειδοποίηση: προστασία απενεργοποιημένη· κρίσιμος: διακομιστής DNS σταματημένος).

## Unbound

Ενεργοποιήστε το κανάλι ελέγχου (το πακέτο Debian το κάνει ήδη, σε socket Unix) και κατά προτίμηση τα εκτεταμένα στατιστικά:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

Ο agent εκτελεί το `unbound-control stats_noreset` κάθε 30 δευτερόλεπτα, χωρίς shell: οι μετρητές δεν μηδενίζονται. Οι μετρητές δίνουν διαφορά ανά διάστημα· αν ένα άλλο εργαλείο διαβάζει το `stats` (που μηδενίζει), χάνεται ένα μόνο διάστημα.

- Μετρητές: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Έλεγχος `unbound.can_connect`: κρίσιμος όταν το `unbound-control` αποτυγχάνει (Unbound σταματημένο, κανάλι ελέγχου απενεργοποιημένο, μη αναγνώσιμα κλειδιά).

## Caddy

Το Caddy εξυπηρετεί τις μετρήσεις Prometheus στο API διαχείρισής του (`/metrics`, θύρα 2019). Οι μετρήσεις του διακομιστή HTTP χρειάζονται τη γενική επιλογή `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

Προφίλ `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (ανά `server` και `handler`), `caddy.http.request.duration` (ιστόγραμμα: `.count` ανά `code` = απαντήσεις ανά κωδικό, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 ανά `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Ο ανιχνευτής `caddy` μόνο διαβάζει (GET) τα `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) και `/reverse_proxy/upstreams` (`caddy.upstream.requests`: αιτήματα σε εξέλιξη, `caddy.upstream.fails`: αποτυχίες που μετρώνται από παθητικούς ελέγχους υγείας, `caddy.upstreams`, `caddy.upstreams.failing`). Έλεγχος `caddy.can_connect`. Το API διαχείρισης δεν πρέπει ποτέ να είναι ανοιχτό στο δίκτυο.

## MinIO

Το MinIO εξυπηρετεί τις μετρήσεις του στο `/minio/v2/metrics/cluster` (cluster) και `/minio/v2/metrics/bucket` (ανά bucket). Δημιουργήστε το token Prometheus του MinIO και αποθηκεύστε την τιμή `bearer_token` σε ένα αρχείο που διαβάζει μόνο ο agent:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

Χωρίς token το MinIO απαντά 403, εκτός αν `MINIO_PROMETHEUS_AUTH_TYPE=public`. Σε cluster, ένας agent αρκεί (το endpoint του cluster συγκεντρώνει όλους τους κόμβους· ετικέτα `server`).

- Υγεία: `minio.cluster.health.status` (1 = υγιές), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Χωρητικότητα: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (byte).
- Χρήση (μετά την πρώτη διέλευση του scanner του MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`· ανά bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Κόμβοι: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

Το MinIO δεν δημοσιεύει πλέον εικόνες ή εκτελέσιμα της δωρεάν έκδοσής του: η έκδοση που δοκιμάστηκε χτίστηκε από τον επίσημο πηγαίο κώδικά του.

## Mosquitto

Ο agent συνδέεται στον broker μέσω MQTT 3.1.1, εγγράφεται στο `$SYS/broker/#` με QoS 0, διαβάζει τις retained τιμές και μετά αποσυνδέεται: δεν δημοσιεύει ποτέ. Δώστε του έναν λογαριασμό που διαβάζει μόνο το `$SYS`:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- Gauges: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Μετρητές (διαφορά ανά διάστημα): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Έλεγχος `mosquitto.can_connect`: λογαριασμός που απορρίφθηκε (CONNACK 4 ή 5), εγγραφή που απορρίφθηκε από το ACL, ή κανένα θέμα `$SYS` δεν ελήφθη (`sys_interval 0`).

## Proxmox Backup Server

Δημιουργήστε έναν χρήστη και ένα token API με τον ρόλο **Audit**, στη διαδρομή `/`, για τον χρήστη ΚΑΙ για το token (τα δικαιώματα ενός token είναι η τομή των δύο):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

Η συνδρομή δεν διαβάζεται ποτέ. Σε κάθε συλλογή:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (εκτίμηση του PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Ομάδες αντιγράφων (VM, container, host· όλοι οι χώροι ονομάτων): `proxmox_backup.group.last_backup.age` (δευτερόλεπτα από το τελευταίο αντίγραφο) και `proxmox_backup.group.snapshots`, ετικέτες `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Επαληθεύσεις (κάθε 15 λεπτά): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Εργασίες που απέτυχαν από την προηγούμενη συλλογή: `proxmox_backup.tasks.failed` (`pbs_task`) και ένα συμβάν ανά εργασία.
- Διακομιστής: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Έλεγχοι: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (κρίσιμος: datastore σε σφάλμα), `proxmox_backup.job` (τελευταία εκτέλεση κάθε εργασίας verify, prune, sync και garbage collection· κρίσιμος σε αποτυχία), `proxmox_backup.backup` (τελευταία εργασία αντιγράφου κάθε ομάδας σε 7 ημέρες, που διαβάζεται ξανά κάθε 5 λεπτά: κρίσιμος σε αποτυχία, εκκαθαρίζεται μόλις επιτύχει η επόμενη).

## Borg και restic

Ο agent εκτελεί το εργαλείο που είναι εγκατεστημένο στο μηχάνημα, χωρίς shell και **χωρίς κλείδωμα**: `borg --bypass-lock`, `restic --no-lock`. Ένα αντίγραφο ασφαλείας, prune ή check σε εξέλιξη δεν εμποδίζεται ούτε καθυστερεί ποτέ από την παρακολούθηση. Κάθε αποθετήριο διαβάζεται ξανά κάθε 15 λεπτά.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- Η φράση πρόσβασης δεν μπαίνει ποτέ στη γραμμή εντολών ούτε σε ορατή μεταβλητή περιβάλλοντος: το Borg την παίρνει στην τυπική είσοδό του (`BORG_PASSPHRASE_FD=0`), το restic διαβάζει μόνο του το `--password-file`. Ένα αρχείο φράσης πρόσβασης, κωδικού ή διεύθυνσης ανοιχτό στην ομάδα ή σε όλους, ή που δεν ανήκει στον root, απορρίπτεται.
- Το `env:` περνά μεταβλητές χωρίς μυστικά (για παράδειγμα `AWS_SHARED_CREDENTIALS_FILE` που δείχνει σε αρχείο μόνο για τον root)· ένας κωδικός μέσα σε διεύθυνση αποθετηρίου απορρίπτεται (χρησιμοποιήστε `repository_file`).
- Υπό το systemd, το εργαλείο εκτελείται στη δική του περιορισμένη μονάδα (512 MiB, μισός πυρήνας, χαμηλή προτεραιότητα I/O, περιορισμένο από το `timeout`): ένα μεγάλο αποθετήριο δεν βαραίνει τον agent. Το Borg κρατά τον φάκελο εργασίας του στο `/var/lib/hypha/borg`.
- Το restic επαναλαμβάνει για αρκετά λεπτά απέναντι σε μη προσβάσιμο διακομιστή: η συλλογή σταματά στο `timeout` και ο έλεγχος γίνεται κρίσιμος.

| Μέτρηση | Σημασία |
|---|---|
| `borg.last_archive.age` | δευτερόλεπτα από την έναρξη του τελευταίου πλήρους αρχείου (archive) |
| `borg.archives`, `borg.checkpoints` | πλήρη αρχεία, checkpoints (`.checkpoint`) |
| `borg.repository.last_modified.age` | δευτερόλεπτα από την τελευταία εγγραφή στο αποθετήριο |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | με `stats: true`: μέγεθος αποθήκευσης (αποδιπλασιασμένο και συμπιεσμένο), αποδιπλασιασμένο, συνολικό |
| `restic.last_snapshot.age` | δευτερόλεπτα από το τελευταίο στιγμιότυπο (snapshot) |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | στιγμιότυπα, ηλικία του τελευταίου ανά μηχάνημα |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | τελευταίο στιγμιότυπο (restic 0.17 ή νεότερο) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | με `stats: true` |

Ετικέτα `repository` (το `name` του αποθετηρίου). Έλεγχοι: `borg.can_connect` και `restic.can_connect` (αποθετήριο αναγνώσιμο, διαφορετικά κρίσιμος: διακομιστής μη προσβάσιμος, φράση πρόσβασης απορριφθείσα, αρχείο κακώς προστατευμένο), `borg.backup` (προειδοποίηση: το τελευταίο αντίγραφο σταμάτησε στη μέση, checkpoint νεότερο από το τελευταίο πλήρες αρχείο· κρίσιμος: κανένα αρχείο) και `restic.backup` (κρίσιμος: κανένα στιγμιότυπο).

## Πρότυπα monitors

- **DNS**: Pi-hole μη προσβάσιμο, αποκλεισμός Pi-hole απενεργοποιημένος, παλιές λίστες αποκλεισμού Pi-hole, προειδοποιήσεις Pi-hole, AdGuard Home μη προσβάσιμο, προστασία AdGuard Home απενεργοποιημένη, παλιές ή κενές λίστες φίλτρων, Unbound μη προσβάσιμο, απαντήσεις SERVFAIL του Unbound, ερωτήματα που απορρίφθηκαν από το Unbound, άκυρες απαντήσεις DNSSEC.
- **Web**: API διαχείρισης Caddy μη προσβάσιμο, upstream Caddy εκτός λειτουργίας, αποτυχία επαναφόρτωσης ρύθμισης Caddy, απαντήσεις 5xx του Caddy.
- **Αποθήκευση**: μη υγιές cluster MinIO, δίσκοι ή κόμβοι MinIO εκτός σύνδεσης, δίσκοι σε healing, χαμηλός ελεύθερος χώρος MinIO, σφάλματα 5xx του API S3.
- **Ουρές μηνυμάτων**: Mosquitto μη προσβάσιμο, μηνύματα MQTT που απορρίφθηκαν, πελάτες MQTT που λείπουν.
- **Αντίγραφα ασφαλείας**: Proxmox Backup Server μη προσβάσιμο, datastore μη διαθέσιμο ή σχεδόν γεμάτο, αποτυχημένο αντίγραφο PBS, αποτυχημένη εργασία PBS, στιγμιότυπα που αποτυγχάνουν στην επαλήθευση, μη αναγνώσιμο αποθετήριο Borg ή restic, διακοπή του τελευταίου αντιγράφου Borg, αποθετήριο restic χωρίς στιγμιότυπα, και **τελευταίο αντίγραφο πολύ παλιό** για PBS (ανά ομάδα), Borg και restic (ανά αποθετήριο), με όρια σε ώρες (48 ώρες κρίσιμο, 26 ώρες προειδοποίηση από προεπιλογή).

## Έτοιμοι πίνακες ελέγχου

**Πίνακες ελέγχου › Κατάλογος**: Pi-hole, AdGuard Home και Unbound (οικογένεια **DNS**), Caddy (**Web**), MinIO (**Αποθήκευση**), Mosquitto (**Ουρές μηνυμάτων**), Proxmox Backup Server, Borg και restic (**Αντίγραφα ασφαλείας**).

## Δεν δοκιμάστηκαν

- Cluster MinIO με πολλούς κόμβους (δοκιμάστηκε σε έναν κόμβο και έναν δίσκο) και healing δίσκων.
- Proxmox Backup Server: συγχρονισμός μεταξύ δύο διακομιστών, ταινίες, αφαιρούμενα datastores και χώροι ονομάτων (διαβάζονται μέσω του API, χωρίς πραγματική δοκιμή).
- Pi-hole 6 μέσω HTTPS και ταυτοποίηση δύο παραγόντων· AdGuard Home πίσω από reverse proxy.
- Mosquitto μέσω TLS (`mqtts://`)· άλλοι brokers MQTT (EMQX, HiveMQ: τα θέματα `$SYS` τους διαφέρουν).
- Borg 2 (νέα μορφή και εντολές)· αποθετήρια restic σε S3 ή SFTP.
