---
id: agent-macos
path: /ja/docs/agent-macos/
title: macOS にエージェントをインストールする
nav: macOS
section: エージェントのインストール
order: 11
updated: 2026-12-04
description: hypha-agent を macOS に 1 つのコマンドで launchd デーモンとしてインストールします。収集する内容と、確認、更新、アンインストールの方法を説明します。
lead: 同じエージェントを launchd デーモンとして、Apple シリコン搭載の Mac と Intel 搭載の Mac で動かします。
---
## 動作要件

- Apple シリコン（arm64）または Intel（amd64）を搭載した Mac。Rosetta 上で実行しても、スクリプトは arm64 のバイナリを選びます。
- 管理者アカウント（`sudo`）。
- `hypha.s33d.fr` への外向きの HTTPS 通信ができること。エージェントはネットワークのポートを開きません。
- 取り込みキー：**設定 › API キー**、または**エージェントのインストール**ページの**キーを作成して挿入**ボタンで作成できます。

## 1 つのコマンドでインストールする

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

スクリプトはバイナリをダウンロードして SHA-256 を検証し、`/etc/hypha/hypha.yaml`（パーミッション 600）を書き込み、`fr.s33d.hypha-agent` デーモンを `/Library/LaunchDaemons` にインストールしてから起動します。`HYPHA_URL`、`HYPHA_TAGS`、`HYPHA_HOSTNAME`、`HYPHA_LANG`、`HYPHA_FORCE_CONF`、`HYPHA_TLS_PIN` は [Linux](/ja/docs/agent-linux/) と同じように使えます。

| パス | 内容 |
|---|---|
| `/usr/local/bin/hypha-agent` | バイナリ |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | 設定 |
| `/var/lib/hypha` | 状態と送信バッファ |
| `/var/log/hypha-agent.log` | エージェントのログ。10 MB に達するとエージェント自身がローテーションします |

`curl` でダウンロードしたバイナリには quarantine（検疫）属性が付かないため、Gatekeeper に止められません。

## 動作を確認する

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## macOS で収集するもの

- 15 秒ごとのシステムメトリクス：CPU、メモリ、スワップ、ボリューム、I/O、ネットワーク、ロード、プロセス、開いているディスクリプタ。ディスク使用量は `/System/Volumes/Data` で読み取ります。macOS が自身のためにマウントするボリューム（封印されたシステム、VM、Preboot など）は対象外です。
- 1 分ごとのプロセスとネットワーク接続のスナップショット。
- 起動時とその後 6 時間ごとのインベントリ：モデル、シリアル番号、ファームウェア、チップ、メモリ、NVMe と SATA のディスク（`system_profiler`）、macOS のバージョン、Homebrew の formula と cask、`/Applications` 内のアプリケーション。
- 保留中の更新：macOS が自身の確認後に保持している一覧です。エージェントが Apple に問い合わせることはありません。
- launchd デーモン：`/Library/LaunchDaemons` にあるサードパーティのデーモンのうち、動作し続ける必要があるもの（`KeepAlive`）が 2 回続けて停止していると、`launchd.job` チェックが重大（critical）になります。`checks.launchd_jobs` には、読み取りのたびに状態を報告するデーモンを追加できます。Apple のデーモンは監視しません。
- ネットワークで待ち受けているポート（`defense.listeners` チェック）と、検出されたソフトウェア。Linux と同じです。

macOS でエージェントが見られないもの：統合ログ（システムログは収集せず、認証失敗も数えません）、ディスク待ち（`iowait`）、そして更新後に再起動が必要かどうか（macOS がこの情報を公開していません）。launchd にはリモート操作（サービスの再起動）がありません。

## 更新

- スクリプト：インストールのコマンドをもう一度実行します。新しいバージョンのときだけデーモンが再起動します。
- 自動：`auto_update: true` にすると、エージェントは**設定 › エージェント**で指定した目標バージョンに追従し、バイナリの署名を検証して置き換えたあと終了します。新しいバイナリは launchd が起動します。[フリートと更新](/ja/docs/fleet/)をご覧ください。

## アンインストール

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

デーモンとバイナリは削除され、設定、状態、ログは残ります。すべて消すには `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*` を実行します。
