---
id: agent-macos
path: /el/docs/agent-macos/
title: Εγκατάσταση του agent σε macOS
nav: macOS
section: Εγκατάσταση του agent
order: 11
updated: 2026-12-04
description: Εγκαταστήστε το hypha-agent σε macOS με μία εντολή, ως daemon του launchd· τι συλλέγει, ελέγξτε το, ενημερώστε το και απεγκαταστήστε το.
lead: Ο ίδιος agent, ως daemon του launchd, για Mac με τσιπ Apple και Mac με Intel.
---
## Προαπαιτούμενα

- Ένα Mac με τσιπ Apple (arm64) ή Intel (amd64). Υπό Rosetta, το script επιλέγει παρ' όλα αυτά το εκτελέσιμο arm64.
- Ένας λογαριασμός διαχειριστή (`sudo`).
- Εξερχόμενη σύνδεση HTTPS προς `hypha.s33d.fr`. Ο agent δεν ανοίγει καμία θύρα δικτύου.
- Ένα κλειδί λήψης: **Ρυθμίσεις › Κλειδιά API**, ή το κουμπί **Δημιουργία κλειδιού και εισαγωγή** στη σελίδα **Εγκατάσταση του agent**.

## Εγκατάσταση με μία εντολή

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Το script κατεβάζει το εκτελέσιμο, ελέγχει το άθροισμα SHA-256, γράφει το `/etc/hypha/hypha.yaml` (λειτουργία 600), εγκαθιστά το daemon `fr.s33d.hypha-agent` στο `/Library/LaunchDaemons` και έπειτα το εκκινεί. Τα `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` και `HYPHA_TLS_PIN` λειτουργούν όπως σε [Linux](/el/docs/agent-linux/).

| Διαδρομή | Περιεχόμενο |
|---|---|
| `/usr/local/bin/hypha-agent` | το εκτελέσιμο |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | η ρύθμιση |
| `/var/lib/hypha` | η κατάσταση και ο ενταμιευτής αποστολής |
| `/var/log/hypha-agent.log` | το αρχείο καταγραφής του agent, το οποίο εναλλάσσει ο ίδιος στα 10 MB |

Επειδή κατεβαίνει με `curl`, το εκτελέσιμο δεν φέρει χαρακτηριστικό καραντίνας: το Gatekeeper δεν το σταματά.

## Έλεγχος

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Τι συλλέγει ο agent σε macOS

- Μετρήσεις συστήματος κάθε 15 δευτερόλεπτα: CPU, μνήμη, swap, τόμοι, I/O, δίκτυο, φορτίο, διεργασίες, ανοιχτοί περιγραφείς. Η χρήση δίσκου διαβάζεται στο `/System/Volumes/Data`: οι τόμοι που προσαρτά το macOS για τον εαυτό του (σφραγισμένο σύστημα, VM, Preboot…) εξαιρούνται.
- Στιγμιότυπο των διεργασιών και των συνδέσεων δικτύου κάθε λεπτό.
- Απογραφή κατά την εκκίνηση και μετά κάθε 6 ώρες: μοντέλο, αριθμός σειράς, υλικολογισμικό, τσιπ, μνήμη, δίσκοι NVMe και SATA (`system_profiler`), έκδοση macOS, formulae και casks του Homebrew, εφαρμογές στο `/Applications`.
- Εκκρεμείς ενημερώσεις: η λίστα που κρατά το macOS μετά τον δικό του έλεγχο. Ο agent δεν ρωτά ποτέ την Apple.
- Daemons του launchd: ένα daemon τρίτου κατασκευαστή στο `/Library/LaunchDaemons` που πρέπει να παραμένει σε λειτουργία (`KeepAlive`) και βρίσκεται σταματημένο σε δύο διαδοχικές αναγνώσεις θέτει τον έλεγχο `launchd.job` σε κρίσιμο. Το `checks.launchd_jobs` προσθέτει daemons των οποίων η κατάσταση αναφέρεται σε κάθε ανάγνωση. Τα daemons της Apple δεν παρακολουθούνται.
- Θύρες σε ακρόαση στο δίκτυο (έλεγχος `defense.listeners`) και το λογισμικό που εντοπίστηκε, όπως σε Linux.

Τι δεν βλέπει ο agent σε macOS: το ενιαίο αρχείο καταγραφής (καμία συλλογή αρχείων καταγραφής συστήματος, καμία καταμέτρηση αποτυχιών ταυτοποίησης), την αναμονή δίσκου (`iowait`) και το αν χρειάζεται επανεκκίνηση μετά από ενημέρωση, κάτι που το macOS δεν δημοσιεύει. Οι ενέργειες από απόσταση (επανεκκίνηση υπηρεσίας) δεν υπάρχουν για το launchd.

## Ενημέρωση

- Script: εκτελέστε ξανά την εντολή εγκατάστασης· μόνο μια νέα έκδοση επανεκκινεί το daemon.
- Αυτόματη: με `auto_update: true`, ο agent ακολουθεί την έκδοση-στόχο που ορίζεται στο **Ρυθμίσεις › Agents**, ελέγχει την υπογραφή του εκτελέσιμου, το αντικαθιστά και τερματίζεται· το launchd εκκινεί το νέο. Δείτε [Στόλος και ενημερώσεις](/el/docs/fleet/).

## Απεγκατάσταση

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Το daemon και το εκτελέσιμο αφαιρούνται· η ρύθμιση, η κατάσταση και το αρχείο καταγραφής παραμένουν. Για να διαγράψετε τα πάντα: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
