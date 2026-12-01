---
id: applications
path: /zh/docs/applications-and-services/
title: "应用与服务：PHP-FPM、Varnish、Squid、Gunicorn、PowerDNS、OpenLDAP、Keycloak、Nexus、Harbor、Ceph……"
nav: 应用与服务
section: 集成
order: 27
updated: 2026-11-20
description: "HYPHA Agent 针对 PHP-FPM、Gunicorn、Varnish、Squid、Lighttpd、Supervisor、Fluentd、PowerDNS（权威服务器和 Recursor）、OpenLDAP、Keycloak、Sonatype Nexus、Harbor、ZooKeeper 和 Ceph 的专用探针：设置、权限、指标和检查。"
lead: 每个软件都通过其原生接口（状态页面、管理套接字、统计命令、REST API）以只读方式读取。
---
## 原则

这些探针遵循其他集成的规则（[系统、Web 和邮件](/zh/docs/integrations/)）：在 `auto` 模式下，如果软件在其常用地址上有响应，探针会自动启用；需要账号、密钥或没有默认地址的探针，只有在提供相应信息后才会启动。一旦发现过该软件，如果它停止响应，其 `<name>.can_connect` 检查会变为严重。累计计数器会转换为每个间隔内的差值。同一探针的多个目标通过 `instances` 声明（[配置](/zh/docs/configuration/)）。

每个探针都有各自的[监控器模板](/zh/docs/monitors/)和现成的仪表板（**仪表板 › 目录**）。

## PHP-FPM

Agent 直接通过 FastCGI 与进程池套接字通信并读取其状态页面：无需在 Web 服务器中开放任何页面。在没有任何设置时，会读取每一个 `/run/php/php*-fpm.sock` 或 `/run/php-fpm/*.sock` 套接字，每个套接字对应一个进程池。在每个进程池的配置中：

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

指标（`pool` 标签）：活动、空闲和总进程数、繁忙占比（`php_fpm.processes.usage`）、监听队列（`php_fpm.listen_queue.size`）、已接受和慢请求、达到 `pm.max_children` 上限（`php_fpm.processes.max_reached`）。检查 `php_fpm.can_connect` 和 `php_fpm.can_ping`。没有状态页面的进程池会保持“未激活”（`hypha-agent status` 会说明），不会告警。

## Gunicorn

Agent 在 `/proc` 中识别 Gunicorn 主进程（安装了 setproctitle 时进程标题为 `gunicorn: master [name]`，否则取 `--name` 或命令行中的 WSGI 模块），并统计其工作进程，区分繁忙或空闲（`gunicorn.worker_processes`，`app` 和 `state` 标签）。检查 `gunicorn.is_running`：已发现过（或列在 `apps` 中）的应用没有主进程或没有工作进程时为严重。

请求数据来自 Gunicorn 原生的 StatsD，由 Agent 接收：

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Gunicorn 的 StatsD 指标：`gunicorn.requests`、`gunicorn.request.duration`、`gunicorn.request.status.<code>`、`gunicorn.workers`、`gunicorn.log.error`。

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

使用 `varnishstat -j`（Varnish 6.5 及更高版本的格式，以及更早的格式），并通过 `varnishadm backend.list -j` 读取后端健康状况。对于容器中的 Varnish 或具名实例：

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

指标：客户端请求、缓存命中、透传和未命中、命中率（`varnish.cache_hit_rate`）、对象、过期和逐出（`varnish.n_lru_nuked`）、被丢弃的会话、工作线程、连接、每个后端的请求和失败、已用和空闲存储。每个后端一个 `varnish.backend_healthy` 检查（探测失败时为严重）。如果无法访问 `varnishadm` 的密钥，则不读取后端健康状况，其余部分继续工作。

## Squid

Squid 在其自身端口上提供的缓存管理页面（`http://127.0.0.1:3128/squid-internal-mgr/counters` 和 `info`）；在本机上使用默认配置（`http_access allow localhost manager`）即可。如果设置了 `cachemgr_passwd`，则将其作为 `password` 提供。

指标：客户端请求、命中、错误、与客户端和服务器交换的 KiB 数、命中率（`squid.cachemgr.client_http.hit_rate`）、被中止的请求、客户端、已用和最大文件描述符、存储。

## Lighttpd

`mod_status` 页面（`status.status-url = "/server-status"`），以 `?auto` 方式读取。由于主机的 80 端口通常属于 Apache 或 nginx，因此需要指定地址：

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

指标：请求和字节数（总量、每秒）、活动和空闲连接、运行时间。

## Supervisor

Supervisor 的 XML-RPC API，通过 `[unix_http_server]` 的 Unix 套接字（会自动在 `/run/supervisor.sock`、`/var/run/supervisor.sock` 等位置查找）或 `[inet_http_server]`（`url: http://127.0.0.1:9001/RPC2`、`username`、`password`）。位于 `/tmp` 下的套接字对 Agent 不可见（其 systemd 单元的 `PrivateTmp`）：请把它放在 `/run` 下。

