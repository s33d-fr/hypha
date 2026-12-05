---
id: boxes-defense
path: /zh/docs/boxes-and-defense/
title: "运营商路由器与主机防御：Freebox、Livebox、开放端口、认证失败、Web 探测"
nav: 路由器与防御
section: 集成
order: 29
updated: 2026-12-04
description: HYPHA 以只读方式读取 Freebox 或 Livebox（线路、吞吐量、设备，以及路由器向互联网开放的一切），并监视主机 - 监听端口、认证失败的突发、Web 探测、Suricata 告警。
lead: 了解您的路由器向互联网开放了什么、您的服务器在监听什么，在发生变化时收到提醒，看到成批的登录失败和 Web 探测。只做检测，不拦截任何东西。
---
## 概览

| 部分 | 代理读取什么 | 发送给 HYPHA 的内容 |
|---|---|---|
| 路由器 | 路由器的本地接口，经 HTTPS | 线路、吞吐量、温度、设备数量、路由器开放内容的列表 |
| 监听端口 | 主机的套接字 | 在网络地址上监听的端口及其进程 |
| 认证 | 已采集的日志 | 失败次数、超过阈值的地址、突发失败后紧接着登录成功的账户 |
| Web 探测 | 访问日志，在本地读取 | 探测次数、超过阈值的地址、三个请求示例 |

从 0.17.0 起，每个代理默认启用防御。路由器需在配置中声明。

## 运营商路由器

HYPHA 读取 **Freebox**（Freebox OS：Delta、Ultra、Pop、Revolution，以及本地接口开放时的 Pro）和 **Livebox**（已在 Livebox 7 上验证）。暂不支持 Bouygues Telecom 和 SFR 的路由器。代理运行在路由器所在网络中的一台机器上，并不安装在路由器里。

读取经由 HTTPS。路由器的证书并非由任何公共机构签发：首次连接时，代理会记住签发该证书的机构的密钥（或证书本身的密钥）及证书名称，此后拒绝任何其他证书。一条“已记住路由器证书”事件会说明这一点。

离开您网络的内容：线路状态、吞吐量、温度、已连接和活动设备的**数量**，以及路由器向互联网开放内容的列表，每项开放附带端口、目标本地地址和规则描述。绝不会发送路由器的公网地址，也不会发送已连接设备的列表：设备的名称、地址和 MAC 地址都留在您这里。为了识别已见过的设备，代理在主机上保存每个 MAC 地址的加盐哈希（状态目录中的 `appareils-<box>.json` 文件，设备 180 天未再出现即删除）：MAC 地址的哈希并不匿名，它从不离开主机。只发送从未见过的设备数量（`box.devices.new`）。

**Freebox。** 请求一个只读令牌，然后在路由器上确认（显示屏的右方向键，或 Freebox 的屏幕）：

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

在 Freebox OS（设置 › 访问管理 › 应用）中，请保持“修改 Freebox 设置”权限关闭：只读就足够了。

**Livebox。** 使用接口的 `admin` 账户，密码放在权限为 600 的文件中。密码被拒绝后，代理会等待 15 分钟再重试：Livebox 在多次失败后会锁定其接口。

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

代理视为向互联网开放的内容：每条生效的端口转发、每个 UPnP 映射、UPnP 本身（此时网络中的任何设备都能开放端口）、暴露主机（DMZ）、对路由器界面的远程访问、可从互联网访问的路由器服务（Freebox：远程访问、FTP、VPN、BitTorrent）、Livebox 的 IPv6 开放规则，以及被关闭的 IPv6 防火墙。

| 指标或检查 | 含义 |
|---|---|
| `box.can_connect` | 路由器已读取（严重：路由器不可达、密码或令牌被拒、证书已变更） |
| `box.wan`, `box.wan.up` | 互联网线路正常 |
| `box.wan.rate_in`, `box.wan.rate_out` | 吞吐量，单位为字节每秒（Freebox） |
| `box.temperature`, `box.fan.speed` | 路由器传感器（Freebox） |
| `box.devices.total`, `box.devices.active` | 设备数量，每 5 分钟读取一次 |
| `box.devices.new` | 代理从未见过的设备，自首次出现起计数一小时；首次读取只记录列表、不计数，路由器遗忘后又重新识别的设备不计入（代理 0.17.3） |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | 路由器开放的内容，以及不在已接受基准内的内容 |

