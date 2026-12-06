---
id: agent-windows
path: /ko/docs/agent-windows/
title: Windows에 에이전트 설치하기
nav: Windows
section: 에이전트 설치
order: 11
updated: 2026-11-19
description: "hypha-agent를 Windows와 Windows Server에 PowerShell 명령 하나로 설치하고, 서비스, 이벤트 로그, 업데이트, 제거를 다루는 방법이에요."
lead: 성능 카운터, 이벤트 로그, 서비스를 읽는 “Hypha Agent”라는 Windows 서비스예요.
---
## 요구 사항

- Windows Server 2016 이상, 또는 Windows 10과 11의 64비트 버전(amd64).
- **관리자 권한**으로 실행한 PowerShell.
- `hypha.s33d.fr`로 나가는 HTTPS 접속이 가능할 것. 에이전트는 포트를 열지 않아요.
- 수집 키(**설정 › API 키**).

## 명령 하나로 설치하기

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

줄 맨 앞에서 TLS 1.2를 켜요. Windows Server 2016과 2019의 PowerShell 5.1은 기본으로 TLS 1.2를 쓰지 못하기 때문이에요. **설정 › 에이전트 설치** 페이지에서 이 명령을 바로 붙여 넣을 수 있게 보여 줘요.

스크립트는 `hypha-agent.exe`를 `C:\Program Files\Hypha`에 내려받아 SHA-256 합계를 확인하고, `C:\ProgramData\Hypha\hypha.yaml`을 쓴 다음, **Hypha Agent** 서비스(짧은 이름 `HyphaAgent`)를 설치하고 시작해요. 자동 시작, LocalSystem 계정으로 실행되고 실패하면 다시 시작돼요.

변수 `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF`, `HYPHA_TLS_PIN`(`curl.exe`를 통해, Windows Server 2019 이상)은 [Linux](/ko/docs/agent-linux/#install-in-one-command)와 같은 방식으로 동작해요.

## 확인하기

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## 기본으로 수집하는 항목

- CPU, 메모리(커밋된 메모리 포함), 페이지 파일, 디스크, I/O, 네트워크, 프로세스.
- **System**과 **Application** 이벤트 로그(대상 목록과 필터는 `logs.windows_eventlog`로 정해요. [Windows](/ko/docs/windows/) 참고).
- 원하는 성능 카운터와 WMI 쿼리, Active Directory 도메인 컨트롤러와 DNS 서버: [Windows](/ko/docs/windows/)를 참고하세요.
- 서비스: Windows Server에서는 멈춘 자동 시작 서비스를 보고해요. 스스로 멈추는 것으로 알려진 업데이트 서비스는 제외돼요. 내 서비스는 `checks.windows_services_exclude`에 추가하세요.
- 대기 중인 Windows 업데이트, 시계(`w32tm`), 컴퓨터 저장소의 인증서.
- IIS, SQL Server, Exchange, Hyper-V(있을 때). [통합](/ko/docs/integrations/)과 [가상화](/ko/docs/virtualization/)를 참고하세요.

데스크톱 에디션에서는 멈춘 서비스를 기본으로 보고하지 않아요. 추적하려면 `checks.windows_auto_services: always`를 설정하세요.

## 백신 소프트웨어

일부 백신 제품은 모르는 실행 파일의 첫 실행을 붙잡아 두거나 거부해요. “액세스가 거부되었습니다”라는 메시지로 설치가 실패하면 `C:\Program Files\Hypha\hypha-agent.exe`를 허용하세요.

자동 업데이트 중에 에이전트는 `C:\ProgramData\Hypha\update\`에 내려받은 바이너리를 한 번 실행하고 응답을 최대 3분 기다려요. 거부되거나, 더 오래 붙잡혀 있거나, 격리되면 에이전트는 이전 바이너리를 그대로 쓰고 에이전트 페이지에 **백신에 의해 차단됨**이라고 표시해요. 백신에서 그 폴더를 허용하거나 새 바이너리를 관리자 권한으로 한 번 실행한 다음, **HyphaAgent** 서비스를 다시 시작하세요. 곧바로 새 시도가 시작돼요. 그렇게 하지 않으면 에이전트가 한 시간 뒤에 다시 시도하고, 최대 세 번까지 해요. 자세한 내용: [백신과 자동 업데이트](/ko/docs/fleet/#antivirus-and-automatic-updates).

## 업데이트

설치 명령을 다시 실행하거나, `auto_update: true`로 플릿이 스스로 업데이트하게 해요. [플릿과 업데이트](/ko/docs/fleet/)를 참고하세요.

## 제거하기

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

서비스와 바이너리가 삭제돼요. `C:\ProgramData\Hypha`(설정과 상태)는 그대로 남아요.
