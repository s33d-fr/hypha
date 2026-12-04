---
id: virtualization
path: /ro/docs/virtualization/
title: Hipervizoare: vSphere, Proxmox VE, Hyper-V, KVM și VirtualBox
nav: Virtualizare
section: Integrări
order: 24
updated: 2026-11-19
description: Monitorizează ESXi și vCenter, Proxmox VE, Hyper-V, KVM cu libvirt și VirtualBox cu HYPHA, doar în citire: gazde, mașini virtuale, datastore-uri, copii de siguranță, instantanee.
lead: Starea hipervizoarelor și a mașinilor lor virtuale, doar în citire, alături de agenții instalați în interiorul mașinilor virtuale.
---
## VMware vSphere (ESXi și vCenter)

Niciun agent nu se instalează pe o gazdă ESXi: un agent al flotei tale interoghează API-ul vSphere cu un cont care deține rolul **ReadOnly**.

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

Ce colectează HYPHA:

- gazde ESXi: stare, alarme, mod de mentenanță, CPU, memorie, mașini virtuale în execuție, timp de funcționare (`vsphere.host.*`);
- datastore-uri: accesibilitate și utilizare (`vsphere.datastore.*`);
- mașini virtuale: alimentare, stare, heartbeat al oaspetelui, CPU, memorie, vechimea celui mai vechi instantaneu (`vsphere.vm.*`);
- evenimente vSphere.

Gazdele ESXi și mașinile virtuale devin resurse în **Infrastructură**. O mașină virtuală care rulează și un agent HYPHA este potrivită cu gazda ei după numărul de serie („VMware-…”): o singură linie, iar pagina ei arată ce spune vSphere despre ea.

## Proxmox VE

Două moduri de a citi clusterul:

- **Pe un nod Proxmox**: agentul folosește `pvesh` ca root, fără cont, într-o unitate systemd separată și limitată. Doar primul nod online citește clusterul: ceilalți agenți tac, fără duplicate.
- **La distanță**: API-ul, cu un token care deține rolul **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Verificări: cvorumul clusterului, nod offline, stocare indisponibilă, oaspete HA în afara stării cerute, ultima copie de siguranță (vzdump) a fiecărui nod eșuată, ștearsă imediat ce următoarea reușește. Metrici pentru noduri, stocări și oaspeți (mașini virtuale și containere). Sarcinile eșuate devin evenimente.

## Hyper-V

Pe Windows, agentul citește `Get-VM` când serviciul Hyper-V este prezent; nu e nevoie de nicio setare.

- Verificarea `hyperv.vm` pe mașină virtuală: stare critică (stocare inaccesibilă), în pauză, oprită cât timp pornirea ei automată este „always”, heartbeat al oaspetelui pierdut.
- Verificarea `hyperv.vm.replication`: sănătatea replicării.
- Metrici: CPU, memorie alocată și solicitată, vCPU-uri, timp de funcționare, numărul de checkpoint-uri și vechimea celui mai vechi (un fișier AVHDX uitat crește la nesfârșit).

## KVM și libvirt

Pe gazdă, `virsh` doar în citire (implicit `qemu:///system`, setat prin `uri`).

- Domenii: stare și motiv, CPU, vCPU-uri, memorie, discuri, rețea (`libvirt.domain.*`).
- Verificări: domeniu prăbușit, în pauză din cauza unei erori de I/O (pool plin, cazul clasic), oprit cât timp autostart este activ; pool de stocare inactiv sau inaccesibil.
- Pool-uri: utilizare și spațiu disponibil (`libvirt.pool.*`).

## VirtualBox

Agentul gazdei colectează mașinile virtuale declarate și pe cele în execuție și raportează o mașină virtuală cu pornire automată care este oprită (`virtualbox.vm.running`). Setarea `user` urmărește un singur cont.

Cu `vm_metrics: true` (Linux), fiecare mașină virtuală în execuție este măsurată din exterior, fără nimic instalat în interior: CPU (timpul CPU al procesului mașinii virtuale raportat la vCPU-urile ei), rețea de intrare și de ieșire, citiri și scrieri pe disc în octeți și operații (contoarele publice VirtualBox, doar în citire), stare (`virtualbox.vm.*`, eticheta `vm`). VBoxManage rulează într-o unitate systemd tranzitorie, sub contul care deține mașinile virtuale.

Furnizori de găzduire: `resources: ["s33d-vm-*"]` publică mașinile virtuale al căror nume se potrivește drept resurse proprii (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; verificarea `vm.state`: în pauză, blocată, oprire bruscă, oprire din oaspete). Fiecare mașină virtuală ajunge atunci în spațiul HYPHA al clientului care o închiriază, sub numele dat de client, fără nimic despre hipervizor: așa își arată S33D Hosting VPS-urile clienților.

## Șabloane de monitoare

Familia **Virtualizare** din catalog: conector vSphere defect, gazdă ESXi defectă, datastore inaccesibil sau aproape plin, mașină virtuală vSphere defectă, instantaneu vechi; Proxmox inaccesibil, cvorum pierdut, nod offline, stocare indisponibilă sau aproape plină, oaspete HA în afara stării, copie de siguranță eșuată; mașină virtuală Hyper-V defectă, checkpoint vechi, replicare degradată; mașină virtuală KVM defectă, pool inactiv sau aproape plin.
