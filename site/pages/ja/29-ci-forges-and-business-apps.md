---
id: ci-forges
path: /ja/docs/ci-forges-and-business-apps/
title: "CI、フォージ、レジストリ、業務アプリ：Jenkins、GitHub、Zot、Odoo"
nav: CI、フォージ、業務アプリ
section: インテグレーション
order: 29
updated: 2026-11-21
description: "Jenkins（JSON API）、GitHub と GitHub Enterprise Cloud（読み取り専用コネクター）、Zot OCI レジストリ（メトリクス拡張）、Odoo（ヘルス、バージョン、ワーカー）向けの HYPHA エージェントのインテグレーション。設定、権限、メトリクス、チェック、モニターテンプレートを説明します。"
lead: 失敗するビルド、増えるキュー、赤くなったワークフロー、レジストリ、ERP を、エージェントが読み取り専用で監視します。
---
## 基本の考え方

これらのインテグレーションは、他のインテグレーション（[アプリケーションとサービス](/ja/docs/applications-and-services/)）と同じルールに従います。`auto` モードでは、ソフトウェアが通常のアドレスで応答すれば、プローブは自動で有効になります。設定にアドレスやアカウントを書くと、それが意思表示となり、失敗は最初の実行から報告されます。ソフトウェアを一度検出すると、応答が止まったときに `<name>.can_connect` チェックが重大になります。複数の対象は `instances` で宣言します（[設定](/ja/docs/configuration/)）。何も書き込みません。ビルドの開始、ワークフローの再実行、イメージのプッシュ、Odoo データベースを開くことは一切ありません。

各インテグレーションには、[モニターテンプレート](/ja/docs/monitors/)（ファミリー「CI et forges」、「Dépôts et registres」、「Applications métier」）と、すぐに使えるダッシュボード（**ダッシュボード › カタログ**）があります。

## Jenkins

エージェントは 60 秒ごとに Jenkins の JSON API を読み取ります。`/api/json`（ジョブと最新のビルド、フォルダーとマルチブランチプロジェクトは 3 階層まで）、`/queue/api/json`（ビルドキュー）、`/computer/api/json`（エグゼキューターとノード）、そして Metrics プラグインがインストールされていれば、そのヘルスチェックです。`auto` モードでは、`127.0.0.1:8080` で Jenkins が応答すると（`X-Jenkins` ヘッダー）、プローブが有効になります。

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

アカウントの権限（マトリックス戦略）：**Overall/Read**、**Job/Read**、**Agent/ExtendedRead**。任意：Metrics プラグインのヘルスチェック用に **Metrics/HealthCheck**。ノードの空き容量とレスポンスタイム用に **Agent/Connect**（Jenkins はこの権限がないと表示しません）。Agent/Connect は、ビルドエージェントの接続も許可します。ノードのディスク容量がそのリスクより重要な場合にだけ付与してください。

| メトリクス | 意味 |
|---|---|
| `jenkins.jobs.total`、`.failing`、`.unstable`、`.disabled`、`.building` | 追跡中のジョブ、最後のビルドが失敗、不安定、無効、実行中 |
| `jenkins.job.health`（`job`） | ジョブの健全性（0 から 100、Jenkins の天気アイコン） |
| `jenkins.job.last_build.duration`（`job`） | 最後に完了したビルドの所要時間（秒） |
| `jenkins.job.last_success.age`（`job`） | 最後に成功したビルドからの経過時間 |
| `jenkins.queue.size`、`.blocked`、`.buildable`、`.stuck`、`.oldest_age` | ビルドキュー：待機中、ブロック中、実行可能、「stuck」の印が付いたもの、最も古いものの待ち時間 |
| `jenkins.executors.total`、`.busy`、`.idle`、`.usage` | エグゼキューター、ビジー、アイドル、ビジー率（%） |
| `jenkins.nodes.total`、`.offline`、`jenkins.node.offline`、`.executors`（`node`） | ノードとオフラインのノード |
| `jenkins.node.disk_free`、`.disk_free_percent`、`.temp_free`、`.response_time`（`node`） | ノードの空き容量とレスポンスタイム（Agent/Connect 権限が必要） |
| `jenkins.health_check`（`check`） | Metrics プラグインのチェック（1 は正常、0 は失敗） |
| `jenkins.quieting_down` | シャットダウンの準備中は 1 |

