---
id: generic-collection
path: /ja/docs/generic-collection/
title: "汎用収集：OpenMetrics、プラグイン、syslog"
nav: OpenMetrics、プラグイン、syslog
section: インテグレーション
order: 25
updated: 2026-11-23
description: "HYPHA エージェントの OpenMetrics リーダーとそのプロファイル、エージェントが実行するプラグイン（チェックのスクリプトとプログラム）、ネットワーク機器からの syslog 受信を説明します。"
lead: 専用のインテグレーションがないものを監視する 3 つの仕組みです。OpenMetrics 形式でメトリクスを公開するあらゆるソフトウェア、チェックのスクリプトとプログラム、syslog で送られるログを扱います。
---
## OpenMetrics リーダー

エージェントは、Prometheus の公開形式（テキスト 0.0.4）または OpenMetrics 1.0（テキスト）で書かれた `/metrics` ページを読み取ります。対象ごとに 1 つの項目を、`integrations.openmetrics` の下に書きます。

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

複数の `conf.d` ファイルのリストは加算されます。アプリケーションごとに 1 ファイルにしてください。その他のヘッダーは `headers` に書き、`username` と `password` で Basic 認証を指定します。ヘッダーの値とパスワードは、`hypha-agent check-config` には表示されません。

### メトリクスの変換のしかた

| Prometheus の型 | HYPHA が受け取るもの |
|---|---|
| gauge、unknown | 値そのまま |
| counter | 1 秒あたりのレート（`_bytes` は `byte_per_second`）。最初の読み取り時とリセット後は何も出ません |
| histogram | `<name>.count` と `<name>.sum`（レート）、`<name>.avg`、`histogram_quantile` と同じ方法で推定したパーセンタイル `<name>.p50`、`.p95`、`.p99`。`histogram_buckets: true` でバケットも出力 |
| summary | `<name>.count`、`<name>.sum`、`<name>.avg`、公開されているすべての分位数（`0.5` → `p50`、`0.999` → `p99_9`） |

HYPHA での名前は `<namespace>.<name>`（カウンターは `_total` が外れます）または `<namespace>.<rename>` です。`labels` にない Prometheus のラベルは捨てられ、それだけが異なる系列は**合算**されます（たとえば、`cpu` ラベルを持たない `node_cpu_seconds_total` は、すべてのコアの時間になります）。すべての系列に `instance_name` と `endpoint` が付きます。

### カーディナリティの上限

1 つの対象で `max_series`（既定は 2,000）を超える系列があると、エージェントはアルファベット順で先頭の系列を残して残りを捨て、そのことをエージェントのステータスとログに記録し、`openmetrics.series.dropped` を公開します。この状態が続くと、「OpenMetrics 系列の上限に到達」のモニターテンプレートが警告します。

### 組み込みのプロファイル

プロファイルは、ポート、パス、選択するメトリクス、その名前、有用なラベルをまとめて提供します。項目で追加した内容（`metrics`、`rename`、`labels`、`tags`）は、プロファイルを補完します。

