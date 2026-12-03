---
id: integrations
path: /zh/docs/integrations/
title: 系统、Web 和邮件集成
nav: 系统、Web 和邮件
section: 集成
order: 20
updated: 2026-12-02
description: "HYPHA Agent 集成：nginx、Apache、HAProxy、IIS、BIND、Postfix、Dovecot、rspamd、Exchange、OpenVPN、fail2ban、SSH、Wazuh、Suricata、证书、SMART、传感器、时钟、更新、systemd 定时器、VirtualBox、Btrfs、NFS。"
lead: Agent 能识别已安装的软件并采集其指标，指标名称与 Datadog 兼容。大多数集成会自动启用。
---
## 工作原理

- `enabled: auto`：首次成功读取后，集成自动启用。软件不存在时：状态为“未检测到”，不做检查，每 10 分钟重试一次。
- `enabled: true` 强制启用集成，`enabled: false` 关闭它。
- 每个集成都会发布一个 `<name>.can_connect` 检查；即使工具缺失，也绝不会拖垮 Agent。
- 每个集成的状态显示在**设置 › Agent** 中。

设置项位于[配置](/zh/docs/configuration/)中的 `integrations.<name>` 之下。数据库有单独的页面：[数据库](/zh/docs/databases/)。

## Web 服务器与负载均衡器

| 集成 | 来源 | 主要指标 | 启用方式 |
|---|---|---|---|
| `nginx` | `stub_status` 页面 | `nginx.requests`、`nginx.connections.active`、`.reading`、`.writing`、`.waiting` | `enabled: true` 和 `url` |
| `apache` | `mod_status`（`?auto`） | `apache.net.hits`、`.request_per_s`、`.bytes_per_s`、`apache.performance.busy_workers`、`.idle_workers`、`apache.conns_total` | auto |
| `haproxy` | 管理套接字（`show stat`）或 CSV 页面 | `haproxy.frontend.*`、`haproxy.backend.*`、`haproxy.server.*`、`haproxy.backend_up`、`haproxy.server.up` | auto |
| `iis`（Windows） | 性能计数器 | `iis.requests_per_s`、`iis.current_connections` | auto |

对于 nginx，请仅向回环地址开放状态页面：

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

