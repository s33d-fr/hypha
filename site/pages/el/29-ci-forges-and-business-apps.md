---
id: ci-forges
path: /el/docs/ci-forges-and-business-apps/
title: "CI, forges, registries και επιχειρηματικές εφαρμογές: Jenkins, GitHub, Zot, Odoo"
nav: CI, forges και επιχειρηματικές εφαρμογές
section: Ενσωματώσεις
order: 29
updated: 2026-11-21
description: "Ενσωματώσεις του agent HYPHA για το Jenkins (JSON API), το GitHub και το GitHub Enterprise Cloud (συνδέτης μόνο ανάγνωσης), το μητρώο OCI Zot (επέκταση μετρήσεων) και το Odoo (υγεία, έκδοση, workers): ρυθμίσεις, δικαιώματα, μετρήσεις, έλεγχοι, πρότυπα monitors."
lead: Builds που αποτυγχάνουν, ουρές που μεγαλώνουν, workflows στο κόκκινο, το μητρώο και το ERP, που διαβάζονται μόνο για ανάγνωση από τον agent.
---
## Αρχή

Αυτές οι ενσωματώσεις ακολουθούν τους κανόνες των άλλων ([Εφαρμογές και υπηρεσίες](/el/docs/applications-and-services/)): σε λειτουργία `auto`, ένας ανιχνευτής του οποίου το λογισμικό απαντά στη συνηθισμένη διεύθυνσή του ενεργοποιείται μόνος του· μια διεύθυνση ή ένας λογαριασμός που ορίζεται στη ρύθμιση δηλώνει πρόθεση και οι αποτυχίες αναφέρονται από την πρώτη εκτέλεση. Μόλις το λογισμικό φανεί, ο έλεγχος `<name>.can_connect` γίνεται κρίσιμος αν σταματήσει να απαντά. Περισσότεροι στόχοι δηλώνονται με `instances` ([Ρυθμίσεις](/el/docs/configuration/)). Τίποτα δεν γράφεται ποτέ: κανένα build δεν ξεκινά, κανένα workflow δεν εκτελείται ξανά, καμία εικόνα δεν αποστέλλεται, καμία βάση του Odoo δεν ανοίγει.

Κάθε ενσωμάτωση έχει τα [πρότυπα monitors](/el/docs/monitors/) (οικογένειες «CI et forges», «Dépôts et registres», «Applications métier») και τον έτοιμο πίνακα ελέγχου της (**Πίνακες ελέγχου › Κατάλογος**).

## Jenkins

