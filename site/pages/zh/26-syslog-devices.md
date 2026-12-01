---
id: syslog-devices
path: /zh/docs/syslog-devices/
title: 网络与安全设备（syslog）
nav: 设备（syslog）
section: 集成
order: 26
updated: 2026-11-20
description: 将防火墙或路由器（Fortinet、Stormshield、pfSense、OPNsense、Palo Alto、Cisco ASA、SonicWall、WatchGuard、Check Point、MikroTik、Ubiquiti）的 syslog 发送到 HYPHA Agent，并查看拒绝、威胁、管理员登录和 VPN 事件。
lead: 设备把日志发送给你网络中的某个 Agent；服务器使用厂商的模型拆分日志，并派生出所有设备共用的属性。
---
## 工作原理

1. 设备把它的 syslog（UDP 或 TCP）发送给其所在网络中的 HYPHA Agent。
2. Agent 接收日志，解码 syslog 头部，并根据其 `parsers` 规则记录应使用哪个解析模型（属性 `syslog.parser`）。
3. 服务器使用该模型拆分消息：防火墙动作、地址和端口、协议、规则、用户、接口、设备自身的严重程度、事件类型。

> **在样本上测试，而非在设备上。** 每个模型都用取自厂商公开文档的日志行（厂商没有公开时，则取自公开的集成指南或文档中记载的格式）进行了检验，这些日志行通过 UDP 和 TCP 发送到测试 Agent。这些设备实际上都没有接入。模型无法识别的行会在消息中保留其完整文本，不添加任何属性。

## 在 Agent 中开启接收

Syslog 接收默认关闭。请在将要接收日志的 Agent 上添加一个 `conf.d/40-syslog.yaml` 文件：

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- 大于 1024 的端口（此处为 5514）不需要为 Agent 授予额外权限；80 端口会被拒绝。
- Agent 绝不会修改防火墙：请在主机上仅对发送日志的设备开放该端口。
- `match` 可以是地址、CIDR 网络，或针对 syslog 头部主机名（否则为地址）的匹配模式（`*`、`?`）。第一个匹配的规则生效。
- `rate_limit`（默认 2 000 行/秒）和 `max_connections`（64）限制接收量；被丢弃的行计入 `syslog.dropped`。
- 用 `sudo hypha-agent check-config` 检查，然后重启 Agent。

## 模型

