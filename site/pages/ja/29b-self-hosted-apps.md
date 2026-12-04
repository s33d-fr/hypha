---
id: self-hosted-apps
path: /ja/docs/self-hosted-apps/
title: "セルフホストアプリ：Nextcloud、Jellyfin、Syncthing、Immich、Forgejo、Matrix、Home Assistant、Mastodon"
nav: セルフホストアプリ
section: インテグレーション
order: 29
updated: 2026-11-21
description: "HYPHA で、人気のセルフホストアプリケーションを監視します。Nextcloud、Jellyfin、Syncthing、Immich、Gitea と Forgejo、Matrix Synapse、Home Assistant、Mastodon を、API または Prometheus メトリクス経由で扱います。"
lead: 自分でホストする 8 つのアプリケーションを、それぞれのネイティブなインターフェースから読み取ります。ヘルス、ユーザー、ジョブキュー、ストレージ、同期を対象に、アプリごとにモニターテンプレートとすぐに使えるダッシュボードを用意しています。
---
## 一覧

各アプリケーションは、最も直接的な方法で読み取ります。Prometheus メトリクスでは要点が足りない場合（Nextcloud、Jellyfin、Syncthing、Immich）は API を使い、それ以外は [OpenMetrics リーダー](/ja/docs/generic-collection/)のプロファイルを使います。すべて、S33D のテスト環境でコンテナとして動かした実際のソフトウェアで検証しました（最後の列）。

| アプリケーション | 収集 | 有効化 | 名前空間 | 検証環境 |
|---|---|---|---|---|
| Nextcloud | プローブ：`status.php` と serverinfo API | `url` を設定したとき | `nextcloud.*` | Nextcloud 35.0.3（serverinfo 7.0.0） |
| Jellyfin | プローブ：`/health` とサーバー API | `127.0.0.1:8096` で自動 | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | プローブ：REST API | `127.0.0.1:8384` で自動 | `syncthing.*` | Syncthing 2.1.7（連携した 2 台のデバイス） |
| Immich | プローブ：サーバー API | `url` を設定したとき | `immich.*` | Immich 3.4.2 |
| Gitea と Forgejo | `gitea` または `forgejo` プロファイル（`/metrics`） | 宣言が必要 | `gitea.*` | Gitea 28.4.0、Forgejo 13.0.5 |
| Matrix Synapse | `synapse` プロファイル（`/_synapse/metrics`） | 宣言が必要 | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | `homeassistant` プロファイル（`/api/prometheus`） | 宣言が必要 | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | `mastodon` と `mastodon_streaming` プロファイル | 宣言が必要 | `mastodon.*`、`mastodon_streaming.*` | Mastodon 4.7.6（Web、Sidekiq、ストリーミング） |

プローブは読み取りしか行いません。書き込みも、ジョブの開始も、アプリケーションが外部のサービスに接続するような呼び出しもありません。キーは、エージェントだけが読めるファイル（`api_key_file`、`token_file`）に置くのが最適です。ファイルは収集のたびに読み直されるため、キーを変更してもエージェントを再起動せずに反映されます。`hypha-agent check-config` では、キーはマスクされて表示されます。

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

4 つのプローブは `instances` を受け付けます（1 台のマシンで複数の Nextcloud や Syncthing を動かす場合。それぞれに `name` を付け、タグ `instance_name` になります）。

## Nextcloud

プローブはまず、アカウントなしで `status.php` を読みます（インストール済みか、メンテナンスモードか、データベースのアップグレード待ちか、バージョン）。続いて、**serverinfo** アプリ（標準で同梱され、有効になっています）の API を読みます。最も簡単なのは、serverinfo 専用のトークンを使う方法です。このトークンでは、これらの統計にしかアクセスできません。

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

同じトークンを `token_file` に入れます（ヘッダー `NC-Token`）。別の方法として、管理者アカウントとアプリパスワード（`username`、`password`）も使えます。

