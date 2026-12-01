---
id: agent-linux
path: /el/docs/agent-linux/
title: Εγκατάσταση του agent σε Linux
nav: Linux
section: Εγκατάσταση του agent
order: 10
updated: 2026-11-19
description: Εγκαταστήστε το hypha-agent σε Linux με μία εντολή ή από πακέτα .deb και .rpm· ελέγξτε το, ενημερώστε το και απεγκαταστήστε το.
lead: Ένα μοναδικό εκτελέσιμο χωρίς εξαρτήσεις, για amd64 και arm64. Εκτελείται ως υπηρεσία systemd και χρησιμοποιεί λιγότερο από ένα τοις εκατό ενός πυρήνα.
---
## Προαπαιτούμενα

- Μια διανομή με systemd, σε amd64 ή arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, Raspberry Pi OS 64 bit…).
- Εξερχόμενη πρόσβαση HTTPS στο `hypha.s33d.fr`, απευθείας ή μέσω proxy. Ο agent δεν ανοίγει καμία θύρα στο host.
- Ένα κλειδί λήψης: **Ρυθμίσεις › Κλειδιά API**, ή το κουμπί **Δημιουργία κλειδιού και εισαγωγή** στη σελίδα **Εγκατάσταση του agent**.

## Εγκατάσταση με μία εντολή

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Το script κατεβάζει το εκτελέσιμο για την αρχιτεκτονική σας, ελέγχει το άθροισμα SHA-256, γράφει το `/etc/hypha/hypha.yaml` (λειτουργία 600), εγκαθιστά τη μονάδα `hypha-agent.service` και την εκκινεί. Δεν κάνει καμία ερώτηση και μπορεί να εκτελεστεί ξανά: η ίδια έκδοση δεν επανεκκινεί την υπηρεσία.

Μεταβλητές που γίνονται δεκτές:

| Μεταβλητή | Χρήση |
|---|---|
| `HYPHA_API_KEY` | κλειδί λήψης, υποχρεωτικό στην πρώτη εγκατάσταση |
| `HYPHA_URL` | διακομιστής προορισμού, από προεπιλογή `https://hypha.s33d.fr`· η δική σας διεύθυνση σε αυτοφιλοξενία |
| `HYPHA_TAGS` | ετικέτες που προστίθενται σε ό,τι στέλνει ο agent: `env:prod,role:web` ή `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | όνομα του host στο HYPHA (από προεπιλογή το όνομα του συστήματος) |
| `HYPHA_FORCE_CONF` | το `1` ξαναγράφει τα `api_key` και `url` σε υπάρχουσα ρύθμιση |
| `HYPHA_TLS_PIN` | αυτοφιλοξενούμενος διακομιστής με αυτοϋπογεγραμμένο πιστοποιητικό ή πιστοποιητικό εσωτερικής αρχής: αποτύπωμα `sha256//…` του δημόσιου κλειδιού του, που εμφανίζεται στο **Ρυθμίσεις › Εγκατάσταση του agent**· οι λήψεις το ελέγχουν και η ρύθμιση το διατηρεί (`tls_pin`) |

Τα `HYPHA_TAGS` και `HYPHA_HOSTNAME` ισχύουν μόνο όταν δημιουργείται το αρχείο: μια υπάρχουσα ρύθμιση δεν ξαναγράφεται ποτέ, εκτός από τα `api_key` και `url` με `HYPHA_FORCE_CONF=1`.

## Εγκατάσταση από πακέτο

Τα πακέτα `.deb` και `.rpm` δημοσιεύονται δίπλα στο εκτελέσιμο, στη διεύθυνση [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Το πακέτο εγκαθιστά το δείγμα ρύθμισης. Ορίστε το `api_key` στο `/etc/hypha/hypha.yaml` και μετά:

```bash
sudo systemctl start hypha-agent
```

Ένας agent που εγκαταστάθηκε από πακέτο ενημερώνεται από τον διαχειριστή πακέτων· το script εγκατάστασης αρνείται τότε να τον αντικαταστήσει.

## Έλεγχος

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Το host εμφανίζεται στην **Υποδομή** μέσα σε ένα λεπτό. Το **Ρυθμίσεις › Agents** δείχνει την έκδοσή του, την κατάσταση κάθε συλλέκτη και το τελευταίο σφάλμα.

## Τι συλλέγει ο agent από προεπιλογή

- Μετρήσεις συστήματος κάθε 15 δευτερόλεπτα: CPU, μνήμη, swap, δίσκοι, I/O, δίκτυο, φορτίο, διεργασίες.
- Το journal του systemd (`journalctl`), με συνέχιση μετά την τελευταία επιτυχή αποστολή.
- Στιγμιότυπο των διεργασιών και των συνδέσεων δικτύου κάθε λεπτό.
- Containers Docker αν υπάρχει το `/var/run/docker.sock`.
- Απογραφή υλικού και λογισμικού κατά την εκκίνηση και μετά κάθε 6 ώρες.
- Αποτυχημένες μονάδες systemd και καθυστερημένα timers, εκκρεμείς ενημερώσεις, ρολόι, πιστοποιητικά, αισθητήρες και δίσκοι SMART όταν υπάρχουν τα εργαλεία.
- Εντοπισμένο λογισμικό: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix και οι υπόλοιπες [ενσωματώσεις](/el/docs/integrations/).

Όλα ρυθμίζονται στα `/etc/hypha/hypha.yaml` και `/etc/hypha/conf.d/*.yaml`: δείτε την [αναφορά ρυθμίσεων](/el/docs/configuration/).

## Δικαιώματα και αποτύπωμα

- Ο agent εκτελείται ως `root` για να διαβάζει όλα τα αρχεία καταγραφής και το `/proc` κάθε διεργασίας.
- Η μονάδα systemd τον περιορίζει: τα `/usr`, `/boot` και `/etc` είναι μόνο για ανάγνωση γι' αυτόν, το `/home` μόνο για ανάγνωση, ιδιωτικό `/tmp`, καμία κλιμάκωση προνομίων· γράφει μόνο κάτω από το `/var/lib/hypha`.
- Χαμηλή προτεραιότητα (`Nice=10`, κλάση I/O idle) και όρια σε περίπτωση εκτροπής: 25% ενός πυρήνα, 256 MB μνήμης.
- Αν ο διακομιστής δεν είναι προσβάσιμος, οι αποστολές περιμένουν σε ενταμιευτή δίσκου (256 MB από προεπιλογή) και μετά ξαναφεύγουν.

## Ενημέρωση

- Script: εκτελέστε ξανά την εντολή εγκατάστασης· μόνο μια νέα έκδοση επανεκκινεί την υπηρεσία.
- Αυτόματη: με `auto_update: true`, ο agent ακολουθεί την έκδοση-στόχο που ορίζεται στο **Ρυθμίσεις › Agents** και ελέγχει την υπογραφή κάθε εκτελέσιμου. Δείτε [Στόλος και ενημερώσεις](/el/docs/fleet/).
- Πακέτο: `apt upgrade` ή `dnf upgrade` μετά τη λήψη του νέου πακέτου.

## Απεγκατάσταση

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Η ρύθμιση (`/etc/hypha`) και η κατάσταση (`/var/lib/hypha`) διατηρούνται. Για να διαγράψετε τα πάντα: `sudo rm -rf /etc/hypha /var/lib/hypha`. Ένας agent που εγκαταστάθηκε από πακέτο αφαιρείται με `apt remove hypha-agent` ή `dnf remove hypha-agent`.