チェック：`jenkins.can_connect`。ジョブごとの `jenkins.job.status`（最後のビルドが失敗したら CRIT、不安定または中断なら WARN。一度もビルドされていない、または無効なジョブは判定しません）。ノードごとの `jenkins.node.status`（オフラインは CRIT、管理者がオフラインにした場合は WARN）。`jenkins.queue`（Jenkins がビルドを stuck としたときに WARN。理由として、ラベルに合致するノードがないことなどが付きます）。`jenkins.health`（Metrics プラグインのチェックが失敗したら CRIT、シャットダウンの準備中は WARN）。

テンプレート：**Jenkins injoignable**、**Tâche Jenkins en échec**、**Nœud Jenkins hors ligne**、**Builds bloqués dans la file Jenkins**、**Attente dans la file Jenkins**、**Exécuteurs Jenkins saturés**、**Place libre d'un nœud Jenkins**、**Santé de Jenkins**。すぐに使えるダッシュボード：**Jenkins**。

Jenkins 2.580.2 LTS（イメージ `jenkins/jenkins:lts-jdk21`、Folders と Metrics プラグイン）で、上記の権限を持つアカウントを使って検証しました。成功、失敗、不安定、入れ子のジョブ、ラベルに合うノードがなくて止まったビルド、一度も接続されていないノード（CRIT）、Jenkins の停止（CRIT、その後正常に復帰）を確認しています。

## GitHub

**github.com** または **GitHub Enterprise Cloud**（`*.ghe.com`）に接続する読み取り専用のコネクターです。[クラウドコネクター](/ja/docs/cloud/)と同じ作りで、エージェント 1 つがポーリングし、そのメトリクスにはそのエージェントの名前が付きます。`interval` ごと（既定は 5 分）に、名前を指定したリポジトリごとに、次を取得します。

- 既定のブランチ（6 時間ごとに再取得）。
- 最新 100 件の GitHub Actions の実行：既定のブランチでの各ワークフローの最後に完了した実行（プルリクエストとタグは除外）、キュー待ちと実行中の実行。
- 許可されたトークンがあれば、未解決の Dependabot、コードスキャン、シークレットスキャンのアラート（種類ごとに最大 100 件）。
- API の割り当て量（`/rate_limit`。割り当て量には数えられません）。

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

トークンがない場合、読み取れるのは公開リポジトリだけで、GitHub はマシンの公開アドレスに**毎時 60 リクエスト**を割り当てます（リポジトリごと、ポーリングごとに 2 リクエスト）。そのため間隔は最低 5 分となり、名前を指定したリポジトリがこの割り当て量を超えそうなときは、エージェントが警告します。トークンがある場合（毎時 5,000 リクエスト）は、最低 1 分です。推奨するトークンは、追跡するリポジトリに限定した**きめ細かいトークン（fine-grained token）**で、読み取り専用です。**Actions**、**Metadata**、そしてアラート用に **Dependabot alerts**、**Code scanning alerts**、**Secret scanning alerts** を付与します。トークンで読み取れない種類のアラートはスキップされ、`github.can_connect` のメッセージに名前が出ます。

| メトリクス | 意味 |
|---|---|
| `github.workflows.failing`（`repo`） | 既定のブランチでの最新の実行が失敗したワークフロー |
| `github.workflow.run.duration`（`repo`、`workflow`） | 最後に完了した実行の所要時間 |
| `github.runs.queued`、`.in_progress`、`.queued.oldest_age`（`repo`） | キュー待ちの実行、実行中の実行、最も古いキュー待ちの実行の待ち時間（秒） |
| `github.dependabot.alerts`、`github.code_scanning.alerts`（`repo`、`severity`） | 重大度別（critical、high、medium、low）の未解決アラート |
| `github.secret_scanning.alerts`（`repo`） | 漏えいしたシークレット、未解決のアラート |
| `github.rate_limit.limit`、`.remaining`、`.used_percent` | API の割り当て量 |

チェック：`github.can_connect`。ワークフローごとの `github.workflow.status`（失敗またはタイムアウトは CRIT、キャンセルまたはアクション待ちは WARN）。リポジトリごとの `github.security`（critical のアラートまたは漏えいしたシークレットが未解決なら CRIT、high のアラートなら WARN）。`github.rate_limit`（割り当て量の 10 % を下回ると WARN、使い切ると CRIT）。GitHub 自身のワークフロー（Dependabot、依存関係グラフ）は、パスで表されます（`dependabot/update-graph`）。

テンプレート：**Connecteur GitHub en échec**、**Workflow GitHub Actions en échec**、**Exécutions GitHub Actions en file**、**Alertes de sécurité GitHub**、**Quota de l'API GitHub**。すぐに使えるダッシュボード：**GitHub**。

