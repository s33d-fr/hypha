---
id: configuration
path: /zh/docs/configuration/
title: Agent 配置参考
nav: Agent 配置
section: 安装 Agent
order: 14
updated: 2026-12-04
description: hypha.yaml 和 conf.d 的所有配置项：密钥、服务器、标签、日志、进程、网络、检查、集成、SNMP、操作、更新。
lead: 一个主文件，在 conf.d 中追加配置，以及一条在重启前检查全部配置的命令。
---
## 配置存放位置

| 系统 | 主文件 | 追加配置 |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml`（600） | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | 容器内的 `/etc/hypha/hypha.yaml` | 挂载的 `/etc/hypha/conf.d/` |

读取规则：

- `conf.d/*.yaml` 文件在主文件之后按字母顺序读取，并逐键合并：对象会合并，列表会替换原列表，缺失的键保留原值。
- 变量 `HYPHA_API_KEY` 和 `HYPHA_URL` 优先于文件。
- 无法读取或无效的文件会使 Agent 停止：绝不会使用只读了一半的配置。未知的键只会产生警告。

每次重启之前：

```bash
sudo hypha-agent check-config
```

该命令显示合并后的配置（密钥已脱敏），并指出每个错误所在的源文件。

## 通用配置项

| 键 | 默认值 | 用途 |
|---|---|---|
| `api_key` | （必填） | 接入密钥，`hph_` 后跟 40 个字符 |
| `url` | `https://hypha.s33d.fr` | 接入服务器；自托管时填你自己的地址 |
| `hostname` | 系统名称 | 在 HYPHA 中显示的主机名 |
| `language` | `fr` | 本地日志、`hypha-agent status` 及其他命令的语言：22 个界面代码之一（`en`、`de`、`ja`…）；`HYPHA_LANG` 可覆盖此设置。发送至 HYPHA 的文本遵循每位用户的语言 |
| `tags` | `{}` | 添加到 Agent 发送的所有数据上的标签；键允许 `a-z 0-9 _ . - /` |
| `interval` | `15s` | 指标和检查的间隔（最小 1 秒） |
| `tls_skip_verify` | `false` | 仅在使用内部证书的自托管服务器上才关闭证书校验 |
| `proxy` | （空） | HTTP 代理；为空时使用变量 `HTTPS_PROXY` 和 `NO_PROXY` |
| `buffer.dir`、`buffer.max_mb` | `/var/lib/hypha/buffer`、`256` | 发送失败时使用的磁盘缓冲区；超出上限后最旧的数据被丢弃 |

## 日志

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

JSON 行会被解码：`message` 或 `msg` 成为消息，`level` 或 `severity` 成为状态，其余进入属性。消息在 32 KiB 处截断。要在服务器端减少数据量，另见[排除过滤器](/zh/docs/logs/#exclusion-filters-and-sampling)。

## 进程、网络、容器

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## 检查

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

HTTP 和 TCP 检查从主机发起：它们能看到内部地址。对于带历史记录和断言的定时测试，参见[拨测](/zh/docs/synthetics/)。

## 集成

每个集成在检测到其软件时会自动启用（`enabled: auto`），也可以强制启用（`true`）或关闭（`false`）。其状态显示在**设置 › Agent** 中：正常、未检测到、已禁用，或遇到的错误。每个集成在[集成](/zh/docs/integrations/)、[数据库](/zh/docs/databases/)、[SNMP](/zh/docs/snmp/)、[云](/zh/docs/cloud/)、[虚拟化](/zh/docs/virtualization/)、[Kubernetes](/zh/docs/kubernetes/)、[AI 与 GPU](/zh/docs/ai-and-gpu/)和[通用采集](/zh/docs/generic-collection/)页面中都有说明（`integrations.openmetrics`、`integrations.plugins`：列表，在各 `conf.d` 文件之间也会累加）。

### 多个实例

要读取同一集成的多个目标（ovhcloud、mysql、redis、memcached、rabbitmq、mongodb、opensearch、kubernetes、libvirt、proxmox、aws、scaleway、azure、gcp、ollama、phpfpm、varnish、squid、lighttpd、supervisord、pgbouncer、proxysql、clickhouse、couchdb、couchbase、zookeeper、ceph、openldap、powerdns、powerdns_recursor、keycloak、nexus、harbor、fluentd、wazuh、suricata），请提供 `instances` 列表。每个条目都有一个 `name`（小写字母、数字、`-` 和 `_`），以该集成的默认值为起点，并在各 `conf.d` 文件之间累加。其数据带有 `instance_name` 标签。

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## 应用指标与链路追踪

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

监听回环地址以外的地址会触发警告：这会把端口暴露给网络。

Syslog 接收（`syslog:`，默认关闭）在[通用采集](/zh/docs/generic-collection/#syslog-reception)中说明。

## 控制通道、更新、操作

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

操作默认关闭。无论列表如何设置，Agent 自身的服务都不会被触碰。具名脚本必须使用绝对路径，属于 root，且组和其他用户均不可写；它不带参数运行，输出上限为 64 KiB。参见[解释与修复](/zh/docs/explain-and-repair/)和[机群与更新](/zh/docs/fleet/)。

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

版本、配置文件和 SNMPv3 设置见 [SNMP](/zh/docs/snmp/) 页面。SNMP 密钥保留在 Agent 的配置中：绝不会发送到服务器。
