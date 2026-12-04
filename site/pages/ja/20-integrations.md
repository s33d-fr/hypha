---
id: integrations
path: /ja/docs/integrations/
title: システム、Web、メールのインテグレーション
nav: システム、Web、メール
section: インテグレーション
order: 20
updated: 2026-12-02
description: "HYPHA エージェントのインテグレーション：nginx、Apache、HAProxy、IIS、BIND、Postfix、Dovecot、rspamd、Exchange、OpenVPN、fail2ban、SSH、Wazuh、Suricata、証明書、SMART、センサー、時刻、更新、systemd タイマー、VirtualBox、Btrfs、NFS。"
lead: エージェントはインストール済みのソフトウェアを認識し、Datadog 互換の名前でメトリクスを収集します。ほとんどのインテグレーションは自動で有効になります。
---
## 仕組み

- `enabled: auto`：最初の読み取りに成功すると、インテグレーションが有効になります。ソフトウェアがない場合は「absent」状態になり、チェックは行わず、10 分ごとに再試行します。
- `enabled: true` はインテグレーションを強制的に有効にし、`enabled: false` は無効にします。
- 各インテグレーションは `<name>.can_connect` チェックを公開し、ツールがなくてもエージェントが壊れることはありません。
- それぞれの状態は**設定 › エージェント**に表示されます。

設定は[設定ファイル](/ja/docs/configuration/)の `integrations.<name>` の下に書きます。データベースには専用のページがあります。[データベース](/ja/docs/databases/)をご覧ください。

## Web サーバーとロードバランサー

| インテグレーション | ソース | 主なメトリクス | 有効化 |
|---|---|---|---|
| `nginx` | `stub_status` ページ | `nginx.requests`、`nginx.connections.active`、`.reading`、`.writing`、`.waiting` | `enabled: true` と `url` |
| `apache` | `mod_status`（`?auto`） | `apache.net.hits`、`.request_per_s`、`.bytes_per_s`、`apache.performance.busy_workers`、`.idle_workers`、`apache.conns_total` | 自動 |
| `haproxy` | 管理ソケット（`show stat`）または CSV ページ | `haproxy.frontend.*`、`haproxy.backend.*`、`haproxy.server.*`、`haproxy.backend_up`、`haproxy.server.up` | 自動 |
| `iis`（Windows） | パフォーマンスカウンター | `iis.requests_per_s`、`iis.current_connections` | 自動 |

nginx では、ステータスページをループバックだけに公開します。

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

