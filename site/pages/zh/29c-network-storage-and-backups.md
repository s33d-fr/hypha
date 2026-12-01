---
id: network-storage-backups
path: /zh/docs/network-storage-backups/
title: "自托管的网络、存储与备份：Pi-hole、AdGuard Home、Unbound、Caddy、MinIO、Mosquitto、Proxmox Backup Server、Borg、restic"
nav: 网络、存储与备份
section: 集成
order: 29
updated: 2026-11-21
description: 用 HYPHA 监控自托管的网络和数据服务：Pi-hole 和 AdGuard Home（DNS 过滤）、Unbound、Caddy、MinIO、Mosquitto MQTT 代理、Proxmox Backup Server、Borg 和 restic（最近一次备份的时间）。
lead: DNS 查询与拦截、上游服务器、对象存储容量、MQTT 客户端，尤其是每个备份组或仓库最近一次备份的时间和状态，全部只读。
---
## 概览

| 软件 | 采集方式 | 启用方式 | 命名空间 | 测试版本 |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST API（`/api`） | 存在 `/etc/pihole` 时自动启用，或设置 `password` | `pihole.*` | Pi-hole 6.6（FTL 6.9） |
| AdGuard Home | `/control` API（Web 界面账号） | 设置 `username` 和 `password` 后 | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | 存在 `/etc/unbound/unbound.conf` 时自动启用 | `unbound.*` | Unbound 1.26.2（Debian 13） |
| Caddy | 管理 API（`:2019`）+ OpenMetrics 配置文件 `caddy` | 探针在 `127.0.0.1:2019` 上自动启用；配置文件需声明 | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics 配置文件 `minio` 和 `minio_bucket` | 需声明 | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | 通过 MQTT 3.1.1 读取 `$SYS` 主题 | 存在 `/etc/mosquitto` 时自动启用，或设置 `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API（`:8007`），带 Audit 角色的令牌 | 设置令牌后 | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json`（以及 `borg info`） | 声明仓库后 | `borg.*` | Borg 1.4.4（服务器 1.4.0） |
| restic | `restic snapshots --json`（以及 `restic stats`） | 声明仓库后 | `restic.*` | restic 0.18.1，rest-server |

每个软件都在 S33D 测试环境中以容器运行，并使用真实数据：真实的 DNS 查询、真实的备份，随后人为制造故障（备份中断、数据块损坏、上游服务停止）。这些探针接受**实例**（`instances:`，每个额外的服务器一个具名条目）和**固定标签**（`tags:`），这些标签会加到它们所有的指标和检查上。绝不会向这些软件写入任何内容。

## Pi-hole

Pi-hole 6 在其 Web 服务器上提供 REST API（默认端口 80 和 443）。请创建一个**应用密码**（Settings › Web interface / API › Configure app password）：它跳过双因素认证，并且可以在不改动界面密码的情况下删除。

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent 在首次采集时打开一个会话，在 Pi-hole 接受它期间一直保持，并在停止时关闭：Pi-hole 会限制打开的会话数量。没有设置密码的 Pi-hole 无需 `password` 即可读取。

| 指标 | 含义 |
|---|---|
| `pihole.queries.total`、`.blocked`、`.cached`、`.forwarded`、`.unique_domains` | 过去 24 小时内（FTL 滑动窗口） |
| `pihole.queries.percent_blocked` | 被拦截查询的占比（%） |
| `pihole.queries.frequency` | 每秒查询数（FTL 近期平均值） |
| `pihole.queries.by_status`（`status`）、`pihole.queries.by_reply`（`reply`） | 按处理方式（gravity、缓存、转发等）和按应答统计的查询 |
| `pihole.clients.active`、`pihole.clients.total` | 客户端 |
| `pihole.gravity.domains_blocked`、`pihole.gravity.age` | 列表中的域名、距上次列表更新的秒数 |
| `pihole.blocking.enabled` | 拦截开启时为 1 |
| `pihole.messages`、`pihole.messages.by_type` | FTL 警告（Tools › Diagnosis） |
| `pihole.updates_available` | Pi-hole 报告有更新版本的组件（core、web、FTL） |

检查：`pihole.can_connect` 和 `pihole.blocking`（警告：拦截已禁用，附带剩余时间；严重：拦截失败）。

## AdGuard Home

