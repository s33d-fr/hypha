---
id: snmp
path: /ko/docs/snmp/
title: SNMP로 네트워크 장비 모니터링하기
nav: SNMP
section: 통합
order: 22
updated: 2026-11-19
description: "HYPHA 에이전트로 SNMP v1, v2c, v3를 통해 스위치, 라우터, NAS, 프린터, UPS를 모니터링해요. 장비에는 아무것도 설치하지 않아요."
lead: 에이전트가 네트워크 안의 장비에 질의해서 완전한 호스트로 게시해요. SNMP 비밀 값은 에이전트 밖으로 나가지 않아요.
---
## 장비 선언하기

장비에 닿는 에이전트의 설정에 써요. `conf.d/20-snmp.yaml` 파일(모드 600)이 좋아요.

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

장비별 그 밖의 설정: `port`(161), `timeout`(5초), `retries`, `context`, `interfaces_exclude`(패턴), `interface_down`.

권장 사항:

- `authPriv`를 쓰는 SNMPv3를 고르고, 에이전트 주소로만 제한한 읽기 전용 계정을 쓰세요.
- SNMP를 켜기 전에 장비의 `public` 커뮤니티를 끄세요.
- `sudo hypha-agent check-config`로 확인한 다음 에이전트를 다시 시작하세요.

## 프로파일

`profile: auto`는 `sysObjectID`를 읽고 프로파일을 골라요.

| 프로파일 | 추가되는 항목 |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: 인터페이스, CPU, 메모리, 스토리지 |
| `mikrotik` | RouterOS의 CPU, 온도, 팬, 전원 공급 장치 |
| `synology` | 디스크, 볼륨, RAID 상태 |
| ASUSTOR(자동 감지) | 온도, 팬, 디스크 상태와 온도, 볼륨 상태와 사용량. 점검 `snmp.disk.health`와 `snmp.volume.health` |
| `printer` | 프린터 상태와 소모품 잔량 |
| `ups` | UPS-MIB: 배터리 충전량, 사용 가능 시간, 출력 부하 |

## 메트릭과 점검

| 메트릭 | 단위 |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | 초당 바이트 |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | 인터페이스 속도 대비 퍼센트 |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | 초당 패킷 |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | 상태 |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | 퍼센트 |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | 도, RPM, 상태 |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | 퍼센트, 초 |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | 초, 밀리초 |

점검:

- `snmp.can_poll`: 장비가 응답하지 않으면 심각이 돼요.
- `snmp.interface.status`: 관리상 켜져 있는데 다운된 인터페이스에서 심각이 돼요. `interface_down: seen`(기본값)에서는 이미 켜진 적이 있는 인터페이스만 대상이에요. 비어 있는 스위치 포트는 OK로 남아요. `always`로 하면 켜져 있는 모든 인터페이스에 이 규칙을 적용해요.

## 트랩

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

받은 v1 또는 v2c 트랩은 각각 이벤트(`source:snmp type:snmp_trap`)가 돼요. 분당 최대 60개예요. “이벤트” 모니터로 이 이벤트에 경보를 걸 수 있어요.

## 화면에서

- **인프라**에서는 유형(서버 또는 네트워크 장비)으로 거를 수 있어요. 장비 페이지에는 장비의 ID와 인터페이스 표가 나와요. 이름, 별칭, 상태, 속도, 처리량, 오류를 작은 그래프와 함께 볼 수 있어요.
- **설정 › 장비**에는 감지된 장비, 그 장비에 질의하는 에이전트, 마지막 접속이 나열돼요.
- 네트워크 맵에서는 장비가 노드로 표시돼요.

카탈로그 템플릿(**네트워크** 계열): 네트워크 인터페이스 다운, 장비 접속 불가.