- チェック：`nextcloud.can_connect`、`nextcloud.status`（メンテナンスモード、データベースが `occ upgrade` を待っているとき、インストールが未完了のときは重大（critical）。この場合、serverinfo には問い合わせません）。
- `nextcloud.maintenance`、`nextcloud.needs_db_upgrade`、`nextcloud.info`（タグ `version`）。
- `nextcloud.users`、`nextcloud.users.disabled`、`nextcloud.users.active`（タグ `period`：`5m`、`1h`、`24h`、`7d`、`30d`）、`nextcloud.files`、`nextcloud.storages`。
- `nextcloud.shares`、`nextcloud.shares.by_type`（`user`、`group`、`link`、`mail`、`room`、`federated_sent`、`federated_received`）、`nextcloud.shares.link_no_password`。
- `nextcloud.storage.free`（データフォルダーの空き容量）、`nextcloud.database.size`（タグ `db_type`）。
- PHP：`nextcloud.php.memory_limit`、`nextcloud.php.opcache.hit_rate`、`.opcache.memory.used`、`.memory.free`、`.memory.wasted`、`nextcloud.php.opcache.full`、`nextcloud.php.opcache.oom_restarts`、`nextcloud.php.apcu.hit_rate`、`nextcloud.php.apcu.memory.available`。

ファイル数とストレージ数は、serverinfo がバックグラウンドジョブで更新している値です（`occ serverinfo:update-storage-statistics` で更新できます）。アプリのアップデートは読み取りません。プローブは serverinfo の既定値（`skipApps`、`skipUpdate`）を維持するため、Nextcloud がアプリストアに問い合わせることはありません。

Nextcloud 35（テストで確認しました）は、OpenMetrics 形式の `/metrics` も公開します（アクティブユーザー、セッション、バックグラウンドジョブ）。既定ではループバックに限定されています（`config.php` の `openmetrics_allowed_clients`）。汎用リーダーでも読み取れますが、要点はプローブでカバーしています。

## Jellyfin

キーがない場合、プローブは `/health`（`Healthy`、`Degraded`、`Unhealthy`）と公開バージョンを読みます。API キー（**Dashboard › API Keys**）があれば、セッション、ライブラリ、スケジュールされたタスクも読みます。Jellyfin 12.4 は、ヘッダー `Authorization: MediaBrowser Token="…"` でしかキーを受け付けません（`X-Emby-Token` と `?api_key=` は拒否されます）。エージェントはこの形式で送ります。

- チェック：`jellyfin.can_connect`、`jellyfin.health`（`Degraded` なら警告、`Unhealthy` なら重大（critical））、`jellyfin.scheduled_tasks`（タスクの最後の実行が失敗したときは警告。タスク名とメッセージ付き）。
- `jellyfin.healthy`、`jellyfin.info`（`version`）、`jellyfin.pending_restart`、`jellyfin.update_available`。
- 直近 16 分以内にアクティブだったセッション：`jellyfin.sessions.active`、`.sessions.playing`、`.sessions.paused`、`.sessions.transcoding`、`jellyfin.streams`（タグ `play_method`：`directplay`、`directstream`、`transcode`）。
- `jellyfin.library.items`（タグ `type`：`movie`、`series`、`episode`、`song`、`album`、`artist`、`book`…）、`jellyfin.library.items_total`。
- `jellyfin.scheduled_tasks.failed`、`jellyfin.scheduled_tasks.running`。

Jellyfin の `/metrics`（`system.xml` の `EnableMetrics`）が公開するのは .NET ランタイムと HTTP リクエストのメトリクスだけです。こちらも汎用リーダーで読み取れます。

## Syncthing

キーがない場合、プローブは `/rest/noauth/health` を読みます。GUI のキー（**Actions › Settings › GUI › API Key**、ヘッダー `X-API-Key`）があれば、デバイス、接続、フォルダー、エラーを毎分読みます。`/rest/db/status` は Syncthing にとって負荷が高いため、プローブはフォルダーごとに 1 分に 1 回だけリクエストし、100 フォルダーで打ち切ります。

- チェック：`syncthing.can_connect`、フォルダーごとの `syncthing.folder`（タグ `folder`、`folder_label`、`folder_type`）：エラー（`.stfolder` マーカーの欠落、権限、ディスク）なら重大（critical）、ファイルを受信できないときや変更ウォッチャーが失敗したときは警告、一時停止中なら OK。リモートデバイスごとの `syncthing.device`（タグ `device`、`device_id`（7 文字））：接続中または一時停止中なら OK、切断中なら警告で、最後に確認した日時を表示します。
- フォルダー：`syncthing.folder.need_files`、`.need_bytes`、`.global_files`、`.global_bytes`、`.local_files`、`.local_bytes`、`.completion`（%）、`.pull_errors`、`.error`、`syncthing.folders`（タグ `state`：`idle`、`scanning`、`syncing`、`error`、`paused`…）。
- デバイス：`syncthing.device.connected`、`syncthing.device.last_seen_age`（秒。接続中は 0）、`syncthing.device.transfer.in` と `.transfer.out`（バイト）、`syncthing.devices`（タグ `state`：`connected`、`disconnected`、`paused`）。
- `syncthing.transfer.in`、`syncthing.transfer.out`、`syncthing.uptime`、`syncthing.goroutines`、`syncthing.memory.alloc`、`syncthing.memory.sys`、`syncthing.system.errors`、`syncthing.listeners.errors`、`syncthing.discovery.errors`、`syncthing.info`（`version`）。

