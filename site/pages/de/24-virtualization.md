---
id: virtualization
path: /de/docs/virtualization/
title: "Hypervisoren: vSphere, Proxmox VE, Hyper-V, KVM und VirtualBox"
nav: Virtualisierung
section: Integrationen
order: 24
updated: 2026-11-19
description: "ESXi und vCenter, Proxmox VE, Hyper-V, KVM mit libvirt und VirtualBox mit HYPHA schreibgeschützt überwachen: Hosts, VMs, Datastores, Backups, Snapshots."
lead: Der Zustand der Hypervisoren und ihrer VMs, schreibgeschützt, neben den Agents, die in den VMs installiert sind.
---
## VMware vSphere (ESXi und vCenter)

Auf einen ESXi-Host kommt kein Agent: Ein Agent Ihrer Flotte fragt die vSphere-API mit einem Konto ab, das die Rolle **ReadOnly** besitzt.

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

Was HYPHA erfasst:

- ESXi-Hosts: Zustand, Alarme, Wartungsmodus, CPU, Speicher, laufende VMs, Betriebszeit (`vsphere.host.*`);
- Datastores: Erreichbarkeit und Belegung (`vsphere.datastore.*`);
- VMs: Betriebszustand, Zustand, Gast-Heartbeat, CPU, Speicher, Alter des ältesten Snapshots (`vsphere.vm.*`);
- vSphere-Ereignisse.

ESXi-Hosts und VMs werden zu Ressourcen unter **Infrastruktur**. Eine VM, auf der zusätzlich ein HYPHA-Agent läuft, wird über die Seriennummer („VMware-…“) ihrem Host zugeordnet: eine Zeile, und ihre Seite zeigt, was vSphere über sie sagt.

## Proxmox VE

Zwei Wege, den Cluster auszulesen:

- **Auf einem Proxmox-Node**: Der Agent verwendet `pvesh` als root, ohne Konto, in einer separaten, begrenzten systemd-Unit. Nur der erste Online-Node liest den Cluster: Die anderen Agents bleiben still, ohne Duplikate.
- **Aus der Ferne**: die API mit einem Token, das die Rolle **PVEAuditor** besitzt.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Prüfungen: Cluster-Quorum, Node offline, Speicher nicht verfügbar, HA-Gast außerhalb seines gewünschten Zustands, letztes Backup (vzdump) jedes Nodes fehlgeschlagen, behoben, sobald das nächste gelingt. Metriken für Nodes, Speicher und Gäste (VMs und Container). Fehlgeschlagene Tasks werden zu Ereignissen.

## Hyper-V

Unter Windows liest der Agent `Get-VM`, wenn der Hyper-V-Dienst vorhanden ist; keine Einstellung nötig.

- Prüfung `hyperv.vm` pro VM: kritischer Zustand (Speicher nicht erreichbar), pausiert, angehalten, obwohl ihr automatischer Start „immer“ lautet, Gast-Heartbeat verloren.
- Prüfung `hyperv.vm.replication`: Zustand der Replikation.
- Metriken: CPU, zugewiesener und angeforderter Speicher, vCPUs, Betriebszeit, Anzahl der Checkpoints und Alter des ältesten (eine vergessene AVHDX-Datei wächst endlos).

## KVM und libvirt

Auf dem Host `virsh` schreibgeschützt (standardmäßig `qemu:///system`, einstellbar über `uri`).

- Domains: Zustand und Grund, CPU, vCPUs, Speicher, Datenträger, Netzwerk (`libvirt.domain.*`).
- Prüfungen: abgestürzte Domain, wegen eines E/A-Fehlers pausiert (voller Pool, der klassische Fall), angehalten bei aktivem Autostart; Storage Pool inaktiv oder nicht erreichbar.
- Pools: Belegung und verfügbarer Platz (`libvirt.pool.*`).

## VirtualBox

Der Agent des Hosts erfasst die deklarierten und laufenden VMs und meldet eine angehaltene VM mit Autostart (`virtualbox.vm.running`). Die Einstellung `user` folgt einem einzelnen Konto.

Mit `vm_metrics: true` (Linux) wird jede laufende VM von außen gemessen, ohne darin etwas zu installieren: Prozessor (CPU-Zeit des VM-Prozesses bezogen auf ihre vCPUs), eingehendes und ausgehendes Netzwerk, Lese- und Schreibzugriffe auf die Festplatte in Bytes und Operationen (öffentliche Zähler von VirtualBox, nur lesend), Zustand (`virtualbox.vm.*`, Tag `vm`). VBoxManage läuft in einer vorübergehenden systemd-Unit unter dem Konto, dem die VMs gehören.

Hosting-Anbieter: `resources: ["s33d-vm-*"]` veröffentlicht die VMs, deren Name passt, als eigene Ressourcen (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; Prüfung `vm.state`: Pause, Blockade, abrupter Stopp, Herunterfahren aus dem System). Jede VM landet danach im HYPHA-Bereich des Kunden, der sie mietet, unter dem Namen, den er ihr gegeben hat, ohne Angaben zum Hypervisor: So zeigt S33D Hosting seinen Kunden ihre VPS.

## Monitor-Vorlagen

Die Familie **Virtualisierung** des Katalogs: vSphere-Konnektor fehlerhaft, ESXi-Host gestört, Datastore nicht erreichbar oder fast voll, vSphere-VM gestört, alter Snapshot; Proxmox nicht erreichbar, Quorum verloren, Node offline, Speicher nicht verfügbar oder fast voll, HA-Gast außerhalb seines Zustands, Backup fehlgeschlagen; Hyper-V-VM gestört, alter Checkpoint, beeinträchtigte Replikation; KVM-VM gestört, Pool inaktiv oder fast voll.