Ο agent διαβάζει το JSON API του Jenkins κάθε 60 δευτερόλεπτα: `/api/json` (jobs και τα τελευταία builds τους, φάκελοι και έργα multibranch μέχρι τρία επίπεδα), `/queue/api/json` (ουρά builds), `/computer/api/json` (executors και κόμβοι) και, όταν είναι εγκατεστημένο το plugin Metrics, οι έλεγχοι υγείας του. Σε λειτουργία `auto`, ο ανιχνευτής ενεργοποιείται όταν ένα Jenkins απαντά στο `127.0.0.1:8080` (κεφαλίδα `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Δικαιώματα του λογαριασμού (στρατηγική matrix): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Προαιρετικά: **Metrics/HealthCheck** (plugin Metrics) για τους ελέγχους υγείας του· **Agent/Connect** για τον ελεύθερο χώρο και τον χρόνο απόκρισης των κόμβων, που το Jenkins εμφανίζει μόνο με αυτό το δικαίωμα. Το Agent/Connect επιτρέπει επίσης τη σύνδεση ενός build agent: παραχωρήστε το μόνο αν ο χώρος δίσκου των κόμβων σας ενδιαφέρει περισσότερο από αυτόν τον κίνδυνο.

| Μέτρηση | Σημασία |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | jobs που παρακολουθούνται, με αποτυχημένο τελευταίο build, ασταθή, απενεργοποιημένα, σε εκτέλεση |
| `jenkins.job.health` (`job`) | υγεία του job (0 έως 100, ο «καιρός» του Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | διάρκεια του τελευταίου ολοκληρωμένου build, σε δευτερόλεπτα |
| `jenkins.job.last_success.age` (`job`) | χρόνος από το τελευταίο επιτυχές build |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | ουρά builds: σε αναμονή, μπλοκαρισμένα, έτοιμα, χαρακτηρισμένα «stuck», αναμονή του παλαιότερου |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executors, απασχολημένοι, αδρανείς, ποσοστό απασχόλησης (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | κόμβοι και κόμβοι εκτός σύνδεσης |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | ελεύθερος χώρος και χρόνος απόκρισης των κόμβων (δικαίωμα Agent/Connect) |
| `jenkins.health_check` (`check`) | έλεγχοι του plugin Metrics (1 υγιές, 0 αποτυγχάνει) |
| `jenkins.quieting_down` | 1 ενώ προετοιμάζεται τερματισμός |

Έλεγχοι: `jenkins.can_connect`· `jenkins.job.status` ανά job (CRIT όταν το τελευταίο build απέτυχε, WARN όταν είναι ασταθές ή ακυρώθηκε· ένα job που δεν έχει ποτέ εκτελεστεί ή είναι απενεργοποιημένο δεν κρίνεται)· `jenkins.node.status` ανά κόμβο (CRIT εκτός σύνδεσης, WARN τέθηκε εκτός σύνδεσης από διαχειριστή)· `jenkins.queue` (WARN όταν το Jenkins χαρακτηρίζει builds ως stuck, με τον λόγο: «there are no nodes with the label…»)· `jenkins.health` (CRIT όταν αποτυγχάνει ένας έλεγχος του plugin Metrics, WARN κατά τη διάρκεια προετοιμαζόμενου τερματισμού).

Πρότυπα: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Έτοιμος πίνακας ελέγχου: **Jenkins**.

Δοκιμάστηκε σε Jenkins 2.580.2 LTS (εικόνα `jenkins/jenkins:lts-jdk21`, plugins Folders και Metrics), με λογαριασμό που διαθέτει τα παραπάνω δικαιώματα: επιτυχημένα, αποτυχημένα, ασταθή και εμφωλευμένα jobs, ένα build κολλημένο λόγω έλλειψης κόμβου με την ετικέτα του, ένας κόμβος που δεν συνδέθηκε ποτέ (CRIT), Jenkins σταματημένο (CRIT, και μετά επιστροφή στο πράσινο).

## GitHub

Συνδέτης μόνο ανάγνωσης προς το **github.com** ή το **GitHub Enterprise Cloud** (`*.ghe.com`), φτιαγμένος όπως οι [συνδέτες cloud](/el/docs/cloud/): ένας μοναδικός agent τον ερωτά και οι μετρήσεις του φέρουν το όνομα αυτού του agent. Σε κάθε `interval` (5 λεπτά από προεπιλογή), για κάθε επώνυμο αποθετήριο:

- ο προεπιλεγμένος κλάδος (διαβάζεται ξανά κάθε 6 ώρες)·
- οι τελευταίες 100 εκτελέσεις GitHub Actions: η τελευταία ολοκληρωμένη εκτέλεση κάθε workflow στον προεπιλεγμένο κλάδο (τα pull requests και τα tags εξαιρούνται), οι εκτελέσεις σε ουρά και σε εξέλιξη·
- με token που το επιτρέπει: ανοιχτές ειδοποιήσεις Dependabot, code scanning και secret scanning (το πολύ 100 ανά είδος)·
- η ποσόστωση του API (`/rate_limit`, που δεν προσμετράται στην ποσόστωση).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

Χωρίς token, μπορούν να διαβαστούν μόνο δημόσια αποθετήρια και το GitHub παρέχει **60 αιτήματα ανά ώρα** στη δημόσια διεύθυνση του μηχανήματος (δύο ανά αποθετήριο και ανά ερώτηση): το διάστημα είναι τότε τουλάχιστον 5 λεπτά και ο agent προειδοποιεί όταν τα αποθετήρια που ορίστηκαν θα υπερέβαιναν αυτή την ποσόστωση. Με token (5.000 αιτήματα ανά ώρα), τουλάχιστον ένα λεπτό. Συνιστώμενο token: ένα **fine-grained token** περιορισμένο στα αποθετήρια που παρακολουθούνται, μόνο ανάγνωση: **Actions**, **Metadata** και, για τις ειδοποιήσεις, **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Ένα είδος ειδοποίησης που το token δεν μπορεί να διαβάσει παραλείπεται και κατονομάζεται στο μήνυμα του `github.can_connect`.

| Μέτρηση | Σημασία |
|---|---|
| `github.workflows.failing` (`repo`) | workflows των οποίων η τελευταία εκτέλεση στον προεπιλεγμένο κλάδο απέτυχε |
| `github.workflow.run.duration` (`repo`, `workflow`) | διάρκεια της τελευταίας ολοκληρωμένης εκτέλεσης |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | εκτελέσεις σε ουρά, σε εξέλιξη, αναμονή της παλαιότερης εκτέλεσης σε ουρά (δευτερόλεπτα) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | ανοιχτές ειδοποιήσεις ανά σοβαρότητα (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | εκτεθειμένα μυστικά, ανοιχτές ειδοποιήσεις |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | ποσόστωση του API |

Έλεγχοι: `github.can_connect`· `github.workflow.status` ανά workflow (CRIT απέτυχε ή έληξε ο χρόνος, WARN ακυρώθηκε ή περιμένει μια ενέργεια)· `github.security` ανά αποθετήριο (CRIT όταν είναι ανοιχτή μια κρίσιμη ειδοποίηση ή ένα εκτεθειμένο μυστικό, WARN για ειδοποίηση υψηλής σοβαρότητας)· `github.rate_limit` (WARN κάτω από το 10 % της ποσόστωσης, CRIT όταν εξαντληθεί). Τα workflows του ίδιου του GitHub (Dependabot, dependency graph) κατονομάζονται από τη διαδρομή τους (`dependabot/update-graph`).

Πρότυπα: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Έτοιμος πίνακας ελέγχου: **GitHub**.

Δοκιμάστηκε στο δημόσιο API του github.com, χωρίς token, με δημόσιο αποθετήριο (επιτυχημένα workflows, δυναμικό workflow του Dependabot). Το token, οι ειδοποιήσεις ασφαλείας και το GitHub Enterprise Cloud ακολουθούν την τεκμηρίωση του GitHub REST API (έκδοση 2022-11-28) και τις μορφές απόκρισής του, που αναπαράγονται στις δοκιμές του agent· δεν έχουν ακόμη διαβαστεί σε πραγματικό λογαριασμό.

## Zot

Το μητρώο OCI [Zot](https://zotregistry.dev) δημοσιεύει τις μετρήσεις του σε μορφή Prometheus μέσω της επέκτασης `metrics` (πλήρης εικόνα· η εικόνα «minimal» δεν την έχει). Στο `config.json` του Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Στη συνέχεια το προφίλ `zot` του [αναγνώστη OpenMetrics](/el/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Μέτρηση | Σημασία |
|---|---|
| `zot.http.requests` (`code`, `method`) | αιτήματα ανά δευτερόλεπτο |
| `zot.http.latency` (`method`) | καθυστέρηση (ιστόγραμμα: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | λήψεις και αποστολές εικόνων ανά δευτερόλεπτο |
| `zot.repo.storage` (`repo`) | χώρος που χρησιμοποιείται ανά αποθετήριο, σε byte |
| `zot.storage.lock_latency` (`locktype`) | αναμονή κλειδώματος αποθήκευσης (ιστόγραμμα) |
| `zot.gc.duration` | garbage collection αποθήκευσης (summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | εργασίες παρασκηνίου: ουρά, workers απασχολημένοι ή αδρανείς |

Πρότυπα: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Έτοιμος πίνακας ελέγχου: **Zot**.

Δοκιμάστηκε σε Zot v2.1.23 (εικόνα `zot-linux-amd64`, σε container): μια εικόνα που στάλθηκε και μετά λήφθηκε, το μητρώο σταματημένο (`openmetrics.can_connect` CRIT, και μετά επιστροφή στο πράσινο).

## Odoo

Ο agent διαβάζει το Odoo (17 και νεότερο) κάθε 30 δευτερόλεπτα, χωρίς λογαριασμό:

- το `/web/health`· από το Odoo 18, το `?db_server_status=1` ελέγχει επίσης ότι ο διακομιστής PostgreSQL απαντά: η αποτυχία του επιστρέφει «fail»·
- την έκδοση μέσω XML-RPC (`/xmlrpc/2/common`, μέθοδος `version`), με εναλλακτική το `/web/webclient/version_info` όταν το XML-RPC είναι απενεργοποιημένο ή αφαιρεμένο·
- τον χρόνο απόκρισης καθενός·
- όταν το url δείχνει το ίδιο το μηχάνημα: διεργασίες Odoo στο `/proc` (master ή threaded server, workers, διεργασία gevent για ειδοποιήσεις σε πραγματικό χρόνο) και η resident μνήμη τους. Με εγκατεστημένο το `setproctitle`, οι workers HTTP και cron διακρίνονται· χωρίς αυτό (επίσημη εικόνα), είναι «worker».

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Μέτρηση | Σημασία |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` ή `version_info`) | χρόνος απόκρισης, σε χιλιοστά του δευτερολέπτου |
| `odoo.database.reachable` | 1 όταν ο διακομιστής PostgreSQL του Odoo απαντά (Odoo 18 και νεότερο) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | διεργασίες και resident μνήμη ανά ρόλο |
| `odoo.workers` | workers σε εκτέλεση (λειτουργία πολλαπλών διεργασιών, `workers` > 0) |

Έλεγχοι: `odoo.can_connect` (με την έκδοση) και `odoo.health` (CRIT όταν το `/web/health` επιστρέφει «fail»). Η ίδια η PostgreSQL παρακολουθείται από την [ενσωμάτωση PostgreSQL](/el/docs/databases/).

Πρότυπα: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Έτοιμος πίνακας ελέγχου: **Odoo**.

Δοκιμάστηκε σε Odoo 19.0 (επίσημη εικόνα `odoo:19`, λειτουργία πολλαπλών διεργασιών με δύο workers HTTP και έναν cron, PostgreSQL 17): έκδοση που διαβάστηκε μέσω XML-RPC, πέντε διεργασίες που φάνηκαν (master, τρεις workers, gevent), συνδέσεις στη βάση δεδομένων απαγορευμένες (`odoo.health` CRIT, και μετά επιστροφή στο πράσινο), Odoo σταματημένο (CRIT).
