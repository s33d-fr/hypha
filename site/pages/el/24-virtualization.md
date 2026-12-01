---
id: virtualization
path: /el/docs/virtualization/
title: "Hypervisors: vSphere, Proxmox VE, Hyper-V, KVM και VirtualBox"
nav: Εικονικοποίηση
section: Ενσωματώσεις
order: 24
updated: 2026-11-19
description: "Παρακολουθήστε ESXi και vCenter, Proxmox VE, Hyper-V, KVM με libvirt και VirtualBox με το HYPHA, μόνο ανάγνωση: hosts, VM, datastores, αντίγραφα ασφαλείας, στιγμιότυπα."
lead: Η κατάσταση των hypervisors και των VM τους, μόνο ανάγνωση, δίπλα στους agents που είναι εγκατεστημένοι μέσα στις VM.
---
## VMware vSphere (ESXi και vCenter)

Κανένας agent δεν μπαίνει σε host ESXi: ένας agent του στόλου σας ερωτά το API του vSphere με λογαριασμό που διαθέτει τον ρόλο **ReadOnly**.

```yaml
integrations:
  vsphere:
    interval: 60s
    targets:
      - name: vcenter
        url: https://vcenter.example/sdk
        username: hypha@vsphere.local
        password: "…"
        thumbprint: "AA:BB:…"     # SHA-1 fingerprint of a self-signed certificate
        # insecure: true          # avoid: accepts any certificate
        tags: {site: paris}
```

Τι συλλέγει το HYPHA:

- hosts ESXi: κατάσταση, συναγερμοί, λειτουργία συντήρησης, CPU, μνήμη, VM σε εκτέλεση, χρόνος λειτουργίας (`vsphere.host.*`)·
- datastores: προσβασιμότητα και χρήση (`vsphere.datastore.*`)·
- VM: τροφοδοσία, κατάσταση, heartbeat του guest, CPU, μνήμη, ηλικία του παλαιότερου στιγμιότυπου (`vsphere.vm.*`)·
- συμβάντα vSphere.

Οι hosts ESXi και οι VM γίνονται πόροι στην **Υποδομή**. Μια VM που εκτελεί και agent HYPHA αντιστοιχίζεται με τον host της μέσω του σειριακού αριθμού («VMware-…»): μία γραμμή, και η σελίδα της δείχνει τι λέει το vSphere γι' αυτήν.

## Proxmox VE

Δύο τρόποι ανάγνωσης του cluster:

- **Σε κόμβο Proxmox**: ο agent χρησιμοποιεί το `pvesh` ως root, χωρίς λογαριασμό, σε ξεχωριστή και περιορισμένη μονάδα systemd. Μόνο ο πρώτος κόμβος σε σύνδεση διαβάζει το cluster: οι άλλοι agents μένουν σιωπηλοί, χωρίς διπλότυπα.
- **Απομακρυσμένα**: το API με token που διαθέτει τον ρόλο **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Έλεγχοι: απαρτία (quorum) του cluster, κόμβος εκτός σύνδεσης, μη διαθέσιμη αποθήκευση, guest HA εκτός της ζητούμενης κατάστασης, τελευταίο αντίγραφο ασφαλείας (vzdump) κάθε κόμβου που αποτυγχάνει, με εκκαθάριση μόλις επιτύχει το επόμενο. Μετρήσεις για κόμβους, αποθηκεύσεις και guests (VM και containers). Οι αποτυχημένες εργασίες γίνονται συμβάντα.

## Hyper-V

Σε Windows, ο agent διαβάζει το `Get-VM` όταν υπάρχει η υπηρεσία Hyper-V· δεν χρειάζεται καμία ρύθμιση.

- Έλεγχος `hyperv.vm` ανά VM: κρίσιμη κατάσταση (μη προσβάσιμη αποθήκευση), σε παύση, σταματημένη ενώ η αυτόματη εκκίνησή της είναι «always», χαμένο heartbeat του guest.
- Έλεγχος `hyperv.vm.replication`: υγεία της αναπαραγωγής.
- Μετρήσεις: CPU, ανατεθειμένη και ζητούμενη μνήμη, vCPU, χρόνος λειτουργίας, αριθμός checkpoints και ηλικία του παλαιότερου (ένα ξεχασμένο αρχείο AVHDX μεγαλώνει ατελείωτα).

## KVM και libvirt

Στον host, `virsh` μόνο ανάγνωση (`qemu:///system` από προεπιλογή, ορίζεται από το `uri`).

- Domains: κατάσταση και λόγος, CPU, vCPU, μνήμη, δίσκοι, δίκτυο (`libvirt.domain.*`).
- Έλεγχοι: domain που κράσαρε, σε παύση λόγω σφάλματος I/O (γεμάτο pool, η κλασική περίπτωση), σταματημένο ενώ το autostart είναι ενεργό· storage pool ανενεργό ή μη προσβάσιμο.
- Pools: χρήση και διαθέσιμος χώρος (`libvirt.pool.*`).

## VirtualBox

Ο agent του host συλλέγει τις δηλωμένες και τις εν εκτελέσει VM και αναφέρει μια VM autostart που είναι σταματημένη (`virtualbox.vm.running`). Η ρύθμιση `user` ακολουθεί έναν μόνο λογαριασμό.

Με `vm_metrics: true` (Linux), κάθε εικονική μηχανή σε λειτουργία μετριέται απ' έξω, χωρίς καμία εγκατάσταση μέσα της: επεξεργαστής (χρόνος CPU της διεργασίας της μηχανής ως προς τις vCPU της), εισερχόμενο και εξερχόμενο δίκτυο, αναγνώσεις και εγγραφές δίσκου σε byte και σε λειτουργίες (δημόσιοι μετρητές του VirtualBox, μόνο ανάγνωση), κατάσταση (`virtualbox.vm.*`, ετικέτα `vm`). Το VBoxManage τρέχει σε μια προσωρινή μονάδα systemd, με τον λογαριασμό στον οποίο ανήκουν οι μηχανές.

Πάροχοι φιλοξενίας: το `resources: ["s33d-vm-*"]` δημοσιεύει τις μηχανές με αντίστοιχο όνομα ως αυτόνομους πόρους (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`· έλεγχος `vm.state`: παύση, κόλλημα, απότομη διακοπή, τερματισμός από το σύστημα). Κάθε μηχανή περνά έπειτα στον χώρο HYPHA του πελάτη που τη νοικιάζει, με το όνομα που της έδωσε και χωρίς τίποτα από τον hypervisor: έτσι το S33D Hosting δείχνει στους πελάτες τα VPS τους.

## Πρότυπα monitors

Η οικογένεια **Εικονικοποίηση** του καταλόγου: συνδέτης vSphere που αποτυγχάνει, host ESXi με βλάβη, datastore μη προσβάσιμο ή σχεδόν γεμάτο, VM vSphere με βλάβη, παλιό στιγμιότυπο· Proxmox μη προσβάσιμο, απώλεια απαρτίας, κόμβος εκτός σύνδεσης, αποθήκευση μη διαθέσιμη ή σχεδόν γεμάτη, guest HA εκτός κατάστασης, αντίγραφο ασφαλείας που αποτυγχάνει· VM Hyper-V με βλάβη, παλιό checkpoint, υποβαθμισμένη αναπαραγωγή· VM KVM με βλάβη, pool ανενεργό ή σχεδόν γεμάτο.
