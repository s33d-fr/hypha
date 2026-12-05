---
id: getting-started
path: /ko/docs/getting-started/
title: HYPHA 시작하기
nav: 시작하기
section: 시작하기
order: 2
updated: 2026-11-19
description: HYPHA 계정을 만들고, 첫 에이전트를 설치하고, 첫 경보를 받는 과정을 10분 안에 안내해요.
lead: 계정 하나와 에이전트 하나면 첫 데이터가 1분 안에 도착해요. 10분 정도 잡아 두세요.
---
## 1. 계정 만들기

1. [hypha.s33d.fr](https://hypha.s33d.fr)을 열고 **로그인**을 선택해요.
2. S33D 계정으로 로그인해요. 계정이 없으면 이메일 주소나 Google, Microsoft, Apple, Facebook, GitHub 계정으로 만들 수 있어요.
3. 처음 로그인하면 HYPHA가 Découverte 요금제의 **작업 공간**을 만들어요. 무료이고 신용카드는 필요 없어요.

새 작업 공간에는 다음이 함께 들어 있어요.

- 계정 이메일 주소로 보내는 이메일 알림 채널.
- 그 채널에 연결된 모니터 여섯 개: 호스트 보고 없음, 디스크 거의 가득 참, 메모리 포화, systemd 유닛 실패, Windows 서비스 중지, 인증서 만료 임박(이름은 아직 프랑스어예요. 마음대로 바꿔도 돼요).

아무것도 설정하지 않아도 흔한 장애를 알림으로 받을 수 있어요.

> 데이터를 사내에 두어야 하나요? 같은 소프트웨어를 내 서버에 설치할 수 있어요. [자체 호스팅](/ko/docs/self-hosting/)을 참고하세요.

## 2. 에이전트 설치하기

**설정 › 에이전트 설치**를 열어요. 이 페이지에서 사용 중인 시스템에 맞는 명령을 알려 주고, 수집 키도 만들어 줘요(**키를 만들어 넣기** 버튼).

Linux에서는 다음과 같이 해요.

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Windows에서는 관리자 권한으로 실행한 PowerShell에서 다음을 실행해요.

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

시스템별 자세한 내용: [Linux](/ko/docs/agent-linux/), [Windows](/ko/docs/agent-windows/), [macOS](/ko/docs/agent-macos/), [Docker](/ko/docs/agent-docker/), [Kubernetes](/ko/docs/kubernetes/).

## 3. 데이터 확인하기

1분쯤 지나면 호스트가 **인프라**에 나타나요. 개요에서는 메트릭을 볼 수 있고, 호스트 페이지에서는 프로세스, 로그, 점검, 인벤토리를 볼 수 있어요.

에이전트가 아직 연결되지 않았다면 개요에 안내 단계 세 개가 표시돼요.

## 4. 경보 받기

기본 모니터 여섯 개가 이미 호스트를 지켜보고 있어요. 더 나아가려면 다음을 활용하세요.

- **모니터 › 새 모니터 › 템플릿에서**에는 90개가 넘는 템플릿이 있어요. CPU, 메모리, 48시간 안에 가득 차는 디스크, 인증서, 데이터베이스, 클라우드, Kubernetes 등이에요.
- **설정 › 알림 채널**에서 Slack, Teams, Telegram, Discord, PagerDuty, 웹훅 같은 채널을 추가할 수 있어요.
- 각 채널의 **테스트 보내기** 버튼으로 알림이 목적지에 도착하는지 확인할 수 있어요.

## 5. 팀 초대하기

**설정 › 멤버**에서 이메일 주소와 역할을 지정해 사람을 초대해요. 역할은 뷰어, 멤버, 관리자, 소유자 중에서 고를 수 있어요. 초대는 상대가 처음 로그인하는 순간부터 유효해요. [계정과 역할](/ko/docs/accounts-and-roles/)을 참고하세요.

## 다음 단계

- 호스트의 소프트웨어 연결하기: [통합](/ko/docs/integrations/)과 [데이터베이스](/ko/docs/databases/).
- 네트워크 장비 모니터링하기: [SNMP](/ko/docs/snmp/).
- AWS, Azure, Google Cloud, OVHcloud, Scaleway 계정 읽기: [클라우드](/ko/docs/cloud/).
- 장애를 이해하고 복구하기: [설명과 복구](/ko/docs/explain-and-repair/).
