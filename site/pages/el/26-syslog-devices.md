---
id: syslog-devices
path: /el/docs/syslog-devices/
title: Συσκευές δικτύου και ασφάλειας (syslog)
nav: Συσκευές (syslog)
section: Ενσωματώσεις
order: 26
updated: 2026-11-20
description: Στείλτε το syslog ενός firewall ή router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) σε έναν agent HYPHA και διαβάστε απορρίψεις, απειλές, συνδέσεις διαχειριστών και συμβάντα VPN.
lead: Η συσκευή στέλνει τα αρχεία καταγραφής της σε έναν agent του δικτύου σας· ο διακομιστής τα χωρίζει με το μοντέλο του κατασκευαστή και παράγει χαρακτηριστικά κοινά για όλες τις συσκευές.
---
## Πώς λειτουργεί

1. Η συσκευή στέλνει το syslog της (UDP ή TCP) σε έναν agent HYPHA του δικτύου της.
2. Ο agent το λαμβάνει, αποκωδικοποιεί την κεφαλίδα syslog και καταγράφει, από τον κανόνα `parsers`, ποιο μοντέλο ανάλυσης εφαρμόζεται (χαρακτηριστικό `syslog.parser`).
3. Ο διακομιστής χωρίζει το μήνυμα με αυτό το μοντέλο: ενέργεια του firewall, διευθύνσεις και θύρες, πρωτόκολλο, κανόνας, χρήστης, διεπαφή, η ίδια η σοβαρότητα της συσκευής, τύπος συμβάντος.

> **Δοκιμασμένο σε δείγματα, όχι στις συσκευές.** Κάθε μοντέλο ελέγχθηκε με γραμμές που ελήφθησαν από τη δημόσια τεκμηρίωση του κατασκευαστή (ή, όταν ο κατασκευαστής δεν δημοσιεύει καμία, από δημόσιο οδηγό ενσωμάτωσης ή από την τεκμηριωμένη μορφή), που στάλθηκαν μέσω UDP και TCP σε έναν agent δοκιμών. Καμία από αυτές τις συσκευές δεν συνδέθηκε πραγματικά. Μια γραμμή που το μοντέλο δεν αναγνωρίζει διατηρεί ολόκληρο το κείμενό της στο μήνυμα, χωρίς προσθήκη χαρακτηριστικών.

## Ενεργοποιήστε τη λήψη σε έναν agent

Η λήψη syslog είναι απενεργοποιημένη από προεπιλογή. Προσθέστε ένα αρχείο `conf.d/40-syslog.yaml` στον agent που θα λαμβάνει τα αρχεία καταγραφής:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- Μια θύρα πάνω από 1024 (εδώ 5514) δεν χρειάζεται επιπλέον δικαιώματα για τον agent· η θύρα 80 απορρίπτεται.
- Ο agent δεν αγγίζει ποτέ ένα firewall: ανοίξτε τη θύρα στο host μόνο για τις συσκευές που στέλνουν.
- Το `match` είναι μια διεύθυνση, ένα δίκτυο CIDR ή ένα μοτίβο (`*`, `?`) στο όνομα host της κεφαλίδας syslog (διαφορετικά στη διεύθυνση). Ο πρώτος κανόνας που ταιριάζει υπερισχύει.
- Τα `rate_limit` (2.000 γραμμές/s από προεπιλογή) και `max_connections` (64) περιορίζουν τη λήψη· οι γραμμές που απορρίπτονται μετρώνται στο `syslog.dropped`.
- Ελέγξτε με `sudo hypha-agent check-config` και μετά επανεκκινήστε τον agent.

## Μοντέλα