| 设备 | `parser` | 接收的格式 | 测试所用的样本 |
|---|---|---|---|
| Fortinet FortiGate（FortiOS） | `fortinet` | key=value（`date=… logid=…`） | 厂商：“Sample logs by log type”（FortiOS 7.0）和 Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value（`id=firewall …`） | 厂商（告警）、FortiSIEM（过滤） |
| pfSense | `pfsense` | `filterlog` CSV | 厂商（“Viewing the Firewall Log”）；Netgate 语法 |
| OPNsense | `opnsense` | `filterlog` CSV（相同格式） | 基于 Netgate 语法构建 |
| Palo Alto Networks（PAN-OS） | `paloalto` | CSV TRAFFIC、THREAT、SYSTEM、CONFIG、GLOBALPROTECT | 基于 PAN-OS 10.2 的字段顺序构建 |
| Cisco ASA 和 FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | 厂商（Cisco Security Center）；消息指南模板 |
| SonicWall（SonicOS） | `sonicwall` | key=value（`id=firewall … m=… msg=…`） | FortiSIEM、IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` 后接 `Allow` 或 `Deny …` | 厂商（Fireware 12.12 日志目录）；Graylog |
| Check Point | `checkpoint` | Log Exporter：syslog `[key:"value"; …]`、CEF、LEEF | 基于 Log Exporter 指南的格式构建 |
| MikroTik RouterOS | `mikrotik` | `topics message`（`firewall,info input: …`） | 厂商（RouterOS “Log” 页面） |
| Ubiquiti UniFi 和 EdgeOS | `ubiquiti` | 内核日志（`[RULE] IN=… SRC=…`）、UniFi Network CEF | Graylog（厂商网站拒绝自动读取） |

`kv` 模型（第一批）仍可用于任何其他写入 `key=value` 键值对的设备：每个键都成为一个属性，不做规范化。

## 生成的属性

对每个模型都相同，只要设备提供了相应信息：

| 属性 | 值 |
|---|---|
| `evt.category` | `traffic`、`threat`、`vpn`、`admin`、`system` |
| `evt.name` | 厂商的事件名称（子类型、消息编号、`admin_login` 等） |
| `evt.outcome` | `success`、`failure`（登录、VPN） |
| `fw.action` | `allow`、`deny` |
| `fw.rule` | 规则、策略或访问列表的名称或编号 |
| `network.source.ip`、`network.source.port` | 流的源 |
| `network.destination.ip`、`network.destination.port` | 流的目的 |
| `network.protocol`、`network.interface.in`、`network.interface.out` | 协议和接口 |
| `usr.name` | 用户或管理员 |
| `threat.name`、`threat.type` | 特征码、病毒、威胁类型 |
| `vpn.tunnel`、`vpn.peer`、`vpn.status` | 隧道、远端对等体、`up` 或 `down` |
| `device.vendor`、`device.product`、`device.name`、`device.severity` | 设备及其上报的严重程度 |

厂商的原始字段保留在其前缀之下（`fortinet.*`、`stormshield.*`、`filterlog.*`、`paloalto.*`、`cisco.asa.*`、`sonicwall.*`、`watchguard.*`、`checkpoint.*`、`mikrotik.*`、`ubiquiti.*`）。`network.client.ip` 仍然是发送设备的地址。

日志行的状态只会被提高，不会被降低：威胁 → `warning`（设备将其评为高或严重时为 `error`）；管理员登录失败、VPN 失败、隧道断开 → `warning`。

检索示例：`source:syslog @fw.action:deny`、`@evt.category:threat`、`@evt.category:admin @evt.outcome:failure`、`@syslog.parser:cisco-asa @vpn.status:down`。

## 在设备上配置发送

请将 `192.0.2.50` 替换为 Agent 的地址，将 `5514` 替换为其端口。菜单会随版本变化：请查阅你所用版本的文档。

- **Fortinet**：`config log syslogd setting`，`set status enable`，`set server "192.0.2.50"`，`set port 5514`，`set mode udp`（TCP 则用 `reliable`），`set format default`；然后在需要的策略上启用日志记录。
- **Stormshield**：*Logs - Syslog - IPFIX* 模块，*Syslog* 标签页：创建一个指向 Agent 的配置文件（UDP 或 TCP、端口、RFC 5424 格式），勾选日志类别（过滤、告警、VPN、管理）。
- **pfSense**：*Status > System Logs > Settings*，*Enable Remote Logging*，服务器 `192.0.2.50:5514`，内容选择 *Firewall Events* 和 *System Events*。pfSense 仅通过 UDP 发送。
- **OPNsense**：*System > Settings > Logging*，远程目的地标签页：UDP 或 TCP 传输、应用 `filter`（filterlog）和 `audit`、端口。
- **Palo Alto**：*Device > Server Profiles > Syslog*（服务器、UDP 或 TCP、端口、BSD 或 IETF 格式），然后在规则上设置 *Log Forwarding* 配置文件（流量、威胁），并在 *Device > Log Settings* 中设置（系统、配置、GlobalProtect）。默认的 CSV 格式正是该模型所期望的。
- **Cisco ASA**：`logging enable`，`logging timestamp`，`logging trap informational`，`logging host inside 192.0.2.50 udp/5514`（或 `tcp/5514`；使用 TCP 时请加上 `logging permit-hostdown`，否则 syslog 服务器停止响应时 ASA 会阻断流量）。
- **SonicWall**：*Device > Log > Syslog*，添加服务器（地址、端口），*Default* 格式。
- **WatchGuard**：*System > Logging*，*Syslog Server* 标签页：地址、端口、*Syslog* 格式。
- **Check Point**：在日志服务器上执行 `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`，然后执行 `cp_log_export restart name hypha`。
- **MikroTik**：`/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`，然后 `/system logging add topics=firewall action=hypha`、`/system logging add topics=account action=hypha`、`/system logging add topics=critical action=hypha`。RouterOS 不会说明日志规则执行了什么动作：请在丢弃规则上设置 `log=yes log-prefix="drop"`，以便 `fw.action` 为 `deny`。
- **Ubiquiti**：UniFi Network 9 及更高版本，*Settings > Control Plane > Integrations > Activity Logging*，SIEM 服务器（CEF）；在需要的防火墙规则上启用日志记录。EdgeOS：`set system syslog host 192.0.2.50:5514 facility all level info`，并在规则上执行 `log enable`。

## 现成的监控器和仪表板

[监控器目录](/zh/docs/monitors/)中的*网络与安全设备*系列，每个都按发送设备分组，并可选择限定为某一个模型（`parser` 变量）：

- **防火墙拒绝量激增**（`fw.action:deny`，5 分钟）；
- **设备检测到的威胁**（`evt.category:threat`）；
- **设备上的管理员登录失败**（10 分钟）；
- **VPN 隧道断开**（`vpn.status:down`）和**VPN 反复失败**（15 分钟）。

接收本身也有专门的模板：*Syslog 接收失败*、*Syslog 设备沉默*、*Syslog 行被丢弃*。

仪表板目录为每个模型提供一个仪表板（*Fortinet FortiGate (syslog)*、*Cisco ASA et FTD (syslog)* 等）：每个设备接收的行数、被丢弃的行数，然后是被拒绝的流量、威胁、管理、VPN 和错误，可按 Agent 和设备过滤。

## 测试了什么

在一台测试机器上，Agent 在非特权端口上先后通过 UDP 和 TCP 接收了这十一个模型的每一条样本行，每个模型都从各自的地址发送；解析出的属性在 HYPHA 中被读回核对。样本行及其来源位于 `server/tests/test_equipements.py`。未测试的内容：真实设备的行为（特定版本的格式、缺失的字段、数据量），以及厂商没有以样本形式公布的管理和 VPN 消息（Stormshield、SonicWall、Check Point、UniFi）。如果你的设备的日志未被识别，该行会保留其全部文本：请把匿名化后的样本发给我们。
