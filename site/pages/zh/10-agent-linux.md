---
id: agent-linux
path: /zh/docs/agent-linux/
title: 在 Linux 上安装 Agent
nav: Linux
section: 安装 Agent
order: 10
updated: 2026-11-19
description: 一条命令或通过 .deb、.rpm 软件包在 Linux 上安装 hypha-agent；检查、更新与卸载。
lead: 单一二进制文件，无任何依赖，支持 amd64 和 arm64。它作为 systemd 服务运行，占用不到一个 CPU 核心的百分之一。
---
## 环境要求

- 使用 systemd 的发行版，amd64 或 arm64 架构（Debian、Ubuntu、Red Hat、Rocky、Alma、Fedora、64 位 Raspberry Pi OS 等）。
- 能够直接或通过代理向 `hypha.s33d.fr` 发起出站 HTTPS 访问。Agent 不会在主机上开放任何端口。
- 一个接入密钥：**设置 › API 密钥**，或**安装 Agent** 页面上的**创建密钥并插入**按钮。

## 一条命令安装

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

脚本会下载适用于你的架构的二进制文件，校验其 SHA-256 值，写入 `/etc/hypha/hypha.yaml`（权限 600），安装 `hypha-agent.service` 单元并启动。它不会提出任何问题，可以重复运行：版本相同时不会重启服务。

可用变量：

| 变量 | 用途 |
|---|---|
| `HYPHA_API_KEY` | 接入密钥，首次安装时必填 |
| `HYPHA_URL` | 目标服务器，默认为 `https://hypha.s33d.fr`；自托管时填你自己的地址 |
| `HYPHA_TAGS` | 添加到 Agent 发送的所有数据上的标签：`env:prod,role:web` 或 `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | 在 HYPHA 中显示的主机名（默认为系统名称） |
| `HYPHA_LANG` | 本地日志和代理命令行的语言（`en`、`de`、`ja`…），在创建文件时设定；**设置 › 安装代理**中显示命令使用界面的语言；默认为 `fr` |
| `HYPHA_FORCE_CONF` | `1` 表示重写现有配置中的 `api_key` 和 `url` |
| `HYPHA_TLS_PIN` | 使用自签名证书或内部 CA 证书的自托管服务器：其公钥的 `sha256//…` 指纹，显示在**设置 › 安装 Agent** 中；下载时会校验该指纹，配置中也会保留它（`tls_pin`） |

`HYPHA_TAGS` 和 `HYPHA_HOSTNAME` 仅在创建文件时生效：现有配置不会被重写，只有加上 `HYPHA_FORCE_CONF=1` 时才会重写 `api_key` 和 `url`。

## 通过软件包安装

`.deb` 和 `.rpm` 软件包与二进制文件发布在同一位置，见 [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS)：

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

软件包会安装示例配置。在 `/etc/hypha/hypha.yaml` 中设置 `api_key`，然后执行：

```bash
sudo systemctl start hypha-agent
```

通过软件包安装的 Agent 由包管理器更新；此时安装脚本会拒绝替换它。

## 检查

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

主机会在一分钟内出现在**基础设施**中。**设置 › Agent** 显示其版本、各采集器的状态和最近一次错误。

## Agent 默认采集的内容

- 每 15 秒采集系统指标：CPU、内存、交换分区、磁盘、I/O、网络、负载、进程。
- systemd 日志（`journalctl`），从上一次成功发送的位置继续。
- 每分钟一次进程和网络连接快照。
- 如果存在 `/var/run/docker.sock`，则采集 Docker 容器。
- 启动时采集软硬件清单，之后每 6 小时一次。
- 失败的 systemd 单元和延迟的定时器、待安装更新、时钟、证书、传感器，以及（在工具存在时）SMART 磁盘。
- 检测到的软件：PostgreSQL、MySQL、Redis、nginx、HAProxy、Postfix 以及其他[集成](/zh/docs/integrations/)。

所有设置都在 `/etc/hypha/hypha.yaml` 和 `/etc/hypha/conf.d/*.yaml` 中：参见[配置参考](/zh/docs/configuration/)。

## 权限与资源占用

- Agent 以 `root` 身份运行，以便读取所有日志和每个进程的 `/proc`。
- systemd 单元对其进行了加固：`/usr`、`/boot` 和 `/etc` 对它只读，`/home` 只读，`/tmp` 私有，禁止提权；它只写入 `/var/lib/hypha`。
- 低优先级（`Nice=10`，空闲 I/O 类别），并在失控时设有上限：一个核心的 25%，256 MB 内存。
- 如果服务器不可达，待发送数据会先存放在磁盘缓冲区（默认 256 MB），之后重新发送。

## 更新

- 脚本：再次运行安装命令；只有出现新版本时才会重启服务。
- 自动：设置 `auto_update: true` 后，Agent 会跟随**设置 › Agent** 中设定的目标版本，并校验每个二进制文件的签名。参见[机群与更新](/zh/docs/fleet/)。
- 软件包：下载新软件包后执行 `apt upgrade` 或 `dnf upgrade`。

## 卸载

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

配置（`/etc/hypha`）和状态（`/var/lib/hypha`）会保留。要彻底清除：`sudo rm -rf /etc/hypha /var/lib/hypha`。通过软件包安装的 Agent 用 `apt remove hypha-agent` 或 `dnf remove hypha-agent` 卸载。
