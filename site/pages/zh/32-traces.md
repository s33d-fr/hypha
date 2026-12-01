---
id: traces
path: /zh/docs/traces/
title: 链路追踪、OpenTelemetry、错误与 RUM
nav: 链路追踪与 OpenTelemetry
section: 观测
order: 32
updated: 2026-11-19
description: 将 OpenTelemetry 的链路、指标和日志发送到 HYPHA；APM、服务地图、错误跟踪和真实用户监控（RUM）。
lead: HYPHA 支持 OpenTelemetry。你的应用直接或通过主机上的 Agent 发送链路追踪数据，HYPHA 据此推导出服务、延迟、错误和依赖地图。
---
## 发送 OpenTelemetry 数据

HYPHA 通过 HTTP 接收 OTLP，格式为 protobuf 或 JSON：

| 信号 | 地址 |
|---|---|
| 链路追踪 | `https://hypha.s33d.fr/v1/traces` |
| 指标 | `https://hypha.s33d.fr/v1/metrics` |
| 日志 | `https://hypha.s33d.fr/v1/logs` |

接入密钥放在 `X-Hypha-Api-Key` 请求头中，或使用 `Authorization: Bearer <key>`。

### 通过 Agent（推荐）

启用 Agent 的中继：应用指向回环地址，由 Agent 添加密钥，并在服务器不可达时重试。

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### 直接发送

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### HYPHA 保留的内容

- `service.name` 确定服务；`host.name` 将链路关联到同名主机。
- span 的资源取自 `http.route`，否则取 `url.path`，再否则取 `db.statement`（200 个字符）。
- OTLP 状态为“error”的 span 即为错误。
- OTLP 指标：gauge 和 sum 变为数据点（累积 sum 变为速率）；直方图给出 `.count`、`.sum`、`.avg` 以及近似分位数 `.p50`、`.p95`、`.p99`。

## APM

{{video:3-traces}}

- **服务**：每个服务的吞吐量、错误率、p50、p95 和 p99 延迟。
- **服务页面**：操作、资源、图表、叠加显示的部署、关联的日志和监控器。
- **链路**：按服务、操作、状态和最小耗时过滤；链路以瀑布图形式显示，包含其 span、属性、事件和关联日志。
- **服务地图**：根据 span 绘制的依赖关系（服务调用另一个服务、数据库、外部服务），按状态着色。
- **服务目录**：每个服务的团队、层级、链接（运行手册、代码仓库、文档、聊天）、监控器、SLO 和错误。运行手册链接会出现在其监控器的通知中。

监控器模板：服务的 HTTP 5xx 错误、p95 延迟、新的应用错误。

## 错误跟踪

**错误**页面将相似的错误归并为问题：

- 带有 `exception` 事件（`exception.type`、`exception.message`、`exception.stacktrace`）的错误 span；
- 带有堆栈跟踪（Python、Java、Go、Node）或 `error.kind` 和 `error.stack` 的错误日志行；
- RUM 上报的 JavaScript 错误。

问题的指纹会综合考虑来源、服务、类型以及堆栈的前五帧，不含行号或具体取值。每个问题都会显示其堆栈、直方图和最近的发生记录，并附带对应的链路或日志行。已解决的问题再次出现时会被重新打开，并标记为“已回归”。按钮：**解决**、**忽略**和**解释**。

## RUM：真实用户监控

在 **RUM** 页面中创建一个应用，然后把它的脚本添加到你的页面：

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

可选属性：`data-env`、`data-version`、`data-sample`（被跟踪会话的比例，0 到 1）、`data-full-url`（设为 `true` 以保留完整地址，包括查询字符串）。

这个无依赖的脚本会采集页面浏览及其加载时间、LCP、CLS 和 INP 等 Web 指标、JavaScript 错误以及耗时超过一秒的资源。它不设置任何 cookie：会话保存在标签页中（`sessionStorage`），闲置 30 分钟后过期。RUM 页面显示浏览量、会话、错误、Web 指标的第 75 百分位数以及最慢的页面。

客户端令牌只能用于发送 RUM 事件：它可以出现在公开页面中。
