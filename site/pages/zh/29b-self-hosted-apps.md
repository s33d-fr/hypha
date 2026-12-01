---
id: self-hosted-apps
path: /zh/docs/self-hosted-apps/
title: "自托管应用：Nextcloud、Jellyfin、Syncthing、Immich、Forgejo、Matrix、Home Assistant、Mastodon"
nav: 自托管应用
section: 集成
order: 29
updated: 2026-11-21
description: "用 HYPHA 监控最流行的自托管应用：Nextcloud、Jellyfin、Syncthing、Immich、Gitea 和 Forgejo、Matrix Synapse、Home Assistant 和 Mastodon，通过其 API 或 Prometheus 指标。"
lead: 八款人们自行托管的应用，通过其原生接口读取：健康状况、用户、任务队列、存储、同步，每款都有监控器模板和现成的仪表板。
---
## 概览

每款应用都采用其提供的最直接的方式读取：当其 Prometheus 指标缺少关键信息时使用其 API（Nextcloud、Jellyfin、Syncthing、Immich），否则使用 [OpenMetrics 读取器](/zh/docs/generic-collection/)的配置文件。所有内容都在 S33D 测试环境的容器中，针对真实运行的软件进行了测试（最后一列）。

| 应用 | 采集方式 | 启用方式 | 命名空间 | 测试版本 |
|---|---|---|---|---|
| Nextcloud | 探针：`status.php` 和 serverinfo API | 设置 `url` 后 | `nextcloud.*` | Nextcloud 35.0.3（serverinfo 7.0.0） |
| Jellyfin | 探针：`/health` 和服务器 API | 在 `127.0.0.1:8096` 上自动启用 | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | 探针：REST API | 在 `127.0.0.1:8384` 上自动启用 | `syncthing.*` | Syncthing 2.1.7（两台互联的设备） |
| Immich | 探针：服务器 API | 设置 `url` 后 | `immich.*` | Immich 3.4.2 |
| Gitea 和 Forgejo | `gitea` 或 `forgejo` 配置文件（`/metrics`） | 需声明 | `gitea.*` | Gitea 28.4.0、Forgejo 13.0.5 |
| Matrix Synapse | `synapse` 配置文件（`/_synapse/metrics`） | 需声明 | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | `homeassistant` 配置文件（`/api/prometheus`） | 需声明 | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | `mastodon` 和 `mastodon_streaming` 配置文件 | 需声明 | `mastodon.*`、`mastodon_streaming.*` | Mastodon 4.7.6（web、Sidekiq、streaming） |

探针只读取：不写入，不启动任务，也不发起会让应用联系外部服务的调用。密钥最好放在仅 Agent 可读的文件中（`api_key_file`、`token_file`），每次采集时重新读取：更换密钥后无需重启 Agent 即可生效。`hypha-agent check-config` 会将它们脱敏显示。

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

这四个探针接受 `instances`（同一台机器上有多个 Nextcloud 或 Syncthing 时，各自带有 `name`，标签 `instance_name`）。

## Nextcloud

探针在无需账号的情况下读取 `status.php`（是否已安装、维护模式、数据库升级待处理、版本），然后读取 **serverinfo** 应用（默认随附并启用）的 API。最简单的方式是使用 serverinfo 专属的令牌，它只允许访问这些统计信息：

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

同一个令牌放入 `token_file`（请求头 `NC-Token`）。否则，使用管理员账号和应用密码（`username`、`password`）。

- 检查：`nextcloud.can_connect`、`nextcloud.status`（处于维护模式、数据库等待 `occ upgrade` 或安装未完成时为严重；此时不会查询 serverinfo）。
- `nextcloud.maintenance`、`nextcloud.needs_db_upgrade`、`nextcloud.info`（标签 `version`）。
- `nextcloud.users`、`nextcloud.users.disabled`、`nextcloud.users.active`（标签 `period`：`5m`、`1h`、`24h`、`7d`、`30d`）、`nextcloud.files`、`nextcloud.storages`。
- `nextcloud.shares`、`nextcloud.shares.by_type`（`user`、`group`、`link`、`mail`、`room`、`federated_sent`、`federated_received`）、`nextcloud.shares.link_no_password`。
- `nextcloud.storage.free`（数据文件夹的剩余空间）、`nextcloud.database.size`（标签 `db_type`）。
- PHP：`nextcloud.php.memory_limit`、`nextcloud.php.opcache.hit_rate`、`.opcache.memory.used`、`.memory.free`、`.memory.wasted`、`nextcloud.php.opcache.full`、`nextcloud.php.opcache.oom_restarts`、`nextcloud.php.apcu.hit_rate`、`nextcloud.php.apcu.memory.available`。

