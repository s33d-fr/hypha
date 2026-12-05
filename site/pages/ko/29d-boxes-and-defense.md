---
id: boxes-defense
path: /ko/docs/boxes-and-defense/
title: "인터넷 공유기와 호스트 방어: Freebox, Livebox, 열린 포트, 인증 실패, 웹 프로빙"
nav: 공유기와 방어
section: 통합
order: 29
updated: 2026-12-04
description: "HYPHA는 Freebox나 Livebox를 읽기 전용으로 읽고(회선, 처리량, 장치, 공유기가 인터넷에 열어 둔 모든 것) 호스트도 감시해요. 대기 중인 포트, 인증 실패 급증, 웹 프로빙, Suricata 경보를 다뤄요."
lead: 공유기가 인터넷에 열어 둔 것과 서버가 대기 중인 것을 파악하고, 달라지면 알림을 받고, 로그인 실패와 웹 프로빙이 급증하는 것도 확인할 수 있어요. 탐지만 하고 아무것도 차단하지 않아요.
---
## 한눈에 보기

| 대상 | 에이전트가 읽는 것 | HYPHA로 보내는 것 |
|---|---|---|
| 공유기 | 공유기의 로컬 인터페이스(HTTPS) | 회선, 처리량, 온도, 장치 수, 공유기가 열어 둔 것의 목록 |
| 대기 중인 포트 | 호스트의 소켓 | 네트워크 주소에서 대기 중인 포트와 그 프로세스 |
| 인증 | 이미 수집한 로그 | 실패 횟수, 임계값을 넘은 주소, 급증 직후 성공한 로그인의 계정 |
| 웹 프로빙 | 액세스 로그(그 자리에서 읽음) | 프로빙 횟수, 임계값을 넘은 주소, 샘플 요청 세 건 |

방어는 0.17.0부터 모든 에이전트에서 기본으로 켜져 있어요. 공유기는 설정에서 선언해요.

## 인터넷 공유기

HYPHA는 **Freebox**(Freebox OS: Delta, Ultra, Pop, Revolution, 그리고 로컬 인터페이스가 열려 있으면 Pro)와 **Livebox**(Livebox 7에서 확인)를 읽어요. Bouygues Telecom과 SFR 공유기는 아직 지원하지 않아요. 에이전트는 공유기와 같은 네트워크에 있는 머신에서 실행해요. 공유기 안에 설치하는 것이 아니에요.

읽기는 HTTPS로 해요. 공유기 인증서는 공인 기관이 서명한 것이 아니에요. 처음 접속할 때 에이전트는 그 인증서에 서명한 기관(또는 인증서 자체)의 키와 이름을 고정하고, 그 뒤로는 다른 인증서를 모두 거부해요. 공유기 인증서를 고정했다는 사실은 이벤트로 알려 줘요.

네트워크 밖으로 나가는 것은 회선 상태, 처리량, 온도, 연결된 장치와 활성 장치의 **수**, 그리고 공유기가 인터넷에 열어 둔 것의 목록이에요. 목록에는 열린 항목마다 포트, 대상 로컬 주소, 규칙 설명이 들어 있어요. 공유기의 공인 주소나 연결된 장치의 목록은 보내지 않아요. 장치의 이름, 주소, MAC 주소는 사용자 쪽에 남아요. 이미 본 장치를 알아보기 위해 에이전트는 각 MAC 주소의 솔트 처리한 해시를 호스트에 보관해요(상태 디렉터리의 `appareils-<box>.json` 파일, 장치를 180일 동안 보지 못하면 잊어요). MAC 주소의 해시는 익명이 아니며 호스트 밖으로 절대 나가지 않아요. 한 번도 본 적 없는 장치의 수만 보내요(`box.devices.new`).

