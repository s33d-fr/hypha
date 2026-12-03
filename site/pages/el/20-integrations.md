---
id: integrations
path: /el/docs/integrations/
title: Ενσωματώσεις συστήματος, web και αλληλογραφίας
nav: Σύστημα, web και αλληλογραφία
section: Ενσωματώσεις
order: 20
updated: 2026-12-02
description: "Ενσωματώσεις του agent HYPHA: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, πιστοποιητικά, SMART, αισθητήρες, ρολόι, ενημερώσεις, χρονιστές systemd, VirtualBox, Btrfs, NFS."
lead: Ο agent αναγνωρίζει το εγκατεστημένο λογισμικό και συλλέγει τις μετρήσεις του, με ονόματα συμβατά με το Datadog. Οι περισσότερες ενσωματώσεις ενεργοποιούνται μόνες τους.
---
## Πώς λειτουργεί

- `enabled: auto`: η ενσωμάτωση ενεργοποιείται μετά από μια πρώτη επιτυχή ανάγνωση. Λογισμικό που απουσιάζει: κατάσταση «απούσα», κανένας έλεγχος, νέα απόπειρα κάθε 10 λεπτά.
- Το `enabled: true` επιβάλλει την ενσωμάτωση, το `enabled: false` την απενεργοποιεί.
- Κάθε ενσωμάτωση δημοσιεύει έναν έλεγχο `<name>.can_connect` και δεν χαλά ποτέ τον agent αν λείπει το εργαλείο.
- Η κατάσταση καθεμιάς εμφανίζεται στο **Ρυθμίσεις › Agents**.

Οι ρυθμίσεις μπαίνουν κάτω από το `integrations.<name>` στη [ρύθμιση](/el/docs/configuration/). Οι βάσεις δεδομένων έχουν τη δική τους σελίδα: [Βάσεις δεδομένων](/el/docs/databases/).

## Web servers και load balancers

| Ενσωμάτωση | Πηγή | Κύριες μετρήσεις | Ενεργοποίηση |
|---|---|---|---|
| `nginx` | σελίδα `stub_status` | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` και `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | socket διαχείρισης (`show stat`) ή σελίδα CSV | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | μετρητές επιδόσεων | `iis.requests_per_s`, `iis.current_connections` | auto |

Για το nginx, ανοίξτε τη σελίδα κατάστασης μόνο στο loopback:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

Τα αρχεία καταγραφής πρόσβασης των nginx, Apache και HAProxy αναλύονται κατά την άφιξη: μέθοδος, διαδρομή, κωδικός HTTP, διάρκεια, διεύθυνση πελάτη. Δείτε [Αρχεία καταγραφής](/el/docs/logs/).

Τα PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn και Supervisor, καθώς και τα PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper και Ceph, έχουν τους ειδικούς ανιχνευτές τους: δείτε [Εφαρμογές και υπηρεσίες](/el/docs/applications-and-services/).

Jenkins, GitHub (και GitHub Enterprise Cloud), μητρώο Zot και Odoo: δείτε [CI, forges και επιχειρηματικές εφαρμογές](/el/docs/ci-forges-and-business-apps/).

## DNS

Το `bind` διαβάζει το κανάλι στατιστικών JSON (`statistics-channels { inet 127.0.0.1 port 8053; };`), διαφορετικά το `rndc status`. Μετρήσεις: `bind.queries` ανά τύπο, `bind.responses.nxdomain`, `bind.responses.servfail`, `bind.zone.serial` ανά ζώνη, `bind.recursive_clients`.

Τα Pi-hole, AdGuard Home και Unbound, καθώς και τα Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg και restic, έχουν τη δική τους σελίδα: [Δίκτυο, αποθήκευση και αντίγραφα ασφαλείας](/el/docs/network-storage-backups/).

Το Freebox και το Livebox (ανάγνωση του router μόνο για ανάγνωση) και η άμυνα του host (θύρες σε ακρόαση, αποτυχίες ταυτοποίησης, ανιχνεύσεις web) έχουν δική τους σελίδα: [Router και άμυνα](/el/docs/boxes-and-defense/).

## Αλληλογραφία

