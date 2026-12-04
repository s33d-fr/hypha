---
id: api
path: /ja/docs/api/
title: HYPHA API
nav: API
section: 管理
order: 52
updated: 2026-11-19
description: HYPHA の REST API の説明です。キーによる認証、データの取り込み、OpenTelemetry、デプロイイベント、モニター、ダウンタイム、メトリクス、ログ、操作を扱います。
lead: インターフェースでできることは、すべて JSON API を通じて行われます。アプリケーションキーがあれば、自動化できます。
---
## 認証

| 用途 | キー | ヘッダー |
|---|---|---|
| インターフェースと同じ読み取りと書き込み | アプリケーション | `X-Hypha-App-Key: hph_…` |
| データの送信 | 取り込み | `X-Hypha-Api-Key: hph_…`（OTLP では `Authorization: Bearer hph_…` も使えます） |

キーは**設定 › API キー**で作成します（[アカウントとロール](/ja/docs/accounts-and-roles/#keys)を参照）。アプリケーションキーは、作成した人のロールで動作します。ベースアドレス：`https://hypha.s33d.fr/api/v1`（セルフホストの場合は、自分のアドレス）。

## 規約

- リクエストとレスポンスの本文は JSON です。タイムスタンプは Unix ミリ秒です（`ts`、`from`、`to`）。`from` と `to` を指定しない場合は、直近 1 時間です。
- エラー：HTTP ステータスと `{"error": "short_code", "detail": "readable sentence"}`。
- 空のリストは `[]` を返します。ワークスペース外のオブジェクトは 404 `not_found` を返します。
- ページネーション：`limit`（既定は 100、最大 1,000）と、データ量が多い場合の `cursor`。
- プランの上限に達すると、詳細付きで 402 `plan_limit` が返ります。

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## 読み取り

| ルート | 返すもの |
|---|---|
| `GET /hosts` | ホスト、その状態、直近 2 分間の値（`?q=`、`?tag=key:value`） |
| `GET /hosts/{id}` | ホスト 1 台、そのエージェント、直近のチェック |
| `GET /problems` | OK ではないグループ（優先度順） |
| `GET /monitors`、`GET /monitors/{id}/history` | モニターと、モニターの履歴 |
| `POST /metrics/query` | 1 つ以上のクエリの系列（数式付き） |
| `GET /logs/search`、`/logs/facets`、`/logs/histogram`、`/logs/patterns` | ログ検索 |
| `GET /apm/services`、`/apm/traces`、`/apm/traces/{trace_id}` | サービス、トレース、トレースの詳細 |
| `GET /inventory`、`/inventory/packages?name=openssl&version_lt=3.5.2` | インベントリと、フリート全体のパッケージ検索 |
| `GET /certificates` | 収集した証明書（有効期限順） |
| `GET /usage` | 日ごとの使用量 |

メトリクスのクエリの例：

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## 書き込み

| ルート | 効果 |
|---|---|
| `POST /monitors`、`PUT /monitors/{id}`、`DELETE /monitors/{id}` | モニター |
| `POST /monitors/from-template` | テンプレートからモニターを作成：`{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | `until`（ミリ秒）まで、または無期限（`null`）でミュート |
| `POST /monitors/{id}/groups/ack` | コメント付きでグループに確認応答 |
| `POST /downtimes` | ダウンタイム。`{"duration_s": 3600, "scope": {…}}` はすぐに開始します |
| `POST /incidents`、`POST /incidents/from-alert` | インシデント |
| `POST /synthetics`、`POST /synthetics/{id}/run` | シンセティックテスト、即時実行 |
| `POST /dashboards`、`POST /dashboards/import` | ダッシュボード |
| `POST /actions` | リモート操作の提案。承認や却下には、インターフェースで開いたセッションが必要で、キーでは行えません |
| `POST /explain` | AI による説明：`{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`。`kind` には `host`、`log`、`trace`、`error` も指定できます |

## イベント

イベントはタイムラインに表示され、グラフに重ねて表示され、モニターのトリガーにもなります。デプロイの最後に送る例：

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM のグラフとサービスページには、`source:deploy` のイベントが重ねて表示されます。

## データの送信

| ルート | 内容 |
|---|---|
| `POST /api/v1/intake/metrics`、`/logs`、`/checks`、`/events`、`/host`… | エージェントのプロトコル（JSON 本文、gzip 可、最大 10 MB） |
| `POST /v1/traces`、`/v1/metrics`、`/v1/logs` | OpenTelemetry（OTLP/HTTP、protobuf または JSON） |
| `POST /api/v1/intake/rum?token=…` | ブラウザー（RUM スクリプト） |

自分のアプリケーションからは、エージェント経由の OpenTelemetry または StatsD をおすすめします。[トレース](/ja/docs/traces/)と[インテグレーション](/ja/docs/integrations/#your-own-metrics)を参照してください。サーバーは、14 日前から 10 分先までのタイムスタンプを受け付けます。

取り込みのレスポンス：`202 {"status":"ok","accepted":N,"dropped":M}`。401 は不明なキー、403 は失効したキーまたはアプリケーションキー、413 は本文が大きすぎる、429 はレート制限、402 はプランの上限です。

## 公開ページ

- `GET /api/public/status/{slug}`：公開されているステータスページの状態を、認証なしで取得します。
- `GET /api/public/dashboards/{token}`：読み取り専用で共有されているダッシュボード。
