---
id: agent-docker
path: /el/docs/agent-docker/
title: Εκτέλεση του agent σε container Docker
nav: Docker
section: Εγκατάσταση του agent
order: 12
updated: 2026-11-19
description: Εκτελέστε το hypha-agent σε container Docker που παρακολουθεί το host και τα containers του· τόμοι, δικαιώματα και αρχεία καταγραφής.
lead: Η εικόνα του agent παρακολουθεί το host που την εκτελεί, τις διεργασίες, το δίκτυο και τα containers του.
---
## Εκτέλεση

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Η καρτέλα **Docker** του **Ρυθμίσεις › Εγκατάσταση του agent** δίνει την εντολή με την τρέχουσα δημοσιευμένη έκδοση.

| Επιλογή | Γιατί |
|---|---|
| `--network host`, `--pid host` | βλέπουν το δίκτυο και τις διεργασίες του host, όχι του container |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | συσχετίζουν κάθε σύνδεση με τη διεργασία της |
| `/proc`, `/sys`, `/` μόνο για ανάγνωση | μετρήσεις συστήματος και δίσκων του host |
| `docker.sock` μόνο για ανάγνωση | λίστα και μετρήσεις των containers |
| τόμος `hypha-agent` | ταυτότητα του agent και ενταμιευτής αποστολής, που διατηρούνται μετά από επανεκκινήσεις |

## Παρακολούθηση αρχείων καταγραφής

Η εικόνα δεν διαβάζει το journal του systemd του host: γι' αυτό, εγκαταστήστε τον agent στο host ([Linux](/el/docs/agent-linux/)). Για να παρακολουθήσετε αρχεία, προσαρτήστε τα και μετά προσαρτήστε μια ρύθμιση που τα δηλώνει:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

Τα `HYPHA_API_KEY` και `HYPHA_URL` που περνούν με `-e` υπερισχύουν του αρχείου.

## Τι αλλάζει σε ένα container

- Οι ενημερώσεις έρχονται με την εικόνα (`docker pull` μιας νέας έκδοσης), ποτέ από τον ίδιο τον agent.
- Οι απομακρυσμένες ενέργειες στις υπηρεσίες του host δεν είναι διαθέσιμες: η εικόνα δεν έχει `systemctl`.
- Οι ιδιωτικοί συνθετικοί έλεγχοι, το SNMP, η απογραφή και οι ενσωματώσεις λειτουργούν όπως σε host· οι ρυθμίσεις τους προσαρτώνται στο `/etc/hypha/conf.d/`.

## Αναμεταδότης OpenTelemetry και StatsD

Με `--network host`, οι εφαρμογές του host φτάνουν στον αναμεταδότη OTLP του agent στο `127.0.0.1:4318` και στο StatsD στο `127.0.0.1:8125/udp`. Ενεργοποιήστε το `otlp.enabled: true` στην προσαρτημένη ρύθμιση. Δείτε [Ίχνη](/el/docs/traces/).
