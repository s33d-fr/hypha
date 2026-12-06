---
id: configuration
path: /ja/docs/configuration/
title: エージェント設定リファレンス
nav: エージェントの設定
section: エージェントのインストール
order: 14
updated: 2026-12-04
description: "hypha.yaml と conf.d のすべてのキーを説明します。キー、サーバー、タグ、ログ、プロセス、ネットワーク、チェック、インテグレーション、SNMP、アクション、更新です。"
lead: 1 つのメインファイルと conf.d の追加ファイル、そして再起動の前にすべてを検証するコマンドがあります。
---
## 設定ファイルの場所

| システム | メインファイル | 追加ファイル |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml`（600） | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | コンテナ内の `/etc/hypha/hypha.yaml` | マウントした `/etc/hypha/conf.d/` |

読み込みのルール：

- `conf.d/*.yaml` のファイルは、メインファイルのあとにアルファベット順で読み込まれ、キーごとにマージされます。オブジェクトはマージされ、リストは置き換えられ、書かれていないキーは値が保たれます。
- 変数 `HYPHA_API_KEY` と `HYPHA_URL` は、ファイルの内容より優先されます。
- 読めないファイルや不正なファイルがあると、エージェントは停止します。中途半端に読み込んだ設定で動くことはありません。未知のキーは警告になるだけです。

再起動の前には、毎回次を実行します。

```bash
sudo hypha-agent check-config
```

このコマンドは、マージ後の設定をシークレットを伏せて表示し、エラーごとにその元のファイルを示します。

## 全般のキー

| キー | 既定値 | 用途 |
|---|---|---|
| `api_key` | （必須） | 取り込みキー。`hph_` に 40 文字が続きます |
| `url` | `https://hypha.s33d.fr` | 取り込み先のサーバー。セルフホストの場合は自分のアドレス |
| `hostname` | システムの名前 | HYPHA でのホスト名 |
| `language` | `fr` | ローカルログ、`hypha-agent status`、およびその他のコマンドの言語：インターフェースの22のコード（`en`、`de`、`ja`…）のいずれか。`HYPHA_LANG` がこれを上書きします。HYPHA に送信されるテキストは各ユーザーの言語に従います |
| `tags` | `{}` | エージェントが送信するすべてに付けるタグ。キーに使える文字は `a-z 0-9 _ . - /` |
| `interval` | `15s` | メトリクスとチェックの間隔（最短 1 秒） |
| `tls_skip_verify` | `false` | 社内証明書を使うセルフホストのサーバーに限って、証明書の検証を無効にします |
| `proxy` | （空） | HTTP プロキシ。空の場合は変数 `HTTPS_PROXY` と `NO_PROXY` を使います |
| `buffer.dir`、`buffer.max_mb` | `/var/lib/hypha/buffer`、`256` | 送信に失敗したデータのディスクバッファ。上限を超えると古いものから消えます |

## ログ

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

JSON の行はデコードされます。`message` または `msg` がメッセージに、`level` または `severity` がステータスになり、残りは属性に入ります。メッセージは 32 KiB で切り詰められます。サーバー側でボリュームを減らす方法は、[除外フィルター](/ja/docs/logs/#exclusion-filters-and-sampling)もご覧ください。

## プロセス、ネットワーク、コンテナ

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## チェック

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

HTTP と TCP のチェックはホストから開始されるため、内部アドレスにも届きます。履歴とアサーションを備えた定期的なテストについては、[シンセティックテスト](/ja/docs/synthetics/)をご覧ください。

## インテグレーション

各インテグレーションは、対応するソフトウェアを検出すると自動で有効になります（`enabled: auto`）。強制的に有効にする（`true`）ことも、無効にする（`false`）こともできます。状態は**設定 › エージェント**に表示されます。ok、未検出、無効、または発生したエラーのいずれかです。それぞれの説明は、[インテグレーション](/ja/docs/integrations/)、[データベース](/ja/docs/databases/)、[SNMP](/ja/docs/snmp/)、[クラウド](/ja/docs/cloud/)、[仮想化](/ja/docs/virtualization/)、[Kubernetes](/ja/docs/kubernetes/)、[AI と GPU](/ja/docs/ai-and-gpu/)、[汎用収集](/ja/docs/generic-collection/)の各ページにあります（`integrations.openmetrics` と `integrations.plugins` はリストで、`conf.d` のファイルをまたいで加算されます）。

### 複数のインスタンス

1 つのインテグレーションで複数の対象を読み取るには（ovhcloud、mysql、redis、memcached、rabbitmq、mongodb、opensearch、kubernetes、libvirt、proxmox、aws、scaleway、azure、gcp、ollama、phpfpm、varnish、squid、lighttpd、supervisord、pgbouncer、proxysql、clickhouse、couchdb、couchbase、zookeeper、ceph、openldap、powerdns、powerdns_recursor、keycloak、nexus、harbor、fluentd、wazuh、suricata）、`instances` リストを指定します。各項目には `name`（小文字、数字、`-`、`_`）があり、インテグレーションの既定値を出発点として、`conf.d` のファイルをまたいで加算されます。そのデータには `instance_name` タグが付きます。

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## アプリケーションのメトリクスとトレース

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

ループバック以外で待ち受けると警告が出ます。ポートがネットワークに公開されるためです。

Syslog の受信（`syslog:`、既定ではオフ）は、[汎用収集](/ja/docs/generic-collection/#syslog-reception)で説明しています。

## 制御チャネル、更新、アクション

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

アクションは既定ではオフです。リストの内容にかかわらず、エージェント自身のサービスには決して触れません。名前付きスクリプトは、絶対パスで指定し、root が所有し、グループにも他のユーザーにも書き込み権限がない必要があります。スクリプトは引数なしで実行され、出力は 64 KiB までに制限されます。[説明と復旧](/ja/docs/explain-and-repair/)と[フリートと更新](/ja/docs/fleet/)をご覧ください。

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

バージョン、プロファイル、SNMPv3 の設定は [SNMP](/ja/docs/snmp/) のページにあります。SNMP のシークレットはエージェントの設定内にとどまり、サーバーには送られません。
