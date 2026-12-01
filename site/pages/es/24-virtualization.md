---
id: virtualization
path: /es/docs/virtualization/
title: "Hipervisores: vSphere, Proxmox VE, Hyper-V, KVM y VirtualBox"
nav: Virtualización
section: Integraciones
order: 24
updated: 2026-11-19
description: "Monitoriza con HYPHA, en solo lectura, ESXi y vCenter, Proxmox VE, Hyper-V, KVM con libvirt y VirtualBox: hosts, VM, datastores, copias de seguridad, instantáneas."
lead: El estado de los hipervisores y de sus VM, en solo lectura, junto a los agentes instalados dentro de las VM.
---
## VMware vSphere (ESXi y vCenter)

No se instala ningún agente en un host ESXi: un agente de tu flota consulta la API de vSphere con una cuenta que tenga el rol **ReadOnly**.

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

Lo que recopila HYPHA:

- hosts ESXi: estado, alarmas, modo de mantenimiento, CPU, memoria, VM en ejecución, tiempo de actividad (`vsphere.host.*`);
- datastores: accesibilidad y uso (`vsphere.datastore.*`);
- VM: energía, estado, latido del invitado, CPU, memoria, antigüedad de la instantánea más antigua (`vsphere.vm.*`);
- eventos de vSphere.

Los hosts ESXi y las VM se convierten en recursos de **Infraestructura**. Una VM que además ejecuta un agente de HYPHA se asocia a su host por número de serie («VMware-…»): una sola línea, y su página muestra lo que vSphere dice de ella.

## Proxmox VE

Dos formas de leer el clúster:

- **En un nodo de Proxmox**: el agente usa `pvesh` como root, sin cuenta, en una unidad systemd separada y acotada. Solo el primer nodo en línea lee el clúster: los demás agentes permanecen en silencio, sin duplicados.
- **De forma remota**: la API con un token que tenga el rol **PVEAuditor**.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Comprobaciones: quórum del clúster, nodo fuera de línea, almacenamiento no disponible, invitado de HA fuera del estado solicitado, última copia de seguridad (vzdump) de cada nodo fallida, que se borra en cuanto la siguiente tiene éxito. Métricas de nodos, almacenamientos e invitados (VM y contenedores). Las tareas fallidas se convierten en eventos.

## Hyper-V

En Windows, el agente lee `Get-VM` cuando el servicio Hyper-V está presente; no hace falta ningún ajuste.

- Comprobación `hyperv.vm` por VM: estado crítico (almacenamiento inaccesible), en pausa, detenida mientras su inicio automático es «siempre», latido del invitado perdido.
- Comprobación `hyperv.vm.replication`: estado de salud de la replicación.
- Métricas: CPU, memoria asignada y demandada, vCPU, tiempo de actividad, número de puntos de control y antigüedad del más antiguo (un archivo AVHDX olvidado crece sin límite).

## KVM y libvirt

En el host, `virsh` en solo lectura (`qemu:///system` por defecto, definido con `uri`).

- Dominios: estado y motivo, CPU, vCPU, memoria, discos, red (`libvirt.domain.*`).
- Comprobaciones: dominio bloqueado, en pausa por un error de E/S (pool lleno, el caso clásico), detenido con el autoarranque activado; pool de almacenamiento inactivo o inaccesible.
- Pools: uso y espacio disponible (`libvirt.pool.*`).

## VirtualBox

El agente del host recopila las VM declaradas y en ejecución, y notifica una VM con autoarranque que está detenida (`virtualbox.vm.running`). El ajuste `user` sigue una única cuenta.

Con `vm_metrics: true` (Linux), cada VM en marcha se mide desde fuera, sin instalar nada dentro: procesador (tiempo de CPU del proceso de la VM respecto a sus vCPU), red entrante y saliente, lecturas y escrituras de disco en bytes y en operaciones (contadores públicos de VirtualBox, solo lectura), estado (`virtualbox.vm.*`, etiqueta `vm`). VBoxManage se ejecuta en una unidad systemd transitoria, con la cuenta propietaria de las VM.

Proveedores de alojamiento: `resources: ["s33d-vm-*"]` publica las VM cuyo nombre coincide como recursos propios (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; control `vm.state`: pausa, bloqueo, parada brusca, apagado desde el sistema). Cada VM pasa después al espacio HYPHA del cliente que la alquila, con el nombre que este le dio y sin nada del hipervisor: así muestra S33D Hosting sus VPS a sus clientes.

## Plantillas de monitores

La familia **Virtualización** del catálogo: conector de vSphere con fallos, host ESXi defectuoso, datastore inaccesible o casi lleno, VM de vSphere defectuosa, instantánea antigua; Proxmox inaccesible, quórum perdido, nodo fuera de línea, almacenamiento no disponible o casi lleno, invitado de HA fuera de su estado, copia de seguridad fallida; VM de Hyper-V defectuosa, punto de control antiguo, replicación degradada; VM de KVM defectuosa, pool inactivo o casi lleno.