## 主机防御

只做检测：代理不拦截任何东西，也不修改任何防火墙。

**监听端口。** 主机网络地址上处于监听状态的 TCP 端口和开放的 UDP 端口，以及对应进程。环回地址（127.0.0.1、::1）不计入。临时端口范围内的 UDP 端口属于客户端（DNS 解析、NTP），予以忽略。临时端口范围内的 TCP 端口每次启动都会变化（RPC、NFS、Windows 服务），按其进程名跟踪。“在网络上监听”并不等于“可从互联网访问”：主机防火墙或路由器可能会将其关闭。DHCP（68）和 DHCPv6（546）客户端端口同样被忽略。临时端口范围取自系统：Linux 上为 `ip_local_port_range`，Windows 上为 TCP 和 UDP 设置，其起点可能远低于 49152；在这样的主机上，已在监听的进程新开的端口不计入，只有新的监听进程才计入。在 Windows 上，NFS 客户端以 System 身份打开的两个保留 UDP 端口（512 至 1023）每次启动都会变化：它们作为 System 的可变端口跟踪。由代理 0.17.0 至 0.17.2 建立的基准，会在代理 0.17.3 首次读取时转为这些规则，不发出任何通告。

**认证失败。** 从代理已在采集的日志中读取：SSH、Postfix 的认证 SMTP、Dovecot 的 IMAP 和 POP，以及 Windows 上 Security 通道的登录事件（4625 失败，4624 成功）。代理默认在主机上读取这两个事件：这些日志行一条也不会发送。若也想在 HYPHA 中查看，请自行列出该通道（见下方示例）。Exchange 记录的无来源地址的失败（认证的 SMTP、IMAP 和 POP）计入全局阈值。当某个地址在时间窗口内超过阈值，或所有地址合计超过全局阈值（分布式攻击）时发出警告。当某个刚刚失败过的地址登录成功时为严重。在 macOS 上，代理不统计认证失败：它不读取统一日志。

**Web 探测。** 代理在本地读取 nginx 和 Apache 的访问日志（common、combined 和 vhost_combined 格式）：不发送任何一行。若请求指向敏感文件（`.env`、`.git`、配置备份）或系统文件（`etc/passwd`）——依据 OWASP Core Rule Set 的公开列表——或向上越过目录树（`../`，无论是否编码），即视为探测。启动时，从每个日志的末尾开始读取。`max_read_mb` 限制每一轮读取的数据量。

**Suricata。** 若主机上运行 Suricata，每条高严重度告警都会成为一条 HYPHA 事件，按签名、发起流的主机和目标分组，每小时最多一次。记录的是发起该流的主机，而不是触发告警的数据包的发送方：应答您请求的服务器绝不会被标为来源。

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## 暴露基准

首次读取时，代理建立一个基准：所有已开放的内容都被接受，并由一条事件给出完整列表，确保任何已开放的内容都不会被忽略。此后，基准之外的任何开放项都会使检查（`box.exposure` 或 `defense.listeners`）进入警告状态。该项一旦关闭，或您在代理所在主机上接受它，告警即解除：

```bash
sudo hypha-agent exposition                     # 当前开放的内容；“+” = 不在基准内
sudo hypha-agent exposition accepter listeners  # 接受主机的端口
sudo hypha-agent exposition accepter box-freebox
```

## 现成的监控器和仪表板

监控器模板：“路由器不可达或读取被拒”“路由器互联网线路中断”“路由器向互联网开放了新内容”“路由器过热”“路由器上出现新设备”“网络上出现新的监听端口”“认证失败突发”“Web 探测突发”。现成仪表板：“运营商路由器”和“主机防御”。另见[安全](/zh/docs/security/)。

## 局限

已在真实路由器上读取：Freebox Delta（Freebox OS 4.13）和 Livebox 7。尚未在真实路由器上测试：UPnP 映射（我们的路由器关闭了 UPnP）、Freebox Pop、Ultra 和 Pro，以及需要在路由器上按键确认的 `freebox-autoriser` 命令（已在模拟路由器上测试）。防御负责报告，并不保证没有任何攻击能够通过。
