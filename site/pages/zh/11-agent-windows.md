---
id: agent-windows
path: /zh/docs/agent-windows/
title: 在 Windows 上安装 Agent
nav: Windows
section: 安装 Agent
order: 11
updated: 2026-11-19
description: 用一条 PowerShell 命令在 Windows 和 Windows Server 上安装 hypha-agent；服务、事件日志、更新与卸载。
lead: 一个名为“Hypha Agent”的 Windows 服务，读取性能计数器、事件日志和服务。
---
## 环境要求

- Windows Server 2016 或更高版本，或 Windows 10 和 11，64 位（amd64）。
- **以管理员身份**运行的 PowerShell。
- 能够向 `hypha.s33d.fr` 发起出站 HTTPS 访问。Agent 不会开放任何端口。
- 一个接入密钥（**设置 › API 密钥**）。

## 一条命令安装

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

这一行的开头启用了 TLS 1.2，而 Windows Server 2016 和 2019 上的 PowerShell 5.1 默认没有启用它。**设置 › 安装 Agent** 页面提供了可直接粘贴的这条命令。

脚本会把 `hypha-agent.exe` 下载到 `C:\Program Files\Hypha`，校验其 SHA-256 值，写入 `C:\ProgramData\Hypha\hypha.yaml`，然后安装并启动 **Hypha Agent** 服务（短名称 `HyphaAgent`），自动启动，使用 LocalSystem 账户，失败时自动重启。

变量 `HYPHA_URL`、`HYPHA_TAGS`、`HYPHA_HOSTNAME`、`HYPHA_LANG`、`HYPHA_FORCE_CONF` 和 `HYPHA_TLS_PIN`（通过 `curl.exe`，Windows Server 2019 及更高版本）的用法与 [Linux](/zh/docs/agent-linux/#install-in-one-command) 相同。

## 检查

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Agent 默认采集的内容

- CPU、内存（包括已提交内存）、页面文件、磁盘、I/O、网络、进程。
- **系统**和**应用程序**事件日志（列表由 `logs.windows_eventlog` 设定并过滤，参见 [Windows](/zh/docs/windows/)）。
- 你自选的性能计数器和 WMI 查询、Active Directory 域控制器和 DNS 服务器：参见 [Windows](/zh/docs/windows/)。
- 服务：在 Windows Server 上，已停止的自动启动服务会被上报。已知会自行停止的更新服务被排除在外；可在 `checks.windows_services_exclude` 中添加你自己的服务。
- 待安装的 Windows 更新、时钟（`w32tm`）、计算机证书存储中的证书。
- IIS、SQL Server、Exchange 和 Hyper-V（如存在）。参见[集成](/zh/docs/integrations/)和[虚拟化](/zh/docs/virtualization/)。

在桌面版本上，默认不上报已停止的服务：设置 `checks.windows_auto_services: always` 即可跟踪它们。

## 杀毒软件

某些杀毒产品会扣留或拒绝首次启动其不认识的可执行文件。如果安装或更新因“拒绝访问”而失败，请放行 `C:\Program Files\Hypha\hypha-agent.exe`。自动更新期间，Agent 最多等待新二进制文件响应 3 分钟；否则保留旧版本，并在一小时后重试，最多三次。

## 更新

再次运行安装命令，或设置 `auto_update: true` 让机群自行更新：参见[机群与更新](/zh/docs/fleet/)。

## 卸载

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

服务和二进制文件会被删除。`C:\ProgramData\Hypha`（配置和状态）保持原样。
