---
id: ci-forges
path: /zh/docs/ci-forges-and-business-apps/
title: "CI、代码托管、镜像仓库与业务应用：Jenkins、GitHub、Zot、Odoo"
nav: CI、代码托管与业务应用
section: 集成
order: 29
updated: 2026-11-21
description: "HYPHA Agent 对 Jenkins（JSON API）、GitHub 和 GitHub Enterprise Cloud（只读连接器）、Zot OCI 镜像仓库（指标扩展）以及 Odoo（健康状况、版本、工作进程）的集成：设置、权限、指标、检查、监控器模板。"
lead: 失败的构建、增长的队列、红色的工作流、镜像仓库和 ERP，由 Agent 以只读方式读取。
---
## 原则

这些集成遵循其他集成的规则（[应用与服务](/zh/docs/applications-and-services/)）：在 `auto` 模式下，如果软件在其常用地址上有响应，探针会自动启用；在配置中设置地址或账号即表明意图，并且从第一次运行起就会报告失败。一旦发现过该软件，如果它停止响应，其 `<name>.can_connect` 检查会变为严重。多个目标通过 `instances` 声明（[配置](/zh/docs/configuration/)）。绝不会写入任何内容：不会启动构建，不会重新运行工作流，不会推送镜像，不会打开 Odoo 数据库。

每个集成都有各自的[监控器模板](/zh/docs/monitors/)（系列“CI et forges”、“Dépôts et registres”、“Applications métier”）和现成的仪表板（**仪表板 › 目录**）。

## Jenkins

Agent 每 60 秒读取一次 Jenkins JSON API：`/api/json`（作业及其最近的构建，文件夹和多分支项目最多三层）、`/queue/api/json`（构建队列）、`/computer/api/json`（执行器和节点），以及在安装了 Metrics 插件时读取其健康检查。在 `auto` 模式下，当 `127.0.0.1:8080` 上有 Jenkins 响应时（`X-Jenkins` 头），探针会自动启用。

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

账号权限（矩阵策略）：**Overall/Read**、**Job/Read**、**Agent/ExtendedRead**。可选：**Metrics/HealthCheck**（Metrics 插件），用于读取其健康检查；**Agent/Connect**，用于节点的剩余空间和响应时间，Jenkins 只有在拥有该权限时才会显示这些信息。Agent/Connect 还允许连接构建 Agent：只有当你认为节点磁盘空间比这一风险更重要时才授予它。

| 指标 | 含义 |
|---|---|
| `jenkins.jobs.total`、`.failing`、`.unstable`、`.disabled`、`.building` | 被跟踪的作业、最近一次构建失败、不稳定、已禁用、运行中 |
| `jenkins.job.health`（`job`） | 作业健康度（0 到 100，即 Jenkins 的天气图标） |
| `jenkins.job.last_build.duration`（`job`） | 最近一次已完成构建的耗时，单位为秒 |
| `jenkins.job.last_success.age`（`job`） | 距上次成功构建的时间 |
| `jenkins.queue.size`、`.blocked`、`.buildable`、`.stuck`、`.oldest_age` | 构建队列：等待中、被阻塞、就绪、标记为“卡住”、最旧项的等待时间 |
| `jenkins.executors.total`、`.busy`、`.idle`、`.usage` | 执行器、繁忙、空闲、繁忙占比（%） |
| `jenkins.nodes.total`、`.offline`；`jenkins.node.offline`、`.executors`（`node`） | 节点和离线节点 |
| `jenkins.node.disk_free`、`.disk_free_percent`、`.temp_free`、`.response_time`（`node`） | 节点的剩余空间和响应时间（需要 Agent/Connect 权限） |
| `jenkins.health_check`（`check`） | Metrics 插件的检查（1 健康，0 失败） |
| `jenkins.quieting_down` | 正在准备关闭时为 1 |

