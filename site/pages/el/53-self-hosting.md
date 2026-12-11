---
id: self-hosting
path: /el/docs/self-hosting/
title: Αυτοφιλοξενία
nav: Αυτοφιλοξενία
section: Διαχείριση
order: 53
updated: 2026-11-21
description: Εγκαταστήστε το HYPHA στον δικό σας διακομιστή με Docker Compose (πλάνο Libre): προαπαιτούμενα, εγκατάσταση, λογαριασμοί, τοπική τεχνητή νοημοσύνη, ενημέρωση, αντίγραφο ασφαλείας. Τα δεδομένα σας μένουν σε εσάς.
lead: Το ίδιο λογισμικό με το hypha.s33d.fr, στο μηχάνημά σας, δωρεάν και χωρίς όρια. Οι μετρήσεις, τα αρχεία καταγραφής και τα ίχνη σας μένουν στη βάση PostgreSQL σας.
---
## Προαπαιτούμενα

- Ένας διακομιστής Linux 64 bit (amd64 ή arm64) με Docker και Docker Compose.
- Μνήμη και δίσκος ανάλογα με τον αριθμό των hosts που παρακολουθούνται και τη διατήρηση των αρχείων καταγραφής.
- Ένα όνομα DNS και το πιστοποιητικό TLS του (`fullchain.pem`, `privkey.pem`) ή, για δοκιμή, ένα αυτοϋπογεγραμμένο πιστοποιητικό (δείτε την ενότητα «Δοκιμή σε τοπικό δίκτυο» παρακάτω). Δημοσιεύεται μόνο η θύρα HTTPS.

## Εγκατάσταση

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Συμπληρώστε το `.env`. Οι τέσσερις υποχρεωτικές τιμές:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Εγκαταστήστε το πιστοποιητικό και μετά ξεκινήστε:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Στην πρώτη εκκίνηση, το HYPHA δημιουργεί τη βάση δεδομένων, τον οργανισμό (`HYPHA_ORG_NAME`), τον λογαριασμό διαχείρισης (`HYPHA_ADMIN_LOGIN`, από προεπιλογή `admin`) και έξι βασικά monitors. Ανοίξτε το `HYPHA_PUBLIC_URL` και συνδεθείτε.

Στη συνέχεια εγκαταστήστε τους agents από το **Ρυθμίσεις › Εγκατάσταση του agent**: η εντολή κατεβάζει τον agent από τον διακομιστή σας και τον συνδέει με αυτόν (`HYPHA_URL`).

## Δοκιμή σε τοπικό δίκτυο

Χωρίς όνομα DNS ή αρχή πιστοποίησης, αρκεί ένα αυτοϋπογεγραμμένο πιστοποιητικό για τη διεύθυνση του διακομιστή (εδώ `192.0.2.20`, αντικαταστήστε την με τη δική σας):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

Το `HYPHA_PUBLIC_URL` είναι τότε `https://192.0.2.20`. Το πρόγραμμα περιήγησής σας επισημαίνει αυτό το πιστοποιητικό στην πρώτη επίσκεψη. Η σελίδα **Ρυθμίσεις › Εγκατάσταση του agent** το αναγνωρίζει: οι εντολές της καρφιτσώνουν το δημόσιο κλειδί του διακομιστή σας (`HYPHA_TLS_PIN`), το οποίο ελέγχουν ο εγκαταστάτης και μετά ο agent σε κάθε σύνδεση. Σε Windows, η εντολή κατεβάζει με `curl.exe`, που περιλαμβάνεται από τα Windows Server 2019 και Windows 10 1803.