每个程序一个 `supervisord.process.status` 检查：RUNNING 为正常，STARTING 为未知，STOPPED 为警告，FATAL、EXITED 和 BACKOFF 为严重，并附带 Supervisor 给出的原因。指标：按状态统计的程序数、每个程序的运行时间。

## Fluentd

Fluentd 的 `monitor_agent` 插件：

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

按插件（`plugin_id`、`type`、`plugin_category` 标签）：排队的数据块和字节数、缓冲区剩余空间（`fluentd.buffer_available_buffer_space_ratios`）、重试、已发出和已写入的记录、回滚、缓慢的刷新。请为每个插件命名（`@id`）：否则其标识符会在 Fluentd 每次重启时改变。

## PowerDNS

内置 Web 服务器的 API，使用 API 密钥（`webserver=yes`、`api=yes`、`api-key=…`）。两个探针：`powerdns`（权威服务器，端口 8081）和 `powerdns_recursor`（端口 8082）。

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

权威服务器：UDP 和 TCP 查询、应答、延迟、数据包缓存和查询缓存（命中率）、SERVFAIL、超时、损坏的数据包、队列、签名。Recursor：问题、出站查询、按延迟区间统计的应答、缓存和命中率、SERVFAIL、NXDOMAIN、超时、并发查询、延迟。检查 `powerdns.authoritative.security_status` 和 `powerdns.recursor.security_status`：PowerDNS 建议升级时为警告，版本存在漏洞时为严重。

## OpenLDAP

slapd 的 `cn=Monitor` 数据库：连接、按类型统计的已发起和已完成的操作、已发送的字节和条目、线程（`openldap.threads`，`status` 标签）、读写等待者、运行时间。必须在 slapd 中声明 `monitor` 数据库，并授予 Agent 账号读取权限：

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

管理端口上的健康状况（`KC_HEALTH_ENABLED=true`、`/health/ready`，包含数据库）以及通过管理 API 读取的会话。对于会话，需要 `master` realm 中启用了“Service accounts roles”的机密客户端，其服务账号拥有所读取的每个 realm 的 `<realm>-realm` 客户端的 `view-realm` 和 `view-users` 权限：

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

指标：`keycloak.health.ready`、按 realm 和客户端统计的活动和离线会话、按 realm 统计的用户。检查 `keycloak.can_connect`（DOWN：严重，并附带失败的检查）和 `keycloak.admin_api`。Keycloak 的 JVM 和 HTTP 指标仅以 Prometheus 格式发布（`/metrics`）：请使用 [OpenMetrics 读取器](/zh/docs/generic-collection/)读取它们。

## Sonatype Nexus

REST API：无需账号即可读取可用性（`/service/rest/v1/status`）和可写性（`nexus.writable`，只读时为严重）；使用角色拥有 `nx-metrics-all` 和 `nx-blobstores-read` 权限的账号时：系统健康检查（`nexus.health`，有检查失败时为警告并列出失败检查的名称）、JVM 堆、线程、按类别统计的 HTTP 请求和响应、延迟、blob 存储的大小和剩余空间。

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0：每个组件（`harbor.component`，无需账号）和整体（`harbor.status`）的健康状况、版本和只读标志；使用管理员账号时：项目、仓库、已用存储、镜像仓库磁盘（`harbor.disk.usage`）。

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

在 `127.0.0.1:2181` 上使用四字命令 `mntr` 和 `ruok`。自 ZooKeeper 3.5 起，它们必须列在 `4lw.commands.whitelist=mntr,ruok,srvr` 中（官方 Docker 镜像中为 `ZOO_4LW_COMMANDS_WHITELIST`）。指标：延迟、未完成的请求、连接、znode、watch、临时节点、数据大小、文件描述符、follower 和已同步的 follower（在 leader 上）、数据包、角色（`zookeeper.server_state`）。检查 `zookeeper.can_connect` 和 `zookeeper.ruok`。

## Ceph

在集群节点上，以 JSON 形式读取 `ceph status` 和 `ceph df`，需要有 `ceph` 工具和可读的密钥环；在 auto 模式下，仅当存在 `/etc/ceph/ceph.conf` 时才启用。只读客户端即可（`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`）：

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

指标（`ceph_fsid` 标签）：监视器和仲裁、处于 up 和 in 状态的 OSD、按状态统计的放置组及 active+clean 占比、容量和使用率、吞吐量和操作、每个存储池的使用率和可用空间。检查 `ceph.overall_status`：HEALTH_WARN 为警告，HEALTH_ERR 为严重，并附带未被静音的健康检查。每个集群一个 Agent 即可。