**Freebox.** 읽기 토큰을 요청한 다음 공유기에서 승인해요(본체 디스플레이의 오른쪽 화살표, 또는 Freebox 화면).

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Freebox OS(Settings › Access management › Applications)에서는 “Modify Freebox settings” 권한을 꺼 두세요. 읽기만 하면 충분해요.

**Livebox.** 인터페이스의 `admin` 계정과, 비밀번호를 담은 모드 600 파일을 써요. 비밀번호가 거부되면 에이전트는 15분을 기다렸다가 다시 시도해요. Livebox는 여러 번 실패하면 인터페이스를 잠그기 때문이에요.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

에이전트가 인터넷에 열려 있다고 보는 것은 다음과 같아요. 활성 상태인 모든 포트 포워딩, 모든 UPnP 매핑, UPnP 자체(그러면 네트워크의 어떤 장치든 포트를 열 수 있어요), 노출 호스트(DMZ), 공유기 인터페이스에 대한 원격 접속, 인터넷에서 닿을 수 있는 공유기 서비스(Freebox: 원격 접속, FTP, VPN, BitTorrent), Livebox의 IPv6 핀홀, 꺼져 있는 IPv6 방화벽이에요.

| 메트릭 또는 점검 | 의미 |
|---|---|
| `box.can_connect` | 공유기를 읽었음(심각(critical): 공유기에 도달할 수 없음, 비밀번호나 토큰이 거부됨, 인증서가 바뀜) |
| `box.wan`, `box.wan.up` | 인터넷 회선 가동 |
| `box.wan.rate_in`, `box.wan.rate_out` | 초당 바이트로 나타낸 처리량(Freebox) |
| `box.temperature`, `box.fan.speed` | 공유기 센서(Freebox) |
| `box.devices.total`, `box.devices.active` | 장치 수(5분마다 읽음) |
| `box.devices.new` | 에이전트가 한 번도 본 적 없는 장치로, 처음 나타난 뒤 1시간 동안 세요. 첫 번째 읽기에서는 아무것도 세지 않고 목록만 기록하며, 공유기가 잊었다가 다시 알게 된 장치는 세지 않아요(에이전트 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | 공유기가 열어 둔 것과, 허용한 기준 밖에 있는 것 |

## 호스트 방어

탐지만 해요. 에이전트는 아무것도 차단하지 않고 방화벽도 바꾸지 않아요.

**대기 중인 포트.** 호스트의 네트워크 주소에서 대기 중인 TCP 포트와 열려 있는 UDP 포트를 프로세스와 함께 가져와요. 루프백(127.0.0.1, ::1)은 세지 않아요. 임시 포트 범위의 UDP 포트는 클라이언트(DNS 확인, NTP)이므로 무시해요. 임시 포트 범위의 TCP 포트(RPC, NFS, Windows 서비스)는 시작할 때마다 바뀌므로 프로세스 이름으로 추적해요. “네트워크에서 대기 중”이라고 해서 “인터넷에서 닿을 수 있다”는 뜻은 아니에요. 호스트 방화벽이나 공유기가 막고 있을 수 있어요. DHCP(68)와 DHCPv6(546) 클라이언트 포트도 무시해요. 임시 포트 범위는 시스템의 범위를 따라요. Linux에서는 `ip_local_port_range`, Windows에서는 TCP와 UDP 설정이며, 49152보다 훨씬 낮은 값에서 시작할 수도 있어요. 그런 호스트에서는 이미 대기 중인 프로세스의 새 포트는 세지 않고, 새로 대기하기 시작한 프로세스만 세요. Windows에서는 NFS 클라이언트가 System으로 여는 예약된 UDP 포트 2개(512부터 1023까지)가 시작할 때마다 바뀌므로 System의 가변 포트로 추적해요. 0.17.0부터 0.17.2까지의 에이전트가 정한 기준은 에이전트 0.17.3의 첫 번째 읽기에서 아무것도 알리지 않고 이 규칙으로 넘어가요.

**인증 실패.** 에이전트가 이미 수집하는 로그에서 읽어요. 대상은 SSH, Postfix의 인증된 SMTP, Dovecot의 IMAP과 POP, 그리고 Windows에서는 Security 채널의 로그온(4625는 실패, 4624는 성공)이에요. 에이전트는 이 두 이벤트를 기본으로 호스트에서 읽고, 이 줄들은 한 줄도 보내지 않아요. HYPHA에서도 보고 싶다면 채널을 직접 나열하세요(아래 예시). Exchange가 출발지 주소 없이 기록하는 실패(인증된 SMTP, IMAP, POP)는 전체 임계값에 더해져요. 윈도우 안에서 주소 하나가 임계값을 넘거나, 전체 합이 전체 임계값을 넘으면(분산 공격) 경고예요. 방금 실패한 주소에서 로그인이 성공하면 심각(critical)이에요. macOS에서는 에이전트가 인증 실패를 세지 않아요. 통합 로그를 읽지 않기 때문이에요.

**웹 프로빙.** 에이전트는 nginx와 Apache 액세스 로그를 그 자리에서 읽어요(common, combined, vhost_combined 형식). 한 줄도 보내지 않아요. 요청이 프로빙으로 세어지는 경우는, OWASP Core Rule Set의 공개 목록에 있는 민감한 파일(`.env`, `.git`, 설정 백업)이나 시스템 파일(`etc/passwd`)을 노리거나, 디렉터리 트리를 거슬러 올라갈 때(`../`, 인코딩 여부와 관계없이)예요. 시작할 때는 각 로그의 끝에서부터 읽기 시작해요. `max_read_mb`는 한 번의 순회에서 읽는 양의 상한이에요.

**Suricata.** 호스트에서 Suricata가 실행 중이면, 심각도가 높은 경보마다 HYPHA 이벤트가 하나씩 생겨요. 시그니처, 흐름을 연 호스트, 대상별로 묶이고 한 시간에 최대 한 번이에요. 기록되는 호스트는 흐름을 연 쪽이고, 경보가 울린 패킷의 발신자가 아니에요. 요청에 응답하는 서버가 출발지로 지목되는 일은 없어요.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## 열림 기준

첫 번째 읽기에서 에이전트는 기준을 정해요. 열려 있는 것은 모두 허용되고 이벤트로 전체 목록을 알려 주기 때문에, 이미 열려 있는 것이 눈에 띄지 않고 지나가는 일은 없어요. 그 뒤로는 기준 밖에서 열린 항목이 있으면 점검(`box.exposure` 또는 `defense.listeners`)이 경고가 돼요. 경보는 그 항목이 닫히거나, 에이전트의 호스트에서 허용하면 해제돼요.

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## 바로 쓸 수 있는 모니터와 대시보드

모니터 템플릿: “공유기 도달 불가 또는 읽기 거부”, “공유기 인터넷 회선 다운”, “공유기가 인터넷에 새로 열어 둔 것”, “공유기 과열”, “공유기의 새 장치”, “네트워크에서 새로 대기 중인 포트”, “인증 실패 급증”, “웹 프로빙 급증”. 바로 쓸 수 있는 대시보드: “인터넷 공유기”와 “호스트 방어”. [보안](/ko/docs/security/)도 참고하세요.

## 한계

실제 공유기에서 읽어 본 것은 Freebox Delta(Freebox OS 4.13)와 Livebox 7이에요. 아직 실제 공유기에서 검증하지 못한 것은 UPnP 매핑(검증에 쓴 공유기에서는 UPnP가 꺼져 있어요), Freebox Pop, Ultra, Pro, 그리고 공유기에서 버튼을 눌러야 하는 `freebox-autoriser` 명령(시뮬레이션한 공유기로 검증)이에요. 방어는 알려 주는 것이지, 공격이 하나도 통과하지 않는다고 보장하는 것은 아니에요.