文件和存储的数量是 serverinfo 通过其后台任务保持更新的数值（`occ serverinfo:update-storage-statistics` 可刷新它们）。应用更新不会被读取：探针保留 serverinfo 的默认值（`skipApps`、`skipUpdate`），因此永远不会让 Nextcloud 去查询应用商店。

Nextcloud 35（测试中所见）还以 OpenMetrics 格式发布 `/metrics`（活跃用户、会话、后台任务），默认仅限回环地址访问（`config.php` 中的 `openmetrics_allowed_clients`）：通用读取器可以读取它，而探针覆盖了关键信息。

## Jellyfin

没有密钥时，探针读取 `/health`（`Healthy`、`Degraded`、`Unhealthy`）和公开的版本。使用 API 密钥（**Dashboard › API Keys**）时，还会读取会话、媒体库和计划任务。Jellyfin 12.4 只接受 `Authorization: MediaBrowser Token="…"` 请求头中的密钥（`X-Emby-Token` 和 `?api_key=` 会被拒绝）：Agent 发送的正是这种方式。

- 检查：`jellyfin.can_connect`、`jellyfin.health`（`Degraded` 时为警告，`Unhealthy` 时为严重）、`jellyfin.scheduled_tasks`（某个任务上次运行失败时为警告，并附带其名称和消息）。
- `jellyfin.healthy`、`jellyfin.info`（`version`）、`jellyfin.pending_restart`、`jellyfin.update_available`。
- 过去 16 分钟内活跃的会话：`jellyfin.sessions.active`、`.sessions.playing`、`.sessions.paused`、`.sessions.transcoding`；`jellyfin.streams`（标签 `play_method`：`directplay`、`directstream`、`transcode`）。
- `jellyfin.library.items`（标签 `type`：`movie`、`series`、`episode`、`song`、`album`、`artist`、`book` 等）、`jellyfin.library.items_total`。
- `jellyfin.scheduled_tasks.failed`、`jellyfin.scheduled_tasks.running`。

Jellyfin 的 `/metrics`（`system.xml` 中的 `EnableMetrics`）只发布 .NET 运行时和 HTTP 请求指标：通用读取器同样可以读取它。

## Syncthing

没有密钥时，探针读取 `/rest/noauth/health`。使用 GUI 密钥（**Actions › Settings › GUI › API Key**，请求头 `X-API-Key`）时，每分钟读取一次设备、连接、文件夹和错误。由于 `/rest/db/status` 对 Syncthing 开销较大，探针每分钟对每个文件夹发出一次请求，最多处理 100 个文件夹。

- 检查：`syncthing.can_connect`；每个文件夹的 `syncthing.folder`（标签 `folder`、`folder_label`、`folder_type`）：出错（缺少 `.stfolder` 标记、权限、磁盘）时为严重，无法接收文件或变更监视器失败时为警告，暂停时为正常；每个远程设备的 `syncthing.device`（标签 `device`、`device_id`，取 7 个字符）：已连接或已暂停为正常，已断开为警告，并附带最后一次见到它的时间。
- 文件夹：`syncthing.folder.need_files`、`.need_bytes`、`.global_files`、`.global_bytes`、`.local_files`、`.local_bytes`、`.completion`（%）、`.pull_errors`、`.error`；`syncthing.folders`（标签 `state`：`idle`、`scanning`、`syncing`、`error`、`paused` 等）。
- 设备：`syncthing.device.connected`、`syncthing.device.last_seen_age`（秒，连接期间为 0）、`syncthing.device.transfer.in` 和 `.transfer.out`（字节）；`syncthing.devices`（标签 `state`：`connected`、`disconnected`、`paused`）。
- `syncthing.transfer.in`、`syncthing.transfer.out`、`syncthing.uptime`、`syncthing.goroutines`、`syncthing.memory.alloc`、`syncthing.memory.sys`、`syncthing.system.errors`、`syncthing.listeners.errors`、`syncthing.discovery.errors`、`syncthing.info`（`version`）。

