---
id: virtualization
path: /sv/docs/virtualization/
title: "Hypervisorer: vSphere, Proxmox VE, Hyper-V, KVM och VirtualBox"
nav: Virtualisering
section: Integrationer
order: 24
updated: 2026-11-19
description: "Övervaka ESXi och vCenter, Proxmox VE, Hyper-V, KVM med libvirt och VirtualBox med HYPHA, skrivskyddat: värdar, VM:ar, datalager, säkerhetskopior, ögonblicksbilder."
lead: Tillståndet för hypervisorer och deras VM:ar, skrivskyddat, bredvid agenterna som är installerade inne i VM:arna.
---
## VMware vSphere (ESXi och vCenter)

Ingen agent installeras på en ESXi-värd: en agent i din serverpark frågar vSphere-API:et med ett konto som har rollen **ReadOnly**.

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

Vad HYPHA samlar in:

- ESXi-värdar: tillstånd, larm, underhållsläge, CPU, minne, körande VM:ar, drifttid (`vsphere.host.*`);
- datalager: åtkomlighet och användning (`vsphere.datastore.*`);
- VM:ar: ström, tillstånd, gästens heartbeat, CPU, minne, åldern på den äldsta ögonblicksbilden (`vsphere.vm.*`);
- vSphere-händelser.

ESXi-värdar och VM:ar blir resurser under **Infrastruktur**. En VM som också kör en HYPHA-agent matchas med sin värd via serienummer (”VMware-…”): en rad, och dess sida visar vad vSphere säger om den.

## Proxmox VE

Två sätt att läsa klustret:

- **På en Proxmox-nod**: agenten använder `pvesh` som root, utan konto, i en separat, begränsad systemd-enhet. Bara den första noden som är online läser klustret: de andra agenterna håller tyst, utan dubbletter.
- **På distans**: API:et med en token som har rollen **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontroller: klustrets kvorum, nod offline, lagring otillgänglig, HA-gäst utanför det begärda tillståndet, senaste säkerhetskopian (vzdump) för varje nod misslyckad, rensad så snart nästa lyckas. Mätvärden för noder, lagringar och gäster (VM:ar och containrar). Misslyckade uppgifter blir händelser.

## Hyper-V

På Windows läser agenten `Get-VM` när Hyper-V-tjänsten finns; ingen inställning behövs.

- Kontrollen `hyperv.vm` per VM: kritiskt tillstånd (lagring onåbar), pausad, stoppad medan dess automatiska start är ”alltid”, gästens heartbeat förlorad.
- Kontrollen `hyperv.vm.replication`: replikeringens hälsa.
- Mätvärden: CPU, tilldelat och begärt minne, vCPU:er, drifttid, antal kontrollpunkter och åldern på den äldsta (en bortglömd AVHDX-fil växer i det oändliga).

## KVM och libvirt

På värden `virsh` skrivskyddat (`qemu:///system` som standard, ställs in med `uri`).

- Domäner: tillstånd och orsak, CPU, vCPU:er, minne, diskar, nätverk (`libvirt.domain.*`).
- Kontroller: havererad domän, pausad på grund av ett I/O-fel (full pool, det klassiska fallet), stoppad medan autostart är på; lagringspool inaktiv eller otillgänglig.
- Pooler: användning och ledigt utrymme (`libvirt.pool.*`).

## VirtualBox

Värdens agent samlar in de deklarerade och körande VM:arna och rapporterar en VM med autostart som är stoppad (`virtualbox.vm.running`). Inställningen `user` följer ett enda konto.

Med `vm_metrics: true` (Linux) mäts varje körande VM utifrån, utan att något installeras inuti: CPU (VM-processens CPU-tid i förhållande till dess vCPU:er), inkommande och utgående nätverk, läsningar och skrivningar på disk i byte och operationer (VirtualBox publika räknare, skrivskyddat), tillstånd (`virtualbox.vm.*`, taggen `vm`). VBoxManage körs i en tillfällig systemd-enhet, under kontot som äger VM:arna.

Hostingleverantörer: `resources: ["s33d-vm-*"]` publicerar de VM:ar vars namn matchar som egna resurser (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; kontrollen `vm.state`: pausad, fastnad, abrupt stopp, avstängning från gästen). Varje VM hamnar då i HYPHA-miljön hos kunden som hyr den, under det namn kunden gav den, utan något om hypervisorn: så visar S33D Hosting sina VPS för sina kunder.

## Övervakarmallar

Familjen **Virtualisering** i katalogen: vSphere-koppling fungerar inte, ESXi-värd felaktig, datalager otillgängligt eller nästan fullt, vSphere-VM felaktig, gammal ögonblicksbild; Proxmox onåbar, kvorum förlorat, nod offline, lagring otillgänglig eller nästan full, HA-gäst utanför sitt tillstånd, säkerhetskopiering misslyckas; Hyper-V-VM felaktig, gammal kontrollpunkt, försämrad replikering; KVM-VM felaktig, pool inaktiv eller nästan full.
