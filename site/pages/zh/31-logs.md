---
id: logs
path: /zh/docs/logs/
title: 日志
nav: 日志
section: 观测
order: 31
updated: 2026-11-19
description: 在 HYPHA 中采集、检索和管控日志：检索语法、分面、模式、实时跟踪、排除过滤器、到达时解析、脱敏、基于日志的指标。
lead: 整个机群的所有日志集中在一处，一行即可检索，到达时即被解析和脱敏，并可控制其数据量。
---
## 日志来源

- **Linux**：systemd 日志以及在 `logs.files` 中声明的文件。
- **Windows**：事件日志（默认为 System 和 Application；其他通道和过滤条件：参见 [Windows](/zh/docs/windows/)）。
- **应用**：OpenTelemetry（`/v1/logs`），直接发送或通过 Agent 的中继。
- JSON 行由 Agent 解码：`message` 或 `msg`、`level` 或 `severity`，其余作为属性。

参见[日志配置](/zh/docs/configuration/#logs)。

{{video:2-journaux}}

## 检索

| 语法 | 效果 |
|---|---|
| `timeout connection` | 同时包含两个词的日志行（隐式 AND，不区分大小写） |
| `"exact phrase"` | 原样短语 |
| `service:nginx`、`host:web-01`、`status:error`、`source:journald` | 字段相等；`service:shop*` 表示前缀 |
| `@http.status_code:502` | 属性值 |
| `-service:sshd` | 排除 |
| `status:error OR status:critical` | 二者之一 |

状态：`emergency`、`alert`、`critical`、`error`、`warning`、`notice`、`info`、`debug`。

页面显示按状态的直方图和分面：状态、服务、主机、来源，以及（如存在）HTTP 状态码和方法。点击某个值会将其加入查询。

- **实时**：每 2 秒到达新的日志行。
- **上下文**：同一主机和服务中某一行前后的日志行。
- **模式**：将相似的消息归并为模板（数字、标识符、地址、路径被替换），并统计数量、占比和状态。点击即可按该模式过滤。
- **视图**：检索可以保存，并在“视图”菜单中再次找到。
- **解释**：在日志行的详情中，S33D 的 AI 会描述正在发生的情况（参见[解释与修复](/zh/docs/explain-and-repair/)）。

## 到达时解析

HYPHA 会将常见格式解析为属性，且不会覆盖已有的属性：

- uvicorn、nginx 和 Apache 的访问日志（combined 格式）、HAProxy（httplog）：`http.method`、`http.url_path`、`http.status_code`、`http.useragent`、`network.client.ip`、`network.bytes_written`、`duration`、`haproxy.frontend`、`haproxy.backend`、`haproxy.server`；
- `sshd`、`sudo`、`su`、`fail2ban`：`evt.name`、`evt.outcome`、`usr.name`、`network.client.ip`、`sudo.command`、`fail2ban.jail`。

HTTP 状态码为 500 或更高的 info 日志行会变为 error，400 或更高的变为 warning。已设置的更严重状态绝不会被降低。

## 排除过滤器与采样

访问日志和健康探测往往占据大部分数据量。**设置 › 日志**按服务和主机显示数据量，并设置在到达时、写入之前应用的过滤器：

- **排除**：匹配查询的日志行会被丢弃。
- **采样**：保留一定比例的日志行（例如 10%），以稳定的方式抽取。
- 第一个匹配的过滤器生效；可通过拖拽调整顺序。
- 保存之前，预览会给出受影响的每小时日志行数、占总量的比例和五个示例。
- error 及更严重的日志行绝不会被采样丢弃，只能通过针对状态的显式排除来丢弃。

在日志页面中，**排除这些日志行**会用当前查询预先填好一个过滤器。被丢弃的日志行不计入你的用量。

## 敏感数据脱敏

在到达时、写入之前，对消息和文本属性应用。被脱敏的数据会变为 `[masqué:<rule>]`。

| 规则 | 脱敏内容 | 新工作区中的状态 |
|---|---|---|
| `secrets` | Bearer 令牌、`password=…`、AWS、GitHub 和 Slack 密钥、HYPHA 密钥、JWT、PEM 私钥 | 开启 |
| `credit_card` | 银行卡号（Luhn 校验） | 可选 |
| `iban` | IBAN | 可选 |
| `email` | 电子邮件地址 | 可选 |
| `phone_fr` | 法国电话号码 | 可选 |
| `ipv4_public` | 公网 IPv4 地址 | 可选 |
| `fr_nir` | 法国社会保险号 | 可选 |

管理员可在**设置 › 日志**中开启规则并用示例文本测试。

## 基于日志的指标

日志查询可以生成指标：日志行数，或某个属性的分布（`.avg`、`.p50`、`.p95`、`.p99`、`.max`），可按分组统计。这些指标与其他指标一样可以绘图和告警，并且在日志保留期结束后仍然保留。

## 应用错误

带有堆栈跟踪（Python、Java、Go、Node）或 `error.kind` 和 `error.stack` 属性的错误日志行会汇入**错误**页面，与来自链路追踪和浏览器的错误一起显示。参见[链路追踪](/zh/docs/traces/#error-tracking)。

## 保留期

保留期取决于套餐：参见[价格](/zh/pricing/)。自托管时由你自行设定。