nginx、Apache、HAProxy のアクセスログは、到着時に解析されます。メソッド、パス、HTTP コード、処理時間、クライアントアドレスです。[ログ](/ja/docs/logs/#parsing-on-arrival)をご覧ください。

PHP-FPM、Varnish、Squid、Lighttpd、Gunicorn、Supervisor、そして PowerDNS、OpenLDAP、Keycloak、Nexus、Harbor、ZooKeeper、Ceph には専用のプローブがあります。[アプリケーションとサービス](/ja/docs/applications-and-services/)をご覧ください。

Jenkins、GitHub（と GitHub Enterprise Cloud）、Zot レジストリ、Odoo については、[CI、フォージ、業務アプリ](/ja/docs/ci-forges-and-business-apps/)をご覧ください。

## DNS

`bind` は JSON の統計チャネル（`statistics-channels { inet 127.0.0.1 port 8053; };`）を読み、ない場合は `rndc status` を使います。メトリクス：種類別の `bind.queries`、`bind.responses.nxdomain`、`bind.responses.servfail`、ゾーンごとの `bind.zone.serial`、`bind.recursive_clients`。

Pi-hole、AdGuard Home、Unbound、そして Caddy、MinIO、Mosquitto、Proxmox Backup Server、Borg、restic には専用のページがあります。[ネットワーク、ストレージ、バックアップ](/ja/docs/network-storage-backups/)をご覧ください。

Freebox と Livebox（ボックスの読み取り専用の参照）、およびホストの防御（待ち受けポート、認証失敗、Web への探りの検知）にも専用のページがあります。[ボックスと防御](/ja/docs/boxes-and-defense/)をご覧ください。

## メール

| インテグレーション | ソース | メトリクスとチェック |
|---|---|---|
| `postfix` | `postqueue -j` と配送ログ | キューごとの `postfix.queue.size`（active、deferred、hold、incoming）、`postfix.delivery.sent`、`.deferred`、`.bounced` |
| `dovecot` | `doveadm stats dump`、`doveadm who` | `dovecot.auth.success`、`.failures`、`dovecot.connections` |
| `rspamd` | ローカルの `/stat` ページ | `rspamd.messages.scanned`、`.learned`、`.spam`、`.ham`、アクションごとの `rspamd.actions`、`rspamd.connections` |
| `exchange`（Windows） | パフォーマンスカウンター | トランスポートの保管場所ごとの `exchange.queue.<state>`、`exchange.database.mounted`（とチェック）、`exchange.imap.connections`。ポイズンメッセージと保留中メッセージのチェック |

メールをエンドツーエンドで確認するには（SMTP バナー、IMAP、送信してから取得、SPF、DKIM、DMARC、ブロックリスト）、[メールのシンセティックテスト](/ja/docs/synthetics/#mail)をご覧ください。

## セキュリティとアクセス

- `openvpn`：ステータスファイル（サーバー：接続中のクライアント、クライアント：トンネルのスループット）：`openvpn.clients.connected`、`openvpn.client.bytes_in`、`.bytes_out`。ファイルが 10 分間更新されないと、`openvpn.can_connect` が重大になります。
- `fail2ban`：`fail2ban-client status` を 5 分ごとに読み取ります。jail ごとの `fail2ban.banned`、`fail2ban.failed`。
- 認証ログ：`sshd`、`sudo`、`su`、`fail2ban` の行は、到着時に解析されます（`evt.name`、`evt.outcome`、`usr.name`、`network.client.ip`）。「SSH ブルートフォース攻撃」テンプレートはこれらを利用します。
- `ssh`：認証なしで、SSH サーバーの可用性とバナーを確認します（エージェントはバナーを読み、自分のバナーを送って切断します。サーバーには、認証前に切断された接続がログに残ります）。対象ごとに `ssh.can_connect` チェックが 1 つあり、ポートが応答しない、または SSH を話さない場合は重大、バナーが `expect_banner` に一致しない、またはプロトコル 1 を告知する場合は警告になります。メトリクスは `ssh.response_time` です。対象を指定するまで無効です。

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`：Wazuh マネージャーの REST API（ポート 55000）を、`readonly` ロールを持つ API アカウントで読み取ります（`url`、`username`、`password`、自己署名証明書の場合は `insecure: true`）。マネージャーのデーモン（`wazuh.manager.daemons`：analysisd、remoted、wazuh-db、modulesd などが止まっていると重大）、接続状態別のエージェント（`wazuh.agents`、`status` タグ）、受信、処理、破棄したイベント、書き込まれたアラート、analysisd と remoted のキュー使用量、remoted のセッションとバイト数。
- `suricata`：`eve.json` ファイル（既定は `/var/log/suricata/eve.json`）を、書き込まれるたびに追跡します。最新の `stats` レコード（キャプチャしたパケットと破棄したパケット、破棄の割合 `suricata.capture.drop_rate`、デコード、フロー、TCP、検知、アプリケーションプロトコル別のフロー、メモリ）と、重大度とアクションごとに数えたアラート（`suricata.alerts`）です。`suricata.can_read` チェックは、最新の `stats` レコードが `stale_after`（5 分）より古いと重大になります（Suricata が止まっている、または `eve-log` のタイプに `stats` がない場合）。最初の読み取りでは、ファイルの末尾 4 MiB だけを読みます。

## 証明書

`x509` は、ホストにインストールされた証明書を監視します。`tls.cert.days_left` と `tls.cert.expiry` チェック（21 日未満で警告、7 日未満で重大）を、1 時間ごとに読み取ります。

- 既定で読むパス：`/etc/letsencrypt/live/*/cert.pem`、`/etc/ssl/*/fullchain.pem`。
- ディスカバリー（`discover`、既定でオン）：Apache、nginx、Postfix、Dovecot、HAProxy が宣言している証明書。
- Windows：コンピューターストア（`stores: [My]`）。より新しい証明書に置き換えられたものと、期限切れから 30 日を超えたものは除きます。

画面の**証明書**ページには、エージェントとシンセティックテストが収集したすべての証明書が、期限の近い順に並びます。

## ハードウェアとシステム

| インテグレーション | ソース | メトリクスとチェック |
|---|---|---|
| `smart` | `smartctl`、30 分ごと。スリープ中のディスクは起こしません | `smart.health`、`.temperature`、`.reallocated_sectors`、`.power_on_hours`、`.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`、`system.fan.rpm` |
| `ntp` | `chronyc`、`timedatectl`、`ntpq`。Windows では `w32tm` | `ntp.offset`、`ntp.in_sync` チェック |
| `updates` | パッケージマネージャーのキャッシュ（`apt update` は実行しません）。1 時間ごとに読み取り | `system.updates.pending`、`.security`、`system.reboot_required`。Windows：`windows.updates.pending` チェック |
| `systemd_timers` | `systemctl` | `systemd.timer` チェック：直近の実行が失敗すると重大、有効なタイマーが 2 周期実行されていないと警告 |
| `virtualbox` | アカウントの `VirtualBox.xml` とプロセス | `virtualbox.vms.running`、`.total`、自動起動する VM の `virtualbox.vm.running` チェック |
| `btrfs` | `/sys/fs/btrfs`（エラーカウンター：カーネル 5.14 以降。それ以前は `btrfs device stats`） | マウントされたファイルシステムごと：`btrfs.allocated`、`.used`、種類（`usage_type`）とプロファイル（`replication_type`）ごとの `.usage`、`btrfs.unallocated` と `.unallocated.pct`、`btrfs.device.errors`。`btrfs.health` チェック：デバイスが欠けていると重大、エラーカウンターが 0 でないと警告 |
| `nfs` | クライアント：`/proc/1/mountstats`、サーバー：`/proc/net/rpc/nfsd` | クライアントはマウントごとに、操作、読み書きしたバイト数、平均のラウンドトリップ時間と実行時間、再送、タイムアウト、使用量。`nfs.mount` チェック（`statfs` が `timeout`（5 秒）以内に応答しないと重大。マウントのハング）。サーバーは、nfsd のスレッド、RPC 呼び出しと不正な呼び出し、バイト数、バージョンごとの操作、エクスポート。`nfs.server` チェック |

コンテナ内の NFS サーバーは、統計を自身のネットワーク名前空間に持ちます。`integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd` を指定してください。`nfs.mounts` で、追跡するマウントをパターンで絞り込めます。

## プロセス、ポート、ページ

特定のインテグレーションがなくても、エージェントは次のものを確認できます。

- プロセスが存在すること（`checks.processes`）：`process.up` チェックと `process.count` メトリクス。
- HTTP ページ（`checks.http`）または TCP ポート（`checks.tcp`）を、ホストのネットワークから確認すること。

## 独自のメトリクス

エージェントは `127.0.0.1:8125/udp` で DogStatsD 形式の StatsD を待ち受け、15 秒ごとに集計して、すべてを通常のメトリクスとして送信します。

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

すでに OpenMetrics 形式のメトリクスを公開しているアプリケーション、チェックのスクリプトやプログラム（プラグイン）、syslog で送られるログについては、[汎用収集](/ja/docs/generic-collection/)をご覧ください。

カウンター（`c`）は合計に、ゲージ（`g`）は値に、タイマー（`ms`、`h`）は分布（`.avg`、`.max`、`.p50`、`.p95`、`.p99`、`.count`）になります。OpenTelemetry のメトリクスについては、[トレース](/ja/docs/traces/)をご覧ください。
