---
id: virtualization
path: /it/docs/virtualization/
title: "Hypervisor: vSphere, Proxmox VE, Hyper-V, KVM e VirtualBox"
nav: Virtualizzazione
section: Integrazioni
order: 24
updated: 2026-11-19
description: "Monitora con HYPHA, in sola lettura, ESXi e vCenter, Proxmox VE, Hyper-V, KVM con libvirt e VirtualBox: host, VM, datastore, backup, snapshot."
lead: Lo stato degli hypervisor e delle loro VM, in sola lettura, accanto agli agenti installati dentro le VM.
---
## VMware vSphere (ESXi e vCenter)

Nessun agente va su un host ESXi: un agente della tua flotta interroga l’API vSphere con un account che ha il ruolo **ReadOnly**.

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

Cosa raccoglie HYPHA:

- host ESXi: stato, allarmi, modalità manutenzione, CPU, memoria, VM in esecuzione, uptime (`vsphere.host.*`);
- datastore: accessibilità e utilizzo (`vsphere.datastore.*`);
- VM: alimentazione, stato, heartbeat del guest, CPU, memoria, età dello snapshot più vecchio (`vsphere.vm.*`);
- eventi vSphere.

Gli host ESXi e le VM diventano risorse in **Infrastruttura**. Una VM su cui gira anche un agente HYPHA viene abbinata al suo host tramite il numero di serie («VMware-…»): una sola riga, e la sua pagina mostra ciò che vSphere dice di essa.

## Proxmox VE

Due modi per leggere il cluster:

- **Su un nodo Proxmox**: l’agente usa `pvesh` come root, senza account, in un’unit systemd separata e limitata. Solo il primo nodo online legge il cluster: gli altri agenti restano in silenzio, senza duplicati.
- **Da remoto**: l’API con un token che ha il ruolo **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Controlli: quorum del cluster, nodo offline, storage non disponibile, guest HA fuori dallo stato richiesto, ultimo backup (vzdump) di ogni nodo in errore, risolto non appena il successivo riesce. Metriche per nodi, storage e guest (VM e container). I task falliti diventano eventi.

## Hyper-V

Su Windows, l’agente legge `Get-VM` quando il servizio Hyper-V è presente; nessuna impostazione necessaria.

- Controllo `hyperv.vm` per VM: stato critico (storage irraggiungibile), in pausa, arrestata mentre il suo avvio automatico è «sempre», heartbeat del guest perso.
- Controllo `hyperv.vm.replication`: salute della replica.
- Metriche: CPU, memoria assegnata e richiesta, vCPU, uptime, numero di checkpoint ed età del più vecchio (un file AVHDX dimenticato cresce all’infinito).

## KVM e libvirt

Sull’host, `virsh` in sola lettura (`qemu:///system` per impostazione predefinita, definito da `uri`).

- Domini: stato e motivo, CPU, vCPU, memoria, dischi, rete (`libvirt.domain.*`).
- Controlli: dominio in crash, in pausa per un errore di I/O (pool pieno, il caso classico), arrestato mentre l’autostart è attivo; storage pool inattivo o inaccessibile.
- Pool: utilizzo e spazio disponibile (`libvirt.pool.*`).

## VirtualBox

L’agente dell’host raccoglie le VM dichiarate e in esecuzione e segnala una VM con avvio automatico che è ferma (`virtualbox.vm.running`). L’impostazione `user` segue un solo account.

Con `vm_metrics: true` (Linux), ogni VM in esecuzione viene misurata dall'esterno, senza installare nulla al suo interno: processore (tempo CPU del processo della VM rapportato alle sue vCPU), rete in entrata e in uscita, letture e scritture su disco in byte e in operazioni (contatori pubblici di VirtualBox, in sola lettura), stato (`virtualbox.vm.*`, etichetta `vm`). VBoxManage gira in un'unità systemd transitoria, con l'account proprietario delle VM.

Fornitori di hosting: `resources: ["s33d-vm-*"]` pubblica le VM il cui nome corrisponde come risorse a sé (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; controllo `vm.state`: pausa, blocco, arresto brusco, spegnimento dal sistema). Ogni VM finisce poi nello spazio HYPHA del cliente che la noleggia, con il nome che le ha dato e senza nulla dell'hypervisor: così S33D Hosting mostra i suoi VPS ai clienti.

## Modelli di monitor

La famiglia **Virtualizzazione** del catalogo: connettore vSphere in errore, host ESXi difettoso, datastore inaccessibile o quasi pieno, VM vSphere difettosa, snapshot vecchio; Proxmox irraggiungibile, quorum perso, nodo offline, storage non disponibile o quasi pieno, guest HA fuori dal suo stato, backup in errore; VM Hyper-V difettosa, checkpoint vecchio, replica degradata; VM KVM difettosa, pool inattivo o quasi pieno.
