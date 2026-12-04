---
id: virtualization
path: /sk/docs/virtualization/
title: "Hypervízory: vSphere, Proxmox VE, Hyper-V, KVM a VirtualBox"
nav: Virtualizácia
section: Integrácie
order: 24
updated: 2026-11-19
description: "Monitorujte pomocou HYPHA len na čítanie ESXi a vCenter, Proxmox VE, Hyper-V, KVM s libvirt a VirtualBox: hostiteľov, virtuálne stroje, datastory, zálohy, snímky."
lead: Stav hypervízorov a ich virtuálnych strojov, len na čítanie, popri agentoch nainštalovaných vnútri virtuálnych strojov.
---
## VMware vSphere (ESXi a vCenter)

Na hostiteľa ESXi sa nedáva žiadny agent: agent z vašej flotily sa dopytuje API vSphere s účtom s rolou **ReadOnly**.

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

Čo HYPHA zbiera:

- hostitelia ESXi: stav, alarmy, režim údržby, CPU, pamäť, bežiace virtuálne stroje, doba behu (`vsphere.host.*`);
- datastory: dostupnosť a využitie (`vsphere.datastore.*`);
- virtuálne stroje: napájanie, stav, heartbeat hosťa, CPU, pamäť, vek najstaršej snímky (`vsphere.vm.*`);
- udalosti vSphere.

Hostitelia ESXi a virtuálne stroje sa stanú zdrojmi v časti **Infraštruktúra**. Virtuálny stroj, na ktorom beží aj agent HYPHA, sa spáruje so svojím hostiteľom podľa sériového čísla („VMware-…“): jeden riadok a jeho stránka ukazuje, čo o ňom hovorí vSphere.

## Proxmox VE

Dva spôsoby čítania clustra:

- **Na uzle Proxmox**: agent používa `pvesh` ako root, bez účtu, v samostatnej, obmedzenej jednotke systemd. Cluster číta len prvý online uzol: ostatní agenti mlčia, bez duplicít.
- **Na diaľku**: API s tokenom s rolou **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontroly: kvórum clustra, uzol offline, úložisko nedostupné, hosť HA mimo požadovaný stav, posledná záloha (vzdump) každého uzla zlyháva, zrušené, hneď ako ďalšia uspeje. Metriky uzlov, úložísk a hostí (virtuálne stroje a kontajnery). Neúspešné úlohy sa stanú udalosťami.

## Hyper-V

Vo Windowse agent číta `Get-VM`, ak je prítomná služba Hyper-V; žiadne nastavenie nie je potrebné.

- Kontrola `hyperv.vm` pre každý virtuálny stroj: kritický stav (nedostupné úložisko), pozastavený, zastavený pri automatickom spustení „vždy“, stratený heartbeat hosťa.
- Kontrola `hyperv.vm.replication`: zdravie replikácie.
- Metriky: CPU, pridelená a požadovaná pamäť, vCPU, doba behu, počet kontrolných bodov a vek najstaršieho (zabudnutý súbor AVHDX rastie donekonečna).

## KVM a libvirt

Na hostiteľovi `virsh` len na čítanie (predvolene `qemu:///system`, nastavuje sa cez `uri`).

- Domény: stav a dôvod, CPU, vCPU, pamäť, disky, sieť (`libvirt.domain.*`).
- Kontroly: zrútená doména, pozastavená kvôli chybe I/O (plný pool, klasický prípad), zastavená pri zapnutom autoštarte; neaktívny alebo nedostupný úložný pool.
- Pooly: využitie a voľné miesto (`libvirt.pool.*`).

## VirtualBox

Agent hostiteľa zbiera deklarované a bežiace virtuálne stroje a hlási stroj s autoštartom, ktorý je zastavený (`virtualbox.vm.running`). Nastavenie `user` sleduje jediný účet.

S `vm_metrics: true` (Linux) sa každý bežiaci virtuálny stroj meria zvonka, bez inštalácie čohokoľvek vnútri: CPU (procesorový čas procesu stroja vzhľadom na jeho vCPU), prichádzajúca a odchádzajúca sieť, čítania a zápisy disku v bajtoch a operáciách (verejné počítadlá VirtualBoxu, len na čítanie), stav (`virtualbox.vm.*`, štítok `vm`). VBoxManage beží v prechodnej jednotke systemd pod účtom, ktorý virtuálne stroje vlastní.

Poskytovatelia hostingu: `resources: ["s33d-vm-*"]` publikuje virtuálne stroje, ktorých názov zodpovedá, ako vlastné zdroje (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; kontrola `vm.state`: pozastavený, zaseknutý, náhle zastavenie, vypnutie z hosťa). Každý virtuálny stroj potom skončí v priestore HYPHA zákazníka, ktorý si ho prenajíma, pod názvom, ktorý mu zákazník dal, a bez čohokoľvek o hypervízore: takto S33D Hosting ukazuje svoje servery VPS zákazníkom.

## Šablóny monitorov

Rodina **Virtualizácia** v katalógu: konektor vSphere zlyháva, hostiteľ ESXi chybný, datastore nedostupný alebo takmer plný, virtuálny stroj vSphere chybný, stará snímka; Proxmox nedostupný, kvórum stratené, uzol offline, úložisko nedostupné alebo takmer plné, hosť HA mimo svojho stavu, záloha zlyháva; virtuálny stroj Hyper-V chybný, starý kontrolný bod, zhoršená replikácia; virtuálny stroj KVM chybný, pool neaktívny alebo takmer plný.