nginx、Apache 和 HAProxy 的访问日志在到达时即被解析：方法、路径、HTTP 状态码、耗时、客户端地址。参见[日志](/zh/docs/logs/#parsing-on-arrival)。

PHP-FPM、Varnish、Squid、Lighttpd、Gunicorn 和 Supervisor，以及 PowerDNS、OpenLDAP、Keycloak、Nexus、Harbor、ZooKeeper 和 Ceph，都有专用探针：参见[应用与服务](/zh/docs/applications-and-services/)。

Jenkins、GitHub（以及 GitHub Enterprise Cloud）、Zot 镜像仓库和 Odoo：参见 [CI、代码托管与业务应用](/zh/docs/ci-forges-and-business-apps/)。

## DNS

`bind` 读取 JSON 统计通道（`statistics-channels { inet 127.0.0.1 port 8053; };`），否则读取 `rndc status`。指标：按类型统计的 `bind.queries`、`bind.responses.nxdomain`、`bind.responses.servfail`、每个区域的 `bind.zone.serial`、`bind.recursive_clients`。

Pi-hole、AdGuard Home 和 Unbound，以及 Caddy、MinIO、Mosquitto、Proxmox Backup Server、Borg 和 restic，有各自的页面：[网络、存储与备份](/zh/docs/network-storage-backups/)。

Freebox 和 Livebox（只读读取路由器）以及主机防御（监听端口、认证失败、Web 探测）有各自的页面：[路由器与防御](/zh/docs/boxes-and-defense/)。

## 邮件

| 集成 | 来源 | 指标与检查 |
|---|---|---|
| `postfix` | `postqueue -j` 和投递日志 | 按队列（active、deferred、hold、incoming）统计的 `postfix.queue.size`、`postfix.delivery.sent`、`.deferred`、`.bounced` |
| `dovecot` | `doveadm stats dump`、`doveadm who` | `dovecot.auth.success`、`.failures`、`dovecot.connections` |
| `rspamd` | 本地 `/stat` 页面 | `rspamd.messages.scanned`、`.learned`、`.spam`、`.ham`、按动作统计的 `rspamd.actions`、`rspamd.connections` |
| `exchange`（Windows） | 性能计数器 | 按传输队列库统计的 `exchange.queue.<state>`、`exchange.database.mounted`（及检查）、`exchange.imap.connections`；针对有害邮件和挂起邮件的检查 |

要端到端检查邮件（SMTP 欢迎信息、IMAP、发送后取回、SPF、DKIM、DMARC、黑名单），参见[邮件拨测](/zh/docs/synthetics/#mail)。

## 安全与访问

- `openvpn`：状态文件（服务器端：已连接客户端；客户端：隧道吞吐量）：`openvpn.clients.connected`、`openvpn.client.bytes_in`、`.bytes_out`。文件冻结 10 分钟会使 `openvpn.can_connect` 变为严重。
- `fail2ban`：`fail2ban-client status`，每 5 分钟读取一次：按 jail 统计的 `fail2ban.banned`、`fail2ban.failed`。
- 认证日志：`sshd`、`sudo`、`su` 和 `fail2ban` 的日志行在到达时被分析（`evt.name`、`evt.outcome`、`usr.name`、`network.client.ip`）。“SSH 暴力破解攻击”模板依赖于它们。
- `ssh`：SSH 服务器的可用性和欢迎信息，不做认证（Agent 读取欢迎信息，发送自己的信息后关闭连接；服务器会记录一个在认证前被关闭的连接）。每个目标一个 `ssh.can_connect` 检查：端口无响应或不使用 SSH 协议时为严重，欢迎信息与 `expect_banner` 不匹配或宣告协议 1 时为警告；指标 `ssh.response_time`。在提供目标之前不会启用：

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`：Wazuh 管理器的 REST API（端口 55000），使用持有 `readonly` 角色的 API 账号（`url`、`username`、`password`，对于其自签名证书使用 `insecure: true`）。管理器守护进程（`wazuh.manager.daemons`：analysisd、remoted、wazuh-db、modulesd 等停止时为严重）、按连接状态统计的 Agent（`wazuh.agents`，`status` 标签）、已接收、已处理和已丢弃的事件、已写入的告警、analysisd 和 remoted 的队列使用率、remoted 会话数和字节数。
- `suricata`：`eve.json` 文件（默认 `/var/log/suricata/eve.json`），随其增长持续跟踪：最新的 `stats` 记录（已捕获和已丢弃的数据包、丢包占比 `suricata.capture.drop_rate`、解码、流、TCP、检测、按应用协议统计的流、内存），以及按严重程度和动作统计的告警（`suricata.alerts`）。`suricata.can_read` 检查：最新的 `stats` 记录早于 `stale_after`（5 分钟；Suricata 已停止，或 `eve-log` 类型中缺少 `stats`）时为严重。首次读取时，只读取文件的最后 4 MiB。

## 证书

`x509` 监控主机上安装的证书：`tls.cert.days_left` 和 `tls.cert.expiry` 检查（少于 21 天为警告，少于 7 天为严重），每小时读取一次。

- 默认读取的路径：`/etc/letsencrypt/live/*/cert.pem`、`/etc/ssl/*/fullchain.pem`。
- 自动发现（`discover`，默认开启）：Apache、nginx、Postfix、Dovecot 和 HAProxy 所声明的证书。
- Windows：计算机存储（`stores: [My]`），不包括已被更新证书取代的证书，以及已过期超过 30 天的证书。

界面中的**证书**页面汇集了 Agent 和拨测采集到的所有证书，按到期时间排序。

## 硬件与系统

| 集成 | 来源 | 指标与检查 |
|---|---|---|
| `smart` | `smartctl`，每 30 分钟一次，不会唤醒休眠的磁盘 | `smart.health`、`.temperature`、`.reallocated_sectors`、`.power_on_hours`、`.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`、`system.fan.rpm` |
| `ntp` | `chronyc`、`timedatectl` 或 `ntpq`；Windows 上为 `w32tm` | `ntp.offset`、`ntp.in_sync` 检查 |
| `updates` | 包管理器缓存（不执行 `apt update`），每小时读取一次 | `system.updates.pending`、`.security`、`system.reboot_required`；Windows：`windows.updates.pending` 检查 |
| `systemd_timers` | `systemctl` | `systemd.timer` 检查：上次运行失败时为严重，活动定时器两个周期未运行时为警告 |
| `virtualbox` | 各账号的 `VirtualBox.xml` 和进程 | `virtualbox.vms.running`、`.total`，针对自动启动虚拟机的 `virtualbox.vm.running` 检查 |
| `btrfs` | `/sys/fs/btrfs`（错误计数器：内核 5.14 及更高版本，否则使用 `btrfs device stats`） | 每个已挂载的文件系统：`btrfs.allocated`、`.used`、按类型（`usage_type`）和配置（`replication_type`）统计的 `.usage`、`btrfs.unallocated` 和 `.unallocated.pct`、`btrfs.device.errors`；`btrfs.health` 检查：设备缺失时为严重，错误计数器不为零时为警告 |
| `nfs` | 客户端：`/proc/1/mountstats`；服务器端：`/proc/net/rpc/nfsd` | 客户端，按挂载点：操作数、读写字节数、平均往返时间和执行时间、重传、超时、使用率；`nfs.mount` 检查（`statfs` 在 `timeout`（5 秒）内无响应时为严重：挂载点挂起）。服务器端：nfsd 线程、RPC 调用和错误调用、字节数、按版本统计的操作、导出；`nfs.server` 检查 |

容器中的 NFS 服务器会把统计数据保存在自己的网络命名空间中：`integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`。`nfs.mounts` 用于限定被跟踪的挂载点（匹配模式）。

## 进程、端口和页面

即使没有任何专门的集成，Agent 也可以检查：

- 某个进程是否存在（`checks.processes`）：`process.up` 检查和 `process.count` 指标；
- 一个 HTTP 页面（`checks.http`）或一个 TCP 端口（`checks.tcp`），从主机的网络发起。

## 你自己的指标

Agent 在 `127.0.0.1:8125/udp` 上监听 DogStatsD 格式的 StatsD，按 15 秒聚合，并将所有数据作为常规指标发送：

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

对于已经发布 OpenMetrics 指标的应用、检查脚本或程序（插件），或通过 syslog 发送的日志，参见[通用采集](/zh/docs/generic-collection/)。

计数器（`c`）变为求和，仪表（`g`）变为数值，计时器（`ms`、`h`）变为分布（`.avg`、`.max`、`.p50`、`.p95`、`.p99`、`.count`）。关于 OpenTelemetry 指标，参见[链路追踪](/zh/docs/traces/)。
