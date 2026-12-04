---
id: network-storage-backups
path: /ja/docs/network-storage-backups/
title: "セルフホストのネットワーク、ストレージ、バックアップ：Pi-hole、AdGuard Home、Unbound、Caddy、MinIO、Mosquitto、Proxmox Backup Server、Borg、restic"
nav: ネットワーク、ストレージ、バックアップ
section: インテグレーション
order: 29
updated: 2026-11-21
description: "HYPHA で、セルフホストのネットワークサービスとデータサービスを監視します。Pi-hole と AdGuard Home（DNS フィルタリング）、Unbound、Caddy、MinIO、MQTT ブローカーの Mosquitto、Proxmox Backup Server、Borg と restic（最後のバックアップの経過時間）を扱います。"
lead: DNS クエリとブロック、アップストリームサーバー、オブジェクトストレージの容量、MQTT クライアント、そして何より、すべてのグループやリポジトリの最後のバックアップの経過時間と状態を、読み取り専用で収集します。
---
## 一覧

| ソフトウェア | 収集 | 有効化 | 名前空間 | 検証環境 |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 の REST API（`/api`） | `/etc/pihole` があれば自動、または `password` を設定したとき | `pihole.*` | Pi-hole 6.6（FTL 6.9） |
| AdGuard Home | `/control` API（Web インターフェースのアカウント） | `username` と `password` を設定したらすぐ | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | `/etc/unbound/unbound.conf` があれば自動 | `unbound.*` | Unbound 1.26.2（Debian 13） |
| Caddy | 管理 API（`:2019`）と OpenMetrics プロファイル `caddy` | プローブは `127.0.0.1:2019` で自動、プロファイルは宣言が必要 | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics プロファイル `minio` と `minio_bucket` | 宣言が必要 | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | MQTT 3.1.1 経由の `$SYS` トピック | `/etc/mosquitto` があれば自動、または `username` を設定したとき | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API（`:8007`）、Audit ロールのトークン | トークンを設定したらすぐ | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json`（と `borg info`） | リポジトリを宣言したらすぐ | `borg.*` | Borg 1.4.4（サーバー 1.4.0） |
| restic | `restic snapshots --json`（と `restic stats`） | リポジトリを宣言したらすぐ | `restic.*` | restic 0.18.1、rest-server |

各ソフトウェアは、S33D のテスト環境でコンテナとして、実データを使って動かしました。実際の DNS クエリ、実際のバックアップ、そして意図的に起こした障害（中断したバックアップ、壊れたチャンク、停止したアップストリーム）です。プローブは**インスタンス**（`instances:`、追加サーバー 1 台につき名前付きのエントリ 1 つ）と**固定タグ**（`tags:`、すべてのメトリクスとチェックに付与）を受け付けます。これらのソフトウェアに対して書き込みは一切行いません。

## Pi-hole

Pi-hole 6 は、自身の Web サーバー（既定ではポート 80 と 443）で REST API を提供します。**アプリパスワード**を作成してください（Settings › Web interface / API › Configure app password）。アプリパスワードは二要素認証を省略でき、インターフェースのパスワードに影響せずに削除できます。

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

エージェントは最初の収集でセッションを開き、Pi-hole が受け付けている間は維持し、停止するときに閉じます。Pi-hole は開いているセッションの数を制限しています。パスワードのない Pi-hole は、`password` なしで読み取ります。

| メトリクス | 意味 |
|---|---|
| `pihole.queries.total`、`.blocked`、`.cached`、`.forwarded`、`.unique_domains` | 直近 24 時間（FTL のスライディングウィンドウ） |
| `pihole.queries.percent_blocked` | ブロックされたクエリの割合（%） |
| `pihole.queries.frequency` | 1 秒あたりのクエリ数（FTL の直近の平均） |
| `pihole.queries.by_status`（`status`）、`pihole.queries.by_reply`（`reply`） | 処理方法（gravity、キャッシュ、転送など）別と、応答別のクエリ数 |
| `pihole.clients.active`、`pihole.clients.total` | クライアント |
| `pihole.gravity.domains_blocked`、`pihole.gravity.age` | リスト登録済みのドメイン数、最後のリスト更新からの秒数 |
| `pihole.blocking.enabled` | ブロックが有効なら 1 |
| `pihole.messages`、`pihole.messages.by_type` | FTL の警告（Tools › Diagnosis） |
| `pihole.updates_available` | Pi-hole がより新しいバージョンを報告しているコンポーネント（core、web、FTL） |

チェック：`pihole.can_connect` と `pihole.blocking`（警告：ブロックが無効で、残り時間付き。重大（critical）：ブロックの失敗）。

## AdGuard Home

エージェントは、Web インターフェースのアカウントを使い、Basic 認証で `/control/status`、`/control/stats`、`/control/filtering/status` を読み取ります。`/control/version.json`（AdGuard のサーバーに問い合わせるルート）や、書き込み系のルートは一切呼び出しません。

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| メトリクス | 意味 |
|---|---|
| `adguard.queries`、`.queries.blocked`、`.queries.percent_blocked` | AdGuard Home の統計ウィンドウ内（既定は 24 時間） |
| `adguard.queries.safebrowsing`、`.safesearch`、`.parental` | セーフブラウジング、セーフサーチ、保護者による制限で置き換えられた応答 |
| `adguard.processing_time` | 平均処理時間（ミリ秒） |
| `adguard.upstream.responses`、`adguard.upstream.avg_time`（`upstream`） | 各アップストリームサーバーの応答数と平均時間（ミリ秒） |
| `adguard.filter.rules`、`adguard.filter.age`（`filter`） | 有効な各リストのルール数と経過時間（秒） |
| `adguard.filters.enabled`、`.rules`、`.empty`、`.oldest_update_age` | 有効なリストの数、ルールの合計、空または未ダウンロードのリスト、最も古い更新 |
| `adguard.running`、`adguard.protection_enabled`、`adguard.filtering.enabled` | 1/0 |

チェック：`adguard.can_connect` と `adguard.protection`（警告：保護が無効。重大（critical）：DNS サーバーの停止）。

## Unbound

コントロールチャネルを有効にします（Debian パッケージでは、すでに Unix ソケットで有効になっています）。できれば、拡張統計も有効にしてください。

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

エージェントは 30 秒ごとに、シェルを介さずに `unbound-control stats_noreset` を実行します。カウンターはリセットされません。カウンターは間隔ごとの差分を返します。別のツールが `stats`（リセットされます）を読むと、1 区間分が失われます。

- カウンター：`unbound.num.queries`、`.cachehits`、`.cachemiss`、`.prefetch`、`.expired`、`.recursivereplies`、`unbound.num.answer.rcode`（`rcode`）、`unbound.num.query.type`（`query_type`）、`unbound.num.answer.secure`、`.bogus`、`unbound.num.rrset.bogus`、`unbound.requestlist.exceeded`、`.overwritten`、`unbound.unwanted.queries`、`.replies`、`unbound.num.query.tcp`、`.tls`、`.https`、`.ipv6`。
- ゲージ：`unbound.cache.hit_rate`（%）、`unbound.requestlist.avg`、`.max`、`.current`、`unbound.recursion.time.avg`、`.median`（秒）、`unbound.time.up`、`unbound.mem.cache.rrset`、`.message`、`unbound.msg.cache.count`、`unbound.rrset.cache.count`、`unbound.infra.cache.count`、`unbound.key.cache.count`。

チェック `unbound.can_connect`：`unbound-control` が失敗すると重大（critical）になります（Unbound の停止、コントロールチャネルの無効化、キーを読み取れない場合）。

## Caddy

Caddy は、Prometheus メトリクスを管理 API（`/metrics`、ポート 2019）で提供します。HTTP サーバーのメトリクスには、グローバルオプション `metrics` が必要です。

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

プロファイル `caddy`：`caddy.http.requests`、`caddy.http.requests_in_flight`、`caddy.http.request_errors`（`server` と `handler` 別）、`caddy.http.request.duration`（ヒストグラム：`code` 別の `.count` = コードごとの応答数、`.p95`…）、`caddy.http.response.duration`、`caddy.http.request.size`、`caddy.http.response.size`、`caddy.reverse_proxy.upstream.healthy`（`upstream` ごとに 1/0）、`caddy.config.last_reload_successful`、`caddy.config.last_reload_success_timestamp`、`caddy.process.resident_memory`、`caddy.go.goroutines`。

`caddy` プローブが読み取る（GET）のは、`/config/apps/http/servers`（`caddy.servers`、`caddy.routes`）と `/reverse_proxy/upstreams`（`caddy.upstream.requests`：処理中のリクエスト、`caddy.upstream.fails`：パッシブヘルスチェックで数えた失敗、`caddy.upstreams`、`caddy.upstreams.failing`）だけです。チェックは `caddy.can_connect`。管理 API は、決してネットワークに公開しないでください。

## MinIO

MinIO は、メトリクスを `/minio/v2/metrics/cluster`（クラスター）と `/minio/v2/metrics/bucket`（バケットごと）で提供します。MinIO の Prometheus トークンを作成し、`bearer_token` の値を、エージェントだけが読めるファイルに保存します。

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

トークンがないと、`MINIO_PROMETHEUS_AUTH_TYPE=public` でない限り、MinIO は 403 を返します。クラスターでは、エージェントは 1 つで十分です（クラスターのエンドポイントがすべてのノードを集約します。タグ `server`）。

- ヘルス：`minio.cluster.health.status`（1 = 正常）、`minio.cluster.nodes.online`、`.offline`、`minio.cluster.drives.online`、`.offline`、`.total`、`minio.cluster.erasure_set.healing_drives`、`.online_drives`、`.status`、`.write_quorum`（`pool`、`set`）。
- 容量：`minio.cluster.capacity.usable.free`、`.total`、`minio.cluster.capacity.raw.free`、`.total`（バイト）。
- 使用量（MinIO のスキャナーが最初の走査を終えたあと）：`minio.cluster.usage.objects`、`.bytes`、`.versions`、`minio.cluster.buckets`、バケットごと：`minio.bucket.usage.bytes`、`.objects`、`minio.bucket.requests`、`minio.bucket.traffic.received`、`.sent`（`bucket`）。
- S3 API：`minio.s3.requests`（`api`）、`minio.s3.requests.errors`、`.4xx_errors`、`.5xx_errors`、`.inflight`、`.waiting`、`minio.s3.requests.rejected.auth`、`.invalid`、`.timestamp`、`.header`、`minio.s3.traffic.received`、`.sent`。
- ノード：`minio.node.uptime`、`minio.node.process.resident_memory`、`minio.node.fd.open`、`.limit`。

MinIO は、無償版のイメージやバイナリを公開しなくなりました。検証したバージョンは、公式のソースからビルドしたものです。

## Mosquitto

エージェントは、MQTT 3.1.1 でブローカーに接続し、QoS 0 で `$SYS/broker/#` をサブスクライブし、保持されている値を読み取ってから切断します。パブリッシュは一切行いません。`$SYS` の読み取りだけを許可したアカウントを用意してください。

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- ゲージ：`mosquitto.clients.connected`、`.disconnected`、`.total`、`.expired`、`mosquitto.subscriptions`、`mosquitto.retained_messages`、`mosquitto.messages.stored`、`mosquitto.store.messages.count`、`.bytes`、`mosquitto.heap.current`、`.maximum`、`mosquitto.connections.sockets`、`mosquitto.uptime`、`mosquitto.load.connections.1min`、`mosquitto.load.messages.received.1min`、`.sent.1min`。
- カウンター（間隔ごとの差分）：`mosquitto.messages.received`、`.sent`、`mosquitto.publish.messages.received`、`.sent`、`.dropped`、`mosquitto.publish.bytes.received`、`.sent`、`mosquitto.bytes.received`、`.sent`。

