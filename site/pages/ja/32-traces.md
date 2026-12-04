---
id: traces
path: /ja/docs/traces/
title: トレース、OpenTelemetry、エラー、RUM
nav: トレースと OpenTelemetry
section: 監視
order: 32
updated: 2026-11-19
description: OpenTelemetry のトレース、メトリクス、ログを HYPHA に送信します。APM、サービスマップ、エラートラッキング、リアルユーザーモニタリング（RUM）を扱います。
lead: HYPHA は OpenTelemetry に対応しています。アプリケーションは、トレースを直接、またはホストのエージェント経由で送信し、HYPHA はそこからサービス、レイテンシー、エラー、依存関係マップを導き出します。
---
## OpenTelemetry データを送信する

HYPHA は、HTTP 上の OTLP を、protobuf または JSON で受信します。

| シグナル | アドレス |
|---|---|
| トレース | `https://hypha.s33d.fr/v1/traces` |
| メトリクス | `https://hypha.s33d.fr/v1/metrics` |
| ログ | `https://hypha.s33d.fr/v1/logs` |

取り込みキーは、`X-Hypha-Api-Key` ヘッダー、または `Authorization: Bearer <key>` に指定します。

### エージェント経由（推奨）

エージェントのリレーを有効にします。アプリケーションはループバックに送信し、エージェントがキーを付与し、サーバーに到達できないときは再送します。

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### 直接送信する

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### HYPHA が保持するもの

- `service.name` がサービスを決めます。`host.name` によって、トレースは同じ名前のホストに紐付けられます。
- スパンのリソースは、`http.route` から取得し、なければ `url.path`、それもなければ `db.statement`（200 文字）を使います。
- OTLP のステータスが error のスパンは、エラーとして扱われます。
- OTLP メトリクス：ゲージと合計値はポイントになります（累積の合計値はレートになります）。ヒストグラムからは、`.count`、`.sum`、`.avg` と、近似の分位数 `.p50`、`.p95`、`.p99` が得られます。

## APM

{{video:3-traces}}

- **サービス**：各サービスのスループット、エラー率、p50、p95、p99 のレイテンシー。
- **サービスページ**：オペレーション、リソース、グラフ、重ねて表示されるデプロイ、関連するログとモニター。
- **トレース**：サービス、オペレーション、ステータス、最小の所要時間で絞り込みます。トレースは、スパン、属性、イベント、関連するログとともに、ウォーターフォールで表示されます。
- **サービスマップ**：スパンから描かれる依存関係（別のサービスを呼ぶサービス、データベース、外部サービス）を、状態ごとに色分けして表示します。
- **サービスカタログ**：各サービスのチーム、ティア、リンク（ランブック、リポジトリ、ドキュメント、チャット）、モニター、SLO、エラー。ランブックへのリンクは、そのモニターの通知に表示されます。

モニターテンプレート：サービスの HTTP 5xx エラー、p95 レイテンシー、新しいアプリケーションエラー。

## エラートラッキング

**エラー**ページでは、似たエラーが課題（issue）にまとめられます。

- `exception` イベント（`exception.type`、`exception.message`、`exception.stacktrace`）を持つエラースパン。
- スタックトレース（Python、Java、Go、Node）、または `error.kind` と `error.stack` を持つエラーのログ行。
- RUM が報告した JavaScript エラー。

課題のフィンガープリントは、発生元、サービス、種類、スタックの最初の 5 フレームから作られ、行番号や値は含みません。各課題には、そのスタック、ヒストグラム、最新の発生が、対応するトレースまたはログ行とともに表示されます。解決済みの課題が再発すると、再び開かれ、「regressed」（再発）の印が付きます。ボタンは、**解決**、**無視**、**説明**です。

## RUM：リアルユーザーモニタリング

**RUM** ページでアプリケーションを作成し、そのスクリプトをページに追加します。

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

任意の属性：`data-env`、`data-version`、`data-sample`（追跡するセッションの割合、0 〜 1）、`data-full-url`（`true` にすると、クエリを含む完全なアドレスを保持します）。

依存関係のないこのスクリプトは、ページビューとその読み込み時間、LCP、CLS、INP のウェブバイタル、JavaScript エラー、1 秒より遅いリソースを収集します。Cookie は設定しません。セッションはタブ内（`sessionStorage`）に保持され、30 分間操作がないと失効します。RUM ページには、ビュー、セッション、エラー、ウェブバイタルの 75 パーセンタイル、最も遅いページが表示されます。

クライアントトークンで開けるのは、RUM イベントの送信だけです。公開ページに載せても構いません。ただし、別のサイトからデータを送り込まれないよう、アプリケーションの**許可するオリジン**を宣言してください（インストールタブ、1 行に 1 つ、`https://www.example.com`）。宣言すると、それ以外のオリジンからの送信は拒否されます。ホスティング版では、各アプリケーションが受け取るイベントは 1 日あたり最大 500 万件です。
