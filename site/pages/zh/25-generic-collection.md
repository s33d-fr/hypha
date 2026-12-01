---
id: generic-collection
path: /zh/docs/generic-collection/
title: 通用采集：OpenMetrics、插件和 syslog
nav: OpenMetrics、插件、syslog
section: 集成
order: 25
updated: 2026-11-23
description: HYPHA Agent 的 OpenMetrics 读取器及其配置文件、由 Agent 运行的插件（检查脚本和程序）、接收网络设备的 syslog。
lead: 三种引擎，用于监控没有专用集成的对象：任何以 OpenMetrics 格式发布指标的软件、你的检查脚本和程序，以及通过 syslog 发送的日志。
---
## OpenMetrics 读取器

Agent 读取 Prometheus 暴露格式（文本 0.0.4）或 OpenMetrics 1.0（文本）的 `/metrics` 页面。每个目标一个条目，位于 `integrations.openmetrics` 之下：

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

来自多个 `conf.d` 文件的列表会累加：每个应用一个文件。其他请求头放在 `headers` 中；`username` 和 `password` 提供基本认证。请求头的值和密码绝不会被 `hypha-agent check-config` 显示。

### 指标如何转换

| Prometheus 类型 | HYPHA 收到的内容 |
|---|---|
| gauge、unknown | 原值 |
| counter | 每秒速率（`_bytes` 对应 `byte_per_second`），首次读取时或重置后无数据 |
| histogram | `<name>.count` 和 `<name>.sum`（速率）、`<name>.avg`、按 `histogram_quantile` 方式估算的百分位数 `<name>.p50`、`.p95`、`.p99`；设置 `histogram_buckets: true` 时还包含各个桶 |
| summary | `<name>.count`、`<name>.sum`、`<name>.avg` 以及所有已发布的分位数（`0.5` → `p50`，`0.999` → `p99_9`） |

HYPHA 名称：`<namespace>.<name>`（counter 会去掉 `_total` 后缀），或 `<namespace>.<rename>`。不在 `labels` 中的 Prometheus 标签会被丢弃，仅因这些标签而不同的序列会被**累加**（例如不带 `cpu` 标签的 `node_cpu_seconds_total` 给出所有核心的总时间）。每个序列都带有 `instance_name` 和 `endpoint`。

### 基数保护

某个目标的序列数超过 `max_series`（默认 2 000）时，Agent 会按字母顺序保留前面的序列，丢弃其余部分，在 Agent 状态和日志中说明，并发布 `openmetrics.series.dropped`。如果这种情况持续，“OpenMetrics series cap reached”监控器模板会发出警告。

### 内置配置文件

配置文件提供端口、路径、选定的指标、它们的名称以及有用的标签。条目所添加的内容（`metrics`、`rename`、`labels`、`tags`）会对配置文件作补充。

