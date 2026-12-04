---
id: metrics
path: /ja/docs/metrics/
title: メトリクスとダッシュボード
nav: メトリクスとダッシュボード
section: 監視
order: 30
updated: 2026-11-20
description: HYPHA のメトリクスクエリ言語、数式と関数、エクスプローラー、ダッシュボードとそのウィジェット、読み取り専用の公開共有について説明します。
lead: 短いクエリ、数式、関数、そしてチーム全員で共有するウィジェットのグリッドです。
---
## クエリ言語

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **集計**（系列をまたぐ）：`avg`、`sum`、`min`、`max`、`count`。
- **フィルター**：`key:value`、除外は `!key:value`、前方一致は `key:prefix*`、すべてを対象にするには `*`。
- **グループ化**：`by {host}`、`by {host,mount}`。
- **時間集計**（任意）：`.rollup(avg|sum|min|max|last, <seconds>)`。

例：

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA は、2 日前までは生のポイントを、60 日前までは 5 分ごとの集計を、それより前は 1 時間ごとの集計を読み取ります。

### 数式と関数

各クエリには識別子（`a`、`b`…）があり、数式でそれらを組み合わせます（`a / b * 100`）。関数は、クエリにも数式にも使えます。

| ファミリー | 関数 |
|---|---|
| 算術 | `abs`、`log2`、`log10`、`cumsum`、`per_second`、`rate`、`derivative` |
| 平滑化 | `moving_avg(x, n)`、`ewma(x, n)`、`median(x, n)` |
| 比較 | `timeshift(x, -86400)`（1 日前の同じ曲線） |
| 選択 | `top(x, 5, 'mean', 'desc')`、`clamp_min`、`clamp_max`、`fill(x, 'zero')` |
| 分析 | `forecast(x, 'linear', horizon)`、`anomalies(x, 'agile', 2)`、`outliers(x, 'mad', 3)` |

## エクスプローラー

**メトリクス**ページでは、メトリクスを探し、そのタグを提案し、クエリと数式をグラフにして、ビューを保存できます。各メトリクスには、単位と説明を付けられます（`system.*`、`snmp.*`、`postgresql.*`、`haproxy.*`、`nginx.*` にはカタログが用意されています）。

## ダッシュボード

2 つのダッシュボードが標準で付属します。**Vue système**（システム）と **Vue réseau**（ネットワーク）で、フランス語のタイトルで作成されており、名前を変更できます。自分で作成するダッシュボードは、12 列のグリッドに配置します。

ウィジェット：時系列、クエリの値、ランキング、ログストリーム、モニターのサマリー、ノート、ホストマップ、チェックの状態、ヒートマップ、分布、テーブル、変化、散布図、円グラフ、イベントのタイムライン、しきい値付きのモニターグラフ、モニターの値、サービスマップ、ネットワークマップ、問題、SLO 一覧、画像、埋め込みフレーム（同一オリジン）、グループ。

ダッシュボードの機能：

- テンプレート変数（複数の値に対応。`$host`、`$env`）。
- イベントの重ね表示（たとえばデプロイ：`source:deploy`）。
- 前の期間との比較、対数軸、色付きのしきい値。
- 複製、フォルダー、自動更新、全画面の TV モード。
- JSON のエクスポートとインポート。

### すぐに使えるダッシュボードのカタログ

**ダッシュボード › カタログ**：ファミリー別に並んだ約 30 のすぐに使えるダッシュボードを、ワンクリックでワークスペースにインストールできます。インストールしたダッシュボードは通常のダッシュボードになり（編集、複製、エクスポートが可能）、2 回インストールすると 2 つのダッシュボードができます。クエリの対象はエージェントが公開するメトリクスなので、インテグレーションが有効になるまでダッシュボードは空のままです。ダッシュボードのタイトルは今のところフランス語ですが、どのダッシュボードも名前を変更できます。

| ファミリー | ダッシュボード |
|---|---|
| システム | システムビュー、ネットワークビュー、システムの詳細、ハードウェア（SMART、センサー）、Windows（IIS、SQL Server） |
| データベース、検索、キュー | PostgreSQL、MySQL と MariaDB、Redis と Valkey、Memcached、MongoDB、OpenSearch と Elasticsearch、RabbitMQ |
| Web、メール、ネットワーク、セキュリティ | nginx と Apache、HAProxy、メール（Postfix、Dovecot、rspamd、Exchange）、BIND DNS、SNMP デバイス、証明書とアクセス |
| コンテナ、仮想化、クラウド | Docker、Kubernetes、KVM と VirtualBox、Proxmox VE、Hyper-V、VMware vSphere、クラウド（AWS、Azure、Google Cloud、Scaleway、OVHcloud） |
| 汎用収集 | OpenMetrics ターゲット、node_exporter、Prometheus サーバー、プラグイン、syslog で受信したログ（[汎用収集](/ja/docs/generic-collection/)を参照） |

API：`GET /api/v1/dashboards/catalogue`、`POST /api/v1/dashboards/catalogue/{id}`。

### 読み取り専用の公開共有

管理者は、秘密のリンク（`/share/?t=…`）でダッシュボードを公開できます。このリンクで実行されるのは、ダッシュボードのウィジェットのクエリだけで、読み取り専用です。リンクはいつでも取り消せます。

## メトリクスを送信する

- StatsD：[インテグレーション](/ja/docs/integrations/#your-own-metrics)を参照してください。
- Prometheus または OpenMetrics 形式の `/metrics` ページ：[汎用収集](/ja/docs/generic-collection/)を参照してください。
- OpenTelemetry：`/v1/metrics` への OTLP メトリクス。[トレース](/ja/docs/traces/)を参照してください。
- デプロイイベント：[API](/ja/docs/api/#events) を参照してください。
