---
id: docs
path: /zh/docs/
title: HYPHA 文档
nav: 概览
section: 入门
order: 1
updated: 2026-11-20
description: "HYPHA（S33D 出品的监控平台）文档：安装 Agent、接入集成、查看指标、日志与链路追踪、告警与修复。"
lead: HYPHA 监控服务器、应用、网络和云。它用你的语言告诉你故障的原因，再给出修复方案，你只需一键批准。
---
## 从哪里开始

<div class="cards">
<a class="card" href="/zh/docs/getting-started/"><b>快速入门</b><span>创建账号，安装第一个 Agent，收到第一条告警。</span></a>
<a class="card" href="/zh/docs/videos/"><b>视频</b><span>七段在真实界面中录制的简短演示。</span></a>
<a class="card" href="/zh/docs/agent-linux/"><b>安装 Agent</b><span>Linux、Windows、Docker 和 Kubernetes。</span></a>
<a class="card" href="/zh/docs/integrations/"><b>集成</b><span>数据库、邮件、Web 服务器、SNMP、云和虚拟化平台。</span></a>
<a class="card" href="/zh/docs/monitors/"><b>监控器</b><span>阈值、异常检测、预测，以及 90 多个现成模板。</span></a>
<a class="card" href="/zh/docs/explain-and-repair/"><b>解释与修复</b><span>故障原因及其证据，然后一键批准执行修复操作。</span></a>
<a class="card" href="/zh/docs/api/"><b>API</b><span>密钥、数据接入、OpenTelemetry、自动化。</span></a>
<a class="card" href="/zh/docs/self-hosting/"><b>自托管</b><span>同一套软件部署在你自己的服务器上，数据留在你手中。</span></a>
</div>

## HYPHA 能做什么

- **基础设施**：Linux 和 Windows 主机、进程、网络、容器、软硬件清单、证书。
- **日志**：采集、全文检索、分面、模式、排除过滤器、敏感数据脱敏。
- **链路追踪**：OpenTelemetry、服务地图、错误跟踪、真实用户监控（RUM）。
- **网络与云**：SNMP 设备、AWS、Azure、Google Cloud、OVHcloud、Scaleway、vSphere、Proxmox、Hyper-V、KVM。
- **告警**：监控器、问题视图、十二种通知渠道（包括推送到手机的通知）、维护窗口、升级策略、事件、SLO、状态页。
- **解释与修复**：S33D 的 AI 连同证据描述可能的原因；你一键批准一个命名操作，由 Agent 执行。

## 两种使用方式

| | 托管服务 | 自托管 |
|---|---|---|
| 数据存放位置 | S33D 自有基础设施，位于法国 | 你的服务器 |
| 套餐 | Découverte（免费）、Pro、Entreprise | Libre（免费） |
| 如何开始 | 一个 S33D 账号，然后安装 Agent | `docker compose up -d`，然后安装 Agent |

套餐和价格见[价格](/zh/pricing/)页面。服务端以 AGPL v3 许可证发布，Agent 以 Apache 2.0 许可证发布。

## HYPHA 术语

- **工作区（Workspace）**：你在 HYPHA 中的组织。成员、密钥、监控器和数据都属于某个工作区。
- **Agent**：`hypha-agent` 程序，安装在每台机器上。它发送指标、日志和检查结果，并查询你指定的设备和 API。
- **主机**：被监控的机器。SNMP 设备或云资源也显示为主机。
- **监控器**：评估数据并改变状态（正常、警告、告警、无数据）的规则。
- **分组**：监控器的一行，例如按主机分组的监控器中的 `host:web-02`。