检查：`jenkins.can_connect`；每个作业的 `jenkins.job.status`（最近一次构建失败为严重，不稳定或被中止为警告；从未构建过或已禁用的作业不做判断）；每个节点的 `jenkins.node.status`（离线为严重，被管理员下线为警告）；`jenkins.queue`（Jenkins 将构建标记为卡住时为警告，并附带原因：“there are no nodes with the label…”）；`jenkins.health`（Metrics 插件的某项检查失败时为严重，准备关闭期间为警告）。

模板：**Jenkins injoignable**、**Tâche Jenkins en échec**、**Nœud Jenkins hors ligne**、**Builds bloqués dans la file Jenkins**、**Attente dans la file Jenkins**、**Exécuteurs Jenkins saturés**、**Place libre d'un nœud Jenkins**、**Santé de Jenkins**。现成的仪表板：**Jenkins**。

已在 Jenkins 2.580.2 LTS（`jenkins/jenkins:lts-jdk21` 镜像，Folders 和 Metrics 插件）上测试，使用拥有上述权限的账号：成功、失败、不稳定和嵌套的作业，因缺少带有对应标签的节点而卡住的构建，一个从未连接过的节点（严重），Jenkins 已停止（严重，随后恢复为绿色）。

## GitHub

连接 **github.com** 或 **GitHub Enterprise Cloud**（`*.ghe.com`）的只读连接器，其构建方式与[云连接器](/zh/docs/cloud/)相同：由单个 Agent 轮询，其指标带有该 Agent 的名称。每隔 `interval`（默认 5 分钟），针对每个指定的仓库：

- 默认分支（每 6 小时重新读取一次）；
- 最近 100 次 GitHub Actions 运行：每个工作流在默认分支上最近一次已完成的运行（不含拉取请求和标签）、排队中和运行中的运行；
- 在令牌允许的情况下：未关闭的 Dependabot、代码扫描和密钥扫描告警（每种最多 100 条）；
- API 配额（`/rate_limit`，不计入配额）。

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

没有令牌时，只能读取公开仓库，且 GitHub 对该机器的公网地址每小时只允许 **60 次请求**（每个仓库每次轮询两次）：此时间隔至少为 5 分钟，如果指定的仓库会超出该配额，Agent 会发出警告。有令牌时（每小时 5 000 次请求），间隔至少为一分钟。推荐的令牌：限定于所跟踪仓库的**细粒度令牌**，只读：**Actions**、**Metadata**，若要读取告警，还需 **Dependabot alerts**、**Code scanning alerts**、**Secret scanning alerts**。令牌无法读取的告警类型会被跳过，并在 `github.can_connect` 消息中点名。

| 指标 | 含义 |
|---|---|
| `github.workflows.failing`（`repo`） | 在默认分支上最近一次运行失败的工作流 |
| `github.workflow.run.duration`（`repo`、`workflow`） | 最近一次已完成运行的耗时 |
| `github.runs.queued`、`.in_progress`、`.queued.oldest_age`（`repo`） | 排队的运行、运行中的运行、最旧排队运行的等待时间（秒） |
| `github.dependabot.alerts`、`github.code_scanning.alerts`（`repo`、`severity`） | 按严重程度（critical、high、medium、low）统计的未关闭告警 |
| `github.secret_scanning.alerts`（`repo`） | 已暴露的密钥，未关闭的告警 |
| `github.rate_limit.limit`、`.remaining`、`.used_percent` | API 配额 |

检查：`github.can_connect`；每个工作流的 `github.workflow.status`（失败或超时为严重，已取消或等待操作为警告）；每个仓库的 `github.security`（存在未关闭的 critical 告警或已暴露的密钥为严重，high 级别告警为警告）；`github.rate_limit`（低于配额的 10 % 时为警告，耗尽时为严重）。GitHub 自身的工作流（Dependabot、依赖关系图）以其路径命名（`dependabot/update-graph`）。

模板：**Connecteur GitHub en échec**、**Workflow GitHub Actions en échec**、**Exécutions GitHub Actions en file**、**Alertes de sécurité GitHub**、**Quota de l'API GitHub**。现成的仪表板：**GitHub**。

