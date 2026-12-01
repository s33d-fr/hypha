---
id: metrics
path: /zh/docs/metrics/
title: 指标与仪表板
nav: 指标与仪表板
section: 观测
order: 30
updated: 2026-11-20
description: HYPHA 的指标查询语言、公式和函数、探索器、仪表板、它们的组件以及公开的只读分享。
lead: 一条简短的查询、公式、函数，以及整个团队共享的组件网格。
---
## 查询语言

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **聚合**（跨序列）：`avg`、`sum`、`min`、`max`、`count`。
- **过滤器**：`key:value`，`!key:value` 表示排除，`key:prefix*`，`*` 表示全部。
- **分组**：`by {host}`、`by {host,mount}`。
- **时间聚合**（可选）：`.rollup(avg|sum|min|max|last, <seconds>)`。

示例：

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA 在两天内读取原始数据点，在 60 天内读取 5 分钟聚合数据，之后读取小时聚合数据。

### 公式与函数

每条查询都有一个标识符（`a`、`b` 等）；公式将它们组合起来：`a / b * 100`。函数可用于查询或公式：

| 类别 | 函数 |
|---|---|
| 算术 | `abs`、`log2`、`log10`、`cumsum`、`per_second`、`rate`、`derivative` |
| 平滑 | `moving_avg(x, n)`、`ewma(x, n)`、`median(x, n)` |
| 对比 | `timeshift(x, -86400)`（同一曲线提前一天） |
| 选择 | `top(x, 5, 'mean', 'desc')`、`clamp_min`、`clamp_max`、`fill(x, 'zero')` |
| 分析 | `forecast(x, 'linear', horizon)`、`anomalies(x, 'agile', 2)`、`outliers(x, 'mad', 3)` |

## 探索器

**指标**页面用于查找指标、推荐其标签、绘制查询和公式，并保存视图。每个指标都可以带有单位和描述（已为 `system.*`、`snmp.*`、`postgresql.*`、`haproxy.*`、`nginx.*` 提供目录）。

## 仪表板

内置两个仪表板：**Vue système**（系统）和 **Vue réseau**（网络），标题为法语，你可以重命名。你自己的仪表板按 12 列网格排布。

组件：时间序列、查询值、排行榜、日志流、监控器摘要、备注、主机地图、检查状态、热力图、分布图、表格、变化、散点图、饼图、事件时间线、带阈值的监控器图表、监控器值、服务地图、网络地图、问题、SLO 列表、图片、嵌入式框架（同源）、分组。

仪表板功能：

- 模板变量，支持多值（`$host`、`$env`）；
- 事件叠加，例如部署（`source:deploy`）；
- 与上一周期对比、对数坐标轴、彩色阈值；
- 克隆、文件夹、自动刷新、全屏电视模式；
- JSON 导出和导入。

### 现成仪表板目录

**仪表板 › 目录**：大约三十个现成的仪表板，按系列分类，一键安装到工作区；安装后的仪表板成为普通仪表板（可编辑、可克隆、可导出），安装两次会得到两个仪表板。它们的查询针对 Agent 发布的指标：在相应集成启用之前，仪表板会保持为空。目前仪表板标题为法语；任何仪表板都可以重命名。

| 系列 | 仪表板 |
|---|---|
| 系统 | 系统视图、网络视图、系统详情、硬件（SMART、传感器）、Windows（IIS、SQL Server） |
| 数据库、搜索、队列 | PostgreSQL、MySQL 和 MariaDB、Redis 和 Valkey、Memcached、MongoDB、OpenSearch 和 Elasticsearch、RabbitMQ |
| Web、邮件、网络、安全 | nginx 和 Apache、HAProxy、邮件（Postfix、Dovecot、rspamd、Exchange）、BIND DNS、SNMP 设备、证书和访问 |
| 容器、虚拟化、云 | Docker、Kubernetes、KVM 和 VirtualBox、Proxmox VE、Hyper-V、VMware vSphere、云（AWS、Azure、Google Cloud、Scaleway、OVHcloud） |
| 通用采集 | OpenMetrics 目标、node_exporter、Prometheus 服务器、插件、通过 syslog 接收的日志（参见[通用采集](/zh/docs/generic-collection/)） |

API：`GET /api/v1/dashboards/catalogue`、`POST /api/v1/dashboards/catalogue/{id}`。

### 公开的只读分享

管理员可以通过一个秘密链接（`/share/?t=…`）发布仪表板。该链接只会以只读方式运行仪表板组件的查询。可随时撤回。

## 发送你的指标

- StatsD：参见[集成](/zh/docs/integrations/#your-own-metrics)。
- Prometheus 或 OpenMetrics 格式的 `/metrics` 页面：参见[通用采集](/zh/docs/generic-collection/)。
- OpenTelemetry：位于 `/v1/metrics` 的 OTLP 指标，参见[链路追踪](/zh/docs/traces/)。
- 部署事件：参见 [API](/zh/docs/api/#events)。
