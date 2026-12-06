---
id: agent-macos
path: /ko/docs/agent-macos/
title: macOS에 에이전트 설치하기
nav: macOS
section: 에이전트 설치
order: 11
updated: 2026-12-04
description: hypha-agent를 macOS에 명령 하나로 launchd 데몬으로 설치해요. 수집하는 항목과 확인, 업데이트, 제거 방법도 다뤄요.
lead: 같은 에이전트를 launchd 데몬으로, Apple 실리콘 Mac과 Intel Mac에서 실행해요.
---
## 요구 사항

- Apple 실리콘(arm64) 또는 Intel(amd64) Mac. Rosetta에서 실행해도 스크립트는 arm64 바이너리를 골라요.
- 관리자 계정(`sudo`).
- `hypha.s33d.fr`로 나가는 HTTPS 접속이 가능할 것. 에이전트는 네트워크 포트를 열지 않아요.
- 수집 키: **설정 › API 키**, 또는 **에이전트 설치** 페이지의 **키를 만들어 넣기** 버튼으로 만들 수 있어요.

## 명령 하나로 설치하기

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

스크립트는 바이너리를 내려받아 SHA-256 합계를 확인하고, `/etc/hypha/hypha.yaml`(모드 600)을 쓴 다음, `fr.s33d.hypha-agent` 데몬을 `/Library/LaunchDaemons`에 설치하고 시작해요. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF`, `HYPHA_TLS_PIN`은 [Linux](/ko/docs/agent-linux/)에서와 똑같이 동작해요.

| 경로 | 내용 |
|---|---|
| `/usr/local/bin/hypha-agent` | 바이너리 |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | 설정 |
| `/var/lib/hypha` | 상태와 전송 버퍼 |
| `/var/log/hypha-agent.log` | 에이전트 로그. 10 MB가 되면 에이전트가 직접 로테이션해요 |

`curl`로 내려받은 바이너리에는 격리(quarantine) 속성이 붙지 않아서 Gatekeeper가 막지 않아요.

## 확인하기

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## macOS에서 수집하는 항목

- 15초마다 시스템 메트릭: CPU, 메모리, 스왑, 볼륨, I/O, 네트워크, 부하, 프로세스, 열린 디스크립터. 디스크 사용량은 `/System/Volumes/Data`에서 읽어요. macOS가 자체용으로 마운트하는 볼륨(봉인된 시스템, VM, Preboot…)은 제외돼요.
- 1분마다 프로세스와 네트워크 연결의 스냅샷.
- 시작할 때와 그 뒤 6시간마다 인벤토리: 모델, 일련번호, 펌웨어, 칩, 메모리, NVMe와 SATA 디스크(`system_profiler`), macOS 버전, Homebrew formula와 cask, `/Applications`의 애플리케이션.
- 대기 중인 업데이트: macOS가 자체 확인 뒤에 보관하는 목록이에요. 에이전트는 Apple에 절대 조회하지 않아요.
- launchd 데몬: `/Library/LaunchDaemons`에 있는 서드파티 데몬 중 계속 실행돼야 하는(`KeepAlive`) 데몬이 두 번 연속 읽기에서 멈춰 있으면 `launchd.job` 점검이 심각(critical)이 돼요. `checks.launchd_jobs`에는 읽을 때마다 상태를 보고할 데몬을 추가해요. Apple의 데몬은 감시하지 않아요.
- 네트워크에서 대기 중인 포트(`defense.listeners` 점검)와 탐지된 소프트웨어. Linux와 같아요.

macOS에서 에이전트가 보지 못하는 것: 통합 로그(시스템 로그를 수집하지 않고, 인증 실패도 세지 않아요), 디스크 대기(`iowait`), 그리고 업데이트 뒤 재시작이 필요한지 여부예요. macOS가 이 정보를 공개하지 않아요. launchd에는 원격 작업(서비스 재시작)이 없어요.

## 업데이트

- 스크립트: 설치 명령을 다시 실행해요. 새 버전일 때만 데몬이 다시 시작돼요.
- 자동: `auto_update: true`로 두면 에이전트가 **설정 › 에이전트**에서 지정한 목표 버전을 따르고, 바이너리 서명을 확인한 뒤 교체하고 종료해요. 새 바이너리는 launchd가 시작해요. [플릿과 업데이트](/ko/docs/fleet/)를 참고하세요.

## 제거하기

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

데몬과 바이너리는 제거되고, 설정, 상태, 로그는 남아요. 전부 지우려면 `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`를 실행하세요.
