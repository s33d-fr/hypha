---
id: agent-windows
path: /el/docs/agent-windows/
title: Εγκατάσταση του agent σε Windows
nav: Windows
section: Εγκατάσταση του agent
order: 11
updated: 2026-11-19
description: Εγκαταστήστε το hypha-agent σε Windows και Windows Server με μία εντολή PowerShell· υπηρεσία, αρχεία καταγραφής συμβάντων, ενημέρωση και απεγκατάσταση.
lead: Μια υπηρεσία Windows, το "Hypha Agent", που διαβάζει μετρητές επιδόσεων, αρχεία καταγραφής συμβάντων και υπηρεσίες.
---
## Προαπαιτούμενα

- Windows Server 2016 ή νεότερο, ή Windows 10 και 11, 64 bit (amd64).
- PowerShell που εκτελείται **ως διαχειριστής**.
- Εξερχόμενη πρόσβαση HTTPS στο `hypha.s33d.fr`. Ο agent δεν ανοίγει καμία θύρα.
- Ένα κλειδί λήψης (**Ρυθμίσεις › Κλειδιά API**).

## Εγκατάσταση με μία εντολή

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Η αρχή της γραμμής ενεργοποιεί το TLS 1.2, το οποίο λείπει από προεπιλογή στο PowerShell 5.1 των Windows Server 2016 και 2019. Η σελίδα **Ρυθμίσεις › Εγκατάσταση του agent** δίνει αυτή την εντολή έτοιμη για επικόλληση.

Το script κατεβάζει το `hypha-agent.exe` στο `C:\Program Files\Hypha`, ελέγχει το άθροισμα SHA-256, γράφει το `C:\ProgramData\Hypha\hypha.yaml`, και μετά εγκαθιστά και εκκινεί την υπηρεσία **Hypha Agent** (σύντομο όνομα `HyphaAgent`), αυτόματη εκκίνηση, λογαριασμός LocalSystem, επανεκκίνηση σε περίπτωση αποτυχίας.

Οι μεταβλητές `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` και `HYPHA_TLS_PIN` (μέσω `curl.exe`, Windows Server 2019 και νεότερο) λειτουργούν όπως σε [Linux](/el/docs/agent-linux/).

## Έλεγχος

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Τι συλλέγει ο agent από προεπιλογή

- CPU, μνήμη (συμπεριλαμβανομένης της δεσμευμένης μνήμης), αρχείο σελιδοποίησης, δίσκοι, I/O, δίκτυο, διεργασίες.
- Τα αρχεία καταγραφής συμβάντων **System** και **Application** (η λίστα ορίζεται και φιλτράρεται από το `logs.windows_eventlog`, δείτε [Windows](/el/docs/windows/)).
- Μετρητές επιδόσεων και ερωτήματα WMI της επιλογής σας, ελεγκτές τομέα Active Directory και διακομιστές DNS: δείτε [Windows](/el/docs/windows/).
- Υπηρεσίες: μια σταματημένη αυτόματη υπηρεσία αναφέρεται σε Windows Server. Οι υπηρεσίες ενημέρωσης που είναι γνωστό ότι σταματούν μόνες τους εξαιρούνται· προσθέστε τις δικές σας στο `checks.windows_services_exclude`.
- Εκκρεμείς ενημερώσεις Windows, ρολόι (`w32tm`), πιστοποιητικά του χώρου αποθήκευσης του υπολογιστή.
- IIS, SQL Server, Exchange και Hyper-V όταν υπάρχουν. Δείτε [Ενσωματώσεις](/el/docs/integrations/) και [Εικονικοποίηση](/el/docs/virtualization/).

Σε έκδοση για επιτραπέζιο υπολογιστή, οι σταματημένες υπηρεσίες δεν αναφέρονται από προεπιλογή: ορίστε `checks.windows_auto_services: always` για να τις παρακολουθείτε.

## Λογισμικό antivirus

Ορισμένα προϊόντα antivirus κρατούν ή αρνούνται την πρώτη εκκίνηση ενός εκτελέσιμου που δεν γνωρίζουν. Αν μια εγκατάσταση ή μια ενημέρωση αποτύχει με «Access denied», επιτρέψτε το `C:\Program Files\Hypha\hypha-agent.exe`. Κατά τη διάρκεια μιας αυτόματης ενημέρωσης, ο agent περιμένει έως 3 λεπτά να απαντήσει το νέο εκτελέσιμο· διαφορετικά κρατά το παλιό και ξαναδοκιμάζει μία ώρα αργότερα, το πολύ τρεις φορές.

## Ενημέρωση

Εκτελέστε ξανά την εντολή εγκατάστασης ή αφήστε τον στόλο να ενημερώνεται μόνος του με `auto_update: true`: δείτε [Στόλος και ενημερώσεις](/el/docs/fleet/).

## Απεγκατάσταση

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Η υπηρεσία και το εκτελέσιμο αφαιρούνται. Το `C:\ProgramData\Hypha` (ρύθμιση και κατάσταση) παραμένει στη θέση του.