Syncthing 2.1 也发布 `/metrics`（需要密钥）：文件夹状态和数据量以代码表示，不含错误或缺失的设备；REST 探针则用通俗的文字给出它们。

## Immich

没有密钥时，探针读取 `/api/server/ping` 和版本。使用拥有 `server.storage`、`server.statistics` 和 `job.read` 权限（且仅限这些权限）的 API 密钥（**Account Settings › API Keys**）时，它会读取媒体库磁盘、照片和视频的数量以及任务队列。

- 检查：`immich.can_connect`、`immich.queues`（某个队列被暂停或存在失败任务时为警告，并附带其名称）。
- `immich.storage.size`、`.storage.used`、`.storage.available`（字节）、`immich.storage.usage`（%）。
- `immich.assets` 和 `immich.usage.by_type`（标签 `type`：`photo`、`video`）、`immich.usage`、`immich.users`；按账号（标签 `user`）：`immich.user.usage`、`immich.user.assets`，设有配额时还有 `immich.user.quota`、`immich.user.quota_usage`（%）。
- `immich.jobs`（标签 `queue`：`thumbnail_generation`、`metadata_extraction`、`video_conversion` 等，以及 `state`：`active`、`waiting`、`delayed`、`failed`、`paused`）、`immich.queue.paused`、`immich.info`（`version`）。

Immich 的 Prometheus 指标（`IMMICH_TELEMETRY_INCLUDE=all`，端口 8081 和 8082）主要给出内部耗时和队列活动，不包含磁盘或队列状态：通用读取器同样可以读取它们。在 Immich 3.4.2 上遇到的陷阱：使用默认监听地址（`::`）时，两个端口对每个请求都返回“400 Bad Request”；设置 `IMMICH_HOST=0.0.0.0` 后即可读取。

## Gitea 和 Forgejo

在 `app.ini` 中：`[metrics] ENABLED = true`（容器中为 `GITEA__metrics__ENABLED=true`、`FORGEJO__metrics__ENABLED=true`）。设置了 `[metrics] TOKEN = …` 时，令牌放入 `bearer_token_file`。Forgejo 发布与 Gitea 相同的 `gitea_*` 指标族：`gitea` 和 `forgejo` 配置文件完全相同，并给出相同的 `gitea.*` 名称，因此仪表板和监控器也相同（用 `instance_name` 区分）。

- `gitea.repositories`、`gitea.users`（标签 `state`：Gitea 上为 `active`、`inactive`）、`gitea.organizations`、`gitea.teams`、`gitea.issues`、`gitea.issues.open`、`gitea.issues.closed`、`gitea.milestones`、`gitea.labels`、`gitea.comments`、`gitea.releases`、`gitea.mirrors`、`gitea.stars`、`gitea.watches`、`gitea.follows`、`gitea.webhooks`、`gitea.hook_tasks`、`gitea.public_keys`、`gitea.oauth_apps`、`gitea.login_sources`、`gitea.projects`、`gitea.projects.boards`、`gitea.attachments`、`gitea.accesses`、`gitea.update_tasks`。
- `gitea.build_info`（标签 `version`）、`gitea.process.resident_memory`、`gitea.process.cpu_seconds`、`gitea.process.open_fds`、`gitea.go.goroutines`。

这些是数据库计数（仪表值）：代码托管服务的健康状况通过 `openmetrics.can_connect` 以及针对 Web 界面的 HTTP 拨测来跟踪。

## Matrix Synapse

