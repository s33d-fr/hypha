---
id: self-hosting
path: /zh/docs/self-hosting/
title: 自托管
nav: 自托管
section: 管理
order: 53
updated: 2026-11-21
description: 使用 Docker Compose 在你自己的服务器上安装 HYPHA（Libre 套餐）：环境要求、安装、账号、本地 AI、更新、备份。你的数据留在你手中。
lead: 与 hypha.s33d.fr 相同的软件，运行在你的机器上，免费且无限制。你的指标、日志和链路追踪都保留在你自己的 PostgreSQL 数据库中。
---
## 环境要求

- 一台 64 位 Linux 服务器（amd64 或 arm64），已安装 Docker 和 Docker Compose。
- 内存和磁盘取决于被监控主机的数量和日志保留期。
- 一个 DNS 名称及其 TLS 证书（`fullchain.pem`、`privkey.pem`），或者在试用时使用自签名证书（参见[在局域网中试用](#trial-on-a-local-network)）。只会发布 HTTPS 端口。

## 安装

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

填写 `.env`。四个必填的值：

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

安装证书，然后启动：

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

首次启动时，HYPHA 会创建数据库、组织（`HYPHA_ORG_NAME`）、管理账号（`HYPHA_ADMIN_LOGIN`，默认为 `admin`）以及六个基础监控器。打开 `HYPHA_PUBLIC_URL` 并登录。

然后在**设置 › 安装 Agent** 中安装 Agent：该命令从你的服务器下载 Agent，并将其连接到该服务器（`HYPHA_URL`）。

## 在局域网中试用

没有 DNS 名称或证书颁发机构时，使用针对服务器地址的自签名证书即可（此处为 `192.0.2.20`，请替换为你的地址）：

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

此时 `HYPHA_PUBLIC_URL` 为 `https://192.0.2.20`。你的浏览器在首次访问时会提示该证书有问题。**设置 › 安装 Agent** 页面能识别它：其命令会固定你的服务器公钥（`HYPHA_TLS_PIN`），安装程序以及之后的 Agent 在每次连接时都会校验该公钥。在 Windows 上，该命令使用 `curl.exe` 下载，它自 Windows Server 2019 和 Windows 10 1803 起内置。

要在不改动 Agent 的情况下更新该证书，请沿用同一个密钥：使用 `-key certs/privkey.pem`，而不是 `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`，然后执行 `docker compose restart nginx`。

## 套件包含什么

| 服务 | 作用 |
|---|---|
| `db` | PostgreSQL 18；数据保存在 `hypha-db` 卷中 |
| `migrate` | 更新数据库结构，然后停止 |
| `api` | HYPHA API 和 Agent 接入 |
| `worker` | 监控器、拨测、通知、数据库分区 |
| `nginx` | 界面、已签名的 Agent 二进制文件，唯一发布的端口（HTTPS） |

公开镜像：`registre-vm.s33d.fr/hypha/server` 和 `registre-vm.s33d.fr/hypha/web`，支持 amd64 和 arm64。

## 常用设置

| 变量 | 用途 |
|---|---|
| `HYPHA_SMTP_HOST`、`_PORT`、`_USER`、`_PASSWORD`、`_FROM`、`_SECURITY` | 通过邮件发送告警 |
| `HYPHA_OIDC_ISSUER`、`_CLIENT_ID`、`_CLIENT_SECRET` | OpenID Connect 登录，作为本地账号之外的补充；只有受邀账号才能进入 |
| `HYPHA_VAPID_PRIVATE_KEY`、`HYPHA_VAPID_SUBJECT` | 向手机和电脑发送推送通知：密钥由 `docker compose exec api python -m hypha vapid-key` 生成（参见[移动应用](/zh/docs/mobile-app/)）；为空时该渠道关闭 |
| `HYPHA_PUSH_RELAY` | HYPHA iPhone 和 Android 应用的通知：设为 `https://hypha.s33d.fr` 时经由 S33D 的中继发送，中继只收到设备票据和它无法读取的端到端加密通知；留空（默认）则关闭这些通知，应用中的登录和查看仍可使用 |
| `HYPHA_LLM_URL`、`HYPHA_LLM_MODEL` | 你的 Ollama 风格模型服务器（`api` 容器可访问）及其上的模型名称，用于故障解释和复盘；为空时该功能关闭 |
| `HYPHA_LLM_TIMEOUT_S` | 等待模型应答的最长时间，单位为秒（默认 90）；没有 GPU 时，小型模型需要数分钟才能读完故障上下文：请设为 600（在套件的 nginx 之后最大为 900） |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | 允许拨测和 webhook 访问内部地址 |
| `HYPHA_LOG_LEVEL` | 服务器日志级别 |
| `HYPHA_OTEL_ENDPOINT`、`HYPHA_OTEL_SAMPLE` | 服务器自身的链路追踪，通过某个 Agent 的 OTLP 中继发送 |

## 账号

自托管时，账号为本地账号。可在**设置 › 成员**中添加，也可通过命令行添加：

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## 更新

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

`migrate` 服务会在 API 重启之前运行迁移。该套件提供已签名的 Agent 二进制文件及其签名：你的 Agent 从你的服务器更新（参见[机群与更新](/zh/docs/fleet/)）。

## 备份

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## 许可证

服务端和界面以 **AGPL v3** 许可证发布，Agent 以 **Apache 2.0** 许可证发布。Libre 套餐没有限制，也不计费。带有保障响应时间的支持包含在托管服务的 Entreprise 套餐中。
