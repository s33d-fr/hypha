---
id: windows
path: /el/docs/windows/
title: "Windows: αρχεία καταγραφής συμβάντων, μετρητές, WMI, Active Directory και DNS"
nav: Windows
section: Ενσωματώσεις
order: 28
updated: 2026-11-21
description: Παρακολουθήστε Windows και Windows Server με το HYPHA - αρχεία καταγραφής συμβάντων φιλτραρισμένα ανά κανάλι, επίπεδο, πηγή και αναγνωριστικό συμβάντος, μετρητές επιδόσεων και ερωτήματα WMI της επιλογής σας, ελεγκτές τομέα Active Directory και διακομιστές Microsoft DNS.
lead: Τα αρχεία καταγραφής συμβάντων που επιλέγετε, οι μετρητές και οι κλάσεις WMI του λογισμικού σας, και δύο ρόλοι των Windows Server που παρακολουθούνται αμέσως - Active Directory και DNS.
---
Ο agent Windows ([εγκατάσταση](/el/docs/agent-windows/)) εκτελείται ως υπηρεσία υπό τον λογαριασμό συστήματος: διαβάζει κάθε αρχείο καταγραφής, συμπεριλαμβανομένου του Security, και τους μετρητές επιδόσεων του host. Όλα όσα ακολουθούν είναι μόνο ανάγνωση.

## Αρχεία καταγραφής συμβάντων

