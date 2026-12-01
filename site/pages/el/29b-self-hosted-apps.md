---
id: self-hosted-apps
path: /el/docs/self-hosted-apps/
title: "Αυτοφιλοξενούμενες εφαρμογές: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Αυτοφιλοξενούμενες εφαρμογές
section: Ενσωματώσεις
order: 29
updated: 2026-11-21
description: "Παρακολουθήστε τις πιο δημοφιλείς αυτοφιλοξενούμενες εφαρμογές με το HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea και Forgejo, Matrix Synapse, Home Assistant και Mastodon, μέσω του API ή των μετρήσεων Prometheus τους."
lead: "Οκτώ εφαρμογές που φιλοξενεί κανείς μόνος του, διαβασμένες μέσω της εγγενούς διεπαφής τους: υγεία, χρήστες, ουρές εργασιών, αποθήκευση, συγχρονισμός, με πρότυπα monitors και έτοιμο πίνακα ελέγχου για καθεμία."
---
## Με μια ματιά

Κάθε εφαρμογή διαβάζεται με τον πιο άμεσο τρόπο που προσφέρει: το API της όταν οι μετρήσεις Prometheus της παραλείπουν τα βασικά (Nextcloud, Jellyfin, Syncthing, Immich), διαφορετικά ένα προφίλ του [αναγνώστη OpenMetrics](/el/docs/generic-collection/). Όλα δοκιμάστηκαν με το πραγματικό λογισμικό που εκτελούνταν σε container σε περιβάλλον δοκιμών της S33D (τελευταία στήλη).

