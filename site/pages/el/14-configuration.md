---
id: configuration
path: /el/docs/configuration/
title: Αναφορά ρυθμίσεων του agent
nav: Ρυθμίσεις του agent
section: Εγκατάσταση του agent
order: 14
updated: 2026-12-04
description: "Όλα τα κλειδιά των hypha.yaml και conf.d: κλειδί, διακομιστής, ετικέτες, αρχεία καταγραφής, διεργασίες, δίκτυο, έλεγχοι, ενσωματώσεις, SNMP, ενέργειες, ενημερώσεις."
lead: Ένα κύριο αρχείο, προσθήκες στο conf.d και μια εντολή που τα ελέγχει όλα πριν από μια επανεκκίνηση.
---
## Πού βρίσκεται η ρύθμιση

| Σύστημα | Κύριο αρχείο | Προσθήκες |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` στο container | προσαρτημένο `/etc/hypha/conf.d/` |

Κανόνες ανάγνωσης:

- Τα αρχεία `conf.d/*.yaml` διαβάζονται μετά το κύριο αρχείο, με αλφαβητική σειρά, και συγχωνεύονται κλειδί προς κλειδί: ένα αντικείμενο συγχωνεύεται, μια λίστα αντικαθιστά τη λίστα, ένα κλειδί που λείπει διατηρεί την τιμή του.
- Οι μεταβλητές `HYPHA_API_KEY` και `HYPHA_URL` υπερισχύουν των αρχείων.
- Ένα μη αναγνώσιμο ή άκυρο αρχείο σταματά τον agent: ποτέ μια μισοδιαβασμένη ρύθμιση. Ένα άγνωστο κλειδί είναι μόνο προειδοποίηση.

Πριν από κάθε επανεκκίνηση:

```bash
sudo hypha-agent check-config
```

Η εντολή εμφανίζει τη συγχωνευμένη ρύθμιση, με κρυμμένα τα μυστικά, και ονομάζει το αρχείο πηγής κάθε σφάλματος.

## Γενικά κλειδιά

| Κλειδί | Προεπιλογή | Χρήση |
|---|---|---|
| `api_key` | (υποχρεωτικό) | κλειδί λήψης, `hph_` ακολουθούμενο από 40 χαρακτήρες |
| `url` | `https://hypha.s33d.fr` | διακομιστής λήψης· η δική σας διεύθυνση σε αυτοφιλοξενία |
| `hostname` | όνομα συστήματος | όνομα του host στο HYPHA |
| `language` | `fr` | Γλώσσα του τοπικού αρχείου καταγραφής, του `hypha-agent status` και των άλλων εντολών: ένας από τους 22 κωδικούς της διεπαφής (`en`, `de`, `ja`…· το `HYPHA_LANG` την αντικαθιστά. Το κείμενα που αποστέλλονται στο HYPHA ακολουθούν τη γλώσσα κάθε χρήστη |
| `tags` | `{}` | ετικέτες που προστίθενται σε ό,τι στέλνει ο agent· κλειδιά `a-z 0-9 _ . - /` |
| `interval` | `15s` | διάστημα μετρήσεων και ελέγχων (ελάχιστο 1 s) |
| `tls_skip_verify` | `false` | απενεργοποιήστε τους ελέγχους πιστοποιητικού μόνο για αυτοφιλοξενούμενο διακομιστή με εσωτερικό πιστοποιητικό |
| `proxy` | (κενό) | proxy HTTP· κενό = μεταβλητές `HTTPS_PROXY` και `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | ενταμιευτής δίσκου για αποτυχημένες αποστολές· οι παλαιότερες διαγράφονται όταν ξεπεραστεί το όριο |

## Αρχεία καταγραφής

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Μια γραμμή JSON αποκωδικοποιείται: το `message` ή `msg` γίνεται το μήνυμα, το `level` ή `severity` η κατάσταση, τα υπόλοιπα πηγαίνουν στα χαρακτηριστικά. Ένα μήνυμα περικόπτεται στα 32 KiB. Για να μειώσετε τον όγκο από την πλευρά του διακομιστή, δείτε επίσης τα [φίλτρα αποκλεισμού](/el/docs/logs/).

## Διεργασίες, δίκτυο, containers

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Έλεγχοι

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

Οι έλεγχοι HTTP και TCP ξεκινούν από το host: βλέπουν εσωτερικές διευθύνσεις. Για προγραμματισμένες δοκιμές με ιστορικό και ισχυρισμούς, δείτε τις [συνθετικές δοκιμές](/el/docs/synthetics/).

## Ενσωματώσεις

Κάθε ενσωμάτωση ενεργοποιείται μόνη της όταν εντοπιστεί το λογισμικό της (`enabled: auto`), ή επιβάλλεται (`true`) ή απενεργοποιείται (`false`). Η κατάστασή της εμφανίζεται στο **Ρυθμίσεις › Agents**: ok, απούσα, απενεργοποιημένη ή το σφάλμα που προέκυψε. Καθεμία περιγράφεται στις σελίδες [Ενσωματώσεις](/el/docs/integrations/), [Βάσεις δεδομένων](/el/docs/databases/), [SNMP](/el/docs/snmp/), [Clouds](/el/docs/cloud/), [Εικονικοποίηση](/el/docs/virtualization/), [Kubernetes](/el/docs/kubernetes/), [Τεχνητή νοημοσύνη και GPU](/el/docs/ai-and-gpu/) και [Γενική συλλογή](/el/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: λίστες, που επίσης αθροίζονται μεταξύ των αρχείων `conf.d`).

### Περισσότερα στιγμιότυπα

Για να διαβάσετε περισσότερους στόχους μιας ενσωμάτωσης (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), δώστε μια λίστα `instances`. Κάθε καταχώριση έχει ένα `name` (πεζά γράμματα, ψηφία, `-` και `_`), ξεκινά από τις προεπιλογές της ενσωμάτωσης και αθροίζεται μεταξύ των αρχείων `conf.d`. Τα δεδομένα της φέρουν την ετικέτα `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Μετρήσεις και ίχνη εφαρμογών

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Η ακρόαση εκτός του loopback προκαλεί προειδοποίηση: ανοίγει τη θύρα στο δίκτυο.

Η λήψη syslog (`syslog:`, απενεργοποιημένη από προεπιλογή) περιγράφεται στη [Γενική συλλογή](/el/docs/generic-collection/).

## Κανάλι ελέγχου, ενημερώσεις, ενέργειες

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Οι ενέργειες είναι απενεργοποιημένες από προεπιλογή. Η ίδια η υπηρεσία του agent δεν αγγίζεται ποτέ, όποια κι αν είναι η λίστα. Ένα επώνυμο script πρέπει να έχει απόλυτη διαδρομή, να ανήκει στον root και να μην είναι εγγράψιμο ούτε από την ομάδα ούτε από τους άλλους· εκτελείται χωρίς ορίσματα και η έξοδός του περιορίζεται στα 64 KiB. Δείτε [Εξήγηση και επισκευή](/el/docs/explain-and-repair/) και [Στόλος και ενημερώσεις](/el/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Οι εκδόσεις, τα προφίλ και οι ρυθμίσεις SNMPv3 βρίσκονται στη σελίδα [SNMP](/el/docs/snmp/). Τα μυστικά SNMP μένουν στη ρύθμιση του agent: δεν πηγαίνουν ποτέ στον διακομιστή.