| プロファイル | ポート | メトリクス（名前空間） |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`、モード別の `node.cpu.seconds`、`node.memory.*`、マウントポイント別の `node.filesystem.*`、デバイス別の `node.network.*` と `node.disk.*`、`node.procs.*`、`node.filefd.*`、`node.hwmon.temperature`、`node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`、`.tsdb.samples_appended`、コード別の `.http.requests`、`.http.request_duration.p95`、`.target.interval_length.p99`、`.rule.evaluation_failures`、`.notifications.dropped`、`.config.last_reload_successful`、`.process.resident_memory` |

さらに 29 のプロファイル（Consul、Vault、etcd、Traefik、JMX エクスポーター経由の Kafka、GitLab、Argo CD など）を、[Prometheus を公開するソフトウェア](/ja/docs/prometheus-software/)で説明しています。

### エージェントのチェックとメトリクス

- `openmetrics.can_connect`：対象が応答しない、エラーで応答する、または読み取れない形式を返す場合に重大になります（protobuf 形式は読み取れません）。
- 対象ごとの `openmetrics.series`、`openmetrics.series.dropped`、`openmetrics.scrape.duration`。

## プラグイン

プラグインは、チェック用のプログラムまたはスクリプトです。終了コード（0 は OK、1 は WARNING、2 は CRITICAL、3 は UNKNOWN）、1 行のテキスト、そして `|` のあとにパフォーマンスデータを返します。エージェントは一定の間隔でこれを実行し、チェックとメトリクスに変換します。

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- 終了コード 0、1、2、3：`plugin.check` チェックが OK、WARNING、CRITICAL、UNKNOWN になります。`plugin` タグ（項目の名前）が付き、プラグインのテキストが添えられます。それ以外のコードは UNKNOWN、タイムアウトは CRITICAL として扱います。
- パフォーマンスデータ（`'label'=value[unit];warn;crit;min;max`）：`perf_label` タグ付きの `plugin.perfdata` メトリクスになり、プラグインが値を返す場合は `plugin.perfdata.warn`、`.crit`、`.min`、`.max` も付きます。変換される単位は `s`、`ms`、`us`、`%`、`B`、`KB`、`MB`、`GB`、`TB`、`c` です。`perfdata: false` にすると無効になります。
- `plugin.duration`：実行ごとの所要時間。

ほかの監視ツール向けに書かれた既存のプラグインも、この規約に従っていれば、そのまま動きます。よく使うパッケージは、`monitoring-plugins`（Debian、Ubuntu）、`nagios-plugins-all`（EPEL）、公開されている `centreon-plugins` リポジトリ（Perl、`libjson-xs-perl` が必要）です。

### セキュリティ

- コマンドは、ホストの設定ファイル**だけ**から取得します。HYPHA サーバーがコマンドを送ったり変更したりすることはできません。
- Linux では、プラグインを宣言したファイルまたは実行ファイル自体が root の所有でない場合、あるいはグループまたは全員が書き込める場合は、エージェントは何も実行しません（UNKNOWN のチェックでそのことを知らせます）。
- 直接実行で、シェルは使いません。`$`、`*`、`|`、`;` は通常の文字として扱われます。名前だけを指定したプラグインは、まず `/usr/lib/hypha/plugins`、次に上記のパッケージがインストールするフォルダー（`/usr/lib/nagios/plugins`、`/usr/lib64/nagios/plugins`、`/usr/lib/monitoring-plugins`、`/usr/local/nagios/libexec`、`/usr/lib/centreon/plugins`）から探します。`PATH` は使いません。
- 環境は最小限です（システムの `PATH`、`LANG=C`）。エージェントの変数は引き継ぎません。出力は 64 KiB までで、タイムアウトするとプラグインとその子プロセスが停止され、同時に実行できるのは最大 4 つのプラグインです。
- Windows では絶対パスが必要です。エージェントの設定フォルダーは、権限で保護してください（管理者のみ）。

0.14.0 より前のエージェントは、これらの項目を `integrations.nagios` キーで読み取っていました。現在のエージェントもそのキーを読み取り、サーバーは結果を上記の名前で保存します。

## Syslog の受信

エージェントは、機器（ファイアウォール、スイッチ、ルーター、NAS、プリンター）やサーバーからのログを受信できます。**既定ではオフです。**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- 形式：RFC 3164（BSD）と RFC 5424、rsyslog の ISO 8601 タイムスタンプ。TCP では、長さを前置したフレーム（オクテットカウント、RFC 6587）または改行で終わるフレームです。どの形式にも一致しない行は、テキストをすべて保持します。
- エージェントはファイアウォールを開きません。ポートの許可は自分で行い、機器からの通信だけに限定してください。ポート 80 は拒否されます。
- 各行は HYPHA のログになります。ソースは `syslog`、サービスはアプリケーション名（なければ `syslog`）、ステータスは重大度から決まります（0 `emergency` ～ 7 `debug`）。タグ `syslog_host` はヘッダーのホスト名、なければ送信元のアドレスです。属性：`syslog.facility`、`syslog.severity`、`syslog.hostname`、`syslog.appname`、`syslog.procid`、`syslog.msgid`、`syslog.timestamp`、`syslog.structured_data`、`network.client.ip`。記録される時刻は受信時刻です（機器の時計は誤っていることがあります）。
- 解析モデル：`parsers` で、アドレス、ネットワーク、ホスト名ごとに、サーバーが到着時に適用するモデルを指定します（属性 `syslog.parser`）。標準で `kv` があり、`key=value` のペアを分割します（`action=deny srcip=203.0.113.9` は `@action`、`@srcip` になります）。通常のパーサー（sshd、sudo、HTTP アクセス）も適用されます。
- メトリクス：`syslog_host` ごとの `syslog.messages`（過去 24 時間に見えた送信元が静かになった場合は 0）、理由ごとの `syslog.dropped`、`syslog.connections`。チェック `syslog.can_receive`。

受信したログも、ほかのログと同じように検索できます。`source:syslog @syslog.hostname:fw01`、`source:syslog status:error` など。

ファイアウォールとルーター（Fortinet、Stormshield、pfSense、OPNsense、Palo Alto、Cisco ASA、SonicWall、WatchGuard、Check Point、MikroTik、Ubiquiti）向けのモデルは、[ネットワーク機器とセキュリティ機器（syslog）](/ja/docs/syslog-devices/)をご覧ください。

## モニターテンプレートとダッシュボード

モニターカタログの **Collecte générique** ファミリー：OpenMetrics の対象に到達不能、系列の上限に到達、プラグインのアラート、syslog 受信の失敗、syslog 機器の沈黙、syslog 行の破棄、syslog で受信した重大なエラー。

[ダッシュボードのカタログ](/ja/docs/metrics/#ready-made-dashboard-catalogue)には、「Cibles OpenMetrics」、「node_exporter (système Linux)」、「Serveur Prometheus」、「Greffons」、「Journaux reçus par syslog」があります。