| 配置文件 | 端口 | 指标（命名空间） |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`、按模式统计的 `node.cpu.seconds`、`node.memory.*`、按挂载点统计的 `node.filesystem.*`、按设备统计的 `node.network.*` 和 `node.disk.*`、`node.procs.*`、`node.filefd.*`、`node.hwmon.temperature`、`node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`、`.tsdb.samples_appended`、按状态码统计的 `.http.requests`、`.http.request_duration.p95`、`.target.interval_length.p99`、`.rule.evaluation_failures`、`.notifications.dropped`、`.config.last_reload_successful`、`.process.resident_memory` |

另外二十九个配置文件（Consul、Vault、etcd、Traefik、通过 JMX exporter 的 Kafka、GitLab、Argo CD 等）在[暴露 Prometheus 指标的软件](/zh/docs/prometheus-software/)中说明。

### Agent 检查与指标

- `openmetrics.can_connect`：目标无响应、返回错误或返回无法读取的暴露内容时为严重（不读取 protobuf 格式）。
- 每个目标的 `openmetrics.series`、`openmetrics.series.dropped`、`openmetrics.scrape.duration`。

## 插件

插件是一个检查程序或脚本：它返回一个退出码（0 正常，1 警告，2 严重，3 未知）、一行文本，以及 `|` 之后的性能数据。Agent 按固定间隔运行它，并将其转换为一个检查和若干指标：

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- 退出码 0、1、2、3：`plugin.check` 检查对应为正常、警告、严重、未知，带有 `plugin` 标签（条目名称），并附带插件输出的文本。任何其他退出码计为未知，超时计为严重。
- 性能数据（`'label'=value[unit];warn;crit;min;max`）：带 `perf_label` 标签的 `plugin.perfdata` 指标，以及插件提供时的 `plugin.perfdata.warn`、`.crit`、`.min`、`.max`。会转换的单位：`s`、`ms`、`us`、`%`、`B`、`KB`、`MB`、`GB`、`TB`、`c`。`perfdata: false` 可将其关闭。
- `plugin.duration`：每次运行的耗时。

为其他监控工具编写的现有插件遵循这一约定，无需修改即可运行。常用软件包：`monitoring-plugins`（Debian、Ubuntu）、`nagios-plugins-all`（EPEL）、开源的 `centreon-plugins` 仓库（Perl，需要 `libjson-xs-perl`）。

### 安全

- 命令**只**来自主机的配置文件。HYPHA 服务器既不能发送也不能修改它们。
- 在 Linux 上，如果声明插件的文件或可执行文件本身不属于 root，或者组或所有人可写，Agent 会拒绝运行任何内容（一个“未知”状态的检查会说明这一点）。
- 直接执行，不经过 shell：`$`、`*`、`|` 或 `;` 仍然是普通字符。仅有插件名称时，会先在 `/usr/lib/hypha/plugins` 中查找，再在上述软件包安装它们的目录中查找（`/usr/lib/nagios/plugins`、`/usr/lib64/nagios/plugins`、`/usr/lib/monitoring-plugins`、`/usr/local/nagios/libexec`、`/usr/lib/centreon/plugins`），绝不会在 `PATH` 中查找。
- 精简的环境（系统 `PATH`、`LANG=C`），不含 Agent 的变量；输出上限为 64 KiB；超时时，插件及其子进程会被终止；同一时间最多运行四个插件。
- 在 Windows 上：必须使用绝对路径；请通过权限保护 Agent 的配置文件夹（仅限管理员）。

0.14.0 之前的 Agent 在 `integrations.nagios` 键下读取这些条目；Agent 仍会读取该键，服务器则以上述名称存储它们的结果。

## Syslog 接收

Agent 可以接收来自你的设备（防火墙、交换机、路由器、NAS、打印机）和服务器的日志。**默认关闭。**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- 格式：RFC 3164（BSD）和 RFC 5424、rsyslog 的 ISO 8601 时间戳；通过 TCP 时，支持带长度前缀的帧（octet counting，RFC 6587）或以换行符结尾的帧。不匹配任何格式的行会保留其全部文本。
- Agent 不会修改任何防火墙：请自行放行该端口，并且仅对你的设备放行。80 端口会被拒绝。
- 每一行都成为一条 HYPHA 日志：来源为 `syslog`，服务为应用名称（否则为 `syslog`），状态由严重程度决定（0 `emergency` … 7 `debug`），`syslog_host` 标签为头部中的主机名，否则为发送方地址。属性：`syslog.facility`、`syslog.severity`、`syslog.hostname`、`syslog.appname`、`syslog.procid`、`syslog.msgid`、`syslog.timestamp`、`syslog.structured_data`、`network.client.ip`。保留的时间为接收时间（设备的时钟可能有误）。
- 解析模型：`parsers` 按地址、网络或主机名指定服务器在日志到达时应用的模型（属性 `syslog.parser`）。已内置：`kv`，它拆分 `key=value` 键值对（`action=deny srcip=203.0.113.9` 变为 `@action`、`@srcip`）。常用解析器（sshd、sudo、HTTP 访问）同样适用。
- 指标：按 `syslog_host` 统计的 `syslog.messages`（对于过去 24 小时内出现过但已沉默的发送方为 0）、按原因统计的 `syslog.dropped`、`syslog.connections`；检查 `syslog.can_receive`。

接收到的日志与其他日志一样检索：`source:syslog @syslog.hostname:fw01`、`source:syslog status:error`。

防火墙和路由器的模型（Fortinet、Stormshield、pfSense、OPNsense、Palo Alto、Cisco ASA、SonicWall、WatchGuard、Check Point、MikroTik、Ubiquiti）：参见[网络与安全设备（syslog）](/zh/docs/syslog-devices/)。

## 监控器模板与仪表板

监控器目录中的 **Collecte générique** 系列：OpenMetrics 目标不可达、已达序列数上限、插件告警、syslog 接收失败、syslog 设备沉默、syslog 行被丢弃、通过 syslog 收到严重错误。

[仪表板目录](/zh/docs/metrics/#ready-made-dashboard-catalogue)提供“Cibles OpenMetrics”、“node_exporter (système Linux)”、“Serveur Prometheus”、“Greffons”和“Journaux reçus par syslog”。
