---
id: windows
path: /ja/docs/windows/
title: "Windows：イベントログ、カウンター、WMI、Active Directory、DNS"
nav: Windows
section: インテグレーション
order: 28
updated: 2026-11-21
description: "HYPHA で Windows と Windows Server を監視します。チャネル、レベル、ソース、イベント ID で絞り込んだイベントログ、任意のパフォーマンスカウンターと WMI クエリ、Active Directory ドメインコントローラー、Microsoft DNS サーバーを扱います。"
lead: 選んだイベントログ、ソフトウェア固有のカウンターと WMI クラス、そして標準で監視される 2 つの Windows Server ロール（Active Directory と DNS）です。
---
Windows エージェント（[インストール](/ja/docs/agent-windows/)）は、システムアカウントのサービスとして動作します。Security を含むすべてのログと、ホストのパフォーマンスカウンターを読み取れます。以下はすべて読み取り専用です。

## イベントログ

既定では、エージェントは **System** ログと **Application** ログを送信します。`logs.windows_eventlog` のリストには、チャネル名、またはフィルター付きのオブジェクトを指定できます。

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| 設定 | 効果 |
|---|---|
| `levels` | `critical`、`error`、`warning`、`information`、`verbose`、`audit_success`、`audit_failure`。空の場合はすべて |
| `event_ids`、`exclude_event_ids` | 残す、または除外する ID（`4625`）や範囲（`4624-4634`） |
| `local_event_ids` | エージェントが自身のチェック（ホスト防御）のために読み取る ID。送信はされません。このリストを設定している場合は、`event_ids` にも追加してください |
| `providers`、`exclude_providers` | 残す、または除外するソース（プロバイダー）。大文字と小文字は区別されず、`*` と `?` のパターンが使えます |
| `service` | このチャネルの行に付く HYPHA のサービス（既定はソース名） |
| `tags` | このチャネルの行に追加するタグ |

リストに `Security` のエントリがない場合、エージェントは[ホスト防御](/ja/docs/boxes-and-defense/)のために、そのチャネルのイベント 4624 と 4625 を既定で読み取ります。読み取りはホスト上だけで行われ、これらの行は送信されません。リストに `Security` のエントリがあれば、そのフィルターとともに優先されます。

残したレベルと ID は、Windows に送る XPath クエリに組み込まれます。ドメインコントローラーの Security ログが丸ごと読み取られることはありません。フィルターで除外されたイベントは送信されませんが、読み取り位置は進みます。再起動後に同じイベントを読み直すことはありません。Security のイベントはレベル 0 にあります。`information` ではなく、`audit_success` と `audit_failure` で絞り込んでください。名前付きチャネル（`…/Operational`、`…/Admin`）も他のチャネルと同じように読み取れます。一覧は `wevtutil el` で確認できます。

各行にはソース `eventlog` と、次の属性が付きます。`@eventlog.channel`、`.event_id`、`.provider`、`.record_id`、`.level`（0 から 5）、`.level_name`（上記の `levels` の名前）、`.audit`（`success` または `failure`）、`.task`、`.opcode`、`.keywords`、Windows が自身の言語で表示するラベル（`.level_text`、`.task_text`、`.opcode_text`、`.keywords_text`）、`.user_sid`、`.pid`、`.computer`、そしてイベントデータ（`@eventlog.data.TargetUserName` など）です。検索例：`source:eventlog @eventlog.event_id:4625`。

メトリクス `windows.eventlog.events` は、収集したイベントをチャネル（`channel`）とステータス（`status`）ごとに数えます。モニターテンプレート（カタログの **Windows** ファミリー）：重大な Windows イベント、予期しないシャットダウン（6008）、ログオン失敗（4625、Security チャネルの追加が必要）、アカウントのロックアウト（4740）、ログごとのエラー。すぐに使えるダッシュボード：「Journaux d'événements Windows」。

## パフォーマンスカウンター

ソフトウェア固有のカウンターを、`integrations.perf_counters` で好きなように選べます。ソフトウェア 1 つにつき 1 セットで、まとめて読み取られます。

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

パスには、Windows の言語にかかわらず、オブジェクトとカウンターの**英語名**を使います（PowerShell は翻訳された名前を表示します）。英語名の一覧は `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter` で取得できます。`(*)` はすべてのインスタンスを読み取ります（インスタンスごとに 1 系列で、`instances` と `exclude_instances` のグロブパターンで絞り込みます）。名前付きのインスタンス（`(_Total)`）は 1 系列になります。`metric` を省略すると、名前はカウンターから決まります。`% Processor Time` は `processor_time_pct`、`Lock Waits/sec` は `lock_waits_per_s` です。「/sec」のカウンターはすでにレートです。