Για να ανανεώσετε αυτό το πιστοποιητικό χωρίς να αγγίξετε τους agents, κρατήστε το ίδιο κλειδί: `-key certs/privkey.pem` αντί για `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, και μετά `docker compose restart nginx`.

## Τι περιέχει το κιτ

| Υπηρεσία | Ρόλος |
|---|---|
| `db` | PostgreSQL 18· δεδομένα στον τόμο `hypha-db` |
| `migrate` | ενημερώνει το σχήμα και μετά σταματά |
| `api` | API του HYPHA και λήψη από τους agents |
| `worker` | monitors, συνθετικές δοκιμές, ειδοποιήσεις, partitions της βάσης δεδομένων |
| `nginx` | διεπαφή, υπογεγραμμένα εκτελέσιμα του agent, η μοναδική δημοσιευμένη θύρα (HTTPS) |

Δημόσιες εικόνες: `registre-vm.s33d.fr/hypha/server` και `registre-vm.s33d.fr/hypha/web`, για amd64 και arm64.

## Χρήσιμες ρυθμίσεις

| Μεταβλητή | Χρήση |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | αποστολή ειδοποιήσεων με email |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | σύνδεση OpenID Connect, επιπλέον των τοπικών λογαριασμών· μπαίνουν μόνο οι λογαριασμοί που έχουν προσκληθεί |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | ειδοποιήσεις push σε κινητά και υπολογιστές: κλειδί που παράγεται από το `docker compose exec api python -m hypha vapid-key` (δείτε [Εφαρμογή για κινητά](/el/docs/mobile-app/))· κενό, το κανάλι είναι απενεργοποιημένο |
| `HYPHA_PUSH_RELAY` | ειδοποιήσεις των εφαρμογών HYPHA για iPhone και Android: το `https://hypha.s33d.fr` τις στέλνει μέσω του αναμεταδότη της S33D, που λαμβάνει ένα εισιτήριο συσκευής και μια ειδοποίηση κρυπτογραφημένη από άκρο σε άκρο, την οποία δεν μπορεί να διαβάσει· κενό (προεπιλογή), αυτές οι ειδοποιήσεις είναι απενεργοποιημένες, ενώ η σύνδεση και η περιήγηση από τις εφαρμογές λειτουργούν κανονικά |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | ο διακομιστής μοντέλων τύπου Ollama, προσβάσιμος από το container `api`, και το όνομα του μοντέλου σε αυτόν, για εξηγήσεις διακοπών και postmortems· κενό, η λειτουργία είναι απενεργοποιημένη |
| `HYPHA_LLM_TIMEOUT_S` | μέγιστη αναμονή για απάντηση του μοντέλου, σε δευτερόλεπτα (90 από προεπιλογή)· χωρίς GPU, ένα μικρό μοντέλο χρειάζεται αρκετά λεπτά για να διαβάσει το περιβάλλον μιας διακοπής: 600 (το πολύ 900 πίσω από το nginx του κιτ) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | επιτρέπει συνθετικές δοκιμές και webhooks προς εσωτερικές διευθύνσεις |
| `HYPHA_LOG_LEVEL` | επίπεδο αρχείου καταγραφής του διακομιστή |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | ίχνη του ίδιου του διακομιστή, μέσω του αναμεταδότη OTLP ενός agent |

## Λογαριασμοί

Σε αυτοφιλοξενία, οι λογαριασμοί είναι τοπικοί. Προσθέστε τους από το **Ρυθμίσεις › Μέλη** ή από τη γραμμή εντολών:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Ενημέρωση

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Η υπηρεσία `migrate` εκτελεί τις μεταναστεύσεις πριν από την επανεκκίνηση του API. Το κιτ εξυπηρετεί τα υπογεγραμμένα εκτελέσιμα του agent και την υπογραφή τους: οι agents σας ενημερώνονται από τον διακομιστή σας (δείτε [Στόλος και ενημερώσεις](/el/docs/fleet/)).

## Αντίγραφο ασφαλείας

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Άδειες χρήσης

Ο διακομιστής και η διεπαφή διανέμονται με την άδεια **AGPL v3**, ο agent με την άδεια **Apache 2.0**. Το πλάνο Libre δεν έχει όριο ούτε τιμολόγηση. Η υποστήριξη με εγγυημένους χρόνους απόκρισης αποτελεί μέρος του πλάνου Entreprise της φιλοξενούμενης υπηρεσίας.
