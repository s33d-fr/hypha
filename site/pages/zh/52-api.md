---
id: api
path: /zh/docs/api/
title: HYPHA API
nav: API
section: 管理
order: 52
updated: 2026-11-19
description: HYPHA REST API：密钥认证、数据接入、OpenTelemetry、部署事件、监控器、维护窗口、指标、日志、操作。
lead: 界面所做的一切都通过 JSON API 完成。只需一个应用密钥即可将其自动化。
---
## 认证

| 用途 | 密钥 | 请求头 |
|---|---|---|
| 像界面一样读写 | 应用密钥 | `X-Hypha-App-Key: hph_…` |
| 发送数据 | 接入密钥 | `X-Hypha-Api-Key: hph_…`（OTLP：也可使用 `Authorization: Bearer hph_…`） |

密钥在**设置 › API 密钥**中创建（参见[账号与角色](/zh/docs/accounts-and-roles/#keys)）。应用密钥以其创建者的角色行事。基础地址：`https://hypha.s33d.fr/api/v1`（自托管时为你自己的地址）。

## 约定

- 请求体和响应均为 JSON；时间戳为 Unix 毫秒（`ts`、`from`、`to`）。未指定 `from` 或 `to` 时，默认为最近一小时。
- 错误：一个 HTTP 状态码和 `{"error": "short_code", "detail": "readable sentence"}`。
- 空列表返回 `[]`；不属于该工作区的对象返回 404 `not_found`。
- 分页：`limit`（默认 100，最大 1 000），数据量大时使用 `cursor`。
- 达到套餐限额时返回 402 `plan_limit` 及详情。

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## 读取

| 路由 | 返回内容 |
|---|---|
| `GET /hosts` | 主机、其状态及最近 2 分钟的值（`?q=`、`?tag=key:value`） |
| `GET /hosts/{id}` | 一台主机、其 Agent、其最新的检查 |
| `GET /problems` | 状态不是正常的分组，按优先级排序 |
| `GET /monitors`、`GET /monitors/{id}/history` | 监控器及某个监控器的历史 |
| `POST /metrics/query` | 一个或多个查询的序列，可带公式 |
| `GET /logs/search`、`/logs/facets`、`/logs/histogram`、`/logs/patterns` | 日志检索 |
| `GET /apm/services`、`/apm/traces`、`/apm/traces/{trace_id}` | 服务、链路、链路详情 |
| `GET /inventory`、`/inventory/packages?name=openssl&version_lt=3.5.2` | 清单以及对整个机群的软件包检索 |
| `GET /certificates` | 已采集的证书，按到期时间排序 |
| `GET /usage` | 每天的用量 |

指标查询示例：

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## 写入

| 路由 | 效果 |
|---|---|
| `POST /monitors`、`PUT /monitors/{id}`、`DELETE /monitors/{id}` | 监控器 |
| `POST /monitors/from-template` | 从模板创建监控器：`{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | 静音到 `until`（毫秒）或无限期（`null`） |
| `POST /monitors/{id}/groups/ack` | 确认某个分组，可附带备注 |
| `POST /downtimes` | 维护窗口；`{"duration_s": 3600, "scope": {…}}` 立即开始 |
| `POST /incidents`、`POST /incidents/from-alert` | 事件 |
| `POST /synthetics`、`POST /synthetics/{id}/run` | 拨测，立即运行 |
| `POST /dashboards`、`POST /dashboards/import` | 仪表板 |
| `POST /actions`、`POST /actions/{id}/approve` | 提出并批准远程操作 |
| `POST /explain` | AI 解释：`{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`；`kind` 也可以是 `host`、`log`、`trace` 或 `error` |

## 事件

事件会出现在时间线上，叠加在图表上，并可触发监控器。例如，在部署结束时：

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM 图表和服务页面会叠加显示 `source:deploy` 事件。

## 发送数据

| 路由 | 内容 |
|---|---|
| `POST /api/v1/intake/metrics`、`/logs`、`/checks`、`/events`、`/host` 等 | Agent 协议（JSON 请求体，接受 gzip，最大 10 MB） |
| `POST /v1/traces`、`/v1/metrics`、`/v1/logs` | OpenTelemetry（OTLP/HTTP，protobuf 或 JSON） |
| `POST /api/v1/intake/rum?token=…` | 浏览器（RUM 脚本） |

对于你自己的应用，建议通过 Agent 使用 OpenTelemetry 或 StatsD：参见[链路追踪](/zh/docs/traces/)和[集成](/zh/docs/integrations/#your-own-metrics)。服务器接受从 14 天前到 10 分钟后的时间戳。

接入的响应：`202 {"status":"ok","accepted":N,"dropped":M}`；401 密钥未知；403 密钥已吊销或为应用密钥；413 请求体过大；429 速率限制；402 套餐限额。

## 公开页面

- `GET /api/public/status/{slug}`：已发布状态页的状态，无需认证。
- `GET /api/public/dashboards/{token}`：以只读方式分享的仪表板。