安全装置：`max_series` を超えた系列は破棄されます。`timeout` を超えた読み取りは中止され、その読み取りが戻るまで次の読み取りは始まりません。`perf_counters.can_collect` チェックは、ホストに存在しないカウンターがあるか系列が破棄されたときに警告、何も読み取れないときに重大になります。読み取りのメトリクス：`perf_counters.series`、`.series.dropped`、`.duration`。

## WMI クエリ

カウンターでは分からないこと（状態、サイズ、ソフトウェア固有のクラス）には、`integrations.wmi` で読み取り専用の WQL クエリを実行します。

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

各行の数値プロパティは、それぞれ `<namespace>.<metric>` の系列になります（既定ではプロパティ名で、`FreePhysicalMemory` は `free_physical_memory` になります）。`tag_by` で指定したプロパティがタグになります（`FriendlyName` は `friendly_name`）。WMI が文字列で返す 64 ビット整数は変換されます。数値でないプロパティは報告されます（`tag_by` に入れてください）。間隔は 15 秒から 1 時間（既定は 1 分）で、`timeout` と `max_series` の安全装置はカウンターと同じです。`wmi.can_query` チェックは、クエリが 1 行も返さないときに警告、失敗したときに重大になります。メトリクス：`wmi.rows`、`wmi.series`、`wmi.series.dropped`、`wmi.duration`。レートが必要なときは、パフォーマンスカウンターを使ってください。`Win32_PerfFormattedData_*` クラスをときどき読み取っても、平均値は当てになりません。

複数の `conf.d` ファイルにある `perf_counters` と `wmi` のリストは、足し合わされます。モニターテンプレート（**Collecte générique** ファミリー）：読み取れないパフォーマンスカウンター、失敗する WMI クエリ。すぐに使えるダッシュボード：「Compteurs de performance et WMI」。

## Active Directory

ドメインコントローラー（NTDS サービスがあるマシン）では、エージェントが自動で有効になります。`integrations.active_directory: {enabled: auto}` です（無効にするには `false`）。

- **30 秒ごと**、カウンター：LDAP セッション、検索、書き込み、バインドとその所要時間（`active_directory.ldap.*`）、ディレクトリの読み取り、書き込み、検索（`.ds.*`）、受信と送信のレプリケーションと保留中の操作（`.dra.*`）、ATQ キュー、Kerberos と NTLM の認証（`.kerberos.*`、`.ntlm.authentications`）、Netlogon のセマフォ、NTLM 認証のボトルネック（`.netlogon.*`）。
- **30 秒ごと**、ロールのサービスのうち存在するものの `active_directory.service` チェック：NTDS、Netlogon、Kdc、ADWS、DFSR、IsmServ、W32Time、LanmanServer、DNS（無効化されたサービスは無視されます）。NTDS が停止しているか、そのカウンターが読み取れないときは、`active_directory.can_connect` が重大になります。
- **5 分ごと**、PowerShell 経由（ActiveDirectory モジュール、ADWS が提供）：受信レプリケーションのパートナー、パートナーとパーティションごとの `active_directory.replication` チェック（失敗で警告、24 時間成功がない、または一度も成功していないと重大）、最後の成功からの経過時間（`.replication.age`）、保持している FSMO ロール（`.fsmo_roles`、および `can_connect` のメッセージ）、`active_directory.sysvol` チェック（SYSVOL と NETLOGON の共有）。
- **Directory Service** ログと **DFS Replication** ログが収集に追加されます（除外するには `logs: false`。`logs.windows_eventlog` に同じチャネルのエントリがあれば、そのフィルターとともに優先されます）。

モニターテンプレート（**Active Directory** ファミリー）：ドメインコントローラーのダウン、ロールのサービスの停止、レプリケーションの失敗、SYSVOL または NETLOGON が共有されていない、LDAP バインドの遅延、Netlogon のボトルネック（NTLM）。すぐに使えるダッシュボード：「Active Directory」。ログオン失敗とアカウントのロックアウトを見るには、Security チャネルを追加してください（上記参照）。

## Microsoft DNS

