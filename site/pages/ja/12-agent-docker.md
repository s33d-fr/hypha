---
id: agent-docker
path: /ja/docs/agent-docker/
title: Docker コンテナでエージェントを実行する
nav: Docker
section: エージェントのインストール
order: 12
updated: 2026-11-19
description: "ホストとそのコンテナを監視する Docker コンテナで hypha-agent を実行します。ボリューム、権限、ログファイルについて説明します。"
lead: エージェントのイメージは、自身を実行しているホスト、そのプロセス、ネットワーク、コンテナを監視します。
---
## 実行する

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

**設定 › エージェントのインストール**の **Docker** タブには、現在公開されているバージョンを指定したコマンドが表示されます。

| オプション | 理由 |
|---|---|
| `--network host`、`--pid host` | コンテナではなくホストのネットワークとプロセスを見るため |
| `--cap-add SYS_PTRACE`、`apparmor=unconfined` | 各接続をプロセスに対応付けるため |
| `/proc`、`/sys`、`/` を読み取り専用 | ホストのシステムとディスクのメトリクスのため |
| `docker.sock` を読み取り専用 | コンテナの一覧とメトリクスのため |
| `hypha-agent` ボリューム | エージェントの ID と送信バッファを、再起動後も保持するため |

## ログファイルを追跡する

このイメージはホストの systemd ジャーナルを読みません。読むには、ホストにエージェントをインストールしてください（[Linux](/ja/docs/agent-linux/)）。ファイルを追跡するには、ファイルをマウントし、それを宣言する設定もマウントします。

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

`-e` で渡した `HYPHA_API_KEY` と `HYPHA_URL` は、ファイルの内容より優先されます。

## コンテナでの違い

- 更新はイメージ単位で行います（新しいバージョンを `docker pull` します）。エージェント自身が更新することはありません。
- ホストのサービスに対するリモートアクションは使えません。イメージに `systemctl` がないためです。
- プライベートなシンセティックテスト、SNMP、インベントリ、インテグレーションはホストと同じように動作します。その設定は `/etc/hypha/conf.d/` にマウントします。

## OpenTelemetry と StatsD のリレー

`--network host` を使うと、ホスト上のアプリケーションはエージェントの OTLP リレーに `127.0.0.1:4318`、StatsD に `127.0.0.1:8125/udp` で接続できます。マウントした設定で `otlp.enabled: true` を有効にしてください。[トレース](/ja/docs/traces/)をご覧ください。
