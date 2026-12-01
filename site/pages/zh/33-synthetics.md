---
id: synthetics
path: /zh/docs/synthetics/
title: 拨测
nav: 拨测
section: 观测
order: 33
updated: 2026-11-19
description: HYPHA 拨测：HTTP、TCP、TLS、DNS、ICMP、多步骤流程、SMTP、IMAP、邮件往返和邮件 DNS，可从 S33D 或你的 Agent 发起。
lead: HYPHA 定期对你的网站、API 和邮件进行探测，可从 S33D 发起，也可从你的网络内部发起。
---
## 测试类型

| 类型 | 检查内容 |
|---|---|
| `http` | 预期状态码、预期文本、耗时、重定向、证书到期 |
| `multistep` | 由多个请求组成的流程，带有断言，并可把变量从一个步骤提取到下一个步骤 |
| `tcp` | 端口是否开放 |
| `ssl` | 所呈现的证书（证书链、名称、到期），包括 STARTTLS 之后（SMTP、IMAP、POP3） |
| `dns` | 某条记录的应答（类型、所查询的服务器、预期值） |
| `icmp` | ping 应答 |
| `smtp`、`imap` | 欢迎信息、能力、依端口而定的 STARTTLS 或 TLS、证书 |
| `mail_roundtrip` | 经过认证的发送，然后通过 IMAP 取回邮件；或经由外部回声服务读取其 SPF 和 DKIM 报告 |
| `mail_dns` | MX、SPF（唯一、最终限定符、最多 10 次查询）、给定选择器的 DKIM、DMARC、黑名单 |

间隔：30 秒到 24 小时；`mail_roundtrip` 和 `mail_dns` 至少 5 分钟。

## 断言

`http`、`ssl` 测试以及 `multistep` 的每个步骤都接受断言：

| 断言 | 示例 |
|---|---|
| `status` | 等于 200 |
| `header` | `content-type` 包含 `json` |
| `body_contains` | 响应体包含 `Order confirmed` |
| `json_path` | `$.stock` 大于 0 |
| `latency_ms` | 小于 800 |

运算符：`eq`、`ne`、`lt`、`gt`、`contains`、`matches`。

### 多步骤流程

每个步骤都可以提取一个值（`json_path`、请求头或正则表达式），并在之后以 `{{name}}` 的形式在地址、请求头或请求体中复用。例如：先获取令牌，再用它调用 API。结果会详细列出每个步骤的耗时、状态和断言。

## 探测位置

- **S33D**：测试从 S33D 的服务器发起，只访问公网地址。
- **你的 Agent**（私有位置）：测试从某台主机的网络发起，包括内部地址。请在 Agent 上启用 `synthetics.enabled: true`；它通过控制通道接收其测试并返回结果。`max_concurrent` 限制同时运行的测试数（默认 4）。

一个测试可以从多个位置运行；测试页面按位置显示结果，监控器可以设置为只有达到指定数量的位置失败时才告警。`mail_roundtrip` 和 `mail_dns` 测试仅从 S33D 运行。

## 邮件

对邮件进行端到端监控：

1. 在每个 MX（端口 25）和提交端口（587）上使用 `smtp`；
2. 在 993 端口上使用 `imap`；
3. 使用带 STARTTLS 的 `ssl` 检查证书到期；
4. `mail_roundtrip`：由专用邮箱给自己发送一封邮件并取回；每次运行只会删除它自己的邮件；
5. 对你的每个域名使用 `mail_dns`：SPF、DMARC、DKIM 和黑名单。

测试邮箱的密码在 API 中以脱敏形式返回，且绝不会显示。

## 告警

**拨测失败**模板会在连续失败 N 次后告警（默认 2 次）。拨测采集到的证书也会出现在**证书**页面中。

## 套餐如何计数

从 S33D 运行的测试按套餐计数；从你自己的 Agent 运行的测试绝不受限。参见[价格](/zh/pricing/)。
