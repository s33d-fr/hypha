---
id: agent-linux
path: /ja/docs/agent-linux/
title: Linux にエージェントをインストールする
nav: Linux
section: エージェントのインストール
order: 10
updated: 2026-11-19
description: "hypha-agent を Linux に 1 つのコマンド、または .deb と .rpm のパッケージからインストールし、動作確認、更新、アンインストールをする方法です。"
lead: 依存関係のない単一のバイナリで、amd64 と arm64 に対応しています。systemd サービスとして動作し、CPU コア 1 つの 1% 未満しか使いません。
---
## 動作要件

- systemd を使うディストリビューションで、amd64 または arm64 であること（Debian、Ubuntu、Red Hat、Rocky、Alma、Fedora、64 ビット版 Raspberry Pi OS など）。
- `hypha.s33d.fr` への外向きの HTTPS 通信ができること。直接でもプロキシ経由でも構いません。エージェントはホストのポートを開きません。
- 取り込みキー：**設定 › API キー**、または**エージェントのインストール**ページの**キーを作成して挿入**ボタンで作成できます。

## 1 つのコマンドでインストールする

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

スクリプトは、お使いのアーキテクチャ向けのバイナリをダウンロードして SHA-256 を検証し、`/etc/hypha/hypha.yaml`（パーミッション 600）を書き込み、`hypha-agent.service` ユニットをインストールして起動します。質問はありません。再実行もでき、同じバージョンならサービスを再起動しません。

使える変数：

| 変数 | 用途 |
|---|---|
| `HYPHA_API_KEY` | 取り込みキー。初回のインストールでは必須です |
| `HYPHA_URL` | 送信先のサーバー。既定は `https://hypha.s33d.fr` で、セルフホストの場合は自分のアドレスを指定します |
| `HYPHA_TAGS` | エージェントが送信するすべてに付けるタグ：`env:prod,role:web` または `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | HYPHA でのホスト名（既定ではシステムの名前） |
| `HYPHA_LANG` | エージェントのローカルログおよびコマンドラインの言語(`en`、`de`、`ja`…)。ファイル作成時に設定されます。**設定 › エージェントのインストール**に表示されるコマンドにはインターフェースの言語が使用されます。デフォルトは `fr` |
| `HYPHA_FORCE_CONF` | `1` を指定すると、既存の設定の `api_key` と `url` を書き換えます |
| `HYPHA_TLS_PIN` | 自己署名証明書や社内認証局の証明書を使うセルフホストのサーバー向け：公開鍵の `sha256//…` フィンガープリントで、**設定 › エージェントのインストール**に表示されます。ダウンロード時に検証し、設定にも保存されます（`tls_pin`） |

`HYPHA_TAGS` と `HYPHA_HOSTNAME` は、ファイルを新規作成するときだけ有効です。既存の設定は書き換えません。例外は、`HYPHA_FORCE_CONF=1` を付けたときの `api_key` と `url` です。

## パッケージからインストールする

`.deb` と `.rpm` のパッケージは、バイナリと同じ場所の [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS) で公開しています。

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

パッケージにはサンプル設定が含まれています。`/etc/hypha/hypha.yaml` に `api_key` を設定してから、次を実行します。

```bash
sudo systemctl start hypha-agent
```

パッケージからインストールしたエージェントはパッケージマネージャーで更新します。インストールスクリプトは、その場合は置き換えを拒否します。

## 動作を確認する

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

ホストは 1 分以内に**インフラストラクチャ**に表示されます。**設定 › エージェント**には、バージョン、各コレクターの状態、直近のエラーが表示されます。

## 既定で収集するもの

- 15 秒ごとのシステムメトリクス：CPU、メモリ、スワップ、ディスク、I/O、ネットワーク、ロード、プロセス。
- systemd ジャーナル（`journalctl`）。最後に送信に成功した位置から再開します。
- 1 分ごとのプロセスとネットワーク接続のスナップショット。
- `/var/run/docker.sock` があれば Docker コンテナ。
- ハードウェアとソフトウェアのインベントリ。起動時に 1 回、その後は 6 時間ごとです。
- 失敗した systemd ユニットと遅延したタイマー、保留中の更新、時刻、証明書、センサー、SMART ディスク（ツールがある場合）。
- 検出したソフトウェア：PostgreSQL、MySQL、Redis、nginx、HAProxy、Postfix、およびその他の[インテグレーション](/ja/docs/integrations/)。

すべての設定は `/etc/hypha/hypha.yaml` と `/etc/hypha/conf.d/*.yaml` で行います。[設定リファレンス](/ja/docs/configuration/)をご覧ください。

## 権限とリソース使用量

- エージェントは、すべてのログと各プロセスの `/proc` を読むために `root` で動作します。
- systemd ユニットで保護を強めています。`/usr`、`/boot`、`/etc` は読み取り専用、`/home` も読み取り専用、`/tmp` は専用で、権限昇格はできません。書き込むのは `/var/lib/hypha` 以下だけです。
- 低い優先度（`Nice=10`、アイドル I/O クラス）で動作し、暴走に備えて CPU コア 1 つの 25%、メモリ 256 MB の上限があります。
- サーバーに接続できないときは、送信データをディスクバッファ（既定は 256 MB）に保持し、復旧後に再送します。

## 更新

- スクリプト：インストールのコマンドをもう一度実行します。新しいバージョンのときだけサービスが再起動します。
- 自動：`auto_update: true` にすると、エージェントは**設定 › エージェント**で指定した目標バージョンに追従し、すべてのバイナリの署名を検証します。[フリートと更新](/ja/docs/fleet/)をご覧ください。
- パッケージ：新しいパッケージをダウンロードしたあとで `apt upgrade` または `dnf upgrade` を実行します。

## アンインストール

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

設定（`/etc/hypha`）と状態（`/var/lib/hypha`）は残ります。すべて消すには `sudo rm -rf /etc/hypha /var/lib/hypha` を実行します。パッケージからインストールしたエージェントは、`apt remove hypha-agent` または `dnf remove hypha-agent` で削除します。
