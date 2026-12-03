---
id: windows
path: /zh/docs/windows/
title: "Windows：事件日志、计数器、WMI、Active Directory 和 DNS"
nav: Windows
section: 集成
order: 28
updated: 2026-11-21
description: 用 HYPHA 监控 Windows 和 Windows Server：按通道、级别、来源和事件 ID 过滤的事件日志，自选的性能计数器和 WMI 查询，Active Directory 域控制器和 Microsoft DNS 服务器。
lead: 你选定的事件日志、你的软件所用的计数器和 WMI 类，以及两个开箱即用的 Windows Server 角色监控：Active Directory 和 DNS。
---
Windows Agent（[安装](/zh/docs/agent-windows/)）以服务形式在系统账户下运行：它读取所有日志（包括 Security）以及主机的性能计数器。以下所有操作均为只读。

## 事件日志

默认情况下，Agent 发送 **System** 和 **Application** 日志。`logs.windows_eventlog` 列表可以填入通道名称，或带过滤条件的对象：

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| 设置 | 效果 |
|---|---|
| `levels` | `critical`、`error`、`warning`、`information`、`verbose`、`audit_success`、`audit_failure`；为空 = 全部 |
| `event_ids`、`exclude_event_ids` | 保留或排除的 ID（`4625`）或范围（`4624-4634`） |
| `local_event_ids` | 代理为自身检查（主机防御）读取、从不发送的 ID；若已设置 `event_ids`，也需将其列入该列表 |
| `providers`、`exclude_providers` | 保留或排除的来源（提供程序），不区分大小写，允许使用 `*` 和 `?` 模式 |
| `service` | 该通道日志行对应的 HYPHA 服务（默认：来源名称） |
| `tags` | 添加到该通道日志行上的标签 |

列表中没有 `Security` 条目时，代理默认读取该通道的 4624 和 4625 事件，用于[主机防御](/zh/docs/boxes-and-defense/)，仅在主机上读取：这些日志行一条也不会发送。列表中的 `Security` 条目优先，并沿用其过滤条件。

保留的级别和 ID 会写入发送给 Windows 的 XPath 查询：域控制器的 Security 日志不会被完整读取。被过滤掉的事件不会发送，但读取位置会前移：重启后不会重复读取任何内容。Security 事件的级别为 0；请使用 `audit_success` 和 `audit_failure` 过滤它们，而不是 `information`。具名通道（`…/Operational`、`…/Admin`）与其他通道的读取方式相同；`wevtutil el` 可列出它们。

每一行的来源为 `eventlog`，并带有以下属性：`@eventlog.channel`、`.event_id`、`.provider`、`.record_id`、`.level`（0 到 5）、`.level_name`（上述 `levels` 的名称）、`.audit`（`success` 或 `failure`）、`.task`、`.opcode`、`.keywords`，由 Windows 以其自身语言呈现的标签（`.level_text`、`.task_text`、`.opcode_text`、`.keywords_text`），以及 `.user_sid`、`.pid`、`.computer` 和事件数据（`@eventlog.data.TargetUserName` 等）。检索示例：`source:eventlog @eventlog.event_id:4625`。

`windows.eventlog.events` 指标按通道（`channel`）和状态（`status`）统计采集到的事件数。监控器模板（目录中的 **Windows** 系列）：严重的 Windows 事件、意外关机（6008）、登录失败（4625，需添加 Security 通道）、账户被锁定（4740）、各日志的错误数。现成的仪表板：“Journaux d'événements Windows”。

## 性能计数器

你的软件所用的计数器可在 `integrations.perf_counters` 中自行选择：每个软件一个集合，一并读取。

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

路径使用对象和计数器的**英文名称**，无论 Windows 使用何种语言（PowerShell 显示的是翻译后的名称）。英文列表：`(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`。`(*)` 读取所有实例（每个实例一个序列，由 `instances` 和 `exclude_instances` 过滤，支持 glob 模式）；具名实例（`(_Total)`）只产生一个序列。没有 `metric` 时，名称取自计数器：`% Processor Time` → `processor_time_pct`，`Lock Waits/sec` → `lock_waits_per_s`。“/sec”计数器本身已是速率。