Από προεπιλογή ο agent στέλνει τα αρχεία καταγραφής **System** και **Application**. Η λίστα `logs.windows_eventlog` δέχεται ονόματα καναλιών ή αντικείμενα με φίλτρα:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| Ρύθμιση | Αποτέλεσμα |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`· κενό = όλα |
| `event_ids`, `exclude_event_ids` | αναγνωριστικά (`4625`) ή εύρη (`4624-4634`) που διατηρούνται ή εξαιρούνται |
| `local_event_ids` | αναγνωριστικά που διαβάζει ο agent για τους δικούς του ελέγχους (άμυνα του host), δεν αποστέλλονται ποτέ· βάλτε τα και στο `event_ids` όταν ορίζεται αυτή η λίστα |
| `providers`, `exclude_providers` | πηγές (providers) που διατηρούνται ή εξαιρούνται, χωρίς διάκριση πεζών-κεφαλαίων, επιτρέπονται μοτίβα `*` και `?` |
| `service` | υπηρεσία HYPHA των γραμμών του καναλιού (προεπιλογή: το όνομα της πηγής) |
| `tags` | ετικέτες που προστίθενται στις γραμμές του καναλιού |

Χωρίς καταχώριση `Security` στη λίστα, ο agent διαβάζει εξ ορισμού τα συμβάντα 4624 και 4625 αυτού του καναλιού για την [άμυνα του host](/el/docs/boxes-and-defense/), μόνο στον host: καμία από αυτές τις γραμμές δεν αποστέλλεται. Μια καταχώριση `Security` της λίστας σας υπερισχύει, με τα φίλτρα της.

Τα επίπεδα και τα αναγνωριστικά που διατηρούνται μπαίνουν στο ερώτημα XPath που στέλνεται στα Windows: το αρχείο Security ενός ελεγκτή τομέα δεν διαβάζεται ολόκληρο. Ένα συμβάν που φιλτράρεται δεν αποστέλλεται, αλλά η θέση ανάγνωσης προχωρά: τίποτα δεν διαβάζεται ξανά μετά από επανεκκίνηση. Τα συμβάντα Security βρίσκονται στο επίπεδο 0· φιλτράρετέ τα με `audit_success` και `audit_failure`, όχι με `information`. Ένα επώνυμο κανάλι (`…/Operational`, `…/Admin`) διαβάζεται όπως κάθε άλλο· το `wevtutil el` τα απαριθμεί.

Κάθε γραμμή έχει την πηγή `eventlog` και τα χαρακτηριστικά `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 έως 5), `.level_name` (τα ονόματα του `levels` παραπάνω), `.audit` (`success` ή `failure`), `.task`, `.opcode`, `.keywords`, τις ετικέτες που αποδίδονται από τα Windows στη δική τους γλώσσα (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` και τα δεδομένα του συμβάντος (`@eventlog.data.TargetUserName`…). Παράδειγμα αναζήτησης: `source:eventlog @eventlog.event_id:4625`.

Η μέτρηση `windows.eventlog.events` μετρά τα συμβάντα που συλλέχθηκαν ανά κανάλι (`channel`) και κατάσταση (`status`). Πρότυπα monitors (οικογένεια **Windows** του καταλόγου): κρίσιμο συμβάν Windows, απρόσμενος τερματισμός (6008), αποτυχίες σύνδεσης (4625, προσθέστε το κανάλι Security), κλειδωμένος λογαριασμός (4740), σφάλματα ανά αρχείο καταγραφής. Έτοιμος πίνακας ελέγχου: «Journaux d'événements Windows».

## Μετρητές επιδόσεων

Οι μετρητές του λογισμικού σας, όπως τους επιλέγετε, στο `integrations.perf_counters`: ένα σύνολο ανά λογισμικό, που διαβάζονται μαζί.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

Οι διαδρομές χρησιμοποιούν τα **αγγλικά ονόματα** των αντικειμένων και των μετρητών, όποια κι αν είναι η γλώσσα των Windows (το PowerShell τα εμφανίζει μεταφρασμένα). Η αγγλική λίστα: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. Το `(*)` διαβάζει κάθε στιγμιότυπο (μία σειρά το καθένα, φιλτραρισμένη από τα `instances` και `exclude_instances`, μοτίβα glob)· ένα επώνυμο στιγμιότυπο (`(_Total)`) δίνει μία μόνο σειρά. Χωρίς `metric`, το όνομα προέρχεται από τον μετρητή: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Οι μετρητές «/sec» είναι ήδη ρυθμοί.

Δικλείδες ασφαλείας: πέρα από το `max_series`, οι επιπλέον σειρές απορρίπτονται· μια ανάγνωση που υπερβαίνει το `timeout` εγκαταλείπεται και καμία άλλη δεν ξεκινά μέχρι να επιστρέψει. Ο έλεγχος `perf_counters.can_collect` γίνεται προειδοποίηση όταν ένας μετρητής δεν υπάρχει στο host ή απορρίπτονται σειρές, και κρίσιμος όταν δεν μπορεί να διαβαστεί τίποτα. Μετρήσεις ανάγνωσης: `perf_counters.series`, `.series.dropped`, `.duration`.

## Ερωτήματα WMI

Για όσα δεν λένε οι μετρητές (καταστάσεις, μεγέθη, κλάσεις ειδικές για λογισμικό), το `integrations.wmi` εκτελεί ερωτήματα WQL μόνο ανάγνωσης:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

Κάθε αριθμητική ιδιότητα κάθε γραμμής γίνεται σειρά `<namespace>.<metric>` (προεπιλογή: το όνομα της ιδιότητας, `FreePhysicalMemory` → `free_physical_memory`), με ετικέτα από το `tag_by` (`FriendlyName` → `friendly_name`). Οι ακέραιοι 64 bit, που επιστρέφονται ως κείμενο από το WMI, μετατρέπονται· μια μη αριθμητική ιδιότητα αναφέρεται (βάλτε την στο `tag_by`). Διάστημα από 15 s έως 1 ώρα (1 λεπτό από προεπιλογή), ίδιες δικλείδες `timeout` και `max_series` με τους μετρητές. Ο έλεγχος `wmi.can_query` γίνεται προειδοποίηση όταν το ερώτημα δεν επιστρέφει καμία γραμμή και κρίσιμος όταν αποτυγχάνει. Μετρήσεις: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Για έναν ρυθμό, προτιμήστε τον μετρητή επιδόσεων: μια κλάση `Win32_PerfFormattedData_*` που διαβάζεται κατά διαστήματα δίνει αναξιόπιστους μέσους όρους.

Οι λίστες `perf_counters` και `wmi` από διάφορα αρχεία `conf.d` αθροίζονται. Πρότυπα monitors (οικογένεια **Collecte générique**): μη αναγνώσιμοι μετρητές επιδόσεων, ερώτημα WMI που αποτυγχάνει. Έτοιμος πίνακας ελέγχου: «Compteurs de performance et WMI».

## Active Directory

Σε έναν ελεγκτή τομέα (υπάρχει η υπηρεσία NTDS) ο agent ενεργοποιείται μόνος του: `integrations.active_directory: {enabled: auto}` (`false` για να τον απενεργοποιήσετε).

- **Κάθε 30 s**, μετρητές: συνεδρίες LDAP, αναζητήσεις, εγγραφές και binds και η διάρκειά τους (`active_directory.ldap.*`), αναγνώσεις, εγγραφές και αναζητήσεις καταλόγου (`.ds.*`), εισερχόμενη και εξερχόμενη αναπαραγωγή και εκκρεμείς λειτουργίες (`.dra.*`), ουρά ATQ, ταυτοποιήσεις Kerberos και NTLM (`.kerberos.*`, `.ntlm.authentications`), σηματοφόροι Netlogon, το σημείο συμφόρησης της ταυτοποίησης NTLM (`.netlogon.*`).
- **Κάθε 30 s**, έλεγχος `active_directory.service` των υπηρεσιών του ρόλου που υπάρχουν: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (μια απενεργοποιημένη υπηρεσία αγνοείται)· το `active_directory.can_connect` είναι κρίσιμο όταν το NTDS είναι σταματημένο ή οι μετρητές του μη αναγνώσιμοι.
- **Κάθε 5 λεπτά**, μέσω PowerShell (μονάδα ActiveDirectory, που εξυπηρετείται από το ADWS): εισερχόμενοι συνεργάτες αναπαραγωγής, έλεγχος `active_directory.replication` ανά συνεργάτη και partition (προειδοποίηση σε αποτυχία, κρίσιμος χωρίς επιτυχία για 24 ώρες ή ποτέ), ηλικία της τελευταίας επιτυχίας (`.replication.age`), ρόλοι FSMO που κατέχονται (`.fsmo_roles`, και στο μήνυμα του `can_connect`), έλεγχος `active_directory.sysvol` (κοινόχρηστοι φάκελοι SYSVOL και NETLOGON).
- Τα αρχεία καταγραφής **Directory Service** και **DFS Replication** προστίθενται στη συλλογή (`logs: false` για να τα εξαιρέσετε· μια καταχώριση για το ίδιο κανάλι στο `logs.windows_eventlog` υπερισχύει, με τα φίλτρα της).

Πρότυπα monitors (οικογένεια **Active Directory**): ελεγκτής τομέα εκτός λειτουργίας, υπηρεσία του ρόλου σταματημένη, αναπαραγωγή που αποτυγχάνει, SYSVOL ή NETLOGON που δεν κοινοποιούνται, αργά binds LDAP, σημείο συμφόρησης Netlogon (NTLM). Έτοιμος πίνακας ελέγχου: «Active Directory». Για αποτυχίες σύνδεσης και κλειδωμένους λογαριασμούς, προσθέστε το κανάλι Security (δείτε παραπάνω).

## Microsoft DNS

Σε διακομιστή Windows DNS (υπάρχει η υπηρεσία DNS), ίδια αρχή: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Κάθε 30 s**: ερωτήματα που ελήφθησαν (UDP, TCP, απορριφθέντα), απαντήσεις, αναδρομικά ερωτήματα και οι αποτυχίες και λήξεις χρόνου τους, δυναμικές ενημερώσεις (`windows_dns.*`)· ενημερώσεις που απορρίφθηκαν, αποτυχημένες ασφαλείς ενημερώσεις, επιτυχείς και αποτυχημένες μεταφορές ζώνης, που μετρώνται μεταξύ δύο αναγνώσεων· μνήμη cache και βάσης δεδομένων.
- **Κάθε 30 s**, ο agent θέτει στον διακομιστή ένα πραγματικό ερώτημα SOA: το `windows_dns.can_connect` είναι κρίσιμο όταν η υπηρεσία είναι σταματημένη, δεν απαντά, απαντά με σφάλμα (REFUSED, SERVFAIL…) ή χωρίς εξουσιοδότηση· χρόνος απόκρισης `windows_dns.response_time`.
- **Κάθε 5 λεπτά**, μέσω PowerShell (μονάδα DnsServer): έλεγχος `windows_dns.zone` ανά ζώνη (προειδοποίηση όταν είναι σε παύση ή όταν η τελευταία μεταφορά μιας δευτερεύουσας ζώνης απέτυχε, κρίσιμος όταν έχει τερματιστεί ή έχει λήξει), σειριακός αριθμός των πρωτευουσών ζωνών (`windows_dns.zone.serial`), ηλικία της τελευταίας επιτυχούς μεταφοράς των δευτερευουσών ζωνών.
- Το αρχείο καταγραφής **DNS Server** προστίθεται στη συλλογή. Οι αλλαγές εγγραφών βρίσκονται στο κανάλι `Microsoft-Windows-DNSServer/Audit`· προσθέστε το στο `logs.windows_eventlog` αν θέλετε να τις κρατήσετε (μεγάλο με πολλές δυναμικές ενημερώσεις).

Πρότυπα monitors (οικογένεια **DNS Microsoft**): σιωπηλός διακομιστής DNS, ζώνη που αποτυγχάνει, αποτυχίες αναδρομής. Έτοιμος πίνακας ελέγχου: «DNS Microsoft».

## WSUS

Ο ανιχνευτής είναι **απενεργοποιημένος από προεπιλογή**: ξεκινά μόνο με ρητή απόφαση, στον ίδιο τον διακομιστή WSUS (`integrations.wsus.enabled: true`). Διαβάζει το API διαχείρισης του WSUS (PowerShell, assembly `Microsoft.UpdateServices.Administration`, που εγκαθίσταται με την κονσόλα του ρόλου), μόνο ανάγνωση: τίποτα δεν εγκρίνεται, δεν απορρίπτεται, δεν συγχρονίζεται και δεν καθαρίζεται.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Κάθε 60 s**: υπηρεσίες του ρόλου (`WsusService`, IIS `W3SVC`, εσωτερική βάση δεδομένων `MSSQL$MICROSOFT##WID`), έλεγχος `wsus.service` ανά υπηρεσία.
- **Κάθε 5 λεπτά**, κάθε λεπτό όσο παρατηρείται βλάβη: υπολογιστές (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), ενημερώσεις (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), συγχρονισμός (`wsus.sync.age` από τον τελευταίο επιτυχή, `wsus.sync.duration`, `wsus.sync.failed`), μέγεθος της SUSDB (εσωτερική βάση δεδομένων) και ελεύθερος χώρος του φακέλου περιεχομένου (`wsus.database.size`, `wsus.content.free`).
- Έλεγχοι: `wsus.can_connect` (υπηρεσία σταματημένη ή API που αποτυγχάνει: CRIT), `wsus.sync` (ο τελευταίος συγχρονισμός απέτυχε: CRIT, με το μήνυμα του WSUS· κανένας επιτυχής, παλαιότερος από το `sync_max_age` ή ακυρωμένος: WARN· σε εξέλιξη: OK), `wsus.app_pool` (pool IIS `WsusPool` σταματημένο: CRIT).

Πρότυπα monitors: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Έτοιμος πίνακας ελέγχου: **WSUS**.

Δοκιμάστηκε σε διακομιστή WSUS δοκιμών (Windows Server 2025 στα γαλλικά, εσωτερική βάση δεδομένων WID), όπως φάνηκε στο HYPHA: ποτέ συγχρονισμένος (WARN), πρώτος συγχρονισμός με το Microsoft Update σε εξέλιξη (OK), WsusService και pool WsusPool σταματημένα (CRIT, και μετά OK με την επιστροφή), αποτυχία συγχρονισμού λόγω ανύπαρκτου proxy (CRIT, με το μήνυμα του WSUS). Δεν έχουν ακόμη παρατηρηθεί σε πραγματικό διακομιστή: ένας επιτυχής συγχρονισμός (ο πρώτος συγχρονισμός κατηγοριών διήρκεσε πάνω από μία ώρα στο μηχάνημα δοκιμών) και υπολογιστές-πελάτες που αναφέρονται.

## Συμβατότητα

Windows Server 2016 και νεότερο, καθώς και Windows 10 και 11 για αρχεία καταγραφής, μετρητές και WMI. Δοκιμασμένο σε Windows Server 2025 στα γαλλικά, μοναδικό ελεγκτή τομέα ενός τομέα με DNS ενσωματωμένο στον κατάλογο: η αναπαραγωγή μεταξύ πολλών ελεγκτών και οι δευτερεύουσες ζώνες διαβάζονται αλλά δεν έχουν ακόμη αποδειχθεί σε πραγματικό διακομιστή.