チェック `mosquitto.can_connect`：アカウントの拒否（CONNACK 4 または 5）、ACL によるサブスクリプションの拒否、または `$SYS` トピックを 1 つも受信できない場合（`sys_interval 0`）。

## Proxmox Backup Server

**Audit** ロールを持つユーザーと API トークンを、パス `/` に対して作成します。ユーザーとトークンの両方に設定してください（トークンの権限は、両者の積集合になります）。

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

サブスクリプションは読み取りません。収集のたびに、次を取得します。

- データストア：`proxmox_backup.datastore.total`、`.used`、`.avail`、`.usage`（%）、`.days_until_full`（PBS による推定）、`.chunks`、`.bad_chunks`、`.gc_pending`、`.dedup_factor`、`.groups`、`.last_backup.age`（`datastore`）。
- バックアップグループ（VM、コンテナ、ホスト。すべての名前空間）：`proxmox_backup.group.last_backup.age`（最後のバックアップからの秒数）と `proxmox_backup.group.snapshots`。タグは `datastore`、`backup_type`、`backup_id`、`pbs_namespace`。
- 検証（15 分ごと）：`proxmox_backup.datastore.snapshots`、`.snapshots.verify_failed`、`.snapshots.unverified`。
- 前回の収集以降に失敗したタスク：`proxmox_backup.tasks.failed`（`pbs_task`）と、タスクごとに 1 件のイベント。
- サーバー：`proxmox_backup.node.cpu`、`.memory.used`、`.memory.total`、`.root.used`、`.root.total`、`.uptime`、`.load.1`。

