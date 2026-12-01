---
id: snmp
path: /el/docs/snmp/
title: Συσκευές δικτύου μέσω SNMP
nav: SNMP
section: Ενσωματώσεις
order: 22
updated: 2026-11-19
description: Παρακολουθήστε switches, routers, NAS, εκτυπωτές και UPS μέσω SNMP v1, v2c και v3 από έναν agent HYPHA, χωρίς να εγκατασταθεί τίποτα στη συσκευή.
lead: Ένας agent ερωτά τις συσκευές του δικτύου του και τις δημοσιεύει ως πλήρη hosts. Τα μυστικά SNMP δεν φεύγουν ποτέ από τον agent.
---
## Δηλώστε μια συσκευή

Στη ρύθμιση ενός agent που φτάνει στη συσκευή, κατά προτίμηση σε ένα αρχείο `conf.d/20-snmp.yaml` (λειτουργία 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Άλλες ρυθμίσεις ανά συσκευή: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (μοτίβα), `interface_down`.

Συμβουλές:

- προτιμήστε το SNMPv3 με `authPriv`, με λογαριασμό μόνο ανάγνωσης περιορισμένο στη διεύθυνση του agent·
- απενεργοποιήστε την κοινότητα `public` της συσκευής πριν ενεργοποιήσετε το SNMP·
- ελέγξτε με `sudo hypha-agent check-config` και μετά επανεκκινήστε τον agent.

## Προφίλ

Το `profile: auto` διαβάζει το `sysObjectID` και επιλέγει το προφίλ:

| Προφίλ | Τι προσθέτει |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: διεπαφές, CPU, μνήμη, αποθήκευση |
| `mikrotik` | CPU του RouterOS, θερμοκρασίες, ανεμιστήρες, τροφοδοτικά |
| `synology` | κατάσταση δίσκων, τόμων και RAID |
| ASUSTOR (εντοπίζεται) | θερμοκρασίες, ανεμιστήρες, κατάσταση και θερμοκρασία δίσκων, κατάσταση και χρήση τόμων· έλεγχοι `snmp.disk.health` και `snmp.volume.health` |
| `printer` | κατάσταση εκτυπωτή και στάθμες αναλωσίμων |
| `ups` | UPS-MIB: φορτίο μπαταρίας, αυτονομία, φορτίο εξόδου |

## Μετρήσεις και έλεγχοι

| Μέτρηση | Μονάδα |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | byte ανά δευτερόλεπτο |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | ποσοστό της ταχύτητας της διεπαφής |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | πακέτα ανά δευτερόλεπτο |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | κατάσταση |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | ποσοστό |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | βαθμοί, RPM, κατάσταση |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | ποσοστό, δευτερόλεπτα |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | δευτερόλεπτα, χιλιοστά του δευτερολέπτου |

Έλεγχοι:

- `snmp.can_poll`: κρίσιμος όταν η συσκευή σταματά να απαντά·
- `snmp.interface.status`: κρίσιμος για μια διεπαφή που είναι διαχειριστικά ενεργή αλλά κάτω. Με `interface_down: seen` (προεπιλογή), μετρά μόνο μια διεπαφή που έχει ήδη φανεί ενεργή: μια ελεύθερη θύρα switch παραμένει OK. Το `always` εφαρμόζει τον κανόνα σε κάθε ενεργή διεπαφή.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Κάθε trap v1 ή v2c που λαμβάνεται γίνεται συμβάν (`source:snmp type:snmp_trap`), το πολύ 60 ανά λεπτό. Ένα monitor «συμβάντων» μπορεί να ειδοποιεί γι' αυτά.

## Στη διεπαφή

- Η **Υποδομή** φιλτράρει ανά τύπο (διακομιστές ή συσκευές δικτύου). Η σελίδα μιας συσκευής δείχνει την ταυτότητά της και τις διεπαφές της ως πίνακα: όνομα, ψευδώνυμο, κατάσταση, ταχύτητα, ρυθμός διέλευσης, σφάλματα, με μικρά γραφήματα.
- Το **Ρυθμίσεις › Συσκευές** απαριθμεί τις συσκευές που έχουν φανεί, τον agent που τις ερωτά και την τελευταία επαφή τους.
- Ο χάρτης δικτύου εμφανίζει τις συσκευές ως κόμβους.

Πρότυπα του καταλόγου (οικογένεια **Δίκτυο**): διεπαφή δικτύου κάτω, συσκευή μη προσβάσιμη.
