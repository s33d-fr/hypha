---
id: cloud
path: /ja/docs/cloud/
title: AWS、Azure、Google Cloud、OVHcloud、Scaleway
nav: クラウド
section: インテグレーション
order: 23
updated: 2026-11-19
description: "HYPHA の読み取り専用クラウドコネクターです。AWS の EC2 インスタンス、EBS ボリューム、CloudWatch アラーム、Azure の VM と Resource Health、Compute Engine、OVHcloud のサーバー、Scaleway の Instances と Elastic Metal を扱います。"
lead: エージェントが、読み取り専用のアカウントでプロバイダーの API を読み取ります。インスタンスは、お使いのホストと並んで HYPHA のリソースになります。
---
## 仕組み

- コネクターは、選んだエージェントで動作します。必要なのは、プロバイダーの API への外向きの通信だけです。
- 認証情報を設定すると、すぐに有効になります。認証情報は、root 専用（600）の `conf.d` ファイルに保管してください。
- 各インスタンスまたはサーバーは**クラウドリソース**になります。エージェントのないホストで、問い合わせているエージェントに紐付き、プロバイダー側の状態とそのチェックを持ちます。
- インスタンスの中でも HYPHA エージェントが動いている場合、HYPHA は 2 つを突き合わせ（同じシリアル番号、または同じパブリックアドレス）、1 行にまとめて表示します。ホストのページには「コネクターで確認」と表示されます。
- 複数のアカウントやプロジェクトには、`instances` リストを使います（[設定](/ja/docs/configuration/#several-instances)をご覧ください）。
- 各コネクターは `<name>.can_connect` を公開します。モニターカタログには、プロバイダーごとの「コネクターの失敗」テンプレートがあります。

## AWS

EC2、EBS、CloudWatch アラーム、アカウントの ID を、読み取り専用の IAM ポリシーで読み取ります。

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

- インスタンス：状態、タイプ、アドレス、EC2 のステータスチェックと予定されたイベント（`aws.ec2.status`）。
- エラー状態の EBS ボリューム（`aws.ebs.volume`）、アラーム状態の CloudWatch アラーム（`aws.cloudwatch.alarm`）。
- `metrics: true` にすると、`cloudwatch:GetMetricData` を通じてインスタンスの CPU が加わります（ポリシーに追加してください）。この呼び出しは AWS がお客様のアカウントに課金するため、既定ではオフです。

## Azure

監視する各サブスクリプションで、**閲覧者（Reader）**ロールを持つサービスプリンシパルを使います。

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

- VM：サイズ、システム、電源状態、アドレス（インターフェースとパブリック IP）。
- Azure から見た健全性（Resource Health）：`azure.vm.health` チェック。所有者が割り当て解除した VM は、障害とは見なしません。
- 発生した Azure Monitor のアラート：サブスクリプションごとにチェックが 1 つあり、アクティブなアラートがなくなると、すぐに緑に戻ります。

## Google Cloud

**Compute Viewer** ロール（`roles/compute.viewer`）を持つサービスアカウントと、その JSON キーを、別のファイルで使います。

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

プロジェクトのすべてのゾーンのインスタンス：状態、タイプ、アドレス（`gcp.instance.status`）。Google が修復中のインスタンス（`REPAIRING`）は重大になります。

## OVHcloud

OVHcloud の API アプリケーションと、読み取りだけに限定した「コンシューマー」キーを使います。`/dedicated/server*`、`/ip*`、`/domain*` に対する `GET` 権限です。

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

マシン上のエージェントからは見えないもの：

- OVHcloud から見た各専用サーバーの状態（`ovh.dedicated_server.state`）。
- スパム（`ovh.ip.spam`）や不正アクセス（`ovh.ip.antihack`）でブロックされた IP アドレス。
- 進行中の DDoS 対策（`ovh.ip.mitigation`）。
- サービスとドメインの有効期限（`ovh.service.renewal`、`ovh.service.days_left`）。6 時間ごとに読み取ります。
- お使いのサーバーに対する OVHcloud の作業とタスク。イベントとして扱います。

送信するのは `GET` リクエストだけで、200 ms の間隔を空け、2 回の取得の間は最低 5 分空けます。

## Scaleway

`InstancesReadOnly` と `ElasticMetalReadOnly` を持つ IAM メンバーの API キーを使います。

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

ゾーンごとに、インスタンス（状態、ロック、予定されたメンテナンス）と Elastic Metal サーバー（状態、Scaleway の ping への応答）を読み取ります。

## 費用

- プロバイダー側：EC2、STS、Azure Resource Manager、Compute Engine の読み取りは課金されません。AWS では、`DescribeAlarms` は CloudWatch の月間無料リクエスト枠に収まり、`metrics: true` は課金されます。プロバイダーの利用規約をご確認ください。
- HYPHA 側：コネクターが読み取った各リソースは、1 台のデバイスとして数えられます。[料金](/ja/pricing/)をご覧ください。
