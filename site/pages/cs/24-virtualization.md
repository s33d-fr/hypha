---
id: virtualization
path: /cs/docs/virtualization/
title: "Hypervizory: vSphere, Proxmox VE, Hyper-V, KVM a VirtualBox"
nav: Virtualizace
section: Integrace
order: 24
updated: 2026-11-19
description: "Monitorujte pomocí HYPHA jen pro čtení ESXi a vCenter, Proxmox VE, Hyper-V, KVM s libvirt a VirtualBox: hostitele, virtuální stroje, datastory, zálohy, snímky."
lead: Stav hypervizorů a jejich virtuálních strojů, jen pro čtení, vedle agentů nainstalovaných uvnitř virtuálních strojů.
---
## VMware vSphere (ESXi a vCenter)

Na hostitele ESXi se nedává žádný agent: agent z vaší flotily se dotazuje API vSphere s účtem s rolí **ReadOnly**.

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

Co HYPHA sbírá:

- hostitelé ESXi: stav, alarmy, režim údržby, CPU, paměť, běžící virtuální stroje, doba běhu (`vsphere.host.*`);
- datastory: dostupnost a využití (`vsphere.datastore.*`);
- virtuální stroje: napájení, stav, heartbeat hosta, CPU, paměť, stáří nejstaršího snímku (`vsphere.vm.*`);
- události vSphere.

Hostitelé ESXi a virtuální stroje se stanou zdroji v části **Infrastruktura**. Virtuální stroj, na němž běží i agent HYPHA, se spáruje se svým hostitelem podle sériového čísla („VMware-…“): jeden řádek a jeho stránka ukazuje, co o něm říká vSphere.

## Proxmox VE

Dva způsoby čtení clusteru:

- **Na uzlu Proxmox**: agent používá `pvesh` jako root, bez účtu, v samostatné, omezené jednotce systemd. Cluster čte jen první online uzel: ostatní agenti mlčí, bez duplicit.
- **Vzdáleně**: API s tokenem s rolí **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontroly: kvórum clusteru, uzel offline, úložiště nedostupné, host HA mimo požadovaný stav, poslední záloha (vzdump) každého uzlu selhává, zrušeno, jakmile další uspěje. Metriky uzlů, úložišť a hostů (virtuální stroje a kontejnery). Neúspěšné úlohy se stanou událostmi.

## Hyper-V

Ve Windows agent čte `Get-VM`, je-li přítomna služba Hyper-V; žádné nastavení není třeba.

- Kontrola `hyperv.vm` pro každý virtuální stroj: kritický stav (nedostupné úložiště), pozastaven, zastaven při automatickém spuštění „vždy“, ztracený heartbeat hosta.
- Kontrola `hyperv.vm.replication`: zdraví replikace.
- Metriky: CPU, přidělená a požadovaná paměť, vCPU, doba běhu, počet kontrolních bodů a stáří nejstaršího (zapomenutý soubor AVHDX roste donekonečna).

## KVM a libvirt

Na hostiteli `virsh` jen pro čtení (ve výchozím stavu `qemu:///system`, nastavuje se přes `uri`).

- Domény: stav a důvod, CPU, vCPU, paměť, disky, síť (`libvirt.domain.*`).
- Kontroly: zhroucená doména, pozastavená kvůli chybě I/O (plný pool, klasický případ), zastavená při zapnutém autostartu; neaktivní nebo nedostupný úložný pool.
- Pooly: využití a volné místo (`libvirt.pool.*`).

## VirtualBox

Agent hostitele sbírá deklarované a běžící virtuální stroje a hlásí stroj s autostartem, který je zastaven (`virtualbox.vm.running`). Nastavení `user` sleduje jediný účet.

S `vm_metrics: true` (Linux) se každý běžící virtuální stroj měří zvenčí, aniž by se uvnitř cokoli instalovalo: CPU (procesorový čas procesu stroje vzhledem k jeho vCPU), příchozí a odchozí síť, čtení a zápisy disku v bajtech a operacích (veřejné čítače VirtualBoxu, jen pro čtení), stav (`virtualbox.vm.*`, štítek `vm`). VBoxManage běží v přechodné jednotce systemd pod účtem, který virtuální stroje vlastní.

Poskytovatelé hostingu: `resources: ["s33d-vm-*"]` publikuje virtuální stroje, jejichž název odpovídá, jako vlastní zdroje (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; kontrola `vm.state`: pozastaven, zaseknut, náhlé zastavení, vypnutí z hosta). Každý virtuální stroj pak skončí v prostoru HYPHA zákazníka, který si jej pronajímá, pod názvem, který mu zákazník dal, a bez čehokoli o hypervizoru: takto S33D Hosting ukazuje své servery VPS zákazníkům.

## Šablony monitorů

Rodina **Virtualizace** v katalogu: konektor vSphere selhává, hostitel ESXi vadný, datastore nedostupný nebo téměř plný, virtuální stroj vSphere vadný, starý snímek; Proxmox nedostupný, kvórum ztraceno, uzel offline, úložiště nedostupné nebo téměř plné, host HA mimo svůj stav, záloha selhává; virtuální stroj Hyper-V vadný, starý kontrolní bod, zhoršená replikace; virtuální stroj KVM vadný, pool neaktivní nebo téměř plný.