已在公开的 github.com API 上测试，不使用令牌，针对一个公开仓库（成功的工作流、Dependabot 动态工作流）。令牌、安全告警和 GitHub Enterprise Cloud 遵循 GitHub REST API 文档（版本 2022-11-28）及其响应格式，并已在 Agent 测试中复现；尚未在真实账号上读取过。

## Zot

[Zot](https://zotregistry.dev) OCI 镜像仓库通过其 `metrics` 扩展以 Prometheus 格式发布指标（完整镜像；“minimal”镜像没有该扩展）。在 Zot 的 `config.json` 中：

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

然后使用 [OpenMetrics 读取器](/zh/docs/prometheus-software/)的 `zot` 配置文件：

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| 指标 | 含义 |
|---|---|
| `zot.http.requests`（`code`、`method`） | 每秒请求数 |
| `zot.http.latency`（`method`） | 延迟（直方图：`.p50`、`.p95`、`.p99`、`.avg`） |
| `zot.repo.downloads`、`zot.repo.uploads`（`repo`） | 每秒镜像下载和上传次数 |
| `zot.repo.storage`（`repo`） | 每个仓库占用的空间，单位为字节 |
| `zot.storage.lock_latency`（`locktype`） | 存储锁等待（直方图） |
| `zot.gc.duration` | 存储垃圾回收（摘要） |
| `zot.scheduler.queue`（`priority`）、`zot.scheduler.workers`（`state`）、`.workers_total`、`zot.scheduler.generators` | 后台任务：队列、繁忙或空闲的工作进程 |

模板：**Zot injoignable**、**Tâches en retard dans Zot**、**Verrous du stockage Zot lents**。现成的仪表板：**Zot**。

已在 Zot v2.1.23（容器中的 `zot-linux-amd64` 镜像）上测试：推送后再拉取一个镜像，镜像仓库已停止（`openmetrics.can_connect` 严重，随后恢复为绿色）。

## Odoo

Agent 每 30 秒读取一次 Odoo（17 及更高版本），无需账号：

- `/web/health`；自 Odoo 18 起，`?db_server_status=1` 还会检查 PostgreSQL 服务器是否有响应：失败时返回“fail”；
- 通过 XML-RPC 读取版本（`/xmlrpc/2/common`，`version` 方法），当 XML-RPC 被禁用或移除时回退到 `/web/webclient/version_info`；
- 二者各自的响应时间；
- 当 url 指向本机时：`/proc` 中的 Odoo 进程（主进程或线程式服务器、工作进程、用于实时通知的 gevent 进程）及其常驻内存。安装了 `setproctitle` 时，可区分 HTTP 和 cron 工作进程；没有时（官方镜像）它们都显示为“worker”。

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| 指标 | 含义 |
|---|---|
| `odoo.response_time`（`endpoint`：`health`、`xmlrpc` 或 `version_info`） | 响应时间，单位为毫秒 |
| `odoo.database.reachable` | Odoo 的 PostgreSQL 服务器有响应时为 1（Odoo 18 及更高版本） |
| `odoo.processes`、`odoo.processes.memory`（`role`：`main`、`worker`、`http`、`cron`、`gevent`） | 按角色统计的进程和常驻内存 |
| `odoo.workers` | 运行中的工作进程（多进程模式，`workers` > 0） |

检查：`odoo.can_connect`（附带版本）和 `odoo.health`（`/web/health` 返回“fail”时为严重）。PostgreSQL 本身由 [PostgreSQL 集成](/zh/docs/databases/)跟踪。

模板：**Odoo injoignable**、**Odoo en défaut**、**Odoo lent**。现成的仪表板：**Odoo**。

已在 Odoo 19.0（官方 `odoo:19` 镜像，多进程模式，两个 HTTP 工作进程和一个 cron 进程，PostgreSQL 17）上测试：通过 XML-RPC 读取版本，发现五个进程（主进程、三个工作进程、gevent），禁止连接数据库（`odoo.health` 严重，随后恢复为绿色），Odoo 已停止（严重）。
