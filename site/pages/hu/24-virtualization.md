---
id: virtualization
path: /hu/docs/virtualization/
title: Hipervizorok: vSphere, Proxmox VE, Hyper-V, KVM és VirtualBox
nav: Virtualizáció
section: Integrációk
order: 24
updated: 2026-11-19
description: Figyeld az ESXi-t és a vCenter-t, a Proxmox VE-t, a Hyper-V-t, a libvirttel használt KVM-et és a VirtualBoxot a HYPHA-val, csak olvasással: gazdagépek, virtuális gépek, adattárolók, mentések, pillanatképek.
lead: A hipervizorok és virtuális gépeik állapota, csak olvasással, a virtuális gépeken belül telepített ügynökök mellett.
---
## VMware vSphere (ESXi és vCenter)

ESXi gazdagépre nem kerül ügynök: a géppark egyik ügynöke kérdezi le a vSphere API-t egy **ReadOnly** szerepű fiókkal.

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

Amit a HYPHA gyűjt:

- ESXi gazdagépek: állapot, riasztások, karbantartási mód, CPU, memória, futó virtuális gépek, üzemidő (`vsphere.host.*`);
- adattárolók: elérhetőség és használat (`vsphere.datastore.*`);
- virtuális gépek: tápellátás, állapot, vendég heartbeat, CPU, memória, a legrégebbi pillanatkép kora (`vsphere.vm.*`);
- vSphere-események.

Az ESXi gazdagépek és a virtuális gépek erőforrásokká válnak az **Infrastruktúra** oldalon. Az a virtuális gép, amelyen HYPHA-ügynök is fut, sorozatszám alapján („VMware-…”) párosul a gazdagépével: egy sor, és az oldala megmutatja, mit mond róla a vSphere.

## Proxmox VE

A fürtöt kétféleképpen olvashatod:

- **Egy Proxmox-csomóponton**: az ügynök a `pvesh` parancsot használja rootként, fiók nélkül, külön, korlátozott systemd-egységben. Csak az első online csomópont olvassa a fürtöt: a többi ügynök csendben marad, duplikátumok nélkül.
- **Távolról**: az API, egy **PVEAuditor** szerepű tokennel.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Ellenőrzések: a fürt kvóruma, offline csomópont, elérhetetlen tároló, a kért állapotán kívüli HA-vendég, az egyes csomópontok utolsó mentése (vzdump) hibás, amely a következő sikeres mentéssel törlődik. Metrikák csomópontokra, tárolókra és vendégekre (virtuális gépek és konténerek). A sikertelen feladatok események lesznek.

## Hyper-V

Windowson az ügynök a `Get-VM` parancsot olvassa, ha a Hyper-V szolgáltatás jelen van; beállítás nem kell.

- `hyperv.vm` ellenőrzés virtuális gépenként: kritikus állapot (elérhetetlen tároló), szüneteltetett, leállított, miközben az automatikus indítása „always”, elveszett vendég heartbeat.
- `hyperv.vm.replication` ellenőrzés: a replikáció állapota.
- Metrikák: CPU, hozzárendelt és igényelt memória, vCPU-k, üzemidő, a checkpointok száma és a legrégebbi kora (egy elfelejtett AVHDX-fájl végtelenül nő).

## KVM és libvirt

A gazdagépen a `virsh` csak olvasási módban (alapértelmezés szerint `qemu:///system`, az `uri` állítja be).

- Domainek: állapot és ok, CPU, vCPU-k, memória, lemezek, hálózat (`libvirt.domain.*`).
- Ellenőrzések: összeomlott domain, I/O-hiba miatt szüneteltetett (megtelt pool, a klasszikus eset), leállított, miközben az autostart be van kapcsolva; inaktív vagy elérhetetlen tárolópool.
- Poolok: használat és szabad hely (`libvirt.pool.*`).

## VirtualBox

A gazdagép ügynöke gyűjti a deklarált és futó virtuális gépeket, és jelzi a leállt, automatikusan induló virtuális gépet (`virtualbox.vm.running`). A `user` beállítás egyetlen fiókot követ.

A `vm_metrics: true` beállítással (Linux) minden futó virtuális gépet kívülről mér a rendszer, a belsejébe telepített bármi nélkül: CPU (a virtuális gép folyamatának CPU-ideje a vCPU-ihoz képest), bejövő és kimenő hálózat, lemezolvasások és -írások bájtban és műveletekben (a VirtualBox nyilvános számlálói, csak olvasással), állapot (`virtualbox.vm.*`, `vm` címke). A VBoxManage átmeneti systemd-egységben fut, a virtuális gépek tulajdonos fiókja alatt.

Tárhelyszolgáltatóknak: a `resources: ["s33d-vm-*"]` a megfelelő nevű virtuális gépeket önálló erőforrásként teszi közzé (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; `vm.state` ellenőrzés: szüneteltetett, elakadt, hirtelen leállás, leállítás a vendégből). Minden virtuális gép így annak az ügyfélnek a HYPHA-terében landol, aki bérli, az ügyfél által adott néven, a hipervizorról semmit nem elárulva: így mutatja az S33D Hosting a VPS-eit az ügyfeleinek.

## Monitorsablonok

A katalógus **Virtualizáció** családja: hibázó vSphere-konnektor, hibás ESXi gazdagép, elérhetetlen vagy majdnem megtelt adattároló, hibás vSphere virtuális gép, régi pillanatkép; elérhetetlen Proxmox, elveszett kvórum, offline csomópont, elérhetetlen vagy majdnem megtelt tároló, a kért állapotán kívüli HA-vendég, hibázó mentés; hibás Hyper-V virtuális gép, régi checkpoint, leromlott replikáció; hibás KVM virtuális gép, inaktív vagy majdnem megtelt pool.
