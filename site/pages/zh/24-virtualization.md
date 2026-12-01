---
id: virtualization
path: /zh/docs/virtualization/
title: 虚拟化平台：vSphere、Proxmox VE、Hyper-V、KVM 和 VirtualBox
nav: 虚拟化
section: 集成
order: 24
updated: 2026-11-19
description: 用 HYPHA 以只读方式监控 ESXi 和 vCenter、Proxmox VE、Hyper-V、使用 libvirt 的 KVM 以及 VirtualBox：主机、虚拟机、数据存储、备份、快照。
lead: 以只读方式读取虚拟化平台及其虚拟机的状态，与安装在虚拟机内部的 Agent 并列。
---
## VMware vSphere（ESXi 和 vCenter）

ESXi 主机上不安装任何 Agent：由你机群中的某个 Agent 使用拥有 **ReadOnly** 角色的账号查询 vSphere API。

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

HYPHA 采集的内容：

- ESXi 主机：状态、告警、维护模式、CPU、内存、运行中的虚拟机、运行时间（`vsphere.host.*`）；
- 数据存储：可访问性和使用率（`vsphere.datastore.*`）；
- 虚拟机：电源、状态、客户机心跳、CPU、内存、最旧快照的存在时间（`vsphere.vm.*`）；
- vSphere 事件。

ESXi 主机和虚拟机会成为**基础设施**中的资源。同时运行 HYPHA Agent 的虚拟机会通过序列号（“VMware-…”）与其主机匹配：只显示一行，其页面会显示 vSphere 对它的描述。

## Proxmox VE

读取集群有两种方式：

- **在 Proxmox 节点上**：Agent 以 root 身份使用 `pvesh`，无需账号，运行在单独的、有资源限制的 systemd 单元中。只有第一个在线节点读取集群：其他 Agent 保持静默，不会产生重复数据。
- **远程**：使用持有 **PVEAuditor** 角色的令牌访问 API。

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

检查：集群仲裁、节点离线、存储不可用、HA 客户机偏离其请求的状态、各节点最近一次备份（vzdump）失败（下一次成功后即清除）。节点、存储和客户机（虚拟机和容器）的指标。失败的任务会成为事件。

## Hyper-V

在 Windows 上，当 Hyper-V 服务存在时，Agent 会读取 `Get-VM`；无需任何设置。

- 每台虚拟机一个 `hyperv.vm` 检查：严重状态（存储不可达）、已暂停、自动启动设置为“始终”却已停止、客户机心跳丢失。
- `hyperv.vm.replication` 检查：复制健康状况。
- 指标：CPU、已分配和所需内存、vCPU、运行时间、检查点数量和最旧检查点的存在时间（被遗忘的 AVHDX 文件会无限增长）。

## KVM 和 libvirt

在主机上以只读方式使用 `virsh`（默认为 `qemu:///system`，由 `uri` 设定）。

- 域：状态及原因、CPU、vCPU、内存、磁盘、网络（`libvirt.domain.*`）。
- 检查：域崩溃、因 I/O 错误而暂停（存储池已满，这是典型情况）、已开启自动启动却已停止；存储池未激活或不可访问。
- 存储池：使用率和可用空间（`libvirt.pool.*`）。

## VirtualBox

主机的 Agent 采集已声明和正在运行的虚拟机，并报告已停止的自动启动虚拟机（`virtualbox.vm.running`）。`user` 设置只跟踪单个账号。

设置 `vm_metrics: true`（Linux）后，每台运行中的虚拟机都从外部测量，无需在其中安装任何软件：处理器（虚拟机进程的 CPU 时间相对其 vCPU 数）、入站与出站网络、以字节和操作数计的磁盘读写（VirtualBox 公开计数器，只读）、状态（`virtualbox.vm.*`，标签 `vm`）。VBoxManage 在临时 systemd 单元中以虚拟机所属账号运行。

托管服务商：`resources: ["s33d-vm-*"]` 会把名称匹配的虚拟机发布为独立资源（`vm.cpu.usage`、`vm.net.rx`、`vm.net.tx`、`vm.disk.read`、`vm.disk.write`、`vm.disk.read_ops`、`vm.disk.write_ops`；检查 `vm.state`：暂停、卡住、意外停止、从系统内关机）。随后每台虚拟机进入租用它的客户的 HYPHA 空间，使用客户起的名称，不暴露任何虚拟化主机信息：S33D Hosting 就是这样向客户展示其 VPS 的。

## 监控器模板

目录中的**虚拟化**系列：vSphere 连接器故障、ESXi 主机故障、数据存储不可访问或即将占满、vSphere 虚拟机故障、旧快照；Proxmox 不可达、仲裁丢失、节点离线、存储不可用或即将占满、HA 客户机偏离状态、备份失败；Hyper-V 虚拟机故障、旧检查点、复制降级；KVM 虚拟机故障、存储池未激活或即将占满。
