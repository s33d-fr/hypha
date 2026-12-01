---
id: cloud
path: /zh/docs/cloud/
title: AWS、Azure、Google Cloud、OVHcloud 和 Scaleway
nav: 云
section: 集成
order: 23
updated: 2026-11-19
description: "HYPHA 只读云连接器：AWS EC2 实例、EBS 卷和 CloudWatch 告警，Azure 虚拟机和 Resource Health，Compute Engine，OVHcloud 服务器，Scaleway Instances 和 Elastic Metal。"
lead: Agent 使用只读账号读取云服务商的 API。实例在 HYPHA 中成为资源，与你的主机并列。
---
## 工作原理

- 连接器运行在你选定的某个 Agent 中：它只需要能出站访问云服务商的 API。
- 一旦设置了凭据，它就会启用。请把凭据放在仅限 root 访问的 `conf.d` 文件中（600）。
- 每个实例或服务器都成为一个**云资源**：一台没有 Agent 的主机，隶属于查询它的 Agent，带有其在云服务商处的状态及检查。
- 如果实例内部也运行着 HYPHA Agent，HYPHA 会将两者匹配（相同的序列号或相同的公网地址），只显示一行。此时主机页面会显示“由连接器发现”。
- 多个账号或项目：使用 `instances` 列表（参见[配置](/zh/docs/configuration/#several-instances)）。
- 每个连接器都会发布 `<name>.can_connect`。监控器目录中为每个云服务商提供了“连接器故障”模板。

## AWS

通过只读 IAM 策略读取 EC2、EBS、CloudWatch 告警和账号身份：

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["ec2:DescribeInstances", "ec2:DescribeInstanceStatus", "ec2:DescribeVolumes",
               "cloudwatch:DescribeAlarms", "sts:GetCallerIdentity"],
    "Resource": "*"
  }]
}
```

```yaml
integrations:
  aws:
    access_key_id: AKIA…
    secret_access_key: "…"
    regions: [eu-west-3, eu-central-1]
    interval: 5m
    metrics: false
```

- 实例：状态、类型、地址、EC2 状态检查和计划事件（`aws.ec2.status`）。
- 处于错误状态的 EBS 卷（`aws.ebs.volume`）、处于告警状态的 CloudWatch 告警（`aws.cloudwatch.alarm`）。
- `metrics: true` 会通过 `cloudwatch:GetMetricData` 增加实例 CPU（请将其加入策略）。AWS 会就该调用向你的账号计费：因此默认关闭。

## Azure

在每个被监控的订阅上拥有 **Reader** 角色的服务主体：

```bash
az ad sp create-for-rbac --name hypha-lecture --role Reader --scopes /subscriptions/<subscription-id>
```

```yaml
integrations:
  azure:
    tenant_id: "…"
    client_id: "…"
    client_secret: "…"
    subscriptions: ["<subscription-id>"]
```

- 虚拟机：规格、系统、电源状态、地址（网络接口和公网 IP）。
- Azure 所见的健康状况（Resource Health）：`azure.vm.health` 检查。被所有者解除分配的虚拟机不算故障。
- 已触发的 Azure Monitor 告警：每个订阅一个检查，一旦没有活动告警即恢复为绿色。

## Google Cloud

拥有 **Compute Viewer** 角色（`roles/compute.viewer`）的服务账号及其 JSON 密钥，放在单独的文件中：

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

项目中每个可用区的实例：状态、类型、地址（`gcp.instance.status`）。正在被 Google 修复的实例（`REPAIRING`）会变为严重。

## OVHcloud

一个 OVHcloud API 应用和一个仅限读取的“consumer”密钥：对 `/dedicated/server*`、`/ip*` 和 `/domain*` 拥有 `GET` 权限。

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

机器上的 Agent 看不到的内容：

- OVHcloud 所见的每台独立服务器的状态（`ovh.dedicated_server.state`）；
- 因垃圾邮件（`ovh.ip.spam`）或入侵（`ovh.ip.antihack`）而被封锁的 IP 地址；
- 正在进行的反 DDoS 清洗（`ovh.ip.mitigation`）；
- 服务和域名的到期情况（`ovh.service.renewal`、`ovh.service.days_left`），每 6 小时读取一次；
- OVHcloud 对你的服务器进行的干预和任务，以事件形式呈现。

只发出 `GET` 请求，每次间隔 200 毫秒；两次轮询之间至少间隔 5 分钟。

## Scaleway

拥有 `InstancesReadOnly` 和 `ElasticMetalReadOnly` 权限的 IAM 成员的 API 密钥：

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

按可用区：实例（状态、锁定、计划维护）和 Elastic Metal 服务器（状态、对 Scaleway ping 的响应）。

## 成本

- 云服务商处：EC2、STS、Azure Resource Manager 和 Compute Engine 的读取不收费；在 AWS，`DescribeAlarms` 属于 CloudWatch 每月免费请求量之内，`metrics: true` 则会计费。请查阅你的云服务商的条款。
- HYPHA 处：连接器读取的每个资源都计为一台设备。参见[价格](/zh/pricing/)。
