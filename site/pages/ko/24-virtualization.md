---
id: virtualization
path: /ko/docs/virtualization/
title: "하이퍼바이저: vSphere, Proxmox VE, Hyper-V, KVM, VirtualBox"
nav: 가상화
section: 통합
order: 24
updated: 2026-11-19
description: "HYPHA로 ESXi와 vCenter, Proxmox VE, Hyper-V, libvirt를 쓰는 KVM, VirtualBox를 읽기 전용으로 모니터링해요. 호스트, VM, 데이터스토어, 백업, 스냅샷을 다뤄요."
lead: 하이퍼바이저와 그 VM의 상태를 읽기 전용으로 확인해요. VM 안에 설치한 에이전트와 함께 쓸 수 있어요.
---
## VMware vSphere(ESXi와 vCenter)

ESXi 호스트에는 에이전트를 설치하지 않아요. 플릿의 에이전트가 **ReadOnly** 역할이 있는 계정으로 vSphere API에 질의해요.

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

HYPHA가 수집하는 항목:

- ESXi 호스트: 상태, 알람, 유지보수 모드, CPU, 메모리, 실행 중인 VM, 가동 시간(`vsphere.host.*`).
- 데이터스토어: 접근 가능 여부와 사용량(`vsphere.datastore.*`).
- VM: 전원, 상태, 게스트 하트비트, CPU, 메모리, 가장 오래된 스냅샷의 경과 시간(`vsphere.vm.*`).
- vSphere 이벤트.

ESXi 호스트와 VM은 **인프라**의 리소스가 돼요. HYPHA 에이전트도 실행 중인 VM은 시리얼 번호(“VMware-…”)로 호스트와 맞춰져서 한 줄이 되고, 그 페이지에 vSphere가 말하는 상태도 함께 표시돼요.

## Proxmox VE

클러스터를 읽는 방법은 두 가지예요.

- **Proxmox 노드에서**: 에이전트가 계정 없이 root로 `pvesh`를 쓰고, 별도의 제한된 systemd 유닛에서 실행해요. 클러스터는 처음으로 온라인이 된 노드만 읽어요. 다른 에이전트는 조용히 있어서 중복이 생기지 않아요.
- **원격으로**: **PVEAuditor** 역할이 있는 토큰으로 API를 써요.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

점검: 클러스터 쿼럼, 노드 오프라인, 스토리지 사용 불가, 요청한 상태에서 벗어난 HA 게스트, 각 노드의 마지막 백업(vzdump) 실패(다음 백업이 성공하면 바로 해소돼요). 노드, 스토리지, 게스트(VM과 컨테이너)의 메트릭. 실패한 작업은 이벤트가 돼요.

## Hyper-V

Windows에서는 Hyper-V 서비스가 있으면 에이전트가 `Get-VM`을 읽어요. 설정은 필요 없어요.

- VM별 `hyperv.vm` 점검: 심각한 상태(스토리지에 닿을 수 없음), 일시 중지, 자동 시작이 “always”인데 중지됨, 게스트 하트비트 끊김.
- `hyperv.vm.replication` 점검: 복제 상태.
- 메트릭: CPU, 할당된 메모리와 요구된 메모리, vCPU, 가동 시간, 체크포인트 수와 가장 오래된 체크포인트의 경과 시간(잊힌 AVHDX 파일은 끝없이 커져요).

## KVM과 libvirt

호스트에서 `virsh`를 읽기 전용으로 써요(기본값은 `qemu:///system`이고 `uri`로 지정해요).

- 도메인: 상태와 이유, CPU, vCPU, 메모리, 디스크, 네트워크(`libvirt.domain.*`).
- 점검: 충돌한 도메인, I/O 오류로 일시 중지됨(풀이 가득 찬 전형적인 경우), autostart가 켜져 있는데 중지됨, 스토리지 풀 비활성 또는 접근 불가.
- 풀: 사용량과 남은 공간(`libvirt.pool.*`).

## VirtualBox

호스트의 에이전트는 선언된 VM과 실행 중인 VM을 수집하고, 중지된 자동 시작 VM을 보고해요(`virtualbox.vm.running`). 설정 `user`는 계정 하나만 따라가요.

`vm_metrics: true`(Linux)로 하면 실행 중인 각 VM을 안에 아무것도 설치하지 않고 바깥에서 측정해요. CPU(VM 프로세스의 CPU 시간을 vCPU 수에 대한 비율로 나타내요), 네트워크 수신과 송신, 디스크 읽기와 쓰기의 바이트와 작업 수(VirtualBox 공개 카운터, 읽기 전용), 상태(`virtualbox.vm.*`, 태그 `vm`)예요. VBoxManage는 VM을 소유한 계정으로, 일시적인 systemd 유닛에서 실행돼요.

호스팅 사업자용: `resources: ["s33d-vm-*"]`로 하면 이름이 일치하는 VM이 독립된 리소스로 게시돼요(`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`. `vm.state` 점검: 일시 중지, 멈춤, 갑작스러운 중지, 게스트에서 종료). 그러면 각 VM은 그것을 임대한 고객의 HYPHA 공간에 고객이 붙인 이름으로 나타나고, 하이퍼바이저에 대한 정보는 담기지 않아요. S33D Hosting은 이렇게 고객에게 VPS를 보여 줘요.

## 모니터 템플릿

카탈로그의 **가상화** 계열: vSphere 커넥터 실패, ESXi 호스트 결함, 데이터스토어 접근 불가 또는 가득 참 임박, vSphere VM 결함, 오래된 스냅샷. Proxmox 접속 불가, 쿼럼 상실, 노드 오프라인, 스토리지 사용 불가 또는 가득 참 임박, 상태에서 벗어난 HA 게스트, 백업 실패. Hyper-V VM 결함, 오래된 체크포인트, 복제 성능 저하. KVM VM 결함, 풀 비활성 또는 가득 참 임박.
