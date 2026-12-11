---
id: self-hosting
path: /ja/docs/self-hosting/
title: セルフホスト
nav: セルフホスト
section: 管理
order: 53
updated: 2026-11-21
description: Docker Compose を使って、自分のサーバーに HYPHA（Libre プラン）をインストールします。要件、インストール、アカウント、ローカル AI、更新、バックアップを説明します。データは手元に残ります。
lead: hypha.s33d.fr と同じソフトウェアを、自分のマシンで、無料かつ無制限で使えます。メトリクス、ログ、トレースは、自分の PostgreSQL データベースに保存されます。
---
## 要件

- Docker と Docker Compose が使える、64 ビットの Linux サーバー（amd64 または arm64）。
- 監視するホストの数とログの保持期間に応じた、メモリとディスク。
- DNS 名とその TLS 証明書（`fullchain.pem`、`privkey.pem`）。お試しの場合は、自己署名証明書でも構いません（[ローカルネットワークでのお試し](#trial-on-a-local-network)を参照）。公開するのは HTTPS ポートだけです。

## インストール

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

`.env` を編集します。必須の値は次の 4 つです。

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

証明書を配置してから、起動します。

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

初回の起動時に、HYPHA はデータベース、組織（`HYPHA_ORG_NAME`）、管理アカウント（`HYPHA_ADMIN_LOGIN`、既定は `admin`）、そして 6 つの基本モニターを作成します。`HYPHA_PUBLIC_URL` を開いてログインします。このアドレスは、インターフェースからの書き込みの送信元として想定されているアドレスでもあります（リクエストフォージェリへの対策）。必ずこのアドレスから HYPHA を開いてください。

その後、**設定 › エージェントのインストール**からエージェントをインストールします。コマンドは、自分のサーバーからエージェントをダウンロードし、そのサーバーに接続します（`HYPHA_URL`）。

## ローカルネットワークでのお試し

DNS 名も認証局もない場合は、サーバーのアドレス用の自己署名証明書があれば十分です（ここでは `192.0.2.20` を使っています。自分のアドレスに置き換えてください）。

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

この場合、`HYPHA_PUBLIC_URL` は `https://192.0.2.20` になります。初回のアクセス時に、ブラウザーがこの証明書に警告を出します。**設定 › エージェントのインストール**のページはこの証明書を認識します。コマンドがサーバーの公開鍵を固定し（`HYPHA_TLS_PIN`）、インストーラー、続いてエージェントが、接続のたびにそれを確認します。Windows では、コマンドは `curl.exe` でダウンロードします。curl.exe は Windows Server 2019 と Windows 10 1803 以降に含まれています。

エージェントに手を加えずにこの証明書を更新するには、同じ鍵を使い続けます。`-key certs/privkey.pem` を指定し（`-newkey rsa:2048 -nodes -keyout certs/privkey.pem` は使いません）、その後 `docker compose restart nginx` を実行します。

## キットの内容

| サービス | 役割 |
|---|---|
| `db` | PostgreSQL 18。データは `hypha-db` ボリュームに保存 |
| `migrate` | スキーマを更新して、停止 |
| `api` | HYPHA の API とエージェントの取り込み |
| `worker` | モニター、シンセティックテスト、通知、データベースのパーティション |
| `nginx` | インターフェース、署名済みのエージェントのバイナリ。公開される唯一のポート（HTTPS） |

公開イメージ：`registre-vm.s33d.fr/hypha/server` と `registre-vm.s33d.fr/hypha/web`。amd64 と arm64 に対応しています。

## 主な設定

| 変数 | 用途 |
|---|---|
| `HYPHA_SMTP_HOST`、`_PORT`、`_USER`、`_PASSWORD`、`_FROM`、`_SECURITY` | アラートのメール送信 |
| `HYPHA_OIDC_ISSUER`、`_CLIENT_ID`、`_CLIENT_SECRET` | ローカルアカウントに加えた OpenID Connect によるログイン。招待されたアカウントだけが入れます |
| `HYPHA_VAPID_PRIVATE_KEY`、`HYPHA_VAPID_SUBJECT` | スマートフォンとパソコンへのプッシュ通知：キーは `docker compose exec api python -m hypha vapid-key` で生成します（[モバイルアプリ](/ja/docs/mobile-app/)を参照）。空の場合、チャネルはオフです |
| `HYPHA_PUSH_RELAY` | iPhone / Android 版 HYPHA アプリの通知：`https://hypha.s33d.fr` を指定すると S33D の中継を経由して送られます。中継が受け取るのはデバイス チケットと、中継自身は読めないエンドツーエンド暗号化された通知です。空（既定）ではこれらの通知は無効ですが、アプリからのサインインと閲覧は使えます |
| `HYPHA_LLM_URL`、`HYPHA_LLM_MODEL` | `api` コンテナから到達できる、Ollama 型の自分のモデルサーバーと、その上のモデル名。障害の説明とポストモーテムに使います。空の場合、この機能はオフです |
| `HYPHA_LLM_TIMEOUT_S` | モデルの回答を待つ最大時間（秒）。既定は 90 です。GPU がない場合、小さなモデルでも障害のコンテキストを読み取るのに数分かかります。600 を指定してください（キットの nginx 経由では最大 900） |
| `HYPHA_INGEST_RATE_PER_MIN` | 取り込みキーごと、API プロセスごとの 1 分あたりのリクエスト数。0（セルフホストの既定）は無制限です。超えると 429 レスポンスが返り、エージェントは後で再送します |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | シンセティックテストと Webhook による、内部アドレスへのアクセスを許可します |
| `HYPHA_LOG_LEVEL` | サーバーのログレベル |
| `HYPHA_OTEL_ENDPOINT`、`HYPHA_OTEL_SAMPLE` | サーバー自身のトレース。エージェントの OTLP リレーを経由します |

## アカウント

セルフホストでは、アカウントはローカルです。**設定 › メンバー**から、またはコマンドラインから追加します。

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## 更新

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

`migrate` サービスは、API が再起動する前にマイグレーションを実行します。キットは、署名済みのエージェントのバイナリとその署名を提供します。エージェントは自分のサーバーから更新されます（[フリートと更新](/ja/docs/fleet/)を参照）。

## バックアップ

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## ライセンス

サーバーとインターフェースは **AGPL v3** ライセンス、エージェントは **Apache 2.0** ライセンスで配布されています。Libre プランには、上限も請求もありません。応答時間を保証するサポートは、ホスティングサービスの Entreprise プランに含まれます。
