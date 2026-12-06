---
id: agent-macos
path: /zh/docs/agent-macos/
title: 在 macOS 上安装 Agent
nav: macOS
section: 安装 Agent
order: 11
updated: 2026-12-04
description: 用一条命令在 macOS 上将 hypha-agent 安装为 launchd 守护进程；采集内容、检查、更新与卸载。
lead: 同一个 Agent，以 launchd 守护进程运行，适用于搭载 Apple 芯片或 Intel 处理器的 Mac。
---
## 环境要求

- 搭载 Apple 芯片（arm64）或 Intel（amd64）的 Mac。在 Rosetta 下，脚本仍会选择 arm64 二进制文件。
- 一个管理员账户（`sudo`）。
- 能向 `hypha.s33d.fr` 发起出站 HTTPS 访问。Agent 不开放任何网络端口。
- 一个接入密钥：**设置 › API 密钥**，或**安装 Agent** 页面上的**创建密钥并插入**按钮。

## 一条命令安装

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

脚本会下载二进制文件，校验其 SHA-256 值，写入 `/etc/hypha/hypha.yaml`（权限 600），将 `fr.s33d.hypha-agent` 守护进程安装到 `/Library/LaunchDaemons`，然后启动它。`HYPHA_URL`、`HYPHA_TAGS`、`HYPHA_HOSTNAME`、`HYPHA_LANG`、`HYPHA_FORCE_CONF` 和 `HYPHA_TLS_PIN` 的用法与 [Linux](/zh/docs/agent-linux/) 相同。

| 路径 | 内容 |
|---|---|
| `/usr/local/bin/hypha-agent` | 二进制文件 |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | 配置 |
| `/var/lib/hypha` | 状态和发送缓冲区 |
| `/var/log/hypha-agent.log` | Agent 的日志，达到 10 MB 时由 Agent 自行轮转 |

通过 `curl` 下载的二进制文件不带隔离属性：Gatekeeper 不会拦截它。

## 检查

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Agent 在 macOS 上采集的内容

- 每 15 秒采集系统指标：CPU、内存、交换分区、卷、I/O、网络、负载、进程、打开的描述符。磁盘占用从 `/System/Volumes/Data` 读取：macOS 为自身挂载的卷（密封系统、VM、Preboot…）不计入。
- 每分钟一次进程和网络连接快照。
- 启动时采集清单，之后每 6 小时一次：型号、序列号、固件、芯片、内存、NVMe 和 SATA 磁盘（`system_profiler`）、macOS 版本、Homebrew 的 formula 和 cask、`/Applications` 中的应用程序。
- 待安装的更新：macOS 自行检查后保存的列表。Agent 从不向 Apple 查询。
- launchd 守护进程：`/Library/LaunchDaemons` 中必须保持运行（`KeepAlive`）的第三方守护进程，若连续两次读取时都处于停止状态，会使 `launchd.job` 检查变为严重。`checks.launchd_jobs` 用于添加每次读取时都上报状态的守护进程。Apple 自带的守护进程不受监视。
- 网络上处于监听状态的端口（`defense.listeners` 检查）和检测到的软件，与 Linux 相同。

Agent 在 macOS 上看不到的内容：统一日志（不采集系统日志，也不统计认证失败）、磁盘等待（`iowait`），以及更新后是否需要重启，因为 macOS 不公开这一信息。launchd 没有远程操作（重启服务）。

## 更新

- 脚本：再次运行安装命令；只有出现新版本时才会重启守护进程。
- 自动：设置 `auto_update: true` 后，Agent 会跟随**设置 › Agent** 中设定的目标版本，校验二进制文件的签名，替换后退出；launchd 会启动新的二进制文件。参见[机群与更新](/zh/docs/fleet/)。

## 卸载

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

守护进程和二进制文件会被删除；配置、状态和日志会保留。要彻底清除：`sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`。
