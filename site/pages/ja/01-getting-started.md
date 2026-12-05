---
id: getting-started
path: /ja/docs/getting-started/
title: HYPHA をはじめる
nav: はじめに
section: はじめに
order: 2
updated: 2026-11-19
description: HYPHA のアカウントを作成し、最初のエージェントをインストールして、最初のアラートを受け取るまでを 10 分で説明します。
lead: アカウントとエージェントがあれば、最初のデータは 1 分以内に届きます。所要時間の目安は 10 分です。
---
## 1. アカウントを作成する

1. [hypha.s33d.fr](https://hypha.s33d.fr) を開き、**ログイン**を選びます。
2. S33D アカウントでログインします。アカウントがない場合は、メールアドレス、または Google、Microsoft、Apple、Facebook、GitHub のアカウントで作成できます。
3. 初めてのログインで、HYPHA が Découverte プランの**ワークスペース**を作成します。無料で、クレジットカードは不要です。

新しいワークスペースには次のものが付属します。

- アカウントのメールアドレス宛ての、メール通知チャネル。
- そのチャネルに結び付いた 6 つのモニター：ホストからの報告なし、ディスク容量逼迫、メモリ飽和、systemd ユニットの失敗、Windows サービスの停止、証明書の期限切れ間近（名前は今のところフランス語です。自由に変更してください）。

何も設定しなくても、よくある障害の通知を受け取れます。

> データを自社内に置く必要がありますか。同じソフトウェアを自社のサーバーにインストールできます。[セルフホスト](/ja/docs/self-hosting/)をご覧ください。

## 2. エージェントをインストールする

**設定 › エージェントのインストール**を開きます。このページには、お使いのシステム向けのコマンドが表示され、取り込みキーも作成できます（**キーを作成して挿入**ボタン）。

Linux の場合：

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Windows の場合は、管理者として実行した PowerShell で次を実行します。

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

システムごとの詳細：[Linux](/ja/docs/agent-linux/)、[Windows](/ja/docs/agent-windows/)、[macOS](/ja/docs/agent-macos/)、[Docker](/ja/docs/agent-docker/)、[Kubernetes](/ja/docs/kubernetes/)。

## 3. データを確認する

1 分ほどで、ホストが**インフラストラクチャ**に表示されます。概要ではメトリクスを確認でき、ホストのページではプロセス、ログ、チェック、インベントリを確認できます。

エージェントがまだ接続されていない間は、概要に手順が 3 つ表示されます。

## 4. アラートを受け取る

既定の 6 つのモニターが、すでにホストを監視しています。さらに進めるには、次の方法があります。

- **モニター › 新しいモニター › テンプレートから**では、90 種類を超えるテンプレートを選べます。CPU、メモリ、48 時間以内のディスク満杯、証明書、データベース、クラウド、Kubernetes などです。
- **設定 › 通知チャネル**から、Slack、Teams、Telegram、Discord、PagerDuty、Webhook などのチャネルを追加できます。
- 各チャネルの**テスト送信**ボタンで、通知が宛先に届くかを確認できます。

## 5. チームを招待する

**設定 › メンバー**から、メールアドレスを指定してロールを付けて招待します。ロールは閲覧者、メンバー、管理者、オーナーから選べます。招待は、相手が初めてログインした時点で有効になります。[アカウントとロール](/ja/docs/accounts-and-roles/)をご覧ください。

## 次のステップ

- ホスト上のソフトウェアを接続する：[インテグレーション](/ja/docs/integrations/)と[データベース](/ja/docs/databases/)。
- ネットワーク機器を監視する：[SNMP](/ja/docs/snmp/)。
- AWS、Azure、Google Cloud、OVHcloud、Scaleway のアカウントを読み取る：[クラウド](/ja/docs/cloud/)。
- 障害を理解して復旧する：[説明と復旧](/ja/docs/explain-and-repair/)。