| Συσκευή | `parser` | Μορφή που λαμβάνεται | Δείγματα που χρησιμοποιήθηκαν στις δοκιμές |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | κατασκευαστής: "Sample logs by log type" (FortiOS 7.0) και Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | κατασκευαστής (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | κατασκευαστής ("Viewing the Firewall Log")· γραμματική Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (ίδια μορφή) | βασισμένο στη γραμματική Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | βασισμένο στη σειρά πεδίων του PAN-OS 10.2 |
| Cisco ASA και FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | κατασκευαστής (Cisco Security Center)· πρότυπα του οδηγού μηνυμάτων |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` και μετά `Allow` ή `Deny …` | κατασκευαστής (κατάλογος αρχείων καταγραφής Fireware 12.12)· Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | βασισμένο στη μορφή του οδηγού Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | κατασκευαστής (σελίδα "Log" του RouterOS) |
| Ubiquiti UniFi και EdgeOS | `ubiquiti` | αρχεία καταγραφής πυρήνα (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (ο ιστότοπος του κατασκευαστή αρνείται αυτοματοποιημένες αναγνώσεις) |

Το μοντέλο `kv` (κύμα 1) παραμένει διαθέσιμο για κάθε άλλη συσκευή που γράφει ζεύγη `key=value`: κάθε κλειδί γίνεται χαρακτηριστικό, χωρίς κανονικοποίηση.

## Χαρακτηριστικά που παράγονται

Ίδια για κάθε μοντέλο, όταν τα παρέχει η συσκευή:

| Χαρακτηριστικό | Τιμές |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | το όνομα συμβάντος του κατασκευαστή (υποτύπος, αριθμός μηνύματος, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (συνδέσεις, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | όνομα ή αριθμός του κανόνα, της πολιτικής ή της λίστας πρόσβασης |
| `network.source.ip`, `network.source.port` | πηγή της ροής |
| `network.destination.ip`, `network.destination.port` | προορισμός της ροής |
| `network.protocol`, `network.interface.in`, `network.interface.out` | πρωτόκολλο και διεπαφές |
| `usr.name` | χρήστης ή διαχειριστής |
| `threat.name`, `threat.type` | υπογραφή, ιός, τύπος απειλής |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | τούνελ, απομακρυσμένος ομότιμος, `up` ή `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | συσκευή και η σοβαρότητα που αναφέρει |

Τα ακατέργαστα πεδία του κατασκευαστή μένουν κάτω από το πρόθεμά του (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). Το `network.client.ip` παραμένει η διεύθυνση της συσκευής που στέλνει.

Η κατάσταση της γραμμής ανεβαίνει, δεν κατεβαίνει ποτέ: απειλή → `warning` (`error` όταν η συσκευή την αξιολογεί ως υψηλή ή κρίσιμη)· αποτυχημένη σύνδεση διαχειριστή, αποτυχία VPN, τούνελ κάτω → `warning`.

Παραδείγματα αναζήτησης: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Ρυθμίστε την αποστολή στη συσκευή

Αντικαταστήστε το `192.0.2.50` με τη διεύθυνση του agent και το `5514` με τη θύρα του. Τα μενού αλλάζουν μεταξύ εκδόσεων: ελέγξτε την τεκμηρίωση της έκδοσής σας.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (ή `reliable` για TCP), `set format default`· στη συνέχεια ενεργοποιήστε την καταγραφή στις πολιτικές που θέλετε.
- **Stormshield**: ενότητα *Logs - Syslog - IPFIX*, καρτέλα *Syslog*: ένα προφίλ προς τον agent (UDP ή TCP, θύρα, μορφή RFC 5424), οικογένειες αρχείων καταγραφής επιλεγμένες (φιλτράρισμα, συναγερμοί, VPN, διαχείριση).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, διακομιστής `192.0.2.50:5514`, περιεχόμενα *Firewall Events* και *System Events*. Το pfSense στέλνει μόνο μέσω UDP.
- **OPNsense**: *System > Settings > Logging*, καρτέλα απομακρυσμένων προορισμών: μεταφορά UDP ή TCP, εφαρμογές `filter` (filterlog) και `audit`, θύρα.
- **Palo Alto**: *Device > Server Profiles > Syslog* (διακομιστής, UDP ή TCP, θύρα, μορφή BSD ή IETF), και μετά ένα προφίλ *Log Forwarding* στους κανόνες (κίνηση, απειλές) και *Device > Log Settings* (σύστημα, ρύθμιση, GlobalProtect). Η προεπιλεγμένη μορφή CSV είναι αυτή που αναμένει το μοντέλο.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (ή `tcp/5514`· με TCP προσθέστε `logging permit-hostdown`, διαφορετικά το ASA μπλοκάρει την κίνηση όταν ο διακομιστής syslog σταματήσει να απαντά).
- **SonicWall**: *Device > Log > Syslog*, προσθέστε τον διακομιστή (διεύθυνση, θύρα), μορφή *Default*.
- **WatchGuard**: *System > Logging*, καρτέλα *Syslog Server*: διεύθυνση, θύρα, μορφή *Syslog*.
- **Check Point**: στον διακομιστή αρχείων καταγραφής, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, και μετά `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, και μετά `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. Το RouterOS δεν λέει τι έκανε ένας κανόνας καταγραφής: ορίστε `log=yes log-prefix="drop"` στους κανόνες drop ώστε το `fw.action` να είναι `deny`.
- **Ubiquiti**: UniFi Network 9 και νεότερο, *Settings > Control Plane > Integrations > Activity Logging*, διακομιστής SIEM (CEF)· καταγραφή ενεργοποιημένη στους κανόνες firewall που θέλετε. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` και `log enable` στους κανόνες.

## Έτοιμα monitors και πίνακες ελέγχου

Οικογένεια *Συσκευές δικτύου και ασφάλειας* του [καταλόγου monitors](/el/docs/monitors/), καθένα ομαδοποιημένο ανά συσκευή αποστολής και προαιρετικά περιορισμένο σε ένα μοντέλο (μεταβλητή `parser`):

- **Αιχμή απορρίψεων firewall** (`fw.action:deny`, 5 λεπτά)·
- **Απειλές που εντοπίστηκαν από μια συσκευή** (`evt.category:threat`)·
- **Αποτυχημένες συνδέσεις διαχειριστή σε μια συσκευή** (10 λεπτά)·
- **Τούνελ VPN κάτω** (`vpn.status:down`) και **Επαναλαμβανόμενες αποτυχίες VPN** (15 λεπτά).

Η ίδια η λήψη έχει τα δικά της: *Λήψη syslog που αποτυγχάνει*, *Σιωπηλή συσκευή syslog*, *Γραμμές syslog που απορρίφθηκαν*.

Ο κατάλογος πινάκων ελέγχου προσφέρει έναν πίνακα ελέγχου ανά μοντέλο (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): γραμμές που ελήφθησαν ανά συσκευή, γραμμές που απορρίφθηκαν, και μετά κίνηση που απορρίφθηκε, απειλές, διαχείριση, VPN και σφάλματα, με δυνατότητα φιλτραρίσματος ανά agent και ανά συσκευή.

## Τι δοκιμάστηκε

Σε ένα μηχάνημα δοκιμών, ένας agent έλαβε σε μη προνομιακή θύρα, μέσω UDP και μετά TCP, κάθε γραμμή δείγματος των έντεκα μοντέλων, με κάθε μοντέλο να στέλνεται από τη δική του διεύθυνση· τα χαρακτηριστικά που αναλύθηκαν διαβάστηκαν ξανά στο HYPHA. Οι γραμμές δείγματος και οι πηγές τους βρίσκονται στο `server/tests/test_equipements.py`. Δεν δοκιμάστηκαν: η συμπεριφορά των πραγματικών συσκευών (μορφές ανά έκδοση, πεδία που λείπουν, όγκοι) και τα μηνύματα διαχειριστή και VPN που οι κατασκευαστές δεν δημοσιεύουν ως δείγματα (Stormshield, SonicWall, Check Point, UniFi). Αν ένα αρχείο καταγραφής της συσκευής σας δεν αναγνωρίζεται, η γραμμή διατηρεί ολόκληρο το κείμενό της: στείλτε μας ένα ανωνυμοποιημένο δείγμα.
