---
id: syslog-devices
path: /ja/docs/syslog-devices/
title: "ネットワーク機器とセキュリティ機器（syslog）"
nav: 機器（syslog）
section: インテグレーション
order: 26
updated: 2026-11-20
description: "ファイアウォールやルーター（Fortinet、Stormshield、pfSense、OPNsense、Palo Alto、Cisco ASA、SonicWall、WatchGuard、Check Point、MikroTik、Ubiquiti）の syslog を HYPHA エージェントに送り、拒否、脅威、管理者のログイン、VPN のイベントを確認します。"
lead: 機器は、ネットワーク内のエージェントにログを送ります。サーバーはベンダーごとのモデルでログを分解し、すべての機器に共通の属性を導き出します。
---
## 仕組み

1. 機器は、同じネットワーク内の HYPHA エージェントに syslog（UDP または TCP）を送ります。
2. エージェントはそれを受信し、syslog ヘッダーをデコードして、`parsers` のルールから、どの解析モデルを適用するかを記録します（属性 `syslog.parser`）。
3. サーバーはそのモデルでメッセージを分解します。ファイアウォールのアクション、アドレスとポート、プロトコル、ルール、ユーザー、インターフェース、機器自身の重大度、イベントの種類です。

> **検証は機器ではなくサンプルで行いました。** 各モデルは、ベンダーの公開ドキュメントにある行（ベンダーが公開していない場合は、公開されている連携ガイドか、文書化されている形式の行）を使い、テスト用のエージェントに UDP と TCP で送って確認しました。実際の機器は 1 台も接続していません。モデルが認識しない行は、メッセージ内に全文が残り、属性は追加されません。

## エージェントで受信を有効にする

Syslog の受信は既定ではオフです。ログを受信するエージェントに、`conf.d/40-syslog.yaml` ファイルを追加します。

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- 1024 より大きいポート（ここでは 5514）は、エージェントに追加の権限が要りません。ポート 80 は拒否されます。
- エージェントがファイアウォールを操作することはありません。ホスト側で、送信元の機器に対してだけポートを開けてください。
- `match` には、アドレス、CIDR ネットワーク、または syslog ヘッダーのホスト名に対するパターン（`*`、`?`）を指定します（ホスト名がなければアドレス）。最初に一致したルールが適用されます。
- `rate_limit`（既定は 1 秒あたり 2,000 行）と `max_connections`（64）で受信を制限します。破棄された行は `syslog.dropped` に数えられます。
- `sudo hypha-agent check-config` で確認してから、エージェントを再起動します。

## モデル

