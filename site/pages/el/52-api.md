---
id: api
path: /el/docs/api/
title: API του HYPHA
nav: API
section: Διαχείριση
order: 52
updated: 2026-11-19
description: "Το REST API του HYPHA: ταυτοποίηση με κλειδί, λήψη δεδομένων, OpenTelemetry, συμβάντα ανάπτυξης, monitors, περίοδοι συντήρησης, μετρήσεις, αρχεία καταγραφής, ενέργειες."
lead: Ό,τι κάνει η διεπαφή περνά μέσα από ένα API JSON. Ένα κλειδί εφαρμογής αρκεί για να το αυτοματοποιήσετε.
---
## Ταυτοποίηση

| Χρήση | Κλειδί | Κεφαλίδα |
|---|---|---|
| Ανάγνωση και εγγραφή όπως η διεπαφή | εφαρμογής | `X-Hypha-App-Key: hph_…` |
| Αποστολή δεδομένων | λήψης | `X-Hypha-Api-Key: hph_…` (OTLP: επίσης `Authorization: Bearer hph_…`) |

Τα κλειδιά δημιουργούνται στο **Ρυθμίσεις › Κλειδιά API** (δείτε [Λογαριασμοί και ρόλοι](/el/docs/accounts-and-roles/)). Ένα κλειδί εφαρμογής ενεργεί με τον ρόλο του συντάκτη του. Βασική διεύθυνση: `https://hypha.s33d.fr/api/v1` (σε αυτοφιλοξενία, η δική σας διεύθυνση).

## Συμβάσεις

- Σώματα και απαντήσεις JSON· χρονοσημάνσεις σε χιλιοστά του δευτερολέπτου Unix (`ts`, `from`, `to`). Χωρίς `from` ή `to`, η τελευταία ώρα.
- Σφάλμα: μια κατάσταση HTTP και `{"error": "short_code", "detail": "readable sentence"}`.
- Μια κενή λίστα επιστρέφει `[]`· ένα αντικείμενο εκτός του workspace επιστρέφει 404 `not_found`.
- Σελιδοποίηση: `limit` (100 από προεπιλογή, 1.000 το πολύ) και `cursor` όταν το απαιτεί ο όγκος.
- Ένα όριο πλάνου που επιτεύχθηκε επιστρέφει 402 `plan_limit` με τη λεπτομέρεια.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Ανάγνωση

| Διαδρομή | Επιστρέφει |
|---|---|
| `GET /hosts` | hosts, την κατάστασή τους και τις τιμές τους των τελευταίων 2 λεπτών (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | έναν host, τον agent του, τους τελευταίους ελέγχους του |
| `GET /problems` | ομάδες μη OK, ταξινομημένες κατά προτεραιότητα |
| `GET /monitors`, `GET /monitors/{id}/history` | monitors και το ιστορικό ενός monitor |
| `POST /metrics/query` | σειρές ενός ή περισσότερων ερωτημάτων, με τύπους |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | αναζήτηση αρχείων καταγραφής |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | υπηρεσίες, ίχνη, λεπτομέρειες ίχνους |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | απογραφή και αναζήτηση πακέτων σε όλο τον στόλο |
| `GET /certificates` | πιστοποιητικά που συλλέχθηκαν, ταξινομημένα κατά λήξη |
| `GET /usage` | χρήση ανά ημέρα |

Παράδειγμα ερωτήματος μέτρησης:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Εγγραφή

| Διαδρομή | Αποτέλεσμα |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitors |
| `POST /monitors/from-template` | monitor από πρότυπο: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | σίγαση μέχρι το `until` (ms) ή επ' αόριστον (`null`) |
| `POST /monitors/{id}/groups/ack` | επιβεβαίωση μιας ομάδας, με σχόλιο |
| `POST /downtimes` | περίοδος συντήρησης· το `{"duration_s": 3600, "scope": {…}}` ξεκινά αμέσως |
| `POST /incidents`, `POST /incidents/from-alert` | περιστατικά |
| `POST /synthetics`, `POST /synthetics/{id}/run` | συνθετικές δοκιμές, άμεση εκτέλεση |
| `POST /dashboards`, `POST /dashboards/import` | πίνακες ελέγχου |
| `POST /actions`, `POST /actions/{id}/approve` | πρόταση και έγκριση μιας απομακρυσμένης ενέργειας |
| `POST /explain` | εξήγηση τεχνητής νοημοσύνης: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`· το `kind` μπορεί επίσης να είναι `host`, `log`, `trace` ή `error` |

## Συμβάντα

Ένα συμβάν εμφανίζεται στο χρονολόγιο, επικαλύπτει τα γραφήματα και μπορεί να ενεργοποιήσει ένα monitor. Παράδειγμα, στο τέλος μιας ανάπτυξης:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Τα γραφήματα APM και η σελίδα υπηρεσίας επικαλύπτουν τα συμβάντα `source:deploy`.

## Αποστολή δεδομένων

| Διαδρομή | Περιεχόμενο |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | πρωτόκολλο agent (σώμα JSON, δεκτό gzip, 10 MB το πολύ) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf ή JSON) |
| `POST /api/v1/intake/rum?token=…` | πρόγραμμα περιήγησης (script RUM) |

Για τις δικές σας εφαρμογές, προτιμήστε το OpenTelemetry ή το StatsD μέσω του agent: δείτε [Ίχνη](/el/docs/traces/) και [Ενσωματώσεις](/el/docs/integrations/). Ο διακομιστής δέχεται χρονοσημάνσεις από 14 ημέρες στο παρελθόν έως 10 λεπτά στο μέλλον.

Απαντήσεις λήψης: `202 {"status":"ok","accepted":N,"dropped":M}`· 401 άγνωστο κλειδί· 403 ανακληθέν κλειδί ή κλειδί εφαρμογής· 413 υπερβολικά μεγάλο σώμα· 429 ρυθμός· 402 όριο πλάνου.

## Δημόσιες σελίδες

- `GET /api/public/status/{slug}`: η κατάσταση μιας δημοσιευμένης σελίδας κατάστασης, χωρίς ταυτοποίηση.
- `GET /api/public/dashboards/{token}`: ένας πίνακας ελέγχου που κοινοποιείται μόνο για ανάγνωση.