Agent 使用 Web 界面账号，通过基本认证读取 `/control/status`、`/control/stats` 和 `/control/filtering/status`。它绝不会调用 `/control/version.json`（该接口会查询 AdGuard 的服务器），也不会调用任何写入路由。

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| 指标 | 含义 |
|---|---|
| `adguard.queries`、`.queries.blocked`、`.queries.percent_blocked` | 在 AdGuard Home 的统计窗口内（默认 24 小时） |
| `adguard.queries.safebrowsing`、`.safesearch`、`.parental` | 被安全浏览、安全搜索、家长控制替换的应答 |
| `adguard.processing_time` | 平均处理时间（毫秒） |
| `adguard.upstream.responses`、`adguard.upstream.avg_time`（`upstream`） | 每个上游服务器的应答数和平均时间（毫秒） |
| `adguard.filter.rules`、`adguard.filter.age`（`filter`） | 每个已启用列表的规则数和存在时间（秒） |
| `adguard.filters.enabled`、`.rules`、`.empty`、`.oldest_update_age` | 已启用的列表、规则总数、空的或从未下载的列表、最旧的更新 |
| `adguard.running`、`adguard.protection_enabled`、`adguard.filtering.enabled` | 1/0 |

检查：`adguard.can_connect` 和 `adguard.protection`（警告：保护已禁用；严重：DNS 服务器已停止）。

## Unbound

启用控制通道（Debian 软件包已通过 Unix 套接字启用），最好同时启用扩展统计：

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

Agent 每 30 秒运行一次 `unbound-control stats_noreset`，不经过 shell：计数器不会被重置。计数器给出每个间隔的差值；如果其他工具读取 `stats`（会重置），则会丢失一个间隔。

- 计数器：`unbound.num.queries`、`.cachehits`、`.cachemiss`、`.prefetch`、`.expired`、`.recursivereplies`、`unbound.num.answer.rcode`（`rcode`）、`unbound.num.query.type`（`query_type`）、`unbound.num.answer.secure`、`.bogus`、`unbound.num.rrset.bogus`、`unbound.requestlist.exceeded`、`.overwritten`、`unbound.unwanted.queries`、`.replies`、`unbound.num.query.tcp`、`.tls`、`.https`、`.ipv6`。
- 仪表值：`unbound.cache.hit_rate`（%）、`unbound.requestlist.avg`、`.max`、`.current`、`unbound.recursion.time.avg`、`.median`（秒）、`unbound.time.up`、`unbound.mem.cache.rrset`、`.message`、`unbound.msg.cache.count`、`unbound.rrset.cache.count`、`unbound.infra.cache.count`、`unbound.key.cache.count`。

检查 `unbound.can_connect`：`unbound-control` 失败（Unbound 已停止、控制通道已禁用、密钥不可读）时为严重。

## Caddy

Caddy 在其管理 API 上提供 Prometheus 指标（`/metrics`，端口 2019）。HTTP 服务器指标需要全局选项 `metrics`：

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

配置文件 `caddy`：`caddy.http.requests`、`caddy.http.requests_in_flight`、`caddy.http.request_errors`（按 `server` 和 `handler`）、`caddy.http.request.duration`（直方图：按 `code` 统计的 `.count` = 每个状态码的响应数、`.p95` 等）、`caddy.http.response.duration`、`caddy.http.request.size`、`caddy.http.response.size`、`caddy.reverse_proxy.upstream.healthy`（按 `upstream` 为 1/0）、`caddy.config.last_reload_successful`、`caddy.config.last_reload_success_timestamp`、`caddy.process.resident_memory`、`caddy.go.goroutines`。

`caddy` 探针只读取（GET）`/config/apps/http/servers`（`caddy.servers`、`caddy.routes`）和 `/reverse_proxy/upstreams`（`caddy.upstream.requests`：进行中的请求，`caddy.upstream.fails`：被被动健康检查计入的失败，`caddy.upstreams`、`caddy.upstreams.failing`）。检查 `caddy.can_connect`。管理 API 绝不能对网络开放。

## MinIO

MinIO 在 `/minio/v2/metrics/cluster`（集群）和 `/minio/v2/metrics/bucket`（按存储桶）上提供其指标。请创建 MinIO 的 Prometheus 令牌，然后把 `bearer_token` 的值存入仅 Agent 可读的文件：

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

没有令牌时，MinIO 返回 403，除非设置 `MINIO_PROMETHEUS_AUTH_TYPE=public`。在集群中，一个 Agent 就够了（集群端点会汇总每个节点；`server` 标签）。

