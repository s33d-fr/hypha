---
id: docs
path: /ko/docs/
title: HYPHA 문서
nav: 개요
section: 시작하기
order: 1
updated: 2026-11-20
description: "S33D의 모니터링 플랫폼 HYPHA 문서예요. 에이전트 설치, 통합 연결, 메트릭·로그·트레이스 확인, 경보와 복구까지 안내해요."
lead: HYPHA는 서버, 애플리케이션, 네트워크, 클라우드를 모니터링해요. 장애 원인을 사용하는 언어로 알려 주고, 복구 방법도 제안해요. 한 번의 클릭으로 승인할 수 있어요.
---
## 어디서 시작할까요

<div class="cards">
<a class="card" href="/ko/docs/getting-started/"><b>시작하기</b><span>계정을 만들고, 첫 에이전트를 설치하고, 첫 경보를 받아요.</span></a>
<a class="card" href="/ko/docs/videos/"><b>동영상</b><span>실제 화면에서 녹화한 짧은 데모 일곱 편이에요.</span></a>
<a class="card" href="/ko/docs/agent-linux/"><b>에이전트 설치</b><span>Linux, Windows, Docker, Kubernetes.</span></a>
<a class="card" href="/ko/docs/integrations/"><b>통합</b><span>데이터베이스, 메일, 웹 서버, SNMP, 클라우드, 하이퍼바이저.</span></a>
<a class="card" href="/ko/docs/monitors/"><b>모니터</b><span>임계값, 이상 탐지, 예측, 90개가 넘는 기성 템플릿.</span></a>
<a class="card" href="/ko/docs/explain-and-repair/"><b>설명과 복구</b><span>장애의 원인과 근거, 그리고 한 번의 클릭으로 승인하는 조치.</span></a>
<a class="card" href="/ko/docs/api/"><b>API</b><span>키, 데이터 수집, OpenTelemetry, 자동화.</span></a>
<a class="card" href="/ko/docs/self-hosting/"><b>자체 호스팅</b><span>같은 소프트웨어를 내 서버에서 실행하고, 데이터는 내 곁에 둬요.</span></a>
</div>

## HYPHA가 하는 일

- **인프라**: Linux와 Windows 호스트, 프로세스, 네트워크, 컨테이너, 하드웨어와 소프트웨어 인벤토리, 인증서.
- **로그**: 수집, 전문 검색, 패싯, 패턴, 제외 필터, 민감한 데이터 마스킹.
- **트레이스**: OpenTelemetry, 서비스 맵, 오류 추적, 실제 사용자 모니터링(RUM).
- **네트워크와 클라우드**: SNMP 장비, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **경보**: 모니터, Problems 보기, 휴대폰 푸시 알림을 포함한 12가지 알림 채널, 다운타임, 에스컬레이션, 인시던트, SLO, 상태 페이지.
- **설명과 복구**: S33D의 AI가 추정되는 원인을 근거와 함께 설명해요. 이름이 붙은 조치를 한 번의 클릭으로 승인하면 에이전트가 실행해요.

## 두 가지 사용 방식

| | 호스팅 | 자체 호스팅 |
|---|---|---|
| 데이터가 있는 곳 | 프랑스 내 S33D 자체 인프라 | 내 서버 |
| 요금제 | Découverte(무료), Pro, Entreprise | Libre(무료) |
| 시작 방법 | S33D 계정을 만든 뒤 에이전트 설치 | `docker compose up -d` 실행 뒤 에이전트 설치 |

요금제와 가격은 [요금](/ko/pricing/) 페이지에서 확인할 수 있어요. 서버는 AGPL v3 라이선스, 에이전트는 Apache 2.0 라이선스로 공개돼 있어요.

## HYPHA 용어

- **작업 공간**: HYPHA에서의 조직이에요. 멤버, 키, 모니터, 데이터가 작업 공간에 속해요.
- **에이전트**: 각 머신에 설치하는 `hypha-agent` 프로그램이에요. 메트릭, 로그, 점검 결과를 보내고, 지정한 장비와 API에 질의해요.
- **호스트**: 모니터링하는 머신이에요. SNMP 장비나 클라우드 리소스도 호스트로 표시돼요.
- **모니터**: 데이터를 평가해서 상태(OK, 경고, 경보, 데이터 없음)를 바꾸는 규칙이에요.
- **그룹**: 모니터의 한 줄이에요. 예를 들어 호스트별로 묶은 모니터에서는 `host:web-02`예요.