| 機器 | `parser` | 受信する形式 | テストに使ったサンプル |
|---|---|---|---|
| Fortinet FortiGate（FortiOS） | `fortinet` | key=value（`date=… logid=…`） | ベンダー：ログの種類別サンプル集（FortiOS 7.0）と Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value（`id=firewall …`） | ベンダー（アラーム）、FortiSIEM（フィルター） |
| pfSense | `pfsense` | `filterlog` の CSV | ベンダー（ファイアウォールログの表示方法の説明）、Netgate の文法 |
| OPNsense | `opnsense` | `filterlog` の CSV（同じ形式） | Netgate の文法に基づく |
| Palo Alto Networks（PAN-OS） | `paloalto` | CSV の TRAFFIC、THREAT、SYSTEM、CONFIG、GLOBALPROTECT | PAN-OS 10.2 のフィールド順に基づく |
| Cisco ASA と FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | ベンダー（Cisco Security Center）、メッセージガイドのテンプレート |
| SonicWall（SonicOS） | `sonicwall` | key=value（`id=firewall … m=… msg=…`） | FortiSIEM、IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` に続けて `Allow` または `Deny …` | ベンダー（Fireware 12.12 のログカタログ）、Graylog |
| Check Point | `checkpoint` | Log Exporter：syslog `[key:"value"; …]`、CEF、LEEF | Log Exporter ガイドの形式に基づく |
| MikroTik RouterOS | `mikrotik` | `topics message`（`firewall,info input: …`） | ベンダー（RouterOS のログのページ） |
| Ubiquiti UniFi と EdgeOS | `ubiquiti` | カーネルログ（`[RULE] IN=… SRC=…`）、UniFi Network の CEF | Graylog（ベンダーのサイトは自動読み取りを拒否します） |

`kv` モデル（第 1 弾）は、`key=value` のペアを書き出すそのほかの機器にも引き続き使えます。各キーは、正規化されないまま属性になります。

## 生成される属性

機器が値を提供する場合、どのモデルでも同じ属性になります。

| 属性 | 値 |
|---|---|
| `evt.category` | `traffic`、`threat`、`vpn`、`admin`、`system` |
| `evt.name` | ベンダーのイベント名（サブタイプ、メッセージ番号、`admin_login` など） |
| `evt.outcome` | `success`、`failure`（ログイン、VPN） |
| `fw.action` | `allow`、`deny` |
| `fw.rule` | ルール、ポリシー、アクセスリストの名前または番号 |
| `network.source.ip`、`network.source.port` | フローの送信元 |
| `network.destination.ip`、`network.destination.port` | フローの宛先 |
| `network.protocol`、`network.interface.in`、`network.interface.out` | プロトコルとインターフェース |
| `usr.name` | ユーザーまたは管理者 |
| `threat.name`、`threat.type` | シグネチャ、ウイルス、脅威の種類 |
| `vpn.tunnel`、`vpn.peer`、`vpn.status` | トンネル、接続先のピア、`up` または `down` |
| `device.vendor`、`device.product`、`device.name`、`device.severity` | 機器と、機器が報告する重大度 |

ベンダー固有の生のフィールドは、そのベンダーのプレフィックスの下に残ります（`fortinet.*`、`stormshield.*`、`filterlog.*`、`paloalto.*`、`cisco.asa.*`、`sonicwall.*`、`watchguard.*`、`checkpoint.*`、`mikrotik.*`、`ubiquiti.*`）。`network.client.ip` は、送信元の機器のアドレスのままです。

行のステータスは引き上げられることはあっても、引き下げられることはありません。脅威は `warning`（機器が高または重大と評価した場合は `error`）、管理者のログイン失敗、VPN の失敗、トンネルのダウンは `warning` になります。

検索の例：`source:syslog @fw.action:deny`、`@evt.category:threat`、`@evt.category:admin @evt.outcome:failure`、`@syslog.parser:cisco-asa @vpn.status:down`。

## 機器側で送信を設定する

`192.0.2.50` はエージェントのアドレスに、`5514` はそのポートに置き換えてください。メニューはバージョンによって変わるので、お使いのバージョンのドキュメントで確認してください。

- **Fortinet**：`config log syslogd setting`、`set status enable`、`set server "192.0.2.50"`、`set port 5514`、`set mode udp`（TCP の場合は `reliable`）、`set format default`。そのあと、対象にしたいポリシーでログを有効にします。
- **Stormshield**：*ログ - Syslog - IPFIX* モジュールの *Syslog* タブで、エージェント宛てのプロファイル（UDP または TCP、ポート、RFC 5424 形式）を作成し、ログのファミリー（フィルタリング、アラーム、VPN、管理）にチェックを入れます。
- **pfSense**：*Status > System Logs > Settings*、*Enable Remote Logging*、サーバー `192.0.2.50:5514`、内容は *Firewall Events* と *System Events*。pfSense は UDP でしか送信しません。
- **OPNsense**：*System > Settings > Logging* のリモート送信先タブで、UDP または TCP のトランスポート、アプリケーション `filter`（filterlog）と `audit`、ポートを指定します。
- **Palo Alto**：*Device > Server Profiles > Syslog*（サーバー、UDP または TCP、ポート、BSD または IETF 形式）で設定し、続いてルール（トラフィック、脅威）に *Log Forwarding* プロファイルを割り当て、*Device > Log Settings*（システム、設定、GlobalProtect）も設定します。モデルが想定しているのは、既定の CSV 形式です。
- **Cisco ASA**：`logging enable`、`logging timestamp`、`logging trap informational`、`logging host inside 192.0.2.50 udp/5514`（または `tcp/5514`。TCP を使う場合は `logging permit-hostdown` を追加してください。追加しないと、syslog サーバーが応答しなくなったときに ASA がトラフィックをブロックします）。
- **SonicWall**：*Device > Log > Syslog* でサーバー（アドレス、ポート）を追加し、*Default* 形式にします。
- **WatchGuard**：*System > Logging* の *Syslog Server* タブで、アドレス、ポート、*Syslog* 形式を指定します。
- **Check Point**：ログサーバーで `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog` を実行し、続けて `cp_log_export restart name hypha` を実行します。
- **MikroTik**：`/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`、続けて `/system logging add topics=firewall action=hypha`、`/system logging add topics=account action=hypha`、`/system logging add topics=critical action=hypha`。RouterOS は、ログのルールが何をしたかを出力しません。drop ルールに `log=yes log-prefix="drop"` を設定すると、`fw.action` が `deny` になります。
- **Ubiquiti**：UniFi Network 9 以降では *Settings > Control Plane > Integrations > Activity Logging* の SIEM サーバー（CEF）を設定し、対象にしたいファイアウォールルールでログを有効にします。EdgeOS では `set system syslog host 192.0.2.50:5514 facility all level info` を実行し、ルールで `log enable` を設定します。

## 既製のモニターとダッシュボード

[モニターカタログ](/ja/docs/monitors/)の*ネットワーク機器とセキュリティ機器*ファミリーです。いずれも送信元の機器ごとにグループ化され、必要に応じて 1 つのモデルに絞り込めます（変数 `parser`）。

- **ファイアウォールの拒否の急増**（`fw.action:deny`、5 分）。
- **機器が検知した脅威**（`evt.category:threat`）。
- **機器での管理者ログインの失敗**（10 分）。
- **VPN トンネルのダウン**（`vpn.status:down`）と **VPN の繰り返しの失敗**（15 分）。

受信自体にも専用のものがあります。*Syslog 受信の失敗*、*沈黙した syslog 機器*、*破棄された syslog 行*。

ダッシュボードのカタログには、モデルごとに 1 つのダッシュボードがあります（*Fortinet FortiGate (syslog)*、*Cisco ASA et FTD (syslog)* など）。機器ごとの受信行数、破棄された行、そして拒否されたトラフィック、脅威、管理、VPN、エラーを、エージェントと機器で絞り込んで確認できます。

## テストした内容

テスト用のマシンで、エージェントが非特権ポートで、UDP、続いて TCP で、11 のモデルすべてのサンプル行を受信しました。モデルごとに、それぞれ専用のアドレスから送信しています。解析された属性は HYPHA で読み戻して確認しました。サンプルの行とその出典は `server/tests/test_equipements.py` にあります。テストしていないのは、実機の動作（バージョン固有の形式、欠けたフィールド、ボリューム）と、ベンダーがサンプルとして公開していない管理者と VPN のメッセージ（Stormshield、SonicWall、Check Point、UniFi）です。お使いの機器のログが認識されない場合は、その行に全文が残ります。匿名化したサンプルをお送りください。