- 健康状况：`minio.cluster.health.status`（1 = 健康）、`minio.cluster.nodes.online`、`.offline`、`minio.cluster.drives.online`、`.offline`、`.total`、`minio.cluster.erasure_set.healing_drives`、`.online_drives`、`.status`、`.write_quorum`（`pool`、`set`）。
- 容量：`minio.cluster.capacity.usable.free`、`.total`、`minio.cluster.capacity.raw.free`、`.total`（字节）。
- 使用情况（在 MinIO 扫描器第一次运行之后）：`minio.cluster.usage.objects`、`.bytes`、`.versions`、`minio.cluster.buckets`；按存储桶：`minio.bucket.usage.bytes`、`.objects`、`minio.bucket.requests`、`minio.bucket.traffic.received`、`.sent`（`bucket`）。
- S3 API：`minio.s3.requests`（`api`）、`minio.s3.requests.errors`、`.4xx_errors`、`.5xx_errors`、`.inflight`、`.waiting`、`minio.s3.requests.rejected.auth`、`.invalid`、`.timestamp`、`.header`、`minio.s3.traffic.received`、`.sent`。
- 节点：`minio.node.uptime`、`minio.node.process.resident_memory`、`minio.node.fd.open`、`.limit`。

MinIO 不再发布其免费版的镜像或二进制文件：测试所用的版本是从其官方源码构建的。

## Mosquitto

Agent 通过 MQTT 3.1.1 连接到代理，以 QoS 0 订阅 `$SYS/broker/#`，读取保留的值，然后断开连接：它绝不会发布消息。请给它一个只读取 `$SYS` 的账号：

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- 仪表值：`mosquitto.clients.connected`、`.disconnected`、`.total`、`.expired`、`mosquitto.subscriptions`、`mosquitto.retained_messages`、`mosquitto.messages.stored`、`mosquitto.store.messages.count`、`.bytes`、`mosquitto.heap.current`、`.maximum`、`mosquitto.connections.sockets`、`mosquitto.uptime`、`mosquitto.load.connections.1min`、`mosquitto.load.messages.received.1min`、`.sent.1min`。
- 计数器（每个间隔的差值）：`mosquitto.messages.received`、`.sent`、`mosquitto.publish.messages.received`、`.sent`、`.dropped`、`mosquitto.publish.bytes.received`、`.sent`、`mosquitto.bytes.received`、`.sent`。

检查 `mosquitto.can_connect`：账号被拒绝（CONNACK 4 或 5）、订阅被 ACL 拒绝，或没有收到任何 `$SYS` 主题（`sys_interval 0`）。

## Proxmox Backup Server

请创建一个用户和一个拥有 **Audit** 角色的 API 令牌，路径为 `/`，同时授予用户和令牌（令牌的权限是两者的交集）：

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

绝不会读取订阅信息。每次采集时：

- 数据存储：`proxmox_backup.datastore.total`、`.used`、`.avail`、`.usage`（%）、`.days_until_full`（PBS 的估算值）、`.chunks`、`.bad_chunks`、`.gc_pending`、`.dedup_factor`、`.groups`、`.last_backup.age`（`datastore`）。
- 备份组（虚拟机、容器、主机；所有命名空间）：`proxmox_backup.group.last_backup.age`（距上次备份的秒数）和 `proxmox_backup.group.snapshots`，标签 `datastore`、`backup_type`、`backup_id`、`pbs_namespace`。
- 校验（每 15 分钟）：`proxmox_backup.datastore.snapshots`、`.snapshots.verify_failed`、`.snapshots.unverified`。
- 自上次采集以来失败的任务：`proxmox_backup.tasks.failed`（`pbs_task`），每个任务一个事件。
- 服务器：`proxmox_backup.node.cpu`、`.memory.used`、`.memory.total`、`.root.used`、`.root.total`、`.uptime`、`.load.1`。

检查：`proxmox_backup.can_connect`、`proxmox_backup.datastore`（严重：数据存储出错）、`proxmox_backup.job`（每个校验、清理、同步和垃圾回收任务的最近一次运行；失败时为严重）、`proxmox_backup.backup`（每个备份组在 7 天内的最近一次备份任务，每 5 分钟重新读取：失败时为严重，下一次成功后即清除）。

## Borg 和 restic

