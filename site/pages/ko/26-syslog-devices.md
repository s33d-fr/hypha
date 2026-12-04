---
id: syslog-devices
path: /ko/docs/syslog-devices/
title: "네트워크 및 보안 장비(syslog)"
nav: 장비(syslog)
section: 통합
order: 26
updated: 2026-11-20
description: "방화벽이나 라우터(Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti)의 syslog를 HYPHA 에이전트로 보내고, 거부, 위협, 관리자 로그인, VPN 이벤트를 확인해요."
lead: 장비가 네트워크 안의 에이전트로 로그를 보내면, 서버가 제조사별 모델로 로그를 나누고 모든 장비에 공통인 속성을 뽑아내요.
---
## 동작 방식

1. 장비가 같은 네트워크의 HYPHA 에이전트로 syslog(UDP 또는 TCP)를 보내요.
2. 에이전트가 이를 받아 syslog 헤더를 디코딩하고, `parsers` 규칙에 따라 어떤 파싱 모델을 적용할지 기록해요(속성 `syslog.parser`).
3. 서버가 그 모델로 메시지를 나눠요. 방화벽 조치, 주소와 포트, 프로토콜, 규칙, 사용자, 인터페이스, 장비 자체의 심각도, 이벤트 유형이에요.

> **장비가 아니라 샘플로 테스트했어요.** 각 모델은 제조사의 공개 문서에 있는 줄(제조사가 공개하지 않으면 공개된 연동 가이드나 문서화된 형식의 줄)을 테스트용 에이전트에 UDP와 TCP로 보내 확인했어요. 실제 장비는 하나도 연결하지 않았어요. 모델이 알아보지 못하는 줄은 메시지에 전체 텍스트가 남고 속성은 추가되지 않아요.

## 에이전트에서 수신 켜기

Syslog 수신은 기본으로 꺼져 있어요. 로그를 받을 에이전트에 `conf.d/40-syslog.yaml` 파일을 추가하세요.

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- 1024보다 큰 포트(여기서는 5514)는 에이전트에 추가 권한이 필요 없어요. 80번 포트는 거부돼요.
- 에이전트는 방화벽을 건드리지 않아요. 호스트에서 보내는 장비에 대해서만 포트를 여세요.
- `match`에는 주소, CIDR 네트워크, 또는 syslog 헤더의 호스트 이름에 대한 패턴(`*`, `?`)을 써요(호스트 이름이 없으면 주소). 처음으로 일치하는 규칙이 적용돼요.
- `rate_limit`(기본값 초당 2,000줄)과 `max_connections`(64)가 수신을 제한해요. 버려진 줄은 `syslog.dropped`에 집계돼요.
- `sudo hypha-agent check-config`로 확인한 다음 에이전트를 다시 시작하세요.

## 모델