Syncthing 2.1 も `/metrics` を公開します（キーが必要）。フォルダーの状態とボリュームがコードで返され、エラーや欠落デバイスは含まれません。REST プローブなら、それらをわかりやすい言葉で取得できます。

## Immich

キーがない場合、プローブは `/api/server/ping` とバージョンを読みます。`server.storage`、`server.statistics`、`job.read` の権限だけを持つ API キー（**Account Settings › API Keys**）があれば、ライブラリのディスク、写真と動画の数、ジョブキューも読みます。

- チェック：`immich.can_connect`、`immich.queues`（キューが一時停止中、または失敗したジョブがあるときは警告。キュー名付き）。
- `immich.storage.size`、`.storage.used`、`.storage.available`（バイト）、`immich.storage.usage`（%）。
- `immich.assets` と `immich.usage.by_type`（タグ `type`：`photo`、`video`）、`immich.usage`、`immich.users`、アカウントごと（タグ `user`）：`immich.user.usage`、`immich.user.assets`、クォータがある場合は `immich.user.quota`、`immich.user.quota_usage`（%）。
- `immich.jobs`（タグ `queue`：`thumbnail_generation`、`metadata_extraction`、`video_conversion`… と `state`：`active`、`waiting`、`delayed`、`failed`、`paused`）、`immich.queue.paused`、`immich.info`（`version`）。

Immich の Prometheus メトリクス（`IMMICH_TELEMETRY_INCLUDE=all`、ポート 8081 と 8082）は、主に内部の処理時間とキューの動きを返すだけで、ディスクやキューの状態は含みません。こちらも汎用リーダーで読み取れます。Immich 3.4.2 で見つかった落とし穴：既定の待ち受けアドレス（`::`）のままだと、2 つのポートはどのリクエストにも「Bad Request」エラー（HTTP 400）を返します。`IMMICH_HOST=0.0.0.0` を設定すると読み取れるようになります。

## Gitea と Forgejo

`app.ini` に `[metrics] ENABLED = true` を設定します（コンテナでは `GITEA__metrics__ENABLED=true`、`FORGEJO__metrics__ENABLED=true`）。`[metrics] TOKEN = …` を設定した場合は、そのトークンを `bearer_token_file` に入れます。Forgejo は Gitea と同じ `gitea_*` ファミリーを公開するため、`gitea` プロファイルと `forgejo` プロファイルは同一で、同じ `gitea.*` の名前になります。したがって、ダッシュボードとモニターも共通です（両者の区別は `instance_name` で行います）。

- `gitea.repositories`、`gitea.users`（タグ `state`：Gitea では `active`、`inactive`）、`gitea.organizations`、`gitea.teams`、`gitea.issues`、`gitea.issues.open`、`gitea.issues.closed`、`gitea.milestones`、`gitea.labels`、`gitea.comments`、`gitea.releases`、`gitea.mirrors`、`gitea.stars`、`gitea.watches`、`gitea.follows`、`gitea.webhooks`、`gitea.hook_tasks`、`gitea.public_keys`、`gitea.oauth_apps`、`gitea.login_sources`、`gitea.projects`、`gitea.projects.boards`、`gitea.attachments`、`gitea.accesses`、`gitea.update_tasks`。
- `gitea.build_info`（タグ `version`）、`gitea.process.resident_memory`、`gitea.process.cpu_seconds`、`gitea.process.open_fds`、`gitea.go.goroutines`。

これらはデータベースの件数（ゲージ）です。フォージのヘルスは、`openmetrics.can_connect` と、Web インターフェースに対する HTTP シンセティックテストで追跡します。

## Matrix Synapse