トークンなしで、公開リポジトリを使い、公開されている github.com の API で検証しました（成功したワークフロー、Dependabot の動的ワークフロー）。トークン、セキュリティアラート、GitHub Enterprise Cloud は、GitHub REST API のドキュメント（バージョン 2022-11-28）とそのレスポンス形式に従っており、エージェントのテストで再現していますが、実際のアカウントではまだ読み取っていません。

## Zot

[Zot](https://zotregistry.dev) OCI レジストリは、`metrics` 拡張を通じて Prometheus 形式でメトリクスを公開します（フルイメージ。「minimal」イメージにはありません）。Zot の `config.json` に次を書きます。

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

次に、[OpenMetrics リーダー](/ja/docs/prometheus-software/)の `zot` プロファイルを使います。

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| メトリクス | 意味 |
|---|---|
| `zot.http.requests`（`code`、`method`） | 毎秒のリクエスト数 |
| `zot.http.latency`（`method`） | レイテンシー（ヒストグラム：`.p50`、`.p95`、`.p99`、`.avg`） |
| `zot.repo.downloads`、`zot.repo.uploads`（`repo`） | 毎秒のイメージのダウンロードとアップロード |
| `zot.repo.storage`（`repo`） | リポジトリごとの使用容量（バイト） |
| `zot.storage.lock_latency`（`locktype`） | ストレージのロック待ち（ヒストグラム） |
| `zot.gc.duration` | ストレージのガベージコレクション（サマリー） |
| `zot.scheduler.queue`（`priority`）、`zot.scheduler.workers`（`state`）、`.workers_total`、`zot.scheduler.generators` | バックグラウンドタスク：キュー、ビジーまたはアイドルのワーカー |

テンプレート：**Zot injoignable**、**Tâches en retard dans Zot**、**Verrous du stockage Zot lents**。すぐに使えるダッシュボード：**Zot**。

Zot v2.1.23（イメージ `zot-linux-amd64`、コンテナ内）で検証しました。イメージのプッシュとプル、レジストリの停止（`openmetrics.can_connect` が CRIT、その後正常に復帰）を確認しています。

## Odoo

エージェントは 30 秒ごとに、アカウントなしで Odoo（17 以降）を読み取ります。

- `/web/health`。Odoo 18 以降は `?db_server_status=1` で、PostgreSQL サーバーが応答するかも確認します。失敗すると「fail」が返ります。
- XML-RPC（`/xmlrpc/2/common`、`version` メソッド）によるバージョン。XML-RPC が無効または削除されている場合は `/web/webclient/version_info` にフォールバックします。
- それぞれのレスポンスタイム。
- URL がマシン自身を指しているとき：`/proc` にある Odoo のプロセス（マスターまたはスレッド型サーバー、ワーカー、ライブ通知用の gevent プロセス）と、その常駐メモリ。`setproctitle` がインストールされていれば HTTP ワーカーと cron ワーカーを区別します。なければ（公式イメージ）、どちらも「worker」になります。

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| メトリクス | 意味 |
|---|---|
| `odoo.response_time`（`endpoint`：`health`、`xmlrpc`、`version_info`） | レスポンスタイム（ミリ秒） |
| `odoo.database.reachable` | Odoo の PostgreSQL サーバーが応答すれば 1（Odoo 18 以降） |
| `odoo.processes`、`odoo.processes.memory`（`role`：`main`、`worker`、`http`、`cron`、`gevent`） | ロールごとのプロセスと常駐メモリ |
| `odoo.workers` | 実行中のワーカー（マルチプロセスモード、`workers` > 0） |

チェック：`odoo.can_connect`（バージョン付き）と `odoo.health`（`/web/health` が「fail」を返したら CRIT）。PostgreSQL 自体は、[PostgreSQL インテグレーション](/ja/docs/databases/)で監視します。

テンプレート：**Odoo injoignable**、**Odoo en défaut**、**Odoo lent**。すぐに使えるダッシュボード：**Odoo**。

Odoo 19.0（公式イメージ `odoo:19`、HTTP ワーカー 2 つと cron 1 つのマルチプロセスモード、PostgreSQL 17）で検証しました。XML-RPC によるバージョンの読み取り、5 つのプロセス（マスター、ワーカー 3 つ、gevent）の確認、データベースへの接続の禁止（`odoo.health` が CRIT、その後正常に復帰）、Odoo の停止（CRIT）を確認しています。