| 장비 | `parser` | 받는 형식 | 테스트에 쓴 샘플 |
|---|---|---|---|
| Fortinet FortiGate(FortiOS) | `fortinet` | key=value(`date=… logid=…`) | 제조사: 로그 유형별 샘플 모음(FortiOS 7.0)과 Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value(`id=firewall …`) | 제조사(경보), FortiSIEM(필터) |
| pfSense | `pfsense` | `filterlog` CSV | 제조사(방화벽 로그 보기 설명), Netgate 문법 |
| OPNsense | `opnsense` | `filterlog` CSV(같은 형식) | Netgate 문법을 바탕으로 함 |
| Palo Alto Networks(PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | PAN-OS 10.2의 필드 순서를 바탕으로 함 |
| Cisco ASA와 FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | 제조사(Cisco Security Center), 메시지 가이드 템플릿 |
| SonicWall(SonicOS) | `sonicwall` | key=value(`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA 문서 |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` 다음에 `Allow` 또는 `Deny …` | 제조사(Fireware 12.12 로그 카탈로그), Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | Log Exporter 가이드의 형식을 바탕으로 함 |
| MikroTik RouterOS | `mikrotik` | `topics message`(`firewall,info input: …`) | 제조사(RouterOS 로그 페이지) |
| Ubiquiti UniFi와 EdgeOS | `ubiquiti` | 커널 로그(`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog(제조사 사이트는 자동 읽기를 거부해요) |

`kv` 모델(1차)은 `key=value` 쌍을 쓰는 다른 모든 장비에도 계속 쓸 수 있어요. 각 키는 정규화 없이 그대로 속성이 돼요.

## 만들어지는 속성

장비가 값을 제공하면 어느 모델이든 같은 속성이 만들어져요.

| 속성 | 값 |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | 제조사의 이벤트 이름(서브타입, 메시지 번호, `admin_login` 등) |
| `evt.outcome` | `success`, `failure`(로그인, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | 규칙, 정책, 접근 목록의 이름 또는 번호 |
| `network.source.ip`, `network.source.port` | 플로의 출발지 |
| `network.destination.ip`, `network.destination.port` | 플로의 목적지 |
| `network.protocol`, `network.interface.in`, `network.interface.out` | 프로토콜과 인터페이스 |
| `usr.name` | 사용자 또는 관리자 |
| `threat.name`, `threat.type` | 시그니처, 바이러스, 위협 유형 |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | 터널, 원격 피어, `up` 또는 `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | 장비와 장비가 보고하는 심각도 |

제조사의 원본 필드는 그 제조사의 접두사 아래에 남아요(`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip`는 계속 보낸 장비의 주소예요.

줄의 상태는 올라갈 수는 있어도 내려가지는 않아요. 위협은 `warning`(장비가 높음 또는 심각으로 평가하면 `error`), 관리자 로그인 실패, VPN 실패, 터널 다운은 `warning`이 돼요.

검색 예: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## 장비에서 전송 설정하기

`192.0.2.50`은 에이전트의 주소로, `5514`는 에이전트의 포트로 바꾸세요. 메뉴는 버전에 따라 달라지니 사용하는 버전의 문서를 확인하세요.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp`(TCP는 `reliable`), `set format default`. 그다음 원하는 정책에서 로깅을 켜요.
- **Stormshield**: *로그 - Syslog - IPFIX* 모듈의 *Syslog* 탭에서 에이전트로 보내는 프로파일(UDP 또는 TCP, 포트, RFC 5424 형식)을 만들고, 로그 계열(필터링, 경보, VPN, 관리)을 체크해요.
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, 서버 `192.0.2.50:5514`, 내용은 *Firewall Events*와 *System Events*. pfSense는 UDP로만 보내요.
- **OPNsense**: *System > Settings > Logging*의 원격 대상 탭에서 UDP 또는 TCP 전송, 애플리케이션 `filter`(filterlog)와 `audit`, 포트를 지정해요.
- **Palo Alto**: *Device > Server Profiles > Syslog*(서버, UDP 또는 TCP, 포트, BSD 또는 IETF 형식)에서 설정한 다음, 규칙(트래픽, 위협)에 *Log Forwarding* 프로파일을 지정하고 *Device > Log Settings*(시스템, 구성, GlobalProtect)도 설정해요. 모델이 기대하는 것은 기본 CSV 형식이에요.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514`(또는 `tcp/5514`. TCP를 쓰면 `logging permit-hostdown`을 추가하세요. 그렇지 않으면 syslog 서버가 응답하지 않을 때 ASA가 트래픽을 막아요).
- **SonicWall**: *Device > Log > Syslog*에서 서버(주소, 포트)를 추가하고 *Default* 형식으로 해요.
- **WatchGuard**: *System > Logging*의 *Syslog Server* 탭에서 주소, 포트, *Syslog* 형식을 지정해요.
- **Check Point**: 로그 서버에서 `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`를 실행하고, 이어서 `cp_log_export restart name hypha`를 실행해요.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, 이어서 `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS는 로깅 규칙이 무엇을 했는지 알려 주지 않아요. drop 규칙에 `log=yes log-prefix="drop"`을 지정하면 `fw.action`이 `deny`가 돼요.
- **Ubiquiti**: UniFi Network 9 이상에서는 *Settings > Control Plane > Integrations > Activity Logging*의 SIEM 서버(CEF)를 설정하고, 원하는 방화벽 규칙에서 로깅을 켜요. EdgeOS에서는 `set system syslog host 192.0.2.50:5514 facility all level info`를 실행하고 규칙에서 `log enable`을 설정해요.

## 기성 모니터와 대시보드

[모니터 카탈로그](/ko/docs/monitors/)의 *네트워크 및 보안 장비* 계열이에요. 모두 보낸 장비별로 묶이고, 필요하면 모델 하나로 좁힐 수 있어요(변수 `parser`).

- **방화벽 거부 급증**(`fw.action:deny`, 5분).
- **장비가 탐지한 위협**(`evt.category:threat`).
- **장비의 관리자 로그인 실패**(10분).
- **VPN 터널 다운**(`vpn.status:down`)과 **VPN 반복 실패**(15분).

수신 자체에도 전용 모니터가 있어요. *Syslog 수신 실패*, *조용해진 syslog 장비*, *버려진 syslog 줄*.

대시보드 카탈로그에는 모델마다 대시보드가 하나씩 있어요(*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)* 등). 장비별 수신 줄 수, 버려진 줄, 그리고 거부된 트래픽, 위협, 관리, VPN, 오류를 에이전트와 장비로 걸러 볼 수 있어요.

## 테스트한 내용

테스트 머신에서 에이전트가 권한이 필요 없는 포트로 UDP, 이어서 TCP로 11개 모델의 모든 샘플 줄을 받았어요. 모델마다 각자의 주소에서 보냈어요. 파싱된 속성은 HYPHA에서 다시 읽어 확인했어요. 샘플 줄과 그 출처는 `server/tests/test_equipements.py`에 있어요. 테스트하지 않은 것은 실제 장비의 동작(버전별 형식, 빠진 필드, 양)과, 제조사가 샘플로 공개하지 않은 관리자와 VPN 메시지(Stormshield, SonicWall, Check Point, UniFi)예요. 사용하는 장비의 로그가 인식되지 않으면 그 줄에는 전체 텍스트가 남아요. 익명 처리한 샘플을 보내 주세요.
