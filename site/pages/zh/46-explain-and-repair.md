---
id: explain
path: /zh/docs/explain-and-repair/
title: 故障解释与一键修复
nav: 解释与修复
section: 告警与处置
order: 46
updated: 2026-11-19
description: HYPHA 如何借助 S33D 的 AI 模型，用你的语言连同证据解释故障，然后提出一个命名操作，由你一键批准并由 Agent 执行。
lead: HYPHA 告诉你正在发生什么、可能的原因及其证据、修复方法。当修复方法是已知操作时，它会提出该操作：由人批准，由 Agent 执行。
---
{{video:4-alerte-expliquee}}

## 解释

**解释**按钮位于告警上（问题视图、概览、监控器）、主机页面、日志行的详情、链路以及应用错误上。

随后，HYPHA 会在工作区范围内，针对相关对象收集：

- 主机：系统、核心数、内存、标签、最近一次联系；
- 监控器：查询、阈值、状态、值及其最近十次变化；
- 该主机上状态不是正常的检查；
- 该主机最近 30 分钟的日志，错误优先，重复的消息会合并；
- 该主机最近 24 小时的事件；
- 该主机最近 30 分钟的指标摘要（CPU、内存、负载、磁盘、交换分区、网络）；
- 其资源占用最高的进程；
- 对于链路，则是错误 span 和关键路径。

模型分四个部分作答：**正在发生什么**、**可能的原因**（附带证据：一条日志行、一个测得的值）、**修复**（适用于该主机系统的命令）、**如何预防**。它不得编造任何内容；如果证据不足，它会说明，并指出需要检查什么。面板还会显示所用的模型、耗时以及读取的上下文。

### 模型运行在哪里

- **托管服务**：在 S33D 位于法国的 GPU 服务器上。发送给模型的数据不会流向任何第三方。
- **自托管**：在你自己的 Ollama 风格的模型服务器上（`HYPHA_LLM_URL`）。没有模型服务器时，该按钮不会出现。

限制：每个工作区每小时 60 次解释；每月的次数取决于套餐（参见[价格](/zh/pricing/)）。

## 一键修复

HYPHA 会重新读取**修复**部分。如果发现它所认识的操作（`systemctl restart|start|stop <unit>`、`Restart-Service <service>`、`service <name> restart`），就会把它作为按钮提出，例如“在 web-01 上重启 shop-worker.service”，前提有两个：该主机的 Agent 接受该操作，且该单元或服务在主机上存在。

1. 点击后会打开确认窗口：操作、主机、原因。
2. 如果你是管理员，操作会在同一步中创建并批准。否则，它会等待管理员在**设置 › 操作**中批准。
3. Agent 通过其控制通道收到该操作，检查其是否被允许，执行它，然后返回退出码和输出。
4. 实时跟进：待处理、已发送、运行中、成功或失败。Agent 会立即发送该单元的状态。

未批准的操作在一小时后过期；已批准但 Agent 尚未获取的操作在 10 分钟后过期。所有内容都会进入[审计日志](/zh/docs/accounts-and-roles/#audit-log)。

## Agent 接受什么

操作**默认关闭**。在每台主机上，由你决定：

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- 没有任意命令：只有命名操作（`restart_service`、`start_service`、`stop_service`、`run_script`、`update_agent`）。
- 列表之外的操作、被禁止的服务或已过期的操作会被 Agent 拒绝，并说明原因。
- Agent 自身的服务绝不会被触碰。
- 脚本通过其名称指定；其路径来自 Agent 的配置，绝不来自服务器。它不带参数运行，输出上限为 64 KiB。
- 在容器中，无法对宿主机的服务执行操作。

也可以手动提出操作，通过提案表单（操作、单元或脚本、原因）或 [API](/zh/docs/api/)。历史记录和待处理的操作位于**设置 › 操作**。
