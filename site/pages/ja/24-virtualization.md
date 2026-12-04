---
id: virtualization
path: /ja/docs/virtualization/
title: "ハイパーバイザー：vSphere、Proxmox VE、Hyper-V、KVM、VirtualBox"
nav: 仮想化
section: インテグレーション
order: 24
updated: 2026-11-19
description: "HYPHA で ESXi と vCenter、Proxmox VE、Hyper-V、libvirt を使う KVM、VirtualBox を読み取り専用で監視します。ホスト、VM、データストア、バックアップ、スナップショットが対象です。"
lead: ハイパーバイザーとその VM の状態を読み取り専用で確認できます。VM の内部にインストールしたエージェントと併用できます。
---
## VMware vSphere（ESXi と vCenter）

ESXi ホストにエージェントは入れません。フリートのエージェントが、**ReadOnly** ロールを持つアカウントで vSphere の API に問い合わせます。

```yaml
integrations:
  vsphere:
    interval: 60s
    targets:
      - name: vcenter
        url: https://vcenter.example/sdk
        username: hypha@vsphere.local
        password: "…"
        thumbprint: "AA:BB:…"     # SHA-1 fingerprint of a self-signed certificate
        # insecure: true          # avoid: accepts any certificate
        tags: {site: paris}
```

HYPHA が収集するもの：

- ESXi ホスト：状態、アラーム、メンテナンスモード、CPU、メモリ、実行中の VM、稼働時間（`vsphere.host.*`）。
- データストア：アクセス可否と使用量（`vsphere.datastore.*`）。
- VM：電源、状態、ゲストのハートビート、CPU、メモリ、最も古いスナップショットの経過時間（`vsphere.vm.*`）。
- vSphere のイベント。

ESXi ホストと VM は、**インフラストラクチャ**のリソースになります。HYPHA エージェントも動いている VM は、シリアル番号（「VMware-…」）でホストと突き合わされ、1 行にまとまります。そのページには、vSphere から見た状態も表示されます。

## Proxmox VE

クラスターの読み取りには、2 つの方法があります。

- **Proxmox ノード上で**：エージェントは、アカウントなしで root として `pvesh` を使い、独立した、制限付きの systemd ユニットで実行します。クラスターを読むのは、最初にオンラインになったノードだけです。ほかのエージェントは何もせず、重複は起きません。
- **リモートで**：**PVEAuditor** ロールを持つトークンで API を使います。

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

チェック：クラスターのクォーラム、ノードのオフライン、ストレージの利用不可、要求された状態から外れた HA ゲスト、各ノードの直近のバックアップ（vzdump）の失敗（次のバックアップが成功するとすぐに解消します）。ノード、ストレージ、ゲスト（VM とコンテナ）のメトリクス。失敗したタスクはイベントになります。

## Hyper-V

Windows では、Hyper-V サービスがある場合、エージェントが `Get-VM` を読み取ります。設定は不要です。

- VM ごとの `hyperv.vm` チェック：重大な状態（ストレージに到達不能）、一時停止、自動起動が「always」なのに停止、ゲストのハートビート喪失。
- `hyperv.vm.replication` チェック：レプリケーションの健全性。
- メトリクス：CPU、割り当て済みと要求されたメモリ、vCPU、稼働時間、チェックポイントの数と最も古いチェックポイントの経過時間（放置された AVHDX ファイルは際限なく大きくなります）。

## KVM と libvirt

ホストでは、`virsh` を読み取り専用で使います（既定は `qemu:///system`。`uri` で指定します）。

- ドメイン：状態と理由、CPU、vCPU、メモリ、ディスク、ネットワーク（`libvirt.domain.*`）。
- チェック：クラッシュしたドメイン、I/O エラーでの一時停止（プールが満杯になる典型的なケース）、autostart が有効なのに停止、ストレージプールの非アクティブまたはアクセス不能。
- プール：使用量と空き容量（`libvirt.pool.*`）。

## VirtualBox

ホストのエージェントは、宣言済みの VM と実行中の VM を収集し、停止している自動起動の VM を報告します（`virtualbox.vm.running`）。設定 `user` は、1 つのアカウントだけを追跡します。

`vm_metrics: true`（Linux）にすると、実行中の各 VM を、内部に何もインストールせず外側から測定します。CPU（VM プロセスの CPU 時間を vCPU に対する割合で表します）、ネットワークの受信と送信、ディスクの読み書きのバイト数と操作数（VirtualBox の公開カウンター、読み取り専用）、状態（`virtualbox.vm.*`、タグ `vm`）です。VBoxManage は、VM を所有するアカウントのもとで、一時的な systemd ユニットとして実行されます。

ホスティング事業者向け：`resources: ["s33d-vm-*"]` を指定すると、名前が一致する VM が独立したリソースとして公開されます（`vm.cpu.usage`、`vm.net.rx`、`vm.net.tx`、`vm.disk.read`、`vm.disk.write`、`vm.disk.read_ops`、`vm.disk.write_ops`。`vm.state` チェック：一時停止、スタック、突然の停止、ゲストからのシャットダウン）。各 VM は、借りている顧客の HYPHA の領域に、顧客が付けた名前で表示され、ハイパーバイザーに関する情報は含まれません。S33D Hosting は、この方法で顧客に VPS を見せています。

## モニターテンプレート

カタログの**仮想化**ファミリー：vSphere コネクターの失敗、ESXi ホストの障害、データストアのアクセス不能またはほぼ満杯、vSphere VM の障害、古いスナップショット。Proxmox への到達不能、クォーラム喪失、ノードのオフライン、ストレージの利用不可またはほぼ満杯、状態から外れた HA ゲスト、バックアップの失敗。Hyper-V VM の障害、古いチェックポイント、レプリケーションの劣化。KVM VM の障害、プールの非アクティブまたはほぼ満杯。
