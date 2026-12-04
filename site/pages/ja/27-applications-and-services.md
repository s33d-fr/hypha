---
id: applications
path: /ja/docs/applications-and-services/
title: "アプリケーションとサービス：PHP-FPM、Varnish、Squid、Gunicorn、PowerDNS、OpenLDAP、Keycloak、Nexus、Harbor、Ceph…"
nav: アプリケーションとサービス
section: インテグレーション
order: 27
updated: 2026-11-20
description: "PHP-FPM、Gunicorn、Varnish、Squid、Lighttpd、Supervisor、Fluentd、PowerDNS（権威サーバーと Recursor）、OpenLDAP、Keycloak、Sonatype Nexus、Harbor、ZooKeeper、Ceph 向けの、HYPHA エージェント専用プローブの設定、権限、メトリクス、チェックです。"
lead: 各ソフトウェアは、ネイティブのインターフェース（ステータスページ、管理ソケット、統計コマンド、REST API）を通じて、読み取り専用で読み取ります。
---
## 基本の考え方

これらのプローブは、他のインテグレーション（[システム、Web、メール](/ja/docs/integrations/)）と同じルールに従います。`auto` モードでは、ソフトウェアが通常のアドレスで応答すれば、プローブは自動で有効になります。アカウント、キー、既定のないアドレスが必要なプローブは、それらを設定したときに初めて起動します。ソフトウェアを一度検出すると、応答が止まったときに `<name>.can_connect` チェックが重大（critical）になります。累積カウンターは、間隔ごとの差分に変換されます。1 つのプローブで複数の対象を監視するには、`instances` を使います（[設定](/ja/docs/configuration/)）。

各プローブには、[モニターテンプレート](/ja/docs/monitors/)と、すぐに使えるダッシュボード（**ダッシュボード › カタログ**）があります。

## PHP-FPM

エージェントは、プールのソケットに直接 FastCGI で接続してステータスページを読み取ります。Web サーバーでページを公開する必要はありません。設定がなければ、`/run/php/php*-fpm.sock` と `/run/php-fpm/*.sock` のすべてのソケットを読み取り、ソケット 1 つにつきプール 1 つとして扱います。各プールの設定には次のように書きます。

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

メトリクス（`pool` タグ）：アクティブ、アイドル、合計のプロセス数、ビジー率（`php_fpm.processes.usage`）、リッスンキューのサイズ（`php_fpm.listen_queue.size`）、受け付けたリクエストと遅いリクエスト、`pm.max_children` の上限への到達（`php_fpm.processes.max_reached`）。チェックは `php_fpm.can_connect` と `php_fpm.can_ping` です。ステータスページのないプールは「inactive」のままになり（`hypha-agent status` に表示されます）、アラートは出ません。

## Gunicorn

エージェントは `/proc` から Gunicorn のマスタープロセスを見つけ（setproctitle がインストールされていればタイトル `gunicorn: master [name]`、そうでなければコマンドラインの `--name` または WSGI モジュール）、ワーカーの数をビジーとアイドルに分けて数えます（`gunicorn.worker_processes`、タグは `app` と `state`）。チェック `gunicorn.is_running` は、すでに検出済み（または `apps` に記載した）アプリケーションのマスターやワーカーがいなくなると重大になります。

リクエストの情報は、エージェントが受信する Gunicorn ネイティブの StatsD から取得します。

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Gunicorn の StatsD メトリクス：`gunicorn.requests`、`gunicorn.request.duration`、`gunicorn.request.status.<code>`、`gunicorn.workers`、`gunicorn.log.error`。

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j`（Varnish 6.5 以降の形式と、それより前の形式に対応）を読み取り、バックエンドの状態は `varnishadm backend.list -j` で取得します。コンテナ内の Varnish や名前付きインスタンスの場合は次のようにします。

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

メトリクス：クライアントのリクエスト、キャッシュのヒット、パス、ミス、ヒット率（`varnish.cache_hit_rate`）、オブジェクト、期限切れと追い出し（`varnish.n_lru_nuked`）、破棄されたセッション、ワーカースレッド、接続、バックエンドごとのリクエストと失敗、使用中と空きのストレージ。バックエンドごとに `varnish.backend_healthy` チェックが 1 つあり、プローブに失敗すると重大になります。`varnishadm` のシークレットにアクセスできない場合、バックエンドの状態は読み取られず、それ以外の収集は続行されます。

## Squid

Squid が自身のポートで提供するキャッシュマネージャーのページ（`http://127.0.0.1:3128/squid-internal-mgr/counters` と `info`）を読み取ります。同じマシンからなら、既定の設定（`http_access allow localhost manager`）で十分です。`cachemgr_passwd` を設定している場合は、`password` として指定します。

メトリクス：クライアントのリクエスト、ヒット、エラー、クライアントとサーバーとやり取りした KiB、ヒット率（`squid.cachemgr.client_http.hit_rate`）、中断されたリクエスト、クライアント、使用中と最大のファイルディスクリプター、ストレージ。

## Lighttpd

`mod_status` のページ（`status.status-url = "/server-status"`）を `?auto` 付きで読み取ります。ホストの 80 番ポートは通常 Apache か nginx が使っているため、アドレスを指定します。

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

メトリクス：リクエスト数とバイト数（合計と毎秒）、アクティブとアイドルの接続、稼働時間。

## Supervisor

