---
id: kubernetes
path: /zh/docs/kubernetes/
title: 监控 Kubernetes
nav: Kubernetes
section: 安装 Agent
order: 13
updated: 2026-11-19
description: 用 HYPHA 监控 Kubernetes 集群：每个节点一个 Agent，使用只读账号读取 API，以及检查和监控器模板。
lead: 需要设置两件事：每个节点上的 Agent 负责系统，另有一个 Agent 使用只读账号读取集群 API。
---
## 节点

像在任何 [Linux](/zh/docs/agent-linux/) 服务器上一样，在每个节点上安装 Agent。它能看到节点的系统、进程、网络和日志。HYPHA 目前不提供 DaemonSet：预期的方式是通过软件包或脚本安装，或使用你惯用的部署工具（Ansible、cloud-init）。

## 集群

每个集群只需一个 Agent 读取 API：可以放在控制平面节点上，或放在能访问 API 的机器上。它读取节点、Pod、Deployment、StatefulSet、DaemonSet 和警告事件。它既不需要 metrics-server，也不需要任何写权限。

### 1. 创建只读账号

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: hypha
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: hypha-lecture
  namespace: hypha
automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: hypha-lecture
rules:
  - apiGroups: [""]
    resources: [nodes, pods, events, namespaces]
    verbs: [get, list, watch]
  - apiGroups: [apps]
    resources: [deployments, statefulsets, daemonsets, replicasets]
    verbs: [get, list, watch]
  - nonResourceURLs: [/version, /healthz, /readyz, /livez]
    verbs: [get]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: hypha-lecture
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: hypha-lecture
subjects:
  - kind: ServiceAccount
    name: hypha-lecture
    namespace: hypha
---
apiVersion: v1
kind: Secret
metadata:
  name: hypha-lecture-jeton
  namespace: hypha
  annotations:
    kubernetes.io/service-account.name: hypha-lecture
type: kubernetes.io/service-account-token
```

该角色不授予对 Secret、ConfigMap、Pod 日志或 `exec` 的访问权限。请验证：

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. 把令牌交给 Agent

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. 声明集群

`/etc/hypha/conf.d/20-kubernetes.yaml`：

```yaml
integrations:
  kubernetes:
    enabled: true
    cluster: production            # kube_cluster tag
    url: https://api.k8s.example:6443
    token_file: /etc/hypha/kubernetes.token   # read again on every pass
    ca_file: /etc/kubernetes/pki/ca.crt
```

然后执行 `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`。

在服务账号拥有该角色的 Pod 中，Agent 会自行找到 API 和挂载的令牌，无需 `url` 或 `token_file`。

多个集群：使用 `instances` 列表，每个集群一个具名条目（参见[配置](/zh/docs/configuration/#several-instances)）。

## HYPHA 采集的内容

| 数据 | 名称 |
|---|---|
| 节点、就绪节点 | `kubernetes.nodes`、`kubernetes.nodes.ready` |
| 节点就绪、压力、cordon（检查） | `kubernetes.node` |
| 运行中、待处理、失败、不可调度的 Pod | `kubernetes.pods.running`、`.pending`、`.failed`、`.unschedulable` |
| 容器重启 | `kubernetes.containers.restarts` |
| 工作负载可用（检查，会点名处于 CrashLoopBackOff 的 Pod） | `kubernetes.workload` |
| 期望副本数和可用副本数 | `kubernetes.workload.desired`、`.available` |
| 每个节点的 CPU 和内存请求 | `kubernetes.node.cpu.requests_pct`、`kubernetes.node.mem.requests_pct` |
| API 可达 | `kubernetes.can_connect` |

在 kubeadm 节点上，把 `/etc/kubernetes/pki/*.crt` 加入被监控的证书（`integrations.x509.paths`）：HYPHA 会在它们一年期限到期前提醒你。

## 监控器模板

目录中的 **Kubernetes** 系列：集群不可达、节点不可用、工作负载降级、容器重启、Pod 不可调度。
