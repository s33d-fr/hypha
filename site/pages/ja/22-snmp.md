---
id: snmp
path: /ja/docs/snmp/
title: SNMP によるネットワーク機器の監視
nav: SNMP
section: インテグレーション
order: 22
updated: 2026-11-19
description: "HYPHA エージェントから SNMP v1、v2c、v3 で、スイッチ、ルーター、NAS、プリンター、UPS を監視します。機器には何もインストールしません。"
lead: エージェントがネットワーク内の機器に問い合わせ、完全なホストとして公開します。SNMP のシークレットがエージェントの外に出ることはありません。
---
## 機器を宣言する

機器に到達できるエージェントの設定に書きます。`conf.d/20-snmp.yaml` ファイル（パーミッション 600）にするのが望ましいです。

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

機器ごとのその他の設定：`port`（161）、`timeout`（5 秒）、`retries`、`context`、`interfaces_exclude`（パターン）、`interface_down`。

おすすめの設定：

- `authPriv` を使う SNMPv3 を選び、エージェントのアドレスだけに限定した読み取り専用アカウントを使います。
- SNMP を有効にする前に、機器の `public` コミュニティを無効にします。
- `sudo hypha-agent check-config` で確認してから、エージェントを再起動します。

## プロファイル

`profile: auto` は `sysObjectID` を読み取って、プロファイルを選びます。

| プロファイル | 追加されるもの |
|---|---|
| `generic` | MIB-II、IF-MIB、HOST-RESOURCES-MIB：インターフェース、CPU、メモリ、ストレージ |
| `mikrotik` | RouterOS の CPU、温度、ファン、電源 |
| `synology` | ディスク、ボリューム、RAID の状態 |
| ASUSTOR（自動検出） | 温度、ファン、ディスクの状態と温度、ボリュームの状態と使用量。チェック `snmp.disk.health` と `snmp.volume.health` |
| `printer` | プリンターの状態と消耗品の残量 |
| `ups` | UPS-MIB：バッテリー残量、稼働可能時間、出力負荷 |

## メトリクスとチェック

| メトリクス | 単位 |
|---|---|
| `snmp.ifBandwidthIn`、`.ifBandwidthOut` | バイト/秒 |
| `snmp.ifBandwidthInUsage`、`.OutUsage` | インターフェース速度に対するパーセント |
| `snmp.ifInErrors`、`.ifOutErrors`、`.ifInDiscards`、`.ifOutDiscards` | パケット/秒 |
| `snmp.ifOperStatus`、`snmp.ifAdminStatus` | 状態 |
| `snmp.cpu.usage`、`snmp.memory.usage`、`snmp.storage.usage` | パーセント |
| `snmp.temperature`、`snmp.fan.speed`、`snmp.psu.status` | 度、RPM、状態 |
| `snmp.ups.battery.charge`、`.runtime`、`.load` | パーセント、秒 |
| `snmp.sysUpTimeInstance`、`snmp.poll.duration` | 秒、ミリ秒 |

チェック：

- `snmp.can_poll`：機器が応答しなくなると重大になります。
- `snmp.interface.status`：管理上は有効なのにダウンしているインターフェースで重大になります。`interface_down: seen`（既定）では、すでに稼働が確認されたインターフェースだけが対象です。未使用のスイッチポートは OK のままです。`always` にすると、有効なすべてのインターフェースにこのルールを適用します。

## トラップ

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

受信した v1 または v2c のトラップは、それぞれイベント（`source:snmp type:snmp_trap`）になります。上限は 1 分あたり 60 件です。「イベント」モニターで、これらに対してアラートを出せます。

## 画面での操作

- **インフラストラクチャ**では、種類（サーバーまたはネットワーク機器）で絞り込めます。機器のページには、機器の ID と、インターフェースの表が表示されます。名前、エイリアス、状態、速度、スループット、エラーを、小さなグラフとともに確認できます。
- **設定 › 機器**には、検出された機器、その機器に問い合わせているエージェント、最終接続が一覧表示されます。
- ネットワークマップでは、機器がノードとして表示されます。

カタログのテンプレート（**ネットワーク**ファミリー）：ネットワークインターフェースのダウン、機器に到達不能。
