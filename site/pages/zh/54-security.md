---
id: security
path: /zh/docs/security/
title: 安全
nav: 安全
section: 管理
order: 54
updated: 2026-12-02
description: HYPHA 的安全措施：不开放端口的 Agent、签名更新、只读连接器、白名单修复操作、哈希存储的密钥、脱敏、审计、托管在法国。
lead: HYPHA 为限制 Agent、密钥或账号所能做的事而采取的措施，以及你的数据去向何处。
---
## Agent

- 主机上默认**不开放任何端口**：Agent 通过 HTTPS 发送数据，并自行向服务器轮询指令。StatsD 和 OTLP 中继只监听回环地址；监听任何其他地址都会触发警告。
- **网络接收器，默认关闭**：启用后，两个接收器会在主机的所有地址上开放端口。SNMP trap（`snmp.traps`）监听 UDP 162 端口。syslog 接收（`syslog`）通过 UDP 和 TCP 监听 514 端口。如需收窄范围，请指定具体的监听地址（`snmp.traps.listen`、`syslog.udp`、`syslog.tcp`），在 `syslog.allowed_sources` 中列出允许的 syslog 发送方，并在防火墙上过滤这些端口。
- **路由器与防御**：代理以只读方式读取路由器，不做任何更改；关于已连接设备，离开网络的只有其数量；路由器的每项开放会连同端口和目标本地地址一起发送。Web 访问日志在本地读取，从不发送。代理为防御默认读取的 Windows 登录事件（4624、4625）留在主机上，除非您列出 Security 通道。为了识别已见过的设备，代理在主机上保存其 MAC 地址的加盐哈希；该哈希并不匿名，从不离开主机。防御只检测，不拦截任何东西。参见[路由器与防御](/zh/docs/boxes-and-defense/)。
- **校验服务器证书**；关闭校验（`tls_skip_verify`）会触发警告。
- **权限**：在 Linux 上，Agent 以 root 身份运行，以便读取所有日志和 `/proc`。systemd 单元对其进行了加固：`/usr`、`/boot` 和 `/etc` 对它只读，`/home` 只读，`/tmp` 私有，禁止提权，仅写入 `/var/lib/hypha`，并设有 CPU 和内存上限。在 Windows 上，它作为 LocalSystem 服务运行。
- **配置**：`hypha.yaml` 权限为 600。机密信息（SNMP、数据库、云）保留在 Agent 的配置中，绝不会发送到服务器；`check-config` 会将它们脱敏显示。

## 签名更新

每个发布的二进制文件都列在 `SHA256SUMS` 中，并使用 **ed25519** 签名。Agent 先用内置的公钥校验签名，再校验二进制文件的校验和，然后运行它以检查其版本和配置，之后才会安装。签名缺失或错误会终止更新。参见[机群与更新](/zh/docs/fleet/)。

通过脚本安装时，会校验所下载二进制文件的 SHA-256 值。

## 只读连接器

每个连接器都只请求云服务商提供的最小读取权限：

| 连接器 | 请求的权限 |
|---|---|
| AWS | `ec2:DescribeInstances`、`ec2:DescribeInstanceStatus`、`ec2:DescribeVolumes`、`cloudwatch:DescribeAlarms`、`sts:GetCallerIdentity` |
| Azure | 订阅上的 Reader 角色 |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | 仅限 `GET` 的“consumer”密钥 |
| Scaleway | `InstancesReadOnly`、`ElasticMetalReadOnly` |
| vSphere | ReadOnly 角色 |
| Proxmox VE | 拥有 PVEAuditor 角色的令牌 |
| Kubernetes | 对节点、Pod、事件、工作负载的 `get`、`list`、`watch`；不含 Secret、日志或 `exec` |
| 数据库 | `pg_monitor`、`PROCESS` 和 `REPLICATION CLIENT`、`clusterMonitor`、RabbitMQ 的 `monitoring` 标签；只读会话 |
| SNMP | 只读的 v3 账号，推荐使用 `authPriv` |

## 白名单修复操作

远程操作默认关闭。启用后，它们只允许执行命名操作，作用于主机配置所允许的服务，并带有拒绝列表（SSH、Agent 自身、systemd）。没有任意命令；脚本通过名称指定，其路径来自主机。操作必须经管理员批准，无人获取时会过期。参见[解释与修复](/zh/docs/explain-and-repair/)。

## 账号、密钥与记录

- 四种角色（只读、成员、管理员、所有者）。
- 40 个随机字符的密钥；HYPHA 只保留其 SHA-256 指纹，并且只显示一次。接入密钥无法访问界面 API。
- 通知渠道的机密信息此后不会再次显示。
- [审计日志](/zh/docs/accounts-and-roles/#audit-log)将每一次写入、其操作者和 IP 地址保留 13 个月。

## 数据

- 托管服务：位于 S33D 位于法国的自有基础设施上。传输过程加密（HTTPS）。
- 解释和复盘由 S33D 的模型在其自有服务器上撰写：任何内容都不会发送给 AI 服务商。
- [脱敏](/zh/docs/logs/#masking-sensitive-data)会在日志写入之前移除其中的机密信息，`secrets` 规则默认开启。
- 从 S33D 运行的拨测和 webhook 只访问公网地址：S33D 的内部网络对它们关闭。
- 公开的状态页和共享的仪表板只暴露你所选择的内容。
- 自托管：任何内容都不会离开你的服务器。

个人数据的处理见[隐私政策](/zh/privacy/)。

## 报告漏洞

请写信至 [contact@s33d.fr](mailto:contact@s33d.fr)，并附上复现步骤。请在公开披露之前给我们留出修复的时间。
