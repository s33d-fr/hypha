---
id: agent-windows
path: /ja/docs/agent-windows/
title: Windows にエージェントをインストールする
nav: Windows
section: エージェントのインストール
order: 11
updated: 2026-11-19
description: "hypha-agent を Windows と Windows Server に PowerShell の 1 つのコマンドでインストールし、サービス、イベントログ、更新、アンインストールを扱う方法です。"
lead: 「Hypha Agent」という Windows サービスで、パフォーマンスカウンター、イベントログ、サービスを読み取ります。
---
## 動作要件

- Windows Server 2016 以降、または Windows 10 と 11 の 64 ビット版（amd64）。
- **管理者として**実行した PowerShell。
- `hypha.s33d.fr` への外向きの HTTPS 通信ができること。エージェントはポートを開きません。
- 取り込みキー（**設定 › API キー**）。

## 1 つのコマンドでインストールする

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

行の先頭で TLS 1.2 を有効にしています。Windows Server 2016 と 2019 の PowerShell 5.1 は、既定では TLS 1.2 を使えないためです。**設定 › エージェントのインストール**のページには、このコマンドが貼り付けられる形で表示されます。

スクリプトは `hypha-agent.exe` を `C:\Program Files\Hypha` にダウンロードして SHA-256 を検証し、`C:\ProgramData\Hypha\hypha.yaml` を書き込み、**Hypha Agent** サービス（短い名前は `HyphaAgent`）をインストールして起動します。自動起動、LocalSystem アカウントで動作し、失敗時は再起動されます。

変数 `HYPHA_URL`、`HYPHA_TAGS`、`HYPHA_HOSTNAME`、`HYPHA_LANG`、`HYPHA_FORCE_CONF`、`HYPHA_TLS_PIN`（`curl.exe` 経由で、Windows Server 2019 以降）は、[Linux](/ja/docs/agent-linux/#install-in-one-command) と同じように使えます。

## 動作を確認する

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## 既定で収集するもの

- CPU、メモリ（コミット済みメモリを含む）、ページファイル、ディスク、I/O、ネットワーク、プロセス。
- **System** と **Application** のイベントログ（対象の一覧と絞り込みは `logs.windows_eventlog` で設定します。[Windows](/ja/docs/windows/) をご覧ください）。
- 任意のパフォーマンスカウンターと WMI クエリ、Active Directory のドメインコントローラーと DNS サーバー：[Windows](/ja/docs/windows/) をご覧ください。
- サービス：Windows Server では、停止した自動起動のサービスを報告します。自動で停止することが分かっている更新用のサービスは除外されています。自分のサービスは `checks.windows_services_exclude` に追加してください。
- 保留中の Windows 更新プログラム、時刻（`w32tm`）、コンピューターストアの証明書。
- IIS、SQL Server、Exchange、Hyper-V（存在する場合）。[インテグレーション](/ja/docs/integrations/)と[仮想化](/ja/docs/virtualization/)をご覧ください。

デスクトップ版の Windows では、停止したサービスは既定では報告されません。監視するには `checks.windows_auto_services: always` を設定します。

## ウイルス対策ソフト

ウイルス対策製品の中には、知らない実行ファイルの初回起動を保留したり拒否したりするものがあります。インストールが「アクセスが拒否されました」で失敗する場合は、`C:\Program Files\Hypha\hypha-agent.exe` を許可してください。

自動更新のとき、エージェントは `C:\ProgramData\Hypha\update\` にダウンロードしたバイナリを一度実行し、応答を最大 3 分待ちます。拒否された場合、保留が長引いた場合、隔離された場合は、エージェントは古いバイナリを使い続け、エージェントのページに**ウイルス対策ソフトによるブロック**と表示されます。ウイルス対策ソフトでそのフォルダーを許可するか、新しいバイナリを管理者として一度実行してから、**HyphaAgent** サービスを再起動してください。すぐに再試行が始まります。そうしない場合、エージェントは 1 時間後に再試行し、最大 3 回までです。詳細：[ウイルス対策ソフトと自動更新](/ja/docs/fleet/#antivirus-and-automatic-updates)。

## 更新

インストールのコマンドをもう一度実行するか、`auto_update: true` でフリートに自動更新させます。[フリートと更新](/ja/docs/fleet/)をご覧ください。

## アンインストール

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

サービスとバイナリは削除されます。`C:\ProgramData\Hypha`（設定と状態）はそのまま残ります。