チェック：`proxmox_backup.can_connect`、`proxmox_backup.datastore`（重大（critical）：データストアのエラー）、`proxmox_backup.job`（すべての検証、プルーン、同期、ガベージコレクションのジョブの最後の実行。失敗すると重大）、`proxmox_backup.backup`（すべてのグループの、7 日以内の最後のバックアップタスク。5 分ごとに読み直します。失敗すると重大で、次のバックアップが成功すると解消されます）。

## Borg と restic

エージェントは、マシンにインストールされているツールを、シェルを介さず、**ロックなし**で実行します（`borg --bypass-lock`、`restic --no-lock`）。実行中のバックアップ、プルーン、チェックが、監視によって妨げられたり遅れたりすることは一切ありません。各リポジトリは 15 分ごとに読み直します。

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- パスフレーズは、コマンドラインにも、見える環境変数にも決して置きません。Borg には標準入力で渡し（`BORG_PASSPHRASE_FD=0`）、restic は自分で `--password-file` を読みます。グループや全員に開放されている、または root 所有でないパスフレーズ、パスワード、アドレスのファイルは拒否されます。
- `env:` は、秘密を含まない変数を渡します（たとえば、root だけが読めるファイルを指す `AWS_SHARED_CREDENTIALS_FILE`）。リポジトリのアドレスに含まれたパスワードは拒否されます（`repository_file` を使ってください）。
- systemd では、ツールは専用の制限付きユニット（512 MiB、コア半分、低い I/O 優先度、`timeout` で制限）で動きます。大きなリポジトリでも、エージェントの負荷になりません。Borg は作業ディレクトリを `/var/lib/hypha/borg` に置きます。
- restic は、到達できないサーバーに対して数分間リトライします。収集は `timeout` で停止し、チェックは重大（critical）になります。