| Εφαρμογή | Συλλογή | Ενεργοποίηση | Namespace | Δοκιμάστηκε σε |
|---|---|---|---|---|
| Nextcloud | ανιχνευτής: `status.php` και API serverinfo | μόλις οριστεί το `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | ανιχνευτής: `/health` και API διακομιστή | auto στο `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | ανιχνευτής: REST API | auto στο `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (δύο συνδεδεμένες συσκευές) |
| Immich | ανιχνευτής: API διακομιστή | μόλις οριστεί το `url` | `immich.*` | Immich 3.4.2 |
| Gitea και Forgejo | προφίλ `gitea` ή `forgejo` (`/metrics`) | να δηλωθεί | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | προφίλ `synapse` (`/_synapse/metrics`) | να δηλωθεί | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | προφίλ `homeassistant` (`/api/prometheus`) | να δηλωθεί | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | προφίλ `mastodon` και `mastodon_streaming` | να δηλωθεί | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Οι ανιχνευτές μόνο διαβάζουν: καμία εγγραφή, καμία εργασία που ξεκινά, καμία κλήση που θα έκανε την εφαρμογή να επικοινωνήσει με εξωτερική υπηρεσία. Τα κλειδιά είναι προτιμότερο να μπαίνουν σε ένα αρχείο που διαβάζει μόνο ο agent (`api_key_file`, `token_file`), το οποίο διαβάζεται ξανά σε κάθε συλλογή: ένα κλειδί που άλλαξε λαμβάνεται υπόψη χωρίς επανεκκίνηση του agent. Το `hypha-agent check-config` τα εμφανίζει κρυμμένα.

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

Οι τέσσερις ανιχνευτές δέχονται `instances` (περισσότερα Nextcloud ή Syncthing σε ένα μηχάνημα, καθένα με το `name` του, ετικέτα `instance_name`).

## Nextcloud

Ο ανιχνευτής διαβάζει το `status.php` χωρίς λογαριασμό (εγκατεστημένο, λειτουργία συντήρησης, εκκρεμής αναβάθμιση βάσης δεδομένων, έκδοση) και μετά το API της εφαρμογής **serverinfo** (παρέχεται και ενεργοποιείται από προεπιλογή). Το πιο απλό είναι ένα token του ίδιου του serverinfo, που δίνει πρόσβαση μόνο σε αυτά τα στατιστικά:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Το ίδιο token μπαίνει στο `token_file` (κεφαλίδα `NC-Token`). Διαφορετικά, ένας λογαριασμός διαχειριστή και ένας κωδικός εφαρμογής (`username`, `password`).

- Έλεγχοι: `nextcloud.can_connect`, `nextcloud.status` (κρίσιμος σε λειτουργία συντήρησης, όταν η βάση δεδομένων περιμένει `occ upgrade` ή όταν η εγκατάσταση είναι ημιτελής· το serverinfo δεν ερωτάται τότε).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (ετικέτα `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (ετικέτα `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (ελεύθερος χώρος του φακέλου δεδομένων), `nextcloud.database.size` (ετικέτα `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

Οι αριθμοί αρχείων και αποθηκών είναι εκείνοι που το serverinfo κρατά ενημερωμένους μέσω της εργασίας παρασκηνίου του (το `occ serverinfo:update-storage-statistics` τους ανανεώνει). Οι ενημερώσεις εφαρμογών δεν διαβάζονται: ο ανιχνευτής κρατά τις προεπιλογές του serverinfo (`skipApps`, `skipUpdate`) ώστε το Nextcloud να μην ερωτά ποτέ το app store.

Το Nextcloud 35 (που φάνηκε στη δοκιμή) δημοσιεύει επίσης το `/metrics` σε μορφή OpenMetrics (ενεργοί χρήστες, συνεδρίες, εργασίες παρασκηνίου), περιορισμένο από προεπιλογή στο loopback (`openmetrics_allowed_clients` στο `config.php`): ο γενικός αναγνώστης μπορεί να το διαβάσει, ο ανιχνευτής καλύπτει τα βασικά.

## Jellyfin

Χωρίς κλειδί, ο ανιχνευτής διαβάζει το `/health` (`Healthy`, `Degraded`, `Unhealthy`) και τη δημόσια έκδοση. Με κλειδί API (**Dashboard › API Keys**), διαβάζει επίσης συνεδρίες, βιβλιοθήκες και προγραμματισμένες εργασίες. Το Jellyfin 12.4 δέχεται το κλειδί μόνο στην κεφαλίδα `Authorization: MediaBrowser Token="…"` (τα `X-Emby-Token` και `?api_key=` απορρίπτονται): αυτό στέλνει ο agent.

- Έλεγχοι: `jellyfin.can_connect`, `jellyfin.health` (προειδοποίηση αν `Degraded`, κρίσιμος αν `Unhealthy`), `jellyfin.scheduled_tasks` (προειδοποίηση όταν η τελευταία εκτέλεση μιας εργασίας απέτυχε, με το όνομα και το μήνυμά της).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Συνεδρίες ενεργές τα τελευταία 16 λεπτά: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`· `jellyfin.streams` (ετικέτα `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (ετικέτα `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Το `/metrics` του Jellyfin (`EnableMetrics` στο `system.xml`) δημοσιεύει μόνο μετρήσεις του runtime .NET και των αιτημάτων HTTP: ο γενικός αναγνώστης μπορεί να το διαβάσει επίσης.

## Syncthing

Χωρίς κλειδί, ο ανιχνευτής διαβάζει το `/rest/noauth/health`. Με το κλειδί του GUI (**Actions › Settings › GUI › API Key**, κεφαλίδα `X-API-Key`), διαβάζει συσκευές, συνδέσεις, φακέλους και σφάλματα κάθε λεπτό. Επειδή το `/rest/db/status` είναι δαπανηρό για το Syncthing, ο ανιχνευτής κάνει ένα αίτημα ανά φάκελο ανά λεπτό και σταματά στους 100 φακέλους.

- Έλεγχοι: `syncthing.can_connect`· `syncthing.folder` ανά φάκελο (ετικέτες `folder`, `folder_label`, `folder_type`): κρίσιμος σε σφάλμα (δείκτης `.stfolder` που λείπει, δικαιώματα, δίσκος), προειδοποίηση όταν δεν μπορούν να ληφθούν αρχεία ή αποτυγχάνει ο παρατηρητής αλλαγών, OK σε παύση· `syncthing.device` ανά απομακρυσμένη συσκευή (ετικέτες `device`, `device_id` σε 7 χαρακτήρες): OK συνδεδεμένη ή σε παύση, προειδοποίηση αποσυνδεδεμένη, με την ημερομηνία της τελευταίας εμφάνισής της.
- Φάκελοι: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`· `syncthing.folders` (ετικέτα `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Συσκευές: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 όσο είναι συνδεδεμένη), `syncthing.device.transfer.in` και `.transfer.out` (byte)· `syncthing.devices` (ετικέτα `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Το Syncthing 2.1 δημοσιεύει επίσης το `/metrics` (απαιτείται κλειδί): καταστάσεις και όγκοι φακέλων ως κωδικοί, χωρίς σφάλματα ή συσκευές που λείπουν· ο ανιχνευτής REST τα δίνει με απλές λέξεις.

## Immich

Χωρίς κλειδί, ο ανιχνευτής διαβάζει το `/api/server/ping` και την έκδοση. Με κλειδί API (**Account Settings › API Keys**) που διαθέτει τα δικαιώματα `server.storage`, `server.statistics` και `job.read` (και τίποτα άλλο), διαβάζει τον δίσκο της βιβλιοθήκης, τον αριθμό φωτογραφιών και βίντεο και τις ουρές εργασιών.

- Έλεγχοι: `immich.can_connect`, `immich.queues` (προειδοποίηση όταν μια ουρά είναι σε παύση ή περιέχει αποτυχημένες εργασίες, με τα ονόματά τους).
- `immich.storage.size`, `.storage.used`, `.storage.available` (byte), `immich.storage.usage` (%).
- `immich.assets` και `immich.usage.by_type` (ετικέτα `type`: `photo`, `video`), `immich.usage`, `immich.users`· ανά λογαριασμό (ετικέτα `user`): `immich.user.usage`, `immich.user.assets`, και με ποσόστωση `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (ετικέτες `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… και `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Οι μετρήσεις Prometheus του Immich (`IMMICH_TELEMETRY_INCLUDE=all`, θύρες 8081 και 8082) δίνουν κυρίως εσωτερικές διάρκειες και δραστηριότητα ουρών, χωρίς τον δίσκο ή την κατάσταση των ουρών: ο γενικός αναγνώστης μπορεί να τις διαβάσει επίσης. Παγίδα που παρατηρήθηκε στο Immich 3.4.2: με την προεπιλεγμένη διεύθυνση ακρόασης (`::`), και οι δύο θύρες απαντούν «400 Bad Request» σε κάθε αίτημα· ο ορισμός `IMMICH_HOST=0.0.0.0` τις κάνει αναγνώσιμες.

## Gitea και Forgejo

Στο `app.ini`: `[metrics] ENABLED = true` (ή `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` σε container). Με `[metrics] TOKEN = …`, το token μπαίνει στο `bearer_token_file`. Το Forgejo δημοσιεύει τις ίδιες οικογένειες `gitea_*` με το Gitea: τα προφίλ `gitea` και `forgejo` είναι πανομοιότυπα και δίνουν τα ίδια ονόματα `gitea.*`, επομένως τους ίδιους πίνακες ελέγχου και monitors (το `instance_name` τα ξεχωρίζει).

- `gitea.repositories`, `gitea.users` (ετικέτα `state`: `active`, `inactive` στο Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (ετικέτα `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Πρόκειται για μετρήσεις πλήθους από τη βάση δεδομένων (gauges): η υγεία του forge παρακολουθείται μέσω του `openmetrics.can_connect` και μιας συνθετικής δοκιμής HTTP στη διεπαφή web.

## Matrix Synapse

Στο `homeserver.yaml`: `enable_metrics: true` και ένας ειδικός listener, δεσμευμένος στο loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (ετικέτες `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, ετικέτα `name`: `federation_sender`, `appservice_sender`…).
- Ομοσπονδία: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Χρήστες: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (αναμονή για σύνδεση στη βάση δεδομένων), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Η δημόσια υγεία του Synapse παρακολουθείται επίσης με μια συνθετική δοκιμή HTTP στο `/health` (απάντηση `OK`) του listener των πελατών.

## Home Assistant

Στο `configuration.yaml`: `prometheus:` (η εγγενής ενσωμάτωση Prometheus). Η διαδρομή `/api/prometheus` απαιτεί ένα long-lived access token (**Profile › Security › Long-lived access tokens**), που ορίζεται στο `bearer_token_file`.

- Ανά οντότητα (ετικέτες `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = μη διαθέσιμη), `homeassistant.entity.state_changes`.
- Αισθητήρες: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm)· `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (ετικέτα `state`).
- Θερμοστάτες: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (ετικέτα `action`).
- `homeassistant.update.available` (1 = περιμένει μια ενημέρωση), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Ένα σπίτι με αρκετές εκατοντάδες οντότητες ξεπερνά το όριο των 2.000 σειρών ενός στόχου (τουλάχιστον δύο σειρές ανά οντότητα): αυξήστε το `max_series` στην καταχώριση ή εξαιρέστε domains στη ρύθμιση της ενσωμάτωσης Prometheus του Home Assistant (`filter`). Άλλες οικογένειες (`homeassistant_sensor_unit_*`, χρόνοι ενημερώσεων) μπορούν να προστεθούν μέσω των `metrics` και `rename`.

## Mastodon

Μεταβλητές περιβάλλοντος του Mastodon (που φάνηκαν στο 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, και είτε `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (το web και το Sidekiq εξυπηρετούν το καθένα το δικό του `/metrics` στο `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 από προεπιλογή: μία θύρα ανά υπηρεσία όταν εκτελούνται στο ίδιο μηχάνημα), είτε η διεργασία `bin/prometheus_exporter` που τα συγκεντρώνει. Το `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` προσθέτει τις ουρές του Sidekiq (μέγεθος, καθυστέρηση), το `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` τα αιτήματα HTTP. Ο διακομιστής streaming δημοσιεύει το `/metrics` στη θύρα του (4000) χωρίς καμία ρύθμιση.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (αναλυτικά): `mastodon.http.requests` (ετικέτα `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (summaries σε s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (με την κεφαλίδα `X-Request-Start` του reverse proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (ετικέτα `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` και `.queue.latency` (s, ανά `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (ετικέτα `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` και `.messages_sent` (ετικέτα `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Οι μετρήσεις Puma και ουρών Sidekiq συγκεντρώνονται από το Mastodon κατά διαστήματα: αμέσως μετά από μια επανεκκίνηση, λείπουν για λίγο. Η δημόσια υγεία παρακολουθείται επίσης με μια συνθετική δοκιμή HTTP στο `/health` (απάντηση `OK`) και στο `/api/v1/streaming/health`.

## Πρότυπα monitors

Στο **Monitors › Νέο › Από πρότυπο**, οικογένεια **Applications auto-hébergées** (αυτοφιλοξενούμενες εφαρμογές):

- **Nextcloud**: μη προσβάσιμο, εκτός λειτουργίας (συντήρηση, εκκρεμής αναβάθμιση), ελεύθερος χώρος (GiB), OPcache γεμάτο.
- **Jellyfin**: μη προσβάσιμο, μη υγιές, αποτυχημένες προγραμματισμένες εργασίες, ταυτόχρονες μετατροπές (transcodes).
- **Syncthing**: μη προσβάσιμο, φάκελος με βλάβη, συσκευή αποσυνδεδεμένη, συσκευή που λείπει για N ώρες, φάκελος που καθυστερεί μία ώρα.
- **Immich**: μη προσβάσιμο, μπλοκαρισμένες ουρές εργασιών (παύση, αποτυχίες), δίσκος βιβλιοθήκης, εργασίες σε αναμονή.
- **Gitea και Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: στόχος μη προσβάσιμος (ανά `instance_name`)· καθυστέρηση επεξεργασίας συμβάντων, ουρά ομοσπονδίας και αργά αιτήματα για το Synapse· οντότητα μη διαθέσιμη, χαμηλή μπαταρία και διαθέσιμη ενημέρωση στο Home Assistant· ουρές Sidekiq που καθυστερούν, εργασίες προς επανάληψη και αιτήματα σε αναμονή στο Puma για το Mastodon.

## Έτοιμοι πίνακες ελέγχου

**Πίνακες ελέγχου › Κατάλογος**, οικογένεια **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea και Forgejo, Matrix Synapse, Home Assistant, Mastodon (με streaming), που εγκαθίστανται με ένα κλικ και μετά επεξεργάζονται όπως κάθε πίνακας ελέγχου.

## Τι δοκιμάστηκε

Κάθε εφαρμογή εκτελέστηκε σε container στο περιβάλλον δοκιμών της S33D, με λογαριασμούς και δεδομένα δοκιμής που δημιουργήθηκαν για την περίσταση. Ο agent την διάβασε πρώτα σε λειτουργία dry-run και μετά ο agent 0.11 του host δοκιμών έστειλε τις μετρήσεις του στο HYPHA: κάθε έλεγχος και κάθε μέτρηση των έτοιμων πινάκων ελέγχου φάνηκε εκεί, εκτός από τα `synapse.push.processed` και `synapse.push.failed` (δεν υπήρχε πύλη push στη δοκιμή).

Βλάβες που προκλήθηκαν, φάνηκαν και μετά επανήλθαν στην κανονικότητα: Nextcloud σε λειτουργία συντήρησης (`nextcloud.status` κρίσιμος)· Jellyfin, Home Assistant και Sidekiq του Mastodon σταματημένα (κρίσιμο)· δεύτερο Syncthing σταματημένο (`syncthing.can_connect` κρίσιμος και, στο πρώτο, συσκευή αποσυνδεδεμένη ως προειδοποίηση με την ημερομηνία της τελευταίας σύνδεσής της)· φάκελος Syncthing χωρίς τον δείκτη `.stfolder` (κρίσιμο)· ουρά Immich σε παύση (προειδοποίηση).

Μένει να φανούν σε πραγματική εγκατάσταση: transcoding Jellyfin, pushes του Synapse και ομοσπονδία μεταξύ δύο διακομιστών Matrix, ένα σπίτι Home Assistant με αρκετές εκατοντάδες οντότητες (η δοκιμή είχε 127), ομοσπονδιακό Mastodon υπό φόρτο, ποσοστώσεις Immich· οι αποτυχημένες προγραμματισμένες εργασίες του Jellyfin και οι αποτυχημένες εργασίες του Immich δοκιμάστηκαν μόνο σε πραγματικές αποκρίσεις που τροποποιήθηκαν στις δοκιμές.