`homeserver.yaml` に、`enable_metrics: true` と、ループバックにバインドした専用リスナーを設定します。

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests`（タグ `method`、`servlet`）、`synapse.http.responses`（`code`）、`synapse.http.response_time`（秒、`.p50`、`.p95`、`.p99`、`.count`）、`synapse.http.in_flight`。
- `synapse.events.persisted`、`synapse.event_processing.lag`（ミリ秒、タグ `name`：`federation_sender`、`appservice_sender`…）。
- フェデレーション：`synapse.federation.pending_pdus`、`.pending_edus`、`.pending_destinations`、`.sent_transactions`、`.received_pdus`、`.staged_pdus`、`.oldest_staged_pdu`、`.known_servers`。
- ユーザー：`synapse.users.mau`、`.mau_max`、`.daily_active`、`.non_deactivated`、`.registrations`、`.logins`。
- `synapse.db.schedule_time`（データベース接続の待ち時間）、`synapse.push.processed`、`synapse.push.failed`、`synapse.rate_limit.rejected`、`synapse.rate_limit.slept`、`synapse.pushers`、`synapse.notifier.rooms`、`.users`、`.listeners`、`synapse.threadpool.working`、`synapse.background_update.status`、`synapse.background_processes.in_flight`、`synapse.scheduler.running_tasks`、`synapse.appservice.failed_transactions`、`synapse.build_info`（`version`）、`synapse.process.resident_memory`、`.cpu_seconds`、`.open_fds`。

Synapse の公開ヘルスは、クライアントリスナーの `/health`（応答は `OK`）に対する HTTP シンセティックテストでも追跡できます。

## Home Assistant

`configuration.yaml` に `prometheus:` を設定します（ネイティブの Prometheus インテグレーション）。`/api/prometheus` ルートには長期アクセストークン（**Profile › Security › Long-lived access tokens**）が必要で、これを `bearer_token_file` に設定します。

- エンティティごと（タグ `entity`、`domain`、`friendly_name`）：`homeassistant.entity.available`（0 = 利用不可）、`homeassistant.entity.state_changes`。
- センサー：`homeassistant.sensor.temperature`（°C）、`.sensor.humidity`（%）、`.sensor.battery`（%）、`.sensor.power`（W）、`.sensor.energy`（kWh）、`.sensor.co2`（ppm）、`homeassistant.binary_sensor.state`、`homeassistant.switch.state`、`homeassistant.light.brightness`、`homeassistant.cover.position`、`homeassistant.lock.state`、`homeassistant.input_boolean.state`、`homeassistant.device_tracker.state`、`homeassistant.alarm.state`（タグ `state`）。
- サーモスタット：`homeassistant.climate.current_temperature`、`.climate.target_temperature`、`.climate.action`（タグ `action`）。
- `homeassistant.update.available`（1 = アップデート待ちがある）、`homeassistant.process.resident_memory`、`.cpu_seconds`、`.open_fds`。

数百のエンティティがある家では、ターゲットあたり 2,000 系列という上限を超えます（エンティティごとに少なくとも 2 系列）。その場合は、エントリの `max_series` を引き上げるか、Home Assistant の Prometheus インテグレーションの設定（`filter`）でドメインを除外してください。それ以外のファミリー（`homeassistant_sensor_unit_*`、更新時刻）は、`metrics` と `rename` で追加できます。

## Mastodon

Mastodon の環境変数（4.7.6 で確認）：`MASTODON_PROMETHEUS_EXPORTER_ENABLED=true` に加えて、次のどちらかを設定します。`MASTODON_PROMETHEUS_EXPORTER_LOCAL=true`（Web と Sidekiq がそれぞれ `MASTODON_PROMETHEUS_EXPORTER_PORT`、既定は 9394 で自分の `/metrics` を提供します。同じマシンで動かす場合は、サービスごとにポートを分けます）、またはそれらを集約する `bin/prometheus_exporter` プロセスです。`MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` を設定すると Sidekiq のキュー（サイズ、レイテンシー）が、`MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` を設定すると HTTP リクエストが追加されます。ストリーミングサーバーは、設定なしで自分のポート（4000）に `/metrics` を公開します。

- Puma：`mastodon.puma.workers`、`.booted_workers`、`.running_threads`、`.busy_threads`、`.thread_pool_capacity`、`.max_threads`、`.request_backlog`。
- HTTP（詳細）：`mastodon.http.requests`（タグ `status`）、`mastodon.http.request_duration`、`.sql_duration`、`.redis_duration`（秒単位のサマリー：`.avg`、`.p50`、`.p90`、`.p99`）、`mastodon.http.queue_duration`（リバースプロキシの `X-Request-Start` ヘッダー経由）。
- Sidekiq：`mastodon.sidekiq.jobs`、`.failed_jobs`、`.dead_jobs`、`.restarted_jobs`（タグ `queue`）、`mastodon.sidekiq.job_duration`、`mastodon.sidekiq.queue.backlog` と `.queue.latency`（秒、`queue` ごと）、`mastodon.sidekiq.process.busy`、`.process.concurrency`、`mastodon.sidekiq.stats.enqueued`、`.retry`、`.dead`、`.scheduled`、`.failed`、`.processed`、`.processes`、`.workers`。
- `mastodon.db_pool.busy`、`.size`、`.waiting`、`.dead`、`mastodon.process.rss`（タグ `type`）、`mastodon.ruby.heap_live_slots`、`mastodon.ruby.major_gc`、`mastodon.collector.working`。
- ストリーミング：`mastodon_streaming.clients` と `.messages_sent`（タグ `type`：`websocket`、`eventsource`）、`.channels`、`.redis.subscriptions`、`.redis.messages_received`、`.pg_pool.total`、`.pg_pool.idle`、`.pg_pool.waiting`、`.eventloop.lag`、`.eventloop.lag_p99`、`.process.resident_memory`。

Puma と Sidekiq のキューのメトリクスは、Mastodon が一定間隔で集計します。再起動の直後は、しばらく取得できません。公開ヘルスは、`/health`（応答は `OK`）と `/api/v1/streaming/health` に対する HTTP シンセティックテストでも追跡できます。

## モニターテンプレート

**モニター › 新しいモニター › テンプレートから**の、**Applications auto-hébergées**（セルフホストアプリ）ファミリー：

- **Nextcloud**：到達不能、サービス停止（メンテナンス、アップグレード待ち）、空き容量（GiB）、OPcache の満杯。
- **Jellyfin**：到達不能、異常、スケジュールされたタスクの失敗、同時トランスコード。
- **Syncthing**：到達不能、障害のあるフォルダー、切断されたデバイス、N 時間不在のデバイス、1 時間遅れのフォルダー。
- **Immich**：到達不能、ジョブキューの停滞（一時停止、失敗）、ライブラリのディスク、待機中のジョブ。
- **Gitea と Forgejo**、**Synapse**、**Home Assistant**、**Mastodon**：ターゲットに到達不能（`instance_name` ごと）。Synapse ではイベント処理の遅延、フェデレーションのキュー、遅いリクエスト。Home Assistant では利用不可のエンティティ、バッテリー残量の低下、アップデートの通知。Mastodon では Sidekiq キューの遅れ、再試行待ちのジョブ、Puma で待機中のリクエスト。

## すぐに使えるダッシュボード

**ダッシュボード › カタログ**の **Applications auto-hébergées**（セルフホストアプリ）ファミリー：Nextcloud、Jellyfin、Syncthing、Immich、Gitea と Forgejo、Matrix Synapse、Home Assistant、Mastodon（ストリーミング付き）。ワンクリックでインストールでき、その後は他のダッシュボードと同じように編集できます。

## 検証した内容

各アプリケーションは、S33D のテスト環境でコンテナとして動かし、このために作成したテスト用のアカウントとデータを使いました。まずエージェントをドライランモードで実行して読み取りを確認し、その後、テストホストの 0.11 エージェントがメトリクスを HYPHA に送信しました。すぐに使えるダッシュボードのすべてのチェックとすべてのメトリクスが確認できました。例外は `synapse.push.processed` と `synapse.push.failed` です（テストにはプッシュゲートウェイがありませんでした）。

意図的に起こした障害は、確認したあと元に戻しました。Nextcloud のメンテナンスモード（`nextcloud.status` が重大（critical））、Jellyfin、Home Assistant、Mastodon の Sidekiq の停止（重大）、2 台目の Syncthing の停止（`syncthing.can_connect` が重大、1 台目ではデバイスの切断が警告となり、最後の接続日時が表示）、`.stfolder` マーカーのない Syncthing フォルダー（重大）、Immich のキューの一時停止（警告）です。

実環境でまだ確認できていない項目：Jellyfin のトランスコード、Synapse のプッシュと 2 つの Matrix サーバー間のフェデレーション、数百のエンティティを持つ Home Assistant の家（テストでは 127 個）、負荷のかかったフェデレーション対応の Mastodon、Immich のクォータ。Jellyfin のスケジュールされたタスクの失敗と Immich のジョブの失敗は、テストで加工した実際の応答でしか検証していません。