保护措施：超过 `max_series` 后，多出的序列会被丢弃；超过 `timeout` 的读取会被放弃，在其返回之前不会启动其他读取。当某个计数器在主机上不存在或有序列被丢弃时，`perf_counters.can_collect` 检查变为警告；什么都读不到时变为严重。读取指标：`perf_counters.series`、`.series.dropped`、`.duration`。

## WMI 查询

对于计数器无法说明的内容（状态、大小、软件专用的类），`integrations.wmi` 会运行只读的 WQL 查询：

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

每一行的每个数值属性都成为一个 `<namespace>.<metric>` 序列（默认：属性名，`FreePhysicalMemory` → `free_physical_memory`），并带有由 `tag_by` 生成的标签（`FriendlyName` → `friendly_name`）。WMI 以文本形式返回的 64 位整数会被转换；非数值属性会被报告（请把它放入 `tag_by`）。间隔为 15 秒到 1 小时（默认 1 分钟），`timeout` 和 `max_series` 保护措施与计数器相同。当查询没有返回任何行时，`wmi.can_query` 检查变为警告；查询失败时变为严重。指标：`wmi.rows`、`wmi.series`、`wmi.series.dropped`、`wmi.duration`。如需速率，请优先使用性能计数器：偶尔读取一次 `Win32_PerfFormattedData_*` 类得到的平均值并不可靠。

来自多个 `conf.d` 文件的 `perf_counters` 和 `wmi` 列表会累加。监控器模板（**Collecte générique** 系列）：性能计数器无法读取、WMI 查询失败。现成的仪表板：“Compteurs de performance et WMI”。

## Active Directory

在域控制器上（存在 NTDS 服务），Agent 会自动启用：`integrations.active_directory: {enabled: auto}`（设为 `false` 可关闭）。

- **每 30 秒**，计数器：LDAP 会话、搜索、写入和绑定及其耗时（`active_directory.ldap.*`）、目录读取、写入和搜索（`.ds.*`）、入站和出站复制及待处理操作（`.dra.*`）、ATQ 队列、Kerberos 和 NTLM 认证（`.kerberos.*`、`.ntlm.authentications`）、Netlogon 信号量、NTLM 认证瓶颈（`.netlogon.*`）。
- **每 30 秒**，对该角色已存在的服务执行 `active_directory.service` 检查：NTDS、Netlogon、Kdc、ADWS、DFSR、IsmServ、W32Time、LanmanServer、DNS（已禁用的服务会被忽略）；NTDS 已停止或其计数器无法读取时，`active_directory.can_connect` 为严重。
- **每 5 分钟**，通过 PowerShell（ActiveDirectory 模块，由 ADWS 提供服务）：入站复制伙伴、每个伙伴和分区一个 `active_directory.replication` 检查（失败时为警告，24 小时无成功或从未成功时为严重）、上次成功的时间间隔（`.replication.age`）、所持有的 FSMO 角色（`.fsmo_roles`，同时出现在 `can_connect` 消息中）、`active_directory.sysvol` 检查（SYSVOL 和 NETLOGON 共享）。
- **Directory Service** 和 **DFS Replication** 日志已加入采集（设置 `logs: false` 可排除；`logs.windows_eventlog` 中针对同一通道的条目优先，并使用其过滤条件）。

监控器模板（**Active Directory** 系列）：域控制器宕机、角色服务停止、复制失败、SYSVOL 或 NETLOGON 未共享、LDAP 绑定缓慢、Netlogon 瓶颈（NTLM）。现成的仪表板：“Active Directory”。对于登录失败和账户锁定，请添加 Security 通道（见上文）。

## Microsoft DNS