Windows の DNS サーバー（DNS サービスがあるマシン）でも同じ考え方で、`integrations.windows_dns` を使います。

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **30 秒ごと**：受信したクエリ（UDP、TCP、破棄）、応答、再帰クエリとその失敗やタイムアウト、動的更新（`windows_dns.*`）。拒否された更新、失敗したセキュア更新、成功と失敗のゾーン転送は、2 回の読み取りの間で数えます。キャッシュとデータベースのメモリも収集します。
- **30 秒ごと**、エージェントがサーバーに実際の SOA クエリを送ります。サービスが停止している、応答しない、エラー（REFUSED、SERVFAIL など）を返す、または権威なしで応答するときは、`windows_dns.can_connect` が重大になります。応答時間は `windows_dns.response_time` です。
- **5 分ごと**、PowerShell 経由（DnsServer モジュール）：ゾーンごとの `windows_dns.zone` チェック（一時停止中、またはセカンダリゾーンの最後の転送が失敗したときは警告、シャットダウンまたは期限切れのときは重大）、プライマリゾーンのシリアル番号（`windows_dns.zone.serial`）、セカンダリゾーンの最後に成功した転送からの経過時間。
- **DNS Server** ログが収集に追加されます。レコードの変更は `Microsoft-Windows-DNSServer/Audit` チャネルにあります。残したい場合は `logs.windows_eventlog` に追加してください（動的更新が多いと大量になります）。

モニターテンプレート（**DNS Microsoft** ファミリー）：応答しない DNS サーバー、失敗するゾーン、再帰の失敗。すぐに使えるダッシュボード：「DNS Microsoft」。

## WSUS

このプローブは**既定では無効**です。WSUS サーバー自体で、明示的に決めたときだけ起動します（`integrations.wsus.enabled: true`）。WSUS の管理 API（PowerShell、`Microsoft.UpdateServices.Administration` アセンブリ、ロールのコンソールと一緒にインストールされます）を読み取り専用で読み取ります。承認、拒否、同期、クリーンアップは一切行いません。

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **60 秒ごと**：ロールのサービス（`WsusService`、IIS の `W3SVC`、内部データベース `MSSQL$MICROSOFT##WID`）。サービスごとに `wsus.service` チェックがあります。
- **5 分ごと**（障害が見られる間は毎分）：コンピューター（`wsus.computers`、`.needing_updates`、`.with_errors`、`.stale`）、更新プログラム（`wsus.updates.total`、`.approved`、`.declined`、`.expired`、`.not_approved`、`.critical_not_approved`、`.needing_files`、`.with_client_errors`、`.with_server_errors`）、同期（最後に成功してからの経過時間 `wsus.sync.age`、`wsus.sync.duration`、`wsus.sync.failed`）、SUSDB のサイズ（内部データベース）とコンテンツフォルダーの空き容量（`wsus.database.size`、`wsus.content.free`）。
- チェック：`wsus.can_connect`（サービスの停止、または API の失敗：CRIT）、`wsus.sync`（最後の同期が失敗：WSUS のメッセージ付きで CRIT。成功した同期がない、`sync_max_age` より古い、またはキャンセルされた：WARN。実行中：OK）、`wsus.app_pool`（IIS の `WsusPool` プールが停止：CRIT）。

モニターテンプレート：**WSUS injoignable**、**Synchronisation WSUS en échec**、**Service du rôle WSUS arrêté**、**Pool d'applications WsusPool arrêté**、**Ordinateurs en défaut dans WSUS**、**Place libre du contenu WSUS**。すぐに使えるダッシュボード：**WSUS**。

テスト用の WSUS サーバー（フランス語版の Windows Server 2025、内部データベースは WID）で検証し、HYPHA 上で次の状態を確認しました。一度も同期していない状態（WARN）、Microsoft Update との初回同期の実行中（OK）、WsusService と WsusPool プールの停止（CRIT、復旧すると OK）、存在しないプロキシが原因の同期失敗（WSUS のメッセージ付きで CRIT）。実際のサーバーではまだ確認できていないのは、同期の成功（テスト機では最初のカテゴリ同期に 1 時間以上かかりました）と、クライアントコンピューターからのレポートです。

## 互換性

Windows Server 2016 以降が対象で、ログ、カウンター、WMI は Windows 10 と 11 でも使えます。フランス語版の Windows Server 2025 で動作を確認しました。ディレクトリ統合 DNS を持つドメインで唯一のドメインコントローラーとしての構成です。複数のコントローラー間のレプリケーションとセカンダリゾーンも読み取りますが、実際のサーバーではまだ確認できていません。
