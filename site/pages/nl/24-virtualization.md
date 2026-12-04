---
id: virtualization
path: /nl/docs/virtualization/
title: "Hypervisors: vSphere, Proxmox VE, Hyper-V, KVM en VirtualBox"
nav: Virtualisatie
section: Integraties
order: 24
updated: 2026-11-19
description: "Monitor ESXi en vCenter, Proxmox VE, Hyper-V, KVM met libvirt en VirtualBox met HYPHA, met alleen leesrechten: hosts, VM’s, datastores, back-ups, snapshots."
lead: De status van hypervisors en hun VM’s, met alleen leesrechten, naast de agents die in de VM’s zijn geïnstalleerd.
---
## VMware vSphere (ESXi en vCenter)

Er komt geen agent op een ESXi-host: een agent van je serverpark bevraagt de vSphere-API met een account met de rol **ReadOnly**.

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

Wat HYPHA verzamelt:

- ESXi-hosts: status, alarmen, onderhoudsmodus, CPU, geheugen, draaiende VM’s, uptime (`vsphere.host.*`);
- datastores: bereikbaarheid en gebruik (`vsphere.datastore.*`);
- VM’s: energie, status, heartbeat van de gast, CPU, geheugen, leeftijd van de oudste snapshot (`vsphere.vm.*`);
- vSphere-gebeurtenissen.

ESXi-hosts en VM’s worden resources onder **Infrastructuur**. Een VM waarop ook een HYPHA-agent draait, wordt op serienummer (“VMware-…”) aan zijn host gekoppeld: één regel, en zijn pagina toont wat vSphere erover zegt.

## Proxmox VE

Twee manieren om het cluster uit te lezen:

- **Op een Proxmox-node**: de agent gebruikt `pvesh` als root, zonder account, in een aparte, begrensde systemd-unit. Alleen de eerste online node leest het cluster: de andere agents zwijgen, zonder dubbelen.
- **Op afstand**: de API met een token met de rol **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Controles: quorum van het cluster, node offline, opslag niet beschikbaar, HA-gast buiten de gevraagde status, laatste back-up (vzdump) van elke node mislukt, gewist zodra de volgende slaagt. Metrieken voor nodes, opslagen en gasten (VM’s en containers). Mislukte taken worden gebeurtenissen.

## Hyper-V

Op Windows leest de agent `Get-VM` wanneer de Hyper-V-service aanwezig is; geen instelling nodig.

- Controle `hyperv.vm` per VM: kritieke status (opslag onbereikbaar), gepauzeerd, gestopt terwijl de automatische start op “altijd” staat, heartbeat van de gast verloren.
- Controle `hyperv.vm.replication`: gezondheid van de replicatie.
- Metrieken: CPU, toegewezen en gevraagd geheugen, vCPU’s, uptime, aantal checkpoints en leeftijd van de oudste (een vergeten AVHDX-bestand groeit eindeloos).

## KVM en libvirt

Op de host `virsh` met alleen leesrechten (standaard `qemu:///system`, in te stellen met `uri`).

- Domeinen: status en reden, CPU, vCPU’s, geheugen, schijven, netwerk (`libvirt.domain.*`).
- Controles: gecrasht domein, gepauzeerd door een I/O-fout (volle pool, het klassieke geval), gestopt terwijl autostart aan staat; opslagpool inactief of onbereikbaar.
- Pools: gebruik en beschikbare ruimte (`libvirt.pool.*`).

## VirtualBox

De agent van de host verzamelt de gedeclareerde en draaiende VM’s en meldt een VM met autostart die gestopt is (`virtualbox.vm.running`). De instelling `user` volgt één enkel account.

Met `vm_metrics: true` (Linux) wordt elke draaiende VM van buitenaf gemeten, zonder iets erin te installeren: CPU (CPU-tijd van het VM-proces ten opzichte van zijn vCPU’s), inkomend en uitgaand netwerk, lees- en schrijfacties op schijf in bytes en bewerkingen (publieke tellers van VirtualBox, met alleen leesrechten), status (`virtualbox.vm.*`, tag `vm`). VBoxManage draait in een tijdelijke systemd-unit, onder het account dat eigenaar van de VM’s is.

Hostingproviders: `resources: ["s33d-vm-*"]` publiceert de VM’s waarvan de naam overeenkomt als eigen resources (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; controle `vm.state`: gepauzeerd, vastgelopen, abrupte stop, afsluiten vanuit de gast). Elke VM komt dan terecht in de HYPHA-omgeving van de klant die hem huurt, onder de naam die de klant eraan gaf, zonder iets over de hypervisor: zo toont S33D Hosting zijn VPS’en aan zijn klanten.

## Monitorsjablonen

De familie **Virtualisatie** van de catalogus: vSphere-connector werkt niet, ESXi-host defect, datastore onbereikbaar of bijna vol, vSphere-VM defect, oude snapshot; Proxmox onbereikbaar, quorum verloren, node offline, opslag niet beschikbaar of bijna vol, HA-gast buiten zijn status, back-up mislukt; Hyper-V-VM defect, oud checkpoint, gedegradeerde replicatie; KVM-VM defect, pool inactief of bijna vol.
