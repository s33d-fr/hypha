---
id: snmp
path: /zh/docs/snmp/
title: 通过 SNMP 监控网络设备
nav: SNMP
section: 集成
order: 22
updated: 2026-11-19
description: 通过 HYPHA Agent 使用 SNMP v1、v2c 和 v3 监控交换机、路由器、NAS、打印机和 UPS，设备上无需安装任何东西。
lead: 一个 Agent 查询其所在网络中的设备，并将它们作为完整的主机发布。SNMP 密钥永远不会离开 Agent。
---
## 声明设备

在能够访问该设备的 Agent 的配置中添加，最好使用 `conf.d/20-snmp.yaml` 文件（权限 600）：

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

其他按设备设置的项：`port`（161）、`timeout`（5 秒）、`retries`、`context`、`interfaces_exclude`（匹配模式）、`interface_down`。

建议：

- 优先使用带 `authPriv` 的 SNMPv3，并使用仅限 Agent 地址访问的只读账号；
- 在启用 SNMP 之前，先禁用设备的 `public` 团体字；
- 用 `sudo hypha-agent check-config` 检查，然后重启 Agent。

## 配置文件（Profile）

`profile: auto` 读取 `sysObjectID` 并选择配置文件：

| 配置文件 | 增加的内容 |
|---|---|
| `generic` | MIB-II、IF-MIB、HOST-RESOURCES-MIB：接口、CPU、内存、存储 |
| `mikrotik` | RouterOS 的 CPU、温度、风扇、电源 |
| `synology` | 磁盘、卷和 RAID 状态 |
| ASUSTOR（自动检测） | 温度、风扇、磁盘状态和温度、卷状态和使用率；`snmp.disk.health` 和 `snmp.volume.health` 检查 |
| `printer` | 打印机状态和耗材余量 |
| `ups` | UPS-MIB：电池电量、续航时间、输出负载 |

## 指标与检查

| 指标 | 单位 |
|---|---|
| `snmp.ifBandwidthIn`、`.ifBandwidthOut` | 字节每秒 |
| `snmp.ifBandwidthInUsage`、`.OutUsage` | 接口速率的百分比 |
| `snmp.ifInErrors`、`.ifOutErrors`、`.ifInDiscards`、`.ifOutDiscards` | 数据包每秒 |
| `snmp.ifOperStatus`、`snmp.ifAdminStatus` | 状态 |
| `snmp.cpu.usage`、`snmp.memory.usage`、`snmp.storage.usage` | 百分比 |
| `snmp.temperature`、`snmp.fan.speed`、`snmp.psu.status` | 摄氏度、转速（RPM）、状态 |
| `snmp.ups.battery.charge`、`.runtime`、`.load` | 百分比、秒 |
| `snmp.sysUpTimeInstance`、`snmp.poll.duration` | 秒、毫秒 |

检查：

- `snmp.can_poll`：设备不再响应时为严重；
- `snmp.interface.status`：对于管理状态为开启但实际为关闭的接口为严重。使用 `interface_down: seen`（默认）时，只有曾经见过为开启的接口才计入：空闲的交换机端口保持正常。`always` 则对所有开启的接口应用该规则。

## Trap

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

收到的每个 v1 或 v2c trap 都会成为一个事件（`source:snmp type:snmp_trap`），每分钟最多 60 个。“事件”监控器可以针对它们告警。

## 在界面中

- **基础设施**按类型（服务器或网络设备）过滤。设备页面显示其身份信息，并以表格形式列出其接口：名称、别名、状态、速率、吞吐量、错误，附带小图表。
- **设置 › 设备**列出已发现的设备、查询它们的 Agent 及其最近一次联系。
- 网络地图将设备显示为节点。

目录中的模板（**网络**系列）：网络接口关闭、设备不可达。