| Ενσωμάτωση | Πηγή | Μετρήσεις και έλεγχοι |
|---|---|---|
| `postfix` | `postqueue -j` και αρχεία καταγραφής παράδοσης | `postfix.queue.size` ανά ουρά (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | τοπική σελίδα `/stat` | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, `rspamd.actions` ανά ενέργεια, `rspamd.connections` |
| `exchange` (Windows) | μετρητές επιδόσεων | `exchange.queue.<state>` ανά αποθήκη μεταφοράς, `exchange.database.mounted` (και έλεγχος), `exchange.imap.connections`· έλεγχοι για μηνύματα poison και ανασταλμένα |

Για να ελέγξετε την αλληλογραφία από άκρο σε άκρο (banner SMTP, IMAP, αποστολή και μετά λήψη, SPF, DKIM, DMARC, λίστες αποκλεισμού), δείτε τις [συνθετικές δοκιμές αλληλογραφίας](/el/docs/synthetics/).

## Ασφάλεια και πρόσβαση

- `openvpn`: αρχεία κατάστασης (διακομιστής: συνδεδεμένοι πελάτες· πελάτης: ρυθμός διέλευσης του τούνελ): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. Ένα αρχείο παγωμένο για 10 λεπτά κάνει το `openvpn.can_connect` κρίσιμο.
- `fail2ban`: `fail2ban-client status`, που διαβάζεται κάθε 5 λεπτά: `fail2ban.banned`, `fail2ban.failed` ανά jail.
- Αρχεία καταγραφής ταυτοποίησης: οι γραμμές `sshd`, `sudo`, `su` και `fail2ban` αναλύονται κατά την άφιξη (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). Το πρότυπο «Επίθεση ωμής βίας SSH» στηρίζεται σε αυτές.
- `ssh`: διαθεσιμότητα και banner των διακομιστών SSH, χωρίς ταυτοποίηση (ο agent διαβάζει το banner, στέλνει το δικό του και κλείνει· ο διακομιστής καταγράφει μια σύνδεση που έκλεισε πριν από την ταυτοποίηση). Ένας έλεγχος `ssh.can_connect` ανά στόχο: κρίσιμος αν η θύρα δεν απαντά ή δεν μιλά SSH, προειδοποίηση αν το banner δεν ταιριάζει με το `expect_banner` ή αν ανακοινώνει πρωτόκολλο 1· μέτρηση `ssh.response_time`. Ανενεργός μέχρι να δοθούν στόχοι:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: REST API του διαχειριστή Wazuh (θύρα 55000), με λογαριασμό API που διαθέτει τον ρόλο `readonly` (`url`, `username`, `password`, `insecure: true` για το αυτοϋπογεγραμμένο πιστοποιητικό του). Δαίμονες του διαχειριστή (`wazuh.manager.daemons`: κρίσιμο αν σταματήσει το analysisd, remoted, wazuh-db, modulesd…), agents ανά κατάσταση σύνδεσης (`wazuh.agents`, ετικέτα `status`), συμβάντα που ελήφθησαν, επεξεργάστηκαν και απορρίφθηκαν, ειδοποιήσεις που γράφτηκαν, χρήση των ουρών analysisd και remoted, συνεδρίες και byte του remoted.
- `suricata`: το αρχείο `eve.json` (από προεπιλογή `/var/log/suricata/eve.json`), που παρακολουθείται καθώς μεγαλώνει: η τελευταία εγγραφή `stats` (πακέτα που συλλέχθηκαν και απορρίφθηκαν, ποσοστό απορρίψεων `suricata.capture.drop_rate`, αποκωδικοποίηση, ροές, TCP, ανίχνευση, ροές ανά πρωτόκολλο εφαρμογής, μνήμη) και ειδοποιήσεις που μετρώνται ανά σοβαρότητα και ενέργεια (`suricata.alerts`). Έλεγχος `suricata.can_read`: κρίσιμος αν η τελευταία εγγραφή `stats` είναι παλαιότερη από το `stale_after` (5 λεπτά· το Suricata έχει σταματήσει ή το `stats` λείπει από τους τύπους του `eve-log`). Στην πρώτη διέλευση διαβάζονται μόνο τα τελευταία 4 MiB του αρχείου.

## Πιστοποιητικά

Το `x509` παρακολουθεί τα πιστοποιητικά που είναι εγκατεστημένα στο host: `tls.cert.days_left` και ο έλεγχος `tls.cert.expiry` (προειδοποίηση κάτω από 21 ημέρες, κρίσιμο κάτω από 7 ημέρες), που διαβάζονται κάθε ώρα.

- Διαδρομές που διαβάζονται από προεπιλογή: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Ανακάλυψη (`discover`, ενεργή από προεπιλογή): τα πιστοποιητικά που δηλώνονται από τα Apache, nginx, Postfix, Dovecot και HAProxy.
- Windows: ο χώρος αποθήκευσης του υπολογιστή (`stores: [My]`), χωρίς τα πιστοποιητικά που αντικαταστάθηκαν από νεότερο ή που έχουν λήξει εδώ και περισσότερες από 30 ημέρες.

Η σελίδα **Πιστοποιητικά** της διεπαφής συγκεντρώνει όλα τα πιστοποιητικά που συλλέγονται από τους agents και τις συνθετικές δοκιμές, ταξινομημένα κατά λήξη.

## Υλικό και σύστημα

| Ενσωμάτωση | Πηγή | Μετρήσεις και έλεγχοι |
|---|---|---|
| `smart` | `smartctl`, κάθε 30 λεπτά, χωρίς να ξυπνά δίσκο που κοιμάται | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` ή `ntpq`· `w32tm` σε Windows | `ntp.offset`, έλεγχος `ntp.in_sync` |
| `updates` | cache του διαχειριστή πακέτων (χωρίς `apt update`), που διαβάζεται κάθε ώρα | `system.updates.pending`, `.security`, `system.reboot_required`· Windows: έλεγχος `windows.updates.pending` |
| `systemd_timers` | `systemctl` | έλεγχος `systemd.timer`: κρίσιμος αν η τελευταία εκτέλεση απέτυχε, προειδοποίηση αν ένας ενεργός χρονιστής δεν έχει εκτελεστεί για δύο περιόδους |
| `virtualbox` | `VirtualBox.xml` των λογαριασμών και διεργασίες | `virtualbox.vms.running`, `.total`, έλεγχος `virtualbox.vm.running` για τις VM με αυτόματη εκκίνηση |
| `btrfs` | `/sys/fs/btrfs` (μετρητές σφαλμάτων: πυρήνας 5.14 και νεότερος, διαφορετικά `btrfs device stats`) | ανά προσαρτημένο σύστημα αρχείων: `btrfs.allocated`, `.used`, `.usage` ανά τύπο (`usage_type`) και προφίλ (`replication_type`), `btrfs.unallocated` και `.unallocated.pct`, `btrfs.device.errors`· έλεγχος `btrfs.health`: κρίσιμος αν λείπει μια συσκευή, προειδοποίηση αν οι μετρητές σφαλμάτων δεν είναι μηδενικοί |
| `nfs` | πελάτης: `/proc/1/mountstats`· διακομιστής: `/proc/net/rpc/nfsd` | πελάτης, ανά προσάρτηση: λειτουργίες, byte που διαβάστηκαν και γράφτηκαν, μέσοι χρόνοι μετ' επιστροφής και εκτέλεσης, αναμεταδόσεις, λήξεις χρόνου, χρήση· έλεγχος `nfs.mount` (κρίσιμος αν το `statfs` δεν απαντά εντός του `timeout`, 5 s: κολλημένη προσάρτηση). Διακομιστής: νήματα nfsd, κλήσεις RPC και κακές κλήσεις, byte, λειτουργίες ανά έκδοση, εξαγωγές· έλεγχος `nfs.server` |

Ένας διακομιστής NFS σε container κρατά τα στατιστικά του στον δικό του χώρο ονομάτων δικτύου: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. Το `nfs.mounts` περιορίζει τις προσαρτήσεις που παρακολουθούνται (μοτίβα).

## Διεργασίες, θύρες και σελίδες

Χωρίς καμία ειδική ενσωμάτωση, ο agent μπορεί επίσης να ελέγξει:

- ότι μια διεργασία υπάρχει (`checks.processes`): έλεγχος `process.up` και μέτρηση `process.count`·
- μια σελίδα HTTP (`checks.http`) ή μια θύρα TCP (`checks.tcp`), από το δίκτυο του host.

## Οι δικές σας μετρήσεις

Ο agent ακούει για StatsD σε μορφή DogStatsD στο `127.0.0.1:8125/udp`, συγκεντρώνει ανά 15 δευτερόλεπτα και στέλνει τα πάντα ως κανονικές μετρήσεις:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Για μια εφαρμογή που δημοσιεύει ήδη μετρήσεις OpenMetrics, για scripts ή προγράμματα ελέγχου (plugins), ή για αρχεία καταγραφής που αποστέλλονται μέσω syslog, δείτε [Γενική συλλογή](/el/docs/generic-collection/).

Οι μετρητές (`c`) γίνονται αθροίσματα, τα gauges (`g`) τιμές, οι χρονιστές (`ms`, `h`) κατανομές (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). Για τις μετρήσεις OpenTelemetry, δείτε [Ίχνη](/el/docs/traces/).
