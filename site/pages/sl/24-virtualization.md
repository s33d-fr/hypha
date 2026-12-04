---
id: virtualization
path: /sl/docs/virtualization/
title: "Hipervizorji: vSphere, Proxmox VE, Hyper-V, KVM in VirtualBox"
nav: Virtualizacija
section: Integracije
order: 24
updated: 2026-11-19
description: "S HYPHA nadzorujte ESXi in vCenter, Proxmox VE, Hyper-V, KVM z libvirt in VirtualBox samo za branje: gostitelji, VM, podatkovne shrambe, varnostne kopije, posnetki."
lead: Stanje hipervizorjev in njihovih VM, samo za branje, ob agentih, nameščenih znotraj VM.
---
## VMware vSphere (ESXi in vCenter)

Na gostitelja ESXi se ne namesti noben agent: agent vaše flote poizveduje API vSphere z računom z vlogo **ReadOnly**.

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

Kaj HYPHA zbira:

- gostitelji ESXi: stanje, alarmi, način vzdrževanja, CPU, pomnilnik, tekoči VM, čas delovanja (`vsphere.host.*`);
- podatkovne shrambe: dostopnost in uporaba (`vsphere.datastore.*`);
- VM: napajanje, stanje, srčni utrip gosta, CPU, pomnilnik, starost najstarejšega posnetka (`vsphere.vm.*`);
- dogodki vSphere.

Gostitelji ESXi in VM postanejo viri v **Infrastruktura**. VM, v katerem teče tudi agent HYPHA, se poveže z gostiteljem prek serijske številke („VMware-…“): ena vrstica, njegova stran pa prikaže, kaj o njem pravi vSphere.

## Proxmox VE

Dva načina branja gruče:

- **Na vozlišču Proxmox**: agent uporabi `pvesh` kot root, brez računa, v ločeni, omejeni enoti systemd. Gručo bere le prvo vozlišče na spletu: drugi agenti molčijo, brez dvojnikov.
- **Na daljavo**: API z žetonom z vlogo **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Preverjanja: kvorum gruče, vozlišče brez povezave, shramba nedosegljiva, gost HA izven zahtevanega stanja, zadnja varnostna kopija (vzdump) vsakega vozlišča spodleti, počiščeno takoj, ko naslednja uspe. Metrike za vozlišča, shrambe in goste (VM in vsebnike). Neuspele naloge postanejo dogodki.

## Hyper-V

V Windows agent prebere `Get-VM`, kadar je storitev Hyper-V prisotna; nastavitev ni potrebna.

- Preverjanje `hyperv.vm` na VM: kritično stanje (shramba nedosegljiva), začasno ustavljen, ustavljen, čeprav je njegov samodejni zagon „vedno“, srčni utrip gosta izgubljen.
- Preverjanje `hyperv.vm.replication`: zdravje replikacije.
- Metrike: CPU, dodeljeni in zahtevani pomnilnik, vCPU, čas delovanja, število kontrolnih točk in starost najstarejše (pozabljena datoteka AVHDX raste v nedogled).

## KVM in libvirt

Na gostitelju `virsh` samo za branje (privzeto `qemu:///system`, nastavljivo z `uri`).

- Domene: stanje in razlog, CPU, vCPU, pomnilnik, diski, omrežje (`libvirt.domain.*`).
- Preverjanja: sesuta domena, začasno ustavljena zaradi napake V/I (polno področje, klasičen primer), ustavljena ob vklopljenem samodejnem zagonu; področje shrambe neaktivno ali nedostopno.
- Področja: uporaba in prosti prostor (`libvirt.pool.*`).

## VirtualBox

Agent gostitelja zbere navedene in tekoče VM ter prijavi VM s samodejnim zagonom, ki je ustavljen (`virtualbox.vm.running`). Nastavitev `user` sledi enemu samemu računu.

Z `vm_metrics: true` (Linux) se vsak tekoči VM meri od zunaj, brez česar koli, nameščenega znotraj: CPU (čas CPU procesa VM glede na njegove vCPU), omrežje navznoter in navzven, branja in pisanja diska v bajtih in operacijah (javni števci VirtualBox, samo za branje), stanje (`virtualbox.vm.*`, oznaka `vm`). VBoxManage teče v prehodni enoti systemd, pod računom, ki je lastnik VM.

Ponudniki gostovanja: `resources: ["s33d-vm-*"]` objavi VM, katerih ime ustreza, kot lastne vire (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; preverjanje `vm.state`: začasno ustavljen, zataknjen, nenaden izklop, zaustavitev iz gosta). Vsak VM nato pristane v prostoru HYPHA stranke, ki ga najema, pod imenom, ki mu ga je dala stranka, brez česar koli o hipervizorju: tako S33D Hosting prikazuje svoje VPS svojim strankam.

## Predloge monitorjev

Družina **Virtualizacija** kataloga: konektor vSphere spodleta, gostitelj ESXi v okvari, podatkovna shramba nedostopna ali skoraj polna, VM vSphere v okvari, star posnetek; Proxmox nedosegljiv, kvorum izgubljen, vozlišče brez povezave, shramba nedosegljiva ali skoraj polna, gost HA izven stanja, varnostna kopija spodleti; VM Hyper-V v okvari, stara kontrolna točka, poslabšana replikacija; VM KVM v okvari, področje neaktivno ali skoraj polno.
