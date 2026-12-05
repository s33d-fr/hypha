---
id: getting-started
path: /zh/docs/getting-started/
title: HYPHA 快速入门
nav: 快速入门
section: 入门
order: 2
updated: 2026-11-19
description: 创建 HYPHA 账号，安装第一个 Agent，十分钟内收到第一条告警。
lead: 一个账号，一个 Agent，一分钟内就能看到第一批数据。请预留十分钟。
---
## 1. 创建账号

1. 打开 [hypha.s33d.fr](https://hypha.s33d.fr)，选择**登录**。
2. 使用你的 S33D 账号登录，或创建一个：邮箱地址，或 Google、Microsoft、Apple、Facebook、GitHub 账号。
3. 首次登录时，HYPHA 会在 Découverte 套餐上为你创建**工作区**，免费且无需信用卡。

新工作区自带：

- 一个发送到你账号邮箱的邮件通知渠道；
- 六个关联到该渠道的监控器：主机未上报、磁盘即将占满、内存饱和、systemd 单元失败、Windows 服务停止、证书即将过期（目前名称为法语，可随意重命名）。

无需任何设置，常见故障就会提醒你。

> 数据必须留在你自己的机房？把同一套软件安装到你的服务器上：参见[自托管](/zh/docs/self-hosting/)。

## 2. 安装 Agent

打开**设置 › 安装 Agent**。该页面给出适用于你的系统的命令，还可以为你创建接入密钥（按钮**创建密钥并插入**）。

在 Linux 上：

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

在 Windows 上，以管理员身份运行 PowerShell：

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

各系统详情：[Linux](/zh/docs/agent-linux/)、[Windows](/zh/docs/agent-windows/)、[macOS](/zh/docs/agent-macos/)、[Docker](/zh/docs/agent-docker/)、[Kubernetes](/zh/docs/kubernetes/)。

## 3. 查看数据

一分钟内，主机就会出现在**基础设施**中。概览显示它的指标；主机页面显示它的进程、日志、检查和清单。

在尚未连接任何 Agent 时，概览会显示三个引导步骤。

## 4. 接收告警

六个默认监控器已经在监控这台主机。要进一步配置：

- **监控器 › 新建监控器 › 从模板创建**提供 90 多个模板：CPU、内存、48 小时内磁盘占满、证书、数据库、云、Kubernetes；
- **设置 › 通知渠道**可添加 Slack、Teams、Telegram、Discord、PagerDuty、Webhook 等渠道；
- 每个渠道的**发送测试**按钮用于检查消息能否送达目的地。

## 5. 邀请团队

**设置 › 成员**通过邮箱地址邀请成员，并指定角色：只读、成员、管理员或所有者。邀请在对方首次登录时生效。参见[账号与角色](/zh/docs/accounts-and-roles/)。

## 后续步骤

- 接入主机上的软件：[集成](/zh/docs/integrations/)和[数据库](/zh/docs/databases/)。
- 监控网络设备：[SNMP](/zh/docs/snmp/)。
- 读取 AWS、Azure、Google Cloud、OVHcloud 或 Scaleway 账号：[云](/zh/docs/cloud/)。
- 理解故障并修复：[解释与修复](/zh/docs/explain-and-repair/)。