在 Windows DNS 服务器上（存在 DNS 服务），原理相同：`integrations.windows_dns`。

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **每 30 秒**：收到的查询（UDP、TCP、被丢弃）、响应、递归查询及其失败和超时、动态更新（`windows_dns.*`）；被拒绝的更新、失败的安全更新、成功和失败的区域传输（按两次读取之间的差值统计）；缓存和数据库内存。
- **每 30 秒**，Agent 向服务器发出一个真实的 SOA 查询：服务停止、无响应、返回错误（REFUSED、SERVFAIL 等）或无权威应答时，`windows_dns.can_connect` 为严重；响应时间为 `windows_dns.response_time`。
- **每 5 分钟**，通过 PowerShell（DnsServer 模块）：每个区域一个 `windows_dns.zone` 检查（暂停时或辅助区域上次传输失败时为警告，关闭或过期时为严重）、主区域的序列号（`windows_dns.zone.serial`）、辅助区域上次成功传输的时间间隔。
- **DNS Server** 日志已加入采集。记录变更位于 `Microsoft-Windows-DNSServer/Audit` 通道；如需保留，请将其加入 `logs.windows_eventlog`（动态更新很多时数据量较大）。

监控器模板（**DNS Microsoft** 系列）：DNS 服务器无响应、区域故障、递归失败。现成的仪表板：“DNS Microsoft”。

## WSUS

该探针**默认关闭**：只有在明确决定后，才在 WSUS 服务器本机上启动（`integrations.wsus.enabled: true`）。它以只读方式读取 WSUS 管理 API（PowerShell，`Microsoft.UpdateServices.Administration` 程序集，随角色控制台一并安装）：不会批准、拒绝、同步或清理任何内容。

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **每 60 秒**：角色服务（`WsusService`、IIS 的 `W3SVC`、内部数据库 `MSSQL$MICROSOFT##WID`），每个服务一个 `wsus.service` 检查。
- **每 5 分钟**，发现故障时每分钟一次：计算机（`wsus.computers`、`.needing_updates`、`.with_errors`、`.stale`）、更新（`wsus.updates.total`、`.approved`、`.declined`、`.expired`、`.not_approved`、`.critical_not_approved`、`.needing_files`、`.with_client_errors`、`.with_server_errors`）、同步（自上次成功同步以来的 `wsus.sync.age`、`wsus.sync.duration`、`wsus.sync.failed`）、SUSDB 大小（内部数据库）和内容文件夹的剩余空间（`wsus.database.size`、`wsus.content.free`）。
- 检查：`wsus.can_connect`（服务停止或 API 失败：严重）、`wsus.sync`（上次同步失败：严重，并附带 WSUS 的消息；没有成功过、早于 `sync_max_age` 或已取消：警告；运行中：正常）、`wsus.app_pool`（IIS 的 `WsusPool` 池已停止：严重）。

监控器模板：**WSUS injoignable**、**Synchronisation WSUS en échec**、**Service du rôle WSUS arrêté**、**Pool d'applications WsusPool arrêté**、**Ordinateurs en défaut dans WSUS**、**Place libre du contenu WSUS**。现成的仪表板：**WSUS**。

已在一台测试 WSUS 服务器（法语版 Windows Server 2025，WID 内部数据库）上测试，并在 HYPHA 中观察到：从未同步（警告）、与 Microsoft Update 的首次同步运行中（正常）、WsusService 和 WsusPool 池已停止（严重，恢复后为正常）、由不存在的代理引起的同步失败（严重，并附带 WSUS 的消息）。尚未在真实服务器上观察到的：同步成功（测试机器上第一次分类同步耗时超过一小时）以及客户端计算机上报。

## 兼容性

日志、计数器和 WMI 支持 Windows Server 2016 及更高版本，以及 Windows 10 和 11。已在法语版 Windows Server 2025 上验证，该机器是带有目录集成 DNS 的域中唯一的域控制器：多个控制器之间的复制和辅助区域可以读取，但尚未在真实服务器上得到验证。