Agent 运行机器上已安装的工具，不经过 shell，并且**不加锁**：`borg --bypass-lock`、`restic --no-lock`。正在进行的备份、清理或检查绝不会被监控阻碍或延迟。每个仓库每 15 分钟重新读取一次。

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- 口令绝不会出现在命令行或可见的环境变量中：Borg 通过其标准输入获取口令（`BORG_PASSPHRASE_FD=0`），restic 自己读取其 `--password-file`。对组或所有人开放的、或不属于 root 的口令、密码或地址文件会被拒绝。
- `env:` 用于传递不含机密的变量（例如指向仅 root 可读文件的 `AWS_SHARED_CREDENTIALS_FILE`）；仓库地址中包含密码会被拒绝（请使用 `repository_file`）。
- 在 systemd 下，该工具运行在它自己的、有资源限制的单元中（512 MiB、半个核心、低 I/O 优先级、受 `timeout` 限制）：大型仓库不会给 Agent 造成负担。Borg 把其工作目录保存在 `/var/lib/hypha/borg`。
- 面对不可达的服务器，restic 会重试数分钟：采集在 `timeout` 时停止，检查变为严重。

| 指标 | 含义 |
|---|---|
| `borg.last_archive.age` | 距最近一个完整归档开始的秒数 |
| `borg.archives`、`borg.checkpoints` | 完整归档、检查点（`.checkpoint`） |
| `borg.repository.last_modified.age` | 距仓库最近一次写入的秒数 |
| `borg.repository.unique_csize`、`.unique_size`、`.total_size` | 设置 `stats: true` 时：存储大小（去重并压缩后）、去重后大小、总大小 |
| `restic.last_snapshot.age` | 距最近一个快照的秒数 |
| `restic.snapshots`、`restic.host.last_snapshot.age`（`restic_host`） | 快照数、每台机器最近一个快照的存在时间 |
| `restic.last_snapshot.files`、`.bytes`、`.added`、`.duration` | 最近一个快照（restic 0.17 或更高版本） |
| `restic.repository.size`、`.uncompressed_size`、`.compression_ratio` | 设置 `stats: true` 时 |

标签 `repository`（仓库的 `name`）。检查：`borg.can_connect` 和 `restic.can_connect`（仓库可读，否则为严重：服务器不可达、口令被拒绝、文件保护不当）、`borg.backup`（警告：最近一次备份中途停止，即存在比最近一个完整归档更新的检查点；严重：没有归档）以及 `restic.backup`（严重：没有快照）。

## 监控器模板

- **DNS**：Pi-hole 不可达、Pi-hole 拦截已禁用、Pi-hole 拦截列表过旧、Pi-hole 警告、AdGuard Home 不可达、AdGuard Home 保护已禁用、过旧或为空的过滤列表、Unbound 不可达、Unbound SERVFAIL 应答、被 Unbound 丢弃的查询、无效的 DNSSEC 应答。
- **Web**：Caddy 管理 API 不可达、Caddy 上游宕机、Caddy 配置重载失败、Caddy 5xx 响应。
- **存储**：MinIO 集群不健康、MinIO 磁盘或节点离线、正在修复的磁盘、MinIO 剩余空间不足、S3 API 5xx 错误。
- **消息队列**：Mosquitto 不可达、被丢弃的 MQTT 消息、缺失的 MQTT 客户端。
- **备份**：Proxmox Backup Server 不可达、数据存储不可用或即将占满、PBS 备份失败、PBS 任务失败、快照校验失败、Borg 或 restic 仓库不可读、Borg 最近一次备份中断、没有快照的 restic 仓库，以及 PBS（按备份组）、Borg 和 restic（按仓库）的**最近一次备份过旧**，阈值以小时为单位（默认 48 小时为严重，26 小时为警告）。

## 现成的仪表板

**仪表板 › 目录**：Pi-hole、AdGuard Home 和 Unbound（**DNS** 系列）、Caddy（**Web**）、MinIO（**存储**）、Mosquitto（**消息队列**）、Proxmox Backup Server、Borg 和 restic（**备份**）。

## 未测试的内容

- 多节点 MinIO 集群（在一个节点和一块磁盘上测试）以及磁盘修复。
- Proxmox Backup Server：两台服务器之间的同步、磁带、可移动数据存储和命名空间（通过 API 读取，未做真实测试）。
- 通过 HTTPS 和双因素认证访问的 Pi-hole 6；位于反向代理之后的 AdGuard Home。
- 通过 TLS（`mqtts://`）访问的 Mosquitto；其他 MQTT 代理（EMQX、HiveMQ：它们的 `$SYS` 主题不同）。
- Borg 2（新格式和新命令）；位于 S3 或 SFTP 上的 restic 仓库。
