---
id: virtualization
path: /hr/docs/virtualization/
title: "Hipervizori: vSphere, Proxmox VE, Hyper-V, KVM i VirtualBox"
nav: Virtualizacija
section: Integracije
order: 24
updated: 2026-11-19
description: "Nadzirite ESXi i vCenter, Proxmox VE, Hyper-V, KVM s libvirtom i VirtualBox pomoću HYPHA, samo za čitanje: hostovi, VM-ovi, datastoreovi, sigurnosne kopije, snimke."
lead: Stanje hipervizora i njihovih VM-ova, samo za čitanje, uz agente instalirane unutar VM-ova.
---
## VMware vSphere (ESXi i vCenter)

Nijedan agent ne ide na ESXi host: agent vaše flote ispituje vSphere API računom s ulogom **ReadOnly**.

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

Što HYPHA prikuplja:

- ESXi hostovi: stanje, alarmi, način održavanja, CPU, memorija, VM-ovi u radu, vrijeme rada (`vsphere.host.*`);
- datastoreovi: dostupnost i popunjenost (`vsphere.datastore.*`);
- VM-ovi: napajanje, stanje, guest heartbeat, CPU, memorija, starost najstarije snimke (`vsphere.vm.*`);
- vSphere događaji.

ESXi hostovi i VM-ovi postaju resursi u **Infrastruktura**. VM na kojem radi i HYPHA agent povezuje se sa svojim hostom po serijskom broju („VMware-…“): jedan redak, a njegova stranica prikazuje što vSphere kaže o njemu.

## Proxmox VE

Dva načina čitanja klastera:

- **Na Proxmox čvoru**: agent koristi `pvesh` kao root, bez računa, u zasebnoj, ograničenoj systemd jedinici. Klaster čita samo prvi online čvor: ostali agenti šute, bez duplikata.
- **Na daljinu**: API s tokenom s ulogom **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Provjere: kvorum klastera, čvor offline, pohrana nedostupna, HA gost izvan traženog stanja, posljednja sigurnosna kopija (vzdump) svakog čvora ne uspijeva, briše se čim sljedeća uspije. Metrike za čvorove, pohrane i goste (VM-ove i spremnike). Neuspjeli zadaci postaju događaji.

## Hyper-V

Na Windowsu agent čita `Get-VM` kad je prisutan Hyper-V servis; postavka nije potrebna.

- Provjera `hyperv.vm` po VM-u: kritično stanje (pohrana nedostupna), pauziran, zaustavljen iako je njegovo automatsko pokretanje „uvijek“, guest heartbeat izgubljen.
- Provjera `hyperv.vm.replication`: zdravlje replikacije.
- Metrike: CPU, dodijeljena i zatražena memorija, vCPU-ovi, vrijeme rada, broj checkpointa i starost najstarijeg (zaboravljena AVHDX datoteka raste bez kraja).

## KVM i libvirt

Na hostu `virsh` samo za čitanje (prema zadanim postavkama `qemu:///system`, postavlja se s `uri`).

- Domene: stanje i razlog, CPU, vCPU-ovi, memorija, diskovi, mreža (`libvirt.domain.*`).
- Provjere: srušena domena, pauzirana zbog I/O pogreške (pun pool, klasičan slučaj), zaustavljena dok je automatsko pokretanje uključeno; storage pool neaktivan ili nedostupan.
- Poolovi: popunjenost i slobodan prostor (`libvirt.pool.*`).

## VirtualBox

Agent hosta prikuplja deklarirane i pokrenute VM-ove i prijavljuje VM s automatskim pokretanjem koji je zaustavljen (`virtualbox.vm.running`). Postavka `user` prati samo jedan račun.

S `vm_metrics: true` (Linux) svaki se pokrenuti VM mjeri izvana, bez ičega instaliranog unutra: CPU (CPU vrijeme procesa VM-a u odnosu na njegove vCPU-ove), dolazna i odlazna mreža, čitanja i pisanja diska u bajtovima i operacijama (javni VirtualBox brojači, samo za čitanje), stanje (`virtualbox.vm.*`, oznaka `vm`). VBoxManage radi u prolaznoj systemd jedinici, pod računom koji posjeduje VM-ove.

Pružatelji hostinga: `resources: ["s33d-vm-*"]` objavljuje VM-ove čiji naziv odgovara kao zasebne resurse (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; provjera `vm.state`: pauziran, zablokiran, naglo zaustavljen, isključen iz gosta). Svaki VM tada završava u HYPHA prostoru kupca koji ga unajmljuje, pod nazivom koji mu je kupac dao, bez ičega o hipervizoru: tako S33D Hosting prikazuje svoje VPS-ove svojim kupcima.

## Predlošci monitora

Obitelj **Virtualizacija** kataloga: vSphere konektor ne uspijeva, ESXi host neispravan, datastore nedostupan ili gotovo pun, vSphere VM neispravan, stara snimka; Proxmox nedostupan, kvorum izgubljen, čvor offline, pohrana nedostupna ili gotovo puna, HA gost izvan stanja, sigurnosna kopija ne uspijeva; Hyper-V VM neispravan, stari checkpoint, degradirana replikacija; KVM VM neispravan, pool neaktivan ili gotovo pun.