在 `homeserver.yaml` 中：`enable_metrics: true` 以及一个绑定到回环地址的专用监听器。

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests`（标签 `method`、`servlet`）、`synapse.http.responses`（`code`）、`synapse.http.response_time`（秒，`.p50`、`.p95`、`.p99`、`.count`）、`synapse.http.in_flight`。
- `synapse.events.persisted`、`synapse.event_processing.lag`（毫秒，标签 `name`：`federation_sender`、`appservice_sender` 等）。
- 联邦：`synapse.federation.pending_pdus`、`.pending_edus`、`.pending_destinations`、`.sent_transactions`、`.received_pdus`、`.staged_pdus`、`.oldest_staged_pdu`、`.known_servers`。
- 用户：`synapse.users.mau`、`.mau_max`、`.daily_active`、`.non_deactivated`、`.registrations`、`.logins`。
- `synapse.db.schedule_time`（等待数据库连接）、`synapse.push.processed`、`synapse.push.failed`、`synapse.rate_limit.rejected`、`synapse.rate_limit.slept`、`synapse.pushers`、`synapse.notifier.rooms`、`.users`、`.listeners`、`synapse.threadpool.working`、`synapse.background_update.status`、`synapse.background_processes.in_flight`、`synapse.scheduler.running_tasks`、`synapse.appservice.failed_transactions`、`synapse.build_info`（`version`）、`synapse.process.resident_memory`、`.cpu_seconds`、`.open_fds`。

Synapse 的公开健康状况同样通过针对客户端监听器 `/health`（应答 `OK`）的 HTTP 拨测来跟踪。

## Home Assistant

在 `configuration.yaml` 中：`prometheus:`（原生 Prometheus 集成）。其 `/api/prometheus` 路由需要长期访问令牌（**Profile › Security › Long-lived access tokens**），设置在 `bearer_token_file` 中。

- 按实体（标签 `entity`、`domain`、`friendly_name`）：`homeassistant.entity.available`（0 = 不可用）、`homeassistant.entity.state_changes`。
- 传感器：`homeassistant.sensor.temperature`（°C）、`.sensor.humidity`（%）、`.sensor.battery`（%）、`.sensor.power`（W）、`.sensor.energy`（kWh）、`.sensor.co2`（ppm）；`homeassistant.binary_sensor.state`、`homeassistant.switch.state`、`homeassistant.light.brightness`、`homeassistant.cover.position`、`homeassistant.lock.state`、`homeassistant.input_boolean.state`、`homeassistant.device_tracker.state`、`homeassistant.alarm.state`（标签 `state`）。
- 恒温器：`homeassistant.climate.current_temperature`、`.climate.target_temperature`、`.climate.action`（标签 `action`）。
- `homeassistant.update.available`（1 = 有更新等待安装）、`homeassistant.process.resident_memory`、`.cpu_seconds`、`.open_fds`。

拥有数百个实体的家庭会超过目标 2 000 个序列的上限（每个实体至少两个序列）：请在条目中提高 `max_series`，或在 Home Assistant 的 Prometheus 集成配置中排除某些域（`filter`）。其他指标族（`homeassistant_sensor_unit_*`、更新时间）可通过 `metrics` 和 `rename` 添加。

## Mastodon

Mastodon 环境变量（在 4.7.6 上所见）：`MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`，再加上 `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true`（web 和 Sidekiq 各自在 `MASTODON_PROMETHEUS_EXPORTER_PORT`（默认 9394）上提供自己的 `/metrics`：当它们运行在同一台机器上时，每个服务一个端口），或使用汇总它们的 `bin/prometheus_exporter` 进程。`MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` 会增加 Sidekiq 队列（大小、延迟），`MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` 会增加 HTTP 请求。streaming 服务器在其端口（4000）上发布 `/metrics`，无需任何设置。

- Puma：`mastodon.puma.workers`、`.booted_workers`、`.running_threads`、`.busy_threads`、`.thread_pool_capacity`、`.max_threads`、`.request_backlog`。
- HTTP（详细）：`mastodon.http.requests`（标签 `status`）、`mastodon.http.request_duration`、`.sql_duration`、`.redis_duration`（以秒为单位的摘要：`.avg`、`.p50`、`.p90`、`.p99`）、`mastodon.http.queue_duration`（需要反向代理的 `X-Request-Start` 头）。
- Sidekiq：`mastodon.sidekiq.jobs`、`.failed_jobs`、`.dead_jobs`、`.restarted_jobs`（标签 `queue`）、`mastodon.sidekiq.job_duration`、`mastodon.sidekiq.queue.backlog` 和 `.queue.latency`（秒，按 `queue`）、`mastodon.sidekiq.process.busy`、`.process.concurrency`、`mastodon.sidekiq.stats.enqueued`、`.retry`、`.dead`、`.scheduled`、`.failed`、`.processed`、`.processes`、`.workers`。
- `mastodon.db_pool.busy`、`.size`、`.waiting`、`.dead`、`mastodon.process.rss`（标签 `type`）、`mastodon.ruby.heap_live_slots`、`mastodon.ruby.major_gc`、`mastodon.collector.working`。
- Streaming：`mastodon_streaming.clients` 和 `.messages_sent`（标签 `type`：`websocket`、`eventsource`）、`.channels`、`.redis.subscriptions`、`.redis.messages_received`、`.pg_pool.total`、`.pg_pool.idle`、`.pg_pool.waiting`、`.eventloop.lag`、`.eventloop.lag_p99`、`.process.resident_memory`。

Puma 和 Sidekiq 队列的指标由 Mastodon 按间隔汇总：刚重启后的一小段时间内会缺失。公开健康状况同样通过针对 `/health`（应答 `OK`）和 `/api/v1/streaming/health` 的 HTTP 拨测来跟踪。

## 监控器模板

在**监控器 › 新建 › 从模板创建**中，系列 **Applications auto-hébergées**（自托管应用）：

- **Nextcloud**：不可达、停止服务（维护、升级待处理）、剩余空间（GiB）、OPcache 已满。
- **Jellyfin**：不可达、不健康、计划任务失败、同时转码数。
- **Syncthing**：不可达、文件夹故障、设备断开、设备缺失 N 小时、文件夹落后一小时。
- **Immich**：不可达、任务队列被阻塞（暂停、失败）、媒体库磁盘、等待中的任务。
- **Gitea 和 Forgejo**、**Synapse**、**Home Assistant**、**Mastodon**：目标不可达（按 `instance_name`）；Synapse 的事件处理延迟、联邦队列和慢请求；Home Assistant 中的实体不可用、电量低和有可用更新；Mastodon 的 Sidekiq 队列落后、待重试的任务和在 Puma 中等待的请求。

## 现成的仪表板

**仪表板 › 目录**，系列 **Applications auto-hébergées**：Nextcloud、Jellyfin、Syncthing、Immich、Gitea 和 Forgejo、Matrix Synapse、Home Assistant、Mastodon（含 streaming），一键安装，之后可像任何仪表板一样编辑。

## 测试了什么

每款应用都在 S33D 测试环境的容器中运行，使用为此创建的测试账号和数据。Agent 先以试运行模式读取，然后测试主机上的 0.11 版 Agent 把指标发送到 HYPHA：现成仪表板的每个检查和每个指标都在其中看到了，唯独 `synapse.push.processed` 和 `synapse.push.failed` 例外（测试中没有推送网关）。

人为制造的故障，观察到之后恢复正常：Nextcloud 处于维护模式（`nextcloud.status` 为严重）；Jellyfin、Home Assistant 和 Mastodon 的 Sidekiq 已停止（严重）；第二个 Syncthing 已停止（`syncthing.can_connect` 为严重，而在第一个上，设备断开为警告，并附带其最后一次连接的日期）；Syncthing 文件夹缺少其 `.stfolder` 标记（严重）；Immich 队列被暂停（警告）。

仍有待在真实安装环境中观察：Jellyfin 转码、Synapse 推送以及两台 Matrix 服务器之间的联邦、拥有数百个实体的 Home Assistant 家庭（测试中有 127 个）、高负载下的联邦 Mastodon、Immich 配额；Jellyfin 计划任务失败和 Immich 任务失败仅在测试中经过改动的真实响应上测试过。
