---
id: docs
path: /ja/docs/
title: HYPHA ドキュメント
nav: 概要
section: はじめに
order: 1
updated: 2026-11-20
description: "S33D の監視プラットフォーム HYPHA のドキュメントです。エージェントのインストール、インテグレーションの接続、メトリクス・ログ・トレースの確認、アラートと復旧までを説明します。"
lead: HYPHA はサーバー、アプリケーション、ネットワーク、クラウドを監視します。障害の原因をお使いの言語で説明し、そのうえで復旧手順を提案します。ワンクリックで承認できます。
---
## まずはここから

<div class="cards">
<a class="card" href="/ja/docs/getting-started/"><b>はじめに</b><span>アカウントを作成し、最初のエージェントをインストールして、最初のアラートを受け取ります。</span></a>
<a class="card" href="/ja/docs/videos/"><b>動画</b><span>実際の画面で収録した 7 本の短いデモです。</span></a>
<a class="card" href="/ja/docs/agent-linux/"><b>エージェントのインストール</b><span>Linux、Windows、Docker、Kubernetes。</span></a>
<a class="card" href="/ja/docs/integrations/"><b>インテグレーション</b><span>データベース、メール、Web サーバー、SNMP、クラウド、ハイパーバイザー。</span></a>
<a class="card" href="/ja/docs/monitors/"><b>モニター</b><span>しきい値、異常検知、予測、90 種類を超える既製テンプレート。</span></a>
<a class="card" href="/ja/docs/explain-and-repair/"><b>説明と復旧</b><span>障害の原因とその根拠、そしてワンクリックで承認するアクション。</span></a>
<a class="card" href="/ja/docs/api/"><b>API</b><span>キー、データの取り込み、OpenTelemetry、自動化。</span></a>
<a class="card" href="/ja/docs/self-hosting/"><b>セルフホスト</b><span>同じソフトウェアを自社のサーバーで動かし、データを手元に置きます。</span></a>
</div>

## HYPHA でできること

- **インフラストラクチャ**：Linux と Windows のホスト、プロセス、ネットワーク、コンテナ、ハードウェアとソフトウェアのインベントリ、証明書。
- **ログ**：収集、全文検索、ファセット、パターン、除外フィルター、機密データのマスキング。
- **トレース**：OpenTelemetry、サービスマップ、エラー追跡、リアルユーザーモニタリング（RUM）。
- **ネットワークとクラウド**：SNMP 機器、AWS、Azure、Google Cloud、OVHcloud、Scaleway、vSphere、Proxmox、Hyper-V、KVM。
- **アラート**：モニター、Problems ビュー、スマートフォンへのプッシュ通知を含む 12 種類の通知チャネル、ダウンタイム、エスカレーション、インシデント、SLO、ステータスページ。
- **説明と復旧**：S33D の AI が考えられる原因を根拠とともに説明します。名前の付いたアクションをワンクリックで承認すると、エージェントが実行します。

## 2 つの使い方

| | ホスティング版 | セルフホスト |
|---|---|---|
| データの保管場所 | フランス国内の S33D 自社インフラ | お客様のサーバー |
| プラン | Découverte（無料）、Pro、Entreprise | Libre（無料） |
| 始め方 | S33D アカウントを作成し、エージェントをインストール | `docker compose up -d` を実行し、エージェントをインストール |

プランと料金は[料金](/ja/pricing/)のページをご覧ください。サーバーは AGPL v3 ライセンス、エージェントは Apache 2.0 ライセンスで公開しています。

## HYPHA の用語

- **ワークスペース**：HYPHA での組織です。メンバー、キー、モニター、データはワークスペースに属します。
- **エージェント**：各マシンにインストールする `hypha-agent` プログラムです。メトリクス、ログ、チェックを送信し、指定した機器や API に問い合わせます。
- **ホスト**：監視対象のマシンです。SNMP 機器やクラウドリソースもホストとして表示されます。
- **モニター**：データを評価して状態（OK、警告、アラート、データなし）を切り替えるルールです。
- **グループ**：モニターの 1 行です。たとえば、ホスト単位でグループ化したモニターでは `host:web-02` です。