| メトリクス | 意味 |
|---|---|
| `borg.last_archive.age` | 最後の完全なアーカイブの開始からの秒数 |
| `borg.archives`、`borg.checkpoints` | 完全なアーカイブ、チェックポイント（`.checkpoint`） |
| `borg.repository.last_modified.age` | リポジトリへの最後の書き込みからの秒数 |
| `borg.repository.unique_csize`、`.unique_size`、`.total_size` | `stats: true` の場合：保存サイズ（重複排除と圧縮後）、重複排除後、合計 |
| `restic.last_snapshot.age` | 最後のスナップショットからの秒数 |
| `restic.snapshots`、`restic.host.last_snapshot.age`（`restic_host`） | スナップショット数、マシンごとの最後のスナップショットの経過時間 |
| `restic.last_snapshot.files`、`.bytes`、`.added`、`.duration` | 最後のスナップショット（restic 0.17 以降） |
| `restic.repository.size`、`.uncompressed_size`、`.compression_ratio` | `stats: true` の場合 |

タグ `repository`（リポジトリの `name`）。チェック：`borg.can_connect` と `restic.can_connect`（リポジトリを読み取れること。そうでなければ重大（critical）：サーバーに到達できない、パスフレーズの拒否、保護の不十分なファイル）、`borg.backup`（警告：最後のバックアップが途中で止まった、最後の完全なアーカイブより新しいチェックポイントがある。重大：アーカイブなし）と `restic.backup`（重大：スナップショットなし）。

## モニターテンプレート

- **DNS**：Pi-hole への到達不能、Pi-hole のブロック無効、古い Pi-hole のブロックリスト、Pi-hole の警告、AdGuard Home への到達不能、AdGuard Home の保護無効、古い、または空のフィルターリスト、Unbound への到達不能、Unbound の SERVFAIL 応答、Unbound が破棄したクエリ、無効な DNSSEC 応答。
- **Web**：Caddy の管理 API への到達不能、Caddy のアップストリームのダウン、Caddy の設定リロードの失敗、Caddy の 5xx 応答。
- **ストレージ**：MinIO クラスターの異常、MinIO のドライブまたはノードのオフライン、修復中のドライブ、MinIO の空き容量の低下、S3 API の 5xx エラー。
- **メッセージキュー**：Mosquitto への到達不能、破棄された MQTT メッセージ、いない MQTT クライアント。
- **バックアップ**：Proxmox Backup Server への到達不能、データストアの利用不可またはほぼ満杯、PBS のバックアップ失敗、PBS のジョブ失敗、検証に失敗するスナップショット、読み取れない Borg または restic のリポジトリ、中断された最後の Borg バックアップ、スナップショットのない restic リポジトリ、そして PBS（グループごと）、Borg と restic（リポジトリごと）の**最後のバックアップが古すぎる**場合。しきい値は時間単位です（既定では、重大が 48 時間、警告が 26 時間）。

## すぐに使えるダッシュボード

**ダッシュボード › カタログ**：Pi-hole、AdGuard Home、Unbound（**DNS** ファミリー）、Caddy（**Web**）、MinIO（**ストレージ**）、Mosquitto（**メッセージキュー**）、Proxmox Backup Server、Borg、restic（**バックアップ**）。

## 未検証の項目

- 複数ノードの MinIO クラスター（1 ノード、1 ドライブで検証）と、ドライブの修復。
- Proxmox Backup Server：2 台のサーバー間の同期、テープ、リムーバブルデータストア、名前空間（API 経由で読み取りますが、実際のテストはしていません）。
- HTTPS 経由の Pi-hole 6 と二要素認証、リバースプロキシの背後にある AdGuard Home。
- TLS（`mqtts://`）経由の Mosquitto、ほかの MQTT ブローカー（EMQX、HiveMQ：`$SYS` トピックが異なります）。
- Borg 2（新しい形式とコマンド）、S3 や SFTP 上の restic リポジトリ。
