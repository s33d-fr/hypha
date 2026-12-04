---
id: kubernetes
path: /ja/docs/kubernetes/
title: Kubernetes を監視する
nav: Kubernetes
section: エージェントのインストール
order: 13
updated: 2026-11-19
description: "HYPHA で Kubernetes クラスターを監視します。各ノードのエージェント、読み取り専用アカウントによる API の読み取り、チェック、モニターテンプレートを説明します。"
lead: 設定するのは 2 つです。システムを見る各ノードのエージェントと、読み取り専用アカウントでクラスターの API を読む 1 つのエージェントです。
---
## ノード

各ノードには、通常の [Linux](/ja/docs/agent-linux/) サーバーと同じようにエージェントをインストールします。エージェントは、ノードのシステム、プロセス、ネットワーク、ジャーナルを見ます。HYPHA は DaemonSet をまだ提供していません。パッケージやスクリプトによるインストール、または普段お使いのデプロイツール（Ansible、cloud-init）での配布を想定しています。

## クラスター

API を読むエージェントは、クラスターごとに 1 つだけです。コントロールプレーンのノード、または API に到達できるマシンに置きます。このエージェントは、ノード、Pod、Deployment、StatefulSet、DaemonSet、警告イベントを読みます。metrics-server も書き込み権限も不要です。

### 1. 読み取り専用アカウントを作成する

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

このロールでは、Secret、ConfigMap、Pod のログ、`exec` にはアクセスできません。確認するには次を実行します。

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. トークンをエージェントに渡す

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. クラスターを宣言する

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

そのあと `sudo hypha-agent check-config && sudo systemctl restart hypha-agent` を実行します。

このロールを持つサービスアカウントで動く Pod の中では、エージェントが `url` や `token_file` なしで、API とマウントされたトークンを自分で見つけます。

複数のクラスターを扱うには、`instances` リストにクラスターごとに名前付きの項目を 1 つずつ書きます（[設定](/ja/docs/configuration/#several-instances)をご覧ください）。

## HYPHA が収集するもの

| データ | 名前 |
|---|---|
| ノード、Ready のノード | `kubernetes.nodes`、`kubernetes.nodes.ready` |
| ノードの Ready、負荷、cordon（チェック） | `kubernetes.node` |
| 実行中、保留中、失敗、スケジュール不能な Pod | `kubernetes.pods.running`、`.pending`、`.failed`、`.unschedulable` |
| コンテナの再起動 | `kubernetes.containers.restarts` |
| ワークロードの可用性（チェック。CrashLoopBackOff の Pod は名前を表示） | `kubernetes.workload` |
| 目標のレプリカ数と利用可能なレプリカ数 | `kubernetes.workload.desired`、`.available` |
| ノードごとの CPU とメモリのリクエスト | `kubernetes.node.cpu.requests_pct`、`kubernetes.node.mem.requests_pct` |
| API への到達性 | `kubernetes.can_connect` |

kubeadm のノードでは、監視対象の証明書（`integrations.x509.paths`）に `/etc/kubernetes/pki/*.crt` を追加してください。1 年の有効期限が切れる前に、HYPHA が警告します。

## モニターテンプレート

カタログの **Kubernetes** ファミリー：クラスターに到達不能、ノード利用不可、ワークロードの劣化、コンテナの再起動、スケジュール不能な Pod。
