---
id: virtualization
path: /pl/docs/virtualization/
title: "Hiperwizory: vSphere, Proxmox VE, Hyper-V, KVM i VirtualBox"
nav: Wirtualizacja
section: Integracje
order: 24
updated: 2026-11-19
description: "Monitoruj z HYPHA ESXi i vCenter, Proxmox VE, Hyper-V, KVM z libvirt i VirtualBox, tylko do odczytu: hosty, maszyny wirtualne, datastore'y, kopie zapasowe, migawki."
lead: Stan hiperwizorów i ich maszyn wirtualnych, tylko do odczytu, obok agentów zainstalowanych wewnątrz maszyn wirtualnych.
---
## VMware vSphere (ESXi i vCenter)

Na hoście ESXi nie instaluje się żadnego agenta: agent z Twojej floty odpytuje API vSphere kontem z rolą **ReadOnly**.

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

Co zbiera HYPHA:

- hosty ESXi: stan, alarmy, tryb konserwacji, CPU, pamięć, działające maszyny wirtualne, czas działania (`vsphere.host.*`);
- datastore'y: dostępność i zajętość (`vsphere.datastore.*`);
- maszyny wirtualne: zasilanie, stan, heartbeat gościa, CPU, pamięć, wiek najstarszej migawki (`vsphere.vm.*`);
- zdarzenia vSphere.

Hosty ESXi i maszyny wirtualne stają się zasobami w **Infrastrukturze**. Maszyna wirtualna, na której działa także agent HYPHA, jest dopasowywana do swojego hosta po numerze seryjnym („VMware-…”): jeden wiersz, a jej strona pokazuje, co mówi o niej vSphere.

## Proxmox VE

Dwa sposoby odczytu klastra:

- **Na węźle Proxmox**: agent używa `pvesh` jako root, bez konta, w osobnej, ograniczonej jednostce systemd. Klaster czyta tylko pierwszy węzeł online: pozostali agenci milczą, bez duplikatów.
- **Zdalnie**: API z tokenem o roli **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontrole: kworum klastra, węzeł offline, magazyn niedostępny, gość HA poza żądanym stanem, ostatnia kopia zapasowa (vzdump) każdego węzła w błędzie, zdejmowana, gdy tylko następna się powiedzie. Metryki dla węzłów, magazynów i gości (maszyn wirtualnych i kontenerów). Nieudane zadania stają się zdarzeniami.

## Hyper-V

W Windows agent czyta `Get-VM`, gdy usługa Hyper-V jest obecna; żadne ustawienie nie jest potrzebne.

- Kontrola `hyperv.vm` dla każdej maszyny wirtualnej: stan krytyczny (magazyn nieosiągalny), wstrzymana, zatrzymana mimo automatycznego startu „zawsze”, utracony heartbeat gościa.
- Kontrola `hyperv.vm.replication`: kondycja replikacji.
- Metryki: CPU, pamięć przydzielona i żądana, vCPU, czas działania, liczba punktów kontrolnych i wiek najstarszego (zapomniany plik AVHDX rośnie bez końca).

## KVM i libvirt

Na hoście `virsh` tylko do odczytu (domyślnie `qemu:///system`, ustawiane przez `uri`).

- Domeny: stan i przyczyna, CPU, vCPU, pamięć, dyski, sieć (`libvirt.domain.*`).
- Kontrole: domena po awarii, wstrzymana z powodu błędu I/O (pełna pula, klasyczny przypadek), zatrzymana mimo włączonego autostartu; pula magazynu nieaktywna lub niedostępna.
- Pule: zajętość i wolne miejsce (`libvirt.pool.*`).

## VirtualBox

Agent hosta zbiera zadeklarowane i działające maszyny wirtualne oraz zgłasza maszynę z autostartem, która jest zatrzymana (`virtualbox.vm.running`). Ustawienie `user` śledzi jedno konto.

Z `vm_metrics: true` (Linux) każda działająca maszyna wirtualna jest mierzona z zewnątrz, bez instalowania w niej czegokolwiek: procesor (czas CPU procesu maszyny w stosunku do jej vCPU), ruch sieciowy przychodzący i wychodzący, odczyty i zapisy dysku w bajtach i operacjach (publiczne liczniki VirtualBox, tylko do odczytu), stan (`virtualbox.vm.*`, etykieta `vm`). VBoxManage działa w tymczasowej jednostce systemd, na koncie właściciela maszyn.

Dostawcy hostingu: `resources: ["s33d-vm-*"]` publikuje maszyny o pasującej nazwie jako osobne zasoby (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; kontrola `vm.state`: pauza, zawieszenie, nagłe zatrzymanie, wyłączenie z poziomu systemu). Każda maszyna trafia następnie do przestrzeni HYPHA klienta, który ją wynajmuje, pod nadaną przez niego nazwą, bez informacji o hiperwizorze: tak S33D Hosting pokazuje klientom ich VPS.

## Szablony monitorów

Rodzina **Wirtualizacja** katalogu: konektor vSphere w błędzie, host ESXi uszkodzony, datastore niedostępny lub prawie pełny, maszyna wirtualna vSphere uszkodzona, stara migawka; Proxmox nieosiągalny, kworum utracone, węzeł offline, magazyn niedostępny lub prawie pełny, gość HA poza swoim stanem, kopia zapasowa w błędzie; maszyna wirtualna Hyper-V uszkodzona, stary punkt kontrolny, replikacja w stanie degradacji; maszyna wirtualna KVM uszkodzona, pula nieaktywna lub prawie pełna.
