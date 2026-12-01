---
id: virtualization
path: /pt/docs/virtualization/
title: "Hipervisores: vSphere, Proxmox VE, Hyper-V, KVM e VirtualBox"
nav: Virtualização
section: Integrações
order: 24
updated: 2026-11-19
description: Monitorizar ESXi e vCenter, Proxmox VE, Hyper-V, KVM com libvirt e VirtualBox com o HYPHA, só de leitura: anfitriões, VM, datastores, cópias de segurança, snapshots.
lead: O estado dos hipervisores e das suas VM, só de leitura, ao lado dos agentes instalados dentro das VM.
---
## VMware vSphere (ESXi e vCenter)

Nenhum agente vai para um anfitrião ESXi: um agente da sua frota consulta a API vSphere com uma conta que tenha a função **ReadOnly**.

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

O que o HYPHA recolhe:

- anfitriões ESXi: estado, alarmes, modo de manutenção, CPU, memória, VM em execução, tempo de atividade (`vsphere.host.*`);
- datastores: acessibilidade e utilização (`vsphere.datastore.*`);
- VM: alimentação, estado, heartbeat do convidado, CPU, memória, idade do snapshot mais antigo (`vsphere.vm.*`);
- eventos vSphere.

Os anfitriões ESXi e as VM tornam-se recursos em **Infraestrutura**. Uma VM que também execute um agente HYPHA é associada ao seu anfitrião pelo número de série («VMware-…»): uma só linha, e a sua página mostra o que o vSphere diz sobre ela.

## Proxmox VE

Duas formas de ler o cluster:

- **Num nó Proxmox**: o agente usa `pvesh` como root, sem conta, numa unidade systemd separada e limitada. Só o primeiro nó em linha lê o cluster: os outros agentes ficam calados, sem duplicados.
- **Remotamente**: a API com um token que tenha a função **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Verificações: quórum do cluster, nó offline, armazenamento indisponível, convidado HA fora do estado pedido, última cópia de segurança (vzdump) de cada nó em falha, limpa assim que a seguinte tem êxito. Métricas dos nós, dos armazenamentos e dos convidados (VM e contentores). As tarefas falhadas tornam-se eventos.

## Hyper-V

No Windows, o agente lê `Get-VM` quando o serviço Hyper-V está presente; nenhuma definição necessária.

- Verificação `hyperv.vm` por VM: estado crítico (armazenamento inacessível), em pausa, parada enquanto o seu arranque automático é «sempre», heartbeat do convidado perdido.
- Verificação `hyperv.vm.replication`: saúde da replicação.
- Métricas: CPU, memória atribuída e pedida, vCPU, tempo de atividade, número de pontos de verificação e idade do mais antigo (um ficheiro AVHDX esquecido cresce sem fim).

## KVM e libvirt

No anfitrião, `virsh` só de leitura (`qemu:///system` por omissão, definido por `uri`).

- Domínios: estado e motivo, CPU, vCPU, memória, discos, rede (`libvirt.domain.*`).
- Verificações: domínio em falha grave, em pausa por erro de E/S (pool cheio, o caso clássico), parado enquanto o arranque automático está ativo; pool de armazenamento inativo ou inacessível.
- Pools: utilização e espaço disponível (`libvirt.pool.*`).

## VirtualBox

O agente do anfitrião recolhe as VM declaradas e em execução, e comunica uma VM de arranque automático que esteja parada (`virtualbox.vm.running`). A definição `user` segue uma única conta.

Com `vm_metrics: true` (Linux), cada VM em funcionamento é medida a partir de fora, sem instalar nada no seu interior: processador (tempo de CPU do processo da VM em relação às suas vCPU), rede de entrada e de saída, leituras e escritas de disco em bytes e em operações (contadores públicos do VirtualBox, apenas leitura), estado (`virtualbox.vm.*`, etiqueta `vm`). O VBoxManage corre numa unidade systemd transitória, com a conta proprietária das VM.

Fornecedores de alojamento: `resources: ["s33d-vm-*"]` publica as VM cujo nome corresponde como recursos próprios (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; controlo `vm.state`: pausa, bloqueio, paragem brusca, encerramento a partir do sistema). Cada VM passa depois para o espaço HYPHA do cliente que a aluga, com o nome que este lhe deu e sem nada do hipervisor: é assim que o S33D Hosting mostra os seus VPS aos clientes.

## Modelos de monitores

A família **Virtualização** do catálogo: conector vSphere em falha, anfitrião ESXi com defeito, datastore inacessível ou quase cheio, VM vSphere com defeito, snapshot antigo; Proxmox inacessível, quórum perdido, nó offline, armazenamento indisponível ou quase cheio, convidado HA fora do seu estado, cópia de segurança em falha; VM Hyper-V com defeito, ponto de verificação antigo, replicação degradada; VM KVM com defeito, pool inativo ou quase cheio.