Supervisor の XML-RPC API を、`[unix_http_server]` の Unix ソケット（`/run/supervisor.sock`、`/var/run/supervisor.sock` などは自動で見つかります）または `[inet_http_server]`（`url: http://127.0.0.1:9001/RPC2`、`username`、`password`）経由で読み取ります。`/tmp` 配下のソケットは、エージェントから見えません（systemd ユニットの `PrivateTmp` のため）。`/run` 配下に置いてください。

プログラムごとに `supervisord.process.status` チェックが 1 つあります。RUNNING は OK、STARTING は UNKNOWN、STOPPED は警告、FATAL、EXITED、BACKOFF は重大で、Supervisor が示す理由が付きます。メトリクス：状態ごとのプログラム数、各プログラムの稼働時間。

## Fluentd

Fluentd の `monitor_agent` プラグインを使います。

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

プラグインごと（タグは `plugin_id`、`type`、`plugin_category`）に、キューにあるチャンクとバイト数、バッファの空き容量（`fluentd.buffer_available_buffer_space_ratios`）、リトライ、送出と書き込みのレコード数、ロールバック、遅いフラッシュを収集します。各プラグインには名前（`@id`）を付けてください。付けないと、Fluentd を再起動するたびに識別子が変わってしまいます。

## PowerDNS

組み込み Web サーバーの API を、API キーを使って読み取ります（`webserver=yes`、`api=yes`、`api-key=…`）。プローブは 2 つあります。`powerdns`（権威サーバー、ポート 8081）と `powerdns_recursor`（ポート 8082）です。

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

権威サーバー：UDP と TCP のクエリ、応答、レイテンシー、パケットキャッシュとクエリキャッシュ（ヒット率）、SERVFAIL、タイムアウト、破損パケット、キュー、署名。Recursor：質問、送信クエリ、レイテンシー区分ごとの応答、キャッシュとヒット率、SERVFAIL、NXDOMAIN、タイムアウト、同時クエリ、レイテンシー。チェック `powerdns.authoritative.security_status` と `powerdns.recursor.security_status` は、PowerDNS がアップグレードを推奨しているときは警告、そのバージョンに脆弱性があるときは重大になります。

## OpenLDAP

slapd の `cn=Monitor` データベースを読み取ります。接続、種類ごとの開始済みと完了済みの操作、送信したバイト数とエントリ数、スレッド（`openldap.threads`、タグは `status`）、読み取りと書き込みの待機、稼働時間を収集します。`monitor` データベースは slapd で宣言し、エージェントのアカウントに読み取りアクセスを与える必要があります。

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

管理ポートのヘルスチェック（`KC_HEALTH_ENABLED=true`、`/health/ready`、データベースを含む）と、管理 API によるセッション情報を読み取ります。セッションを読み取るには、`master` レルムに、「Service accounts roles」を有効にした機密クライアントを作成します。そのサービスアカウントには、読み取る各レルムの `<realm>-realm` クライアントの `view-realm` と `view-users` を付与します。

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

メトリクス：`keycloak.health.ready`、レルムごととクライアントごとのアクティブセッションとオフラインセッション、レルムごとのユーザー数。チェックは `keycloak.can_connect`（DOWN で重大、失敗しているチェックが付きます）と `keycloak.admin_api` です。Keycloak の JVM と HTTP のメトリクスは Prometheus 形式（`/metrics`）でしか公開されません。[OpenMetrics リーダー](/ja/docs/generic-collection/)で読み取ってください。

## Sonatype Nexus

REST API を使います。アカウントなしでは、可用性（`/service/rest/v1/status`）と書き込み可否（`nexus.writable`、読み取り専用のときは重大）を確認します。ロールに `nx-metrics-all` と `nx-blobstores-read` を持つアカウントを使うと、システムのヘルスチェック（`nexus.health`、失敗しているチェックの名前付きで警告）、JVM ヒープ、スレッド、クラスごとの HTTP リクエストとレスポンス、レイテンシー、BLOB ストアのサイズと空き容量も取得できます。

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0 を使います。各コンポーネント（`harbor.component`、アカウント不要）と全体（`harbor.status`）の状態、バージョン、読み取り専用フラグを取得します。管理者アカウントを使うと、プロジェクト、リポジトリ、消費ストレージ、レジストリのディスク（`harbor.disk.usage`）も取得できます。

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

`127.0.0.1:2181` に対して、4 文字コマンドの `mntr` と `ruok` を実行します。ZooKeeper 3.5 以降では、これらを `4lw.commands.whitelist=mntr,ruok,srvr` に列挙する必要があります（公式 Docker イメージでは `ZOO_4LW_COMMANDS_WHITELIST`）。メトリクス：レイテンシー、未処理のリクエスト、接続、znode、ウォッチ、エフェメラル、データサイズ、ファイルディスクリプター、フォロワーと同期済みフォロワー（リーダー上）、パケット、ロール（`zookeeper.server_state`）。チェックは `zookeeper.can_connect` と `zookeeper.ruok` です。

## Ceph

`ceph status` と `ceph df` を JSON で実行します。`ceph` ツールと読み取り可能なキーリングがあるクラスターノード上で動かします。auto モードでは、`/etc/ceph/ceph.conf` が存在するときだけ有効になります。読み取り専用のクライアントで十分です（`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`）。

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

メトリクス（タグは `ceph_fsid`）：モニターとクォーラム、up かつ in の OSD、状態ごとのプレイスメントグループと active+clean の割合、容量と使用量、スループットと操作数、各プールの使用量と空き容量。チェック `ceph.overall_status` は、HEALTH_WARN が警告、HEALTH_ERR が重大で、ミュートされていないヘルスチェックが付きます。クラスターごとにエージェントは 1 つあれば十分です。
