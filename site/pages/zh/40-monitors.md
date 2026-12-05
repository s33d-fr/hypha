---
id: monitors
path: /zh/docs/monitors/
title: 监控器与模板
nav: 监控器
section: 告警与处置
order: 40
updated: 2026-12-04
description: HYPHA 的监控器类型（指标、主机、检查、日志、APM、拨测、异常、预测、离群、组合、变化、事件、进程、错误、SLO）、其阈值、选项和模板目录。
lead: 监控器每分钟评估一次数据并改变状态。可以从目录模板开始（共 90 多个），也可以在实时预览下自行编写。
---
{{video:5-moniteurs}}

## 状态

| 状态 | 含义 |
|---|---|
| 正常 | 低于阈值 |
| 警告 | 越过 `warning` 阈值 |
| 告警 | 越过 `critical` 阈值 |
| 无数据 | 在窗口期内没有数据（`no_data_s`） |

分组监控器（`by {host}`）每个分组有一个状态。每次状态变化都会被记录，通知该监控器的渠道，并生成一个事件。

## 类型

| 类型 | 评估内容 |
|---|---|
| `metric` | 窗口期内的指标查询（平均值、最大值、最小值、总和、最新值） |
| `host` | Agent 在设定的延迟内未发送任何数据的主机 |
| `service_check` | 某个检查最近的最差状态（`systemd.unit`、`windows.service`、`launchd.job`、`tls.cert.expiry` 等） |
| `log` | 窗口期内某次检索的日志行数，可按字段或属性分组 |
| `apm` | 服务的错误率、p95 延迟或吞吐量 |
| `synthetic` | 某个拨测连续失败 N 次 |
| `anomaly` | 超出常规边界的数据点占比（滑动平均、过去 7 天的相同时间段，或季节性分解） |
| `forecast` | 曲线越过阈值前的剩余时间，使用稳健回归（例如 48 小时内磁盘占满） |
| `outlier` | 偏离其他分组的那个分组（中位数绝对偏差） |
| `composite` | 基于其他监控器的逻辑表达式：`12 && (13 \|\| !14)` |
| `change` | 查询值与更早的同一窗口相比的变化 |
| `event` | 某次检索得到的事件数（例如 SNMP trap） |
| `process` | 每台主机上具有给定名称的进程数 |
| `error_tracking` | 错误页面中新出现或已回归的问题 |
| `slo` | SLO 的剩余错误预算或燃烧速率 |

表单会显示实时预览：分组、它们的状态、图表，并根据类型显示异常边界或预测结果。

## 阈值与选项

- `critical` 和 `warning`，以及可选的恢复阈值（`critical_recovery`、`warning_recovery`），以避免在某个值附近来回抖动。
- **优先级**从 P1（严重）到 P5（信息）。
- 告警之前以及恢复为正常之前所需的**连续评估次数**。
- 针对延迟到达数据的**评估延迟**。
- **主机依赖**（默认开启）：当某台主机不再响应时，该主机的其他告警会被抑制，不发送通知。监控器也可以依赖其他监控器。
- **抖动**：30 分钟内变化超过 5 次时，只发送一条“不稳定”通知，然后保持静默，直到情况平稳。
- 告警持续期间的**重复通知**，以及在一段时间无人确认后向其他渠道的**升级**。
- **静音**到某个日期，或无限期静音。

## 消息

通知消息支持变量和条件块：

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

变量：`{{name}}`、`{{group}}`、`{{host}}`、`{{value}}`、`{{last_value}}`、`{{state}}`、`{{priority}}`、`{{threshold}}`、`{{duration}}`、`{{url}}`、`{{tags.<key>}}`，预测类监控器还有 `{{eta}}`。条件块：`is_alert`、`is_warning`、`is_recovery`、`is_nodata`。提及 `@canal-<id>` 会为该消息增加一个渠道。

## 模板目录

**监控器 › 新建监控器 › 从模板创建**：按系列提供 180 多个模板，每个都带有其变量（目标标签、阈值、服务）。模板的名称和描述，以及它们创建的监控器，目前都是法语；任何监控器都可以重命名。

| 系列 | 示例 |
|---|---|
| 系统 | CPU 或内存饱和、磁盘 I/O 等待、磁盘即将占满、48 小时内磁盘占满、inode、交换分区、负载异常、主机未上报、需要重启 |
| 服务 | systemd 单元失败、Windows 服务停止、launchd 守护进程停止、Supervisor 程序失败 |
| 安全 | 证书即将过期、待安装的安全更新、SSH 暴力破解攻击、SSH 不可达、Wazuh 守护进程停止、Wazuh Agent 断开、Suricata 沉默、Suricata 丢包、Suricata 严重程度 1 的告警 |
| 应用 | HTTP 5xx 错误、p95 延迟、新的应用错误 |
| 数据库、消息队列、搜索 | PostgreSQL、MySQL、Redis、Memcached、MongoDB、RabbitMQ、OpenSearch、PgBouncer、ProxySQL、ClickHouse、CouchDB、Couchbase |
| Web | PHP-FPM（监听队列、达到进程数上限）、Varnish（后端不健康、会话被丢弃）、Squid、Lighttpd、Gunicorn |
| 存储 | ZooKeeper、Ceph 集群健康状况、Ceph 存储池即将占满、Btrfs 降级或未分配空间耗尽、NFS 挂载点挂起、NFS 服务器停止、NFS 重传 |
| 目录与身份、DNS | OpenLDAP、Keycloak、PowerDNS 及其 Recursor（版本存在漏洞、SERVFAIL） |
| 仓库与镜像仓库、日志 | Nexus（只读、健康状况）、Harbor（组件宕机、磁盘）、Fluentd（缓冲区已满、输出卡住） |
| 网络 | 接口关闭、设备不可达 |
| 邮件 | Postfix 队列 |
| 拨测 | 拨测失败 |
| Kubernetes、云、虚拟化 | 集群、节点、AWS、Azure、Google Cloud、OVHcloud、Scaleway、vSphere、Proxmox、Hyper-V、KVM |
| 通用采集 | OpenMetrics 目标不可达、已达序列数上限、插件告警、syslog 接收失败、syslog 设备沉默、syslog 行被丢弃、通过 syslog 收到严重错误 |
| AI 与 GPU | Ollama、vLLM、LiteLLM、TGI、llama.cpp：不可达、队列、延迟；NVIDIA GPU 过热、饱和、显存已满、故障 |

新工作区会获得六个目录中的监控器，关联到发送至账号邮箱的邮件渠道：主机未上报、磁盘即将占满、内存饱和、systemd 单元失败、Windows 服务停止、证书即将过期。
