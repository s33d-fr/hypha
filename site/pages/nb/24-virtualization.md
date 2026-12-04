---
id: virtualization
path: /nb/docs/virtualization/
title: "Hypervisorer: vSphere, Proxmox VE, Hyper-V, KVM og VirtualBox"
nav: Virtualisering
section: Integrasjoner
order: 24
updated: 2026-11-19
description: Overvåk ESXi og vCenter, Proxmox VE, Hyper-V, KVM med libvirt og VirtualBox med HYPHA, skrivebeskyttet: verter, VM-er, datalagre, sikkerhetskopier, øyeblikksbilder.
lead: Tilstanden til hypervisorer og VM-ene deres, skrivebeskyttet, ved siden av agentene som er installert inne i VM-ene.
---
## VMware vSphere (ESXi og vCenter)

Ingen agent installeres på en ESXi-vert: en agent i serverparken din spør vSphere-API-et med en konto som har rollen **ReadOnly**.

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

Hva HYPHA samler inn:

- ESXi-verter: tilstand, alarmer, vedlikeholdsmodus, CPU, minne, kjørende VM-er, oppetid (`vsphere.host.*`);
- datalagre: tilgjengelighet og bruk (`vsphere.datastore.*`);
- VM-er: strøm, tilstand, gjestens heartbeat, CPU, minne, alderen på det eldste øyeblikksbildet (`vsphere.vm.*`);
- vSphere-hendelser.

ESXi-verter og VM-er blir ressurser under **Infrastruktur**. En VM som også kjører en HYPHA-agent, kobles til verten sin via serienummeret («VMware-…»): én linje, og siden viser hva vSphere sier om den.

## Proxmox VE

To måter å lese klyngen på:

- **På en Proxmox-node**: agenten bruker `pvesh` som root, uten konto, i en egen, begrenset systemd-enhet. Bare den første noden som er pålogget, leser klyngen: de andre agentene er stille, uten duplikater.
- **Eksternt**: API-et med et token som har rollen **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontroller: klyngens quorum, node frakoblet, lagring utilgjengelig, HA-gjest utenfor ønsket tilstand, siste sikkerhetskopi (vzdump) på hver node som feiler, fjernet så snart neste lykkes. Metrikker for noder, lagringer og gjester (VM-er og containere). Mislykkede oppgaver blir hendelser.

## Hyper-V

På Windows leser agenten `Get-VM` når Hyper-V-tjenesten er til stede; ingen innstilling trengs.

- Kontrollen `hyperv.vm` per VM: kritisk tilstand (lagring utilgjengelig), pauset, stoppet mens automatisk start er «always», gjestens heartbeat tapt.
- Kontrollen `hyperv.vm.replication`: replikeringshelse.
- Metrikker: CPU, tildelt og etterspurt minne, vCPU-er, oppetid, antall sjekkpunkter og alderen på det eldste (en glemt AVHDX-fil vokser i det uendelige).

## KVM og libvirt

På verten, `virsh` skrivebeskyttet (`qemu:///system` som standard, settes med `uri`).

- Domener: tilstand og årsak, CPU, vCPU-er, minne, disker, nettverk (`libvirt.domain.*`).
- Kontroller: krasjet domene, pauset på grunn av I/O-feil (full pool, det klassiske tilfellet), stoppet mens autostart er på; lagringspool inaktiv eller utilgjengelig.
- Pooler: bruk og ledig plass (`libvirt.pool.*`).

## VirtualBox

Vertens agent samler inn VM-ene som er deklarert og kjører, og rapporterer en VM med autostart som er stoppet (`virtualbox.vm.running`). Innstillingen `user` følger én enkelt konto.

Med `vm_metrics: true` (Linux) måles hver kjørende VM utenfra, uten at noe er installert inni: CPU (CPU-tiden til VM-prosessen i forhold til vCPU-ene), innkommende og utgående nettverk, disklesinger og diskskrivinger i byte og operasjoner (VirtualBoxs offentlige tellere, skrivebeskyttet), tilstand (`virtualbox.vm.*`, taggen `vm`). VBoxManage kjører i en forbigående systemd-enhet, under kontoen som eier VM-ene.

Hostingleverandører: `resources: ["s33d-vm-*"]` publiserer VM-ene hvis navn samsvarer, som egne ressurser (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; kontrollen `vm.state`: pauset, fastlåst, brå stopp, avslutning fra gjesten). Hver VM havner da i HYPHA-området til kunden som leier den, under navnet kunden ga den, uten noe om hypervisoren: slik viser S33D Hosting VPS-ene sine til kundene.

## Overvåkermaler

Familien **Virtualisering** i katalogen: vSphere-kobling feiler, ESXi-vert med feil, datalager utilgjengelig eller nesten fullt, vSphere-VM med feil, gammelt øyeblikksbilde; Proxmox utilgjengelig, quorum tapt, node frakoblet, lagring utilgjengelig eller nesten full, HA-gjest utenfor tilstanden, sikkerhetskopi som feiler; Hyper-V-VM med feil, gammelt sjekkpunkt, degradert replikering; KVM-VM med feil, pool inaktiv eller nesten full.
