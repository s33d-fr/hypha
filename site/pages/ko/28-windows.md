---
id: windows
path: /ko/docs/windows/
title: "Windows: 이벤트 로그, 카운터, WMI, Active Directory, DNS"
nav: Windows
section: 통합
order: 28
updated: 2026-11-21
description: "HYPHA로 Windows와 Windows Server를 모니터링해요. 채널, 수준, 소스, 이벤트 ID로 거른 이벤트 로그, 원하는 성능 카운터와 WMI 쿼리, Active Directory 도메인 컨트롤러, Microsoft DNS 서버를 다뤄요."
lead: 직접 고른 이벤트 로그, 소프트웨어별 카운터와 WMI 클래스, 그리고 기본으로 감시되는 두 가지 Windows Server 역할(Active Directory와 DNS)이에요.
---
Windows 에이전트([설치](/ko/docs/agent-windows/))는 시스템 계정의 서비스로 실행돼요. Security를 포함한 모든 로그와 호스트의 성능 카운터를 읽을 수 있어요. 아래 내용은 모두 읽기 전용이에요.

## 이벤트 로그

기본적으로 에이전트는 **System** 로그와 **Application** 로그를 보내요. `logs.windows_eventlog` 목록에는 채널 이름이나 필터가 있는 객체를 넣을 수 있어요.

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| 설정 | 효과 |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`. 비어 있으면 전부 |
| `event_ids`, `exclude_event_ids` | 남기거나 제외할 ID(`4625`) 또는 범위(`4624-4634`) |
| `local_event_ids` | 에이전트가 자체 점검(호스트 방어)을 위해 읽는 ID. 전송되지는 않아요. 이 목록을 설정했다면 `event_ids`에도 함께 넣으세요 |
| `providers`, `exclude_providers` | 남기거나 제외할 소스(프로바이더). 대소문자를 구분하지 않고 `*`와 `?` 패턴을 쓸 수 있어요 |
| `service` | 이 채널의 줄에 붙는 HYPHA 서비스(기본값은 소스 이름) |
| `tags` | 이 채널의 줄에 추가하는 태그 |

목록에 `Security` 항목이 없으면 에이전트는 [호스트 방어](/ko/docs/boxes-and-defense/)를 위해 그 채널의 이벤트 4624와 4625를 기본으로 읽어요. 읽기는 호스트에서만 이뤄지고, 이 줄들은 전송되지 않아요. 목록에 `Security` 항목이 있으면 그 필터와 함께 우선 적용돼요.

남긴 수준과 ID는 Windows에 보내는 XPath 쿼리에 들어가요. 도메인 컨트롤러의 Security 로그를 통째로 읽지는 않아요. 필터로 제외된 이벤트는 전송되지 않지만 읽기 위치는 앞으로 나아가요. 다시 시작한 뒤에 같은 이벤트를 다시 읽지 않아요. Security 이벤트는 수준 0에 있어요. `information`이 아니라 `audit_success`와 `audit_failure`로 거르세요. 이름이 있는 채널(`…/Operational`, `…/Admin`)도 다른 채널처럼 읽혀요. 목록은 `wevtutil el`로 볼 수 있어요.

각 줄에는 `eventlog` 소스와 다음 속성이 붙어요. `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level`(0에서 5), `.level_name`(위 `levels`의 이름), `.audit`(`success` 또는 `failure`), `.task`, `.opcode`, `.keywords`, Windows가 자기 언어로 표시하는 레이블(`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer`, 그리고 이벤트 데이터(`@eventlog.data.TargetUserName` 등)예요. 검색 예: `source:eventlog @eventlog.event_id:4625`.

`windows.eventlog.events` 메트릭은 수집한 이벤트를 채널(`channel`)과 상태(`status`)별로 세요. 모니터 템플릿(카탈로그의 **Windows** 패밀리): 심각한 Windows 이벤트, 예기치 않은 종료(6008), 로그온 실패(4625, Security 채널을 추가해야 해요), 잠긴 계정(4740), 로그별 오류. 바로 쓸 수 있는 대시보드: "Journaux d'événements Windows".

## 성능 카운터

소프트웨어별 카운터를 `integrations.perf_counters`에서 원하는 대로 고를 수 있어요. 소프트웨어 하나에 한 세트이고, 함께 읽혀요.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

경로에는 Windows의 언어와 상관없이 개체와 카운터의 **영어 이름**을 써요(PowerShell은 번역된 이름을 보여 줘요). 영어 이름 목록은 `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`로 가져올 수 있어요. `(*)`는 모든 인스턴스를 읽어요(인스턴스마다 시리즈 하나이고, `instances`와 `exclude_instances`의 글로브 패턴으로 걸러요). 이름이 있는 인스턴스(`(_Total)`)는 시리즈 하나가 돼요. `metric`을 생략하면 이름은 카운터에서 정해져요. `% Processor Time`은 `processor_time_pct`, `Lock Waits/sec`는 `lock_waits_per_s`예요. "/sec" 카운터는 이미 비율이에요.

안전장치: `max_series`를 넘는 시리즈는 버려져요. `timeout`을 넘는 읽기는 중단되고, 그 읽기가 돌아올 때까지 다른 읽기는 시작되지 않아요. `perf_counters.can_collect` 점검은 호스트에 없는 카운터가 있거나 시리즈가 버려지면 경고, 아무것도 읽을 수 없으면 심각 상태가 돼요. 읽기 메트릭: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI 쿼리

카운터로는 알 수 없는 것(상태, 크기, 소프트웨어별 클래스)은 `integrations.wmi`로 읽기 전용 WQL 쿼리를 실행해요.

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

각 행의 숫자 속성은 `<namespace>.<metric>` 시리즈가 돼요(기본값은 속성 이름이고, `FreePhysicalMemory`는 `free_physical_memory`가 돼요). `tag_by`로 지정한 속성이 태그가 돼요(`FriendlyName`은 `friendly_name`). WMI가 텍스트로 돌려주는 64비트 정수는 변환돼요. 숫자가 아닌 속성은 보고돼요(`tag_by`에 넣으세요). 간격은 15초에서 1시간(기본값 1분)이고, `timeout`과 `max_series` 안전장치는 카운터와 같아요. `wmi.can_query` 점검은 쿼리가 행을 하나도 돌려주지 않으면 경고, 실패하면 심각 상태가 돼요. 메트릭: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. 비율이 필요하면 성능 카운터를 쓰세요. `Win32_PerfFormattedData_*` 클래스를 가끔 읽으면 평균값을 믿을 수 없어요.

여러 `conf.d` 파일에 있는 `perf_counters`와 `wmi` 목록은 합쳐져요. 모니터 템플릿(**Collecte générique** 패밀리): 읽을 수 없는 성능 카운터, 실패하는 WMI 쿼리. 바로 쓸 수 있는 대시보드: "Compteurs de performance et WMI".

## Active Directory

도메인 컨트롤러(NTDS 서비스가 있는 머신)에서는 에이전트가 저절로 켜져요. `integrations.active_directory: {enabled: auto}`예요(끄려면 `false`).

- **30초마다**, 카운터: LDAP 세션, 검색, 쓰기, 바인드와 그 소요 시간(`active_directory.ldap.*`), 디렉터리 읽기, 쓰기, 검색(`.ds.*`), 인바운드 및 아웃바운드 복제와 대기 중인 작업(`.dra.*`), ATQ 큐, Kerberos와 NTLM 인증(`.kerberos.*`, `.ntlm.authentications`), Netlogon 세마포어, NTLM 인증 병목(`.netlogon.*`).
- **30초마다**, 역할의 서비스 중 있는 것의 `active_directory.service` 점검: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS(비활성화된 서비스는 무시돼요). NTDS가 중지됐거나 그 카운터를 읽을 수 없으면 `active_directory.can_connect`가 심각 상태가 돼요.
- **5분마다**, PowerShell 사용(ActiveDirectory 모듈, ADWS가 제공): 인바운드 복제 파트너, 파트너와 파티션별 `active_directory.replication` 점검(실패하면 경고, 24시간 동안 성공이 없거나 한 번도 성공하지 못했으면 심각 상태), 마지막 성공 이후 경과 시간(`.replication.age`), 보유 중인 FSMO 역할(`.fsmo_roles`, 그리고 `can_connect` 메시지), `active_directory.sysvol` 점검(SYSVOL과 NETLOGON 공유).
- **Directory Service** 로그와 **DFS Replication** 로그가 수집에 추가돼요(제외하려면 `logs: false`. `logs.windows_eventlog`에 같은 채널의 항목이 있으면 그 필터와 함께 우선 적용돼요).

모니터 템플릿(**Active Directory** 패밀리): 도메인 컨트롤러 다운, 역할 서비스 중지, 복제 실패, SYSVOL 또는 NETLOGON 미공유, 느린 LDAP 바인드, Netlogon 병목(NTLM). 바로 쓸 수 있는 대시보드: "Active Directory". 로그온 실패와 잠긴 계정을 보려면 Security 채널을 추가하세요(위 내용 참고).

## Microsoft DNS

Windows DNS 서버(DNS 서비스가 있는 머신)에서도 같은 원리로 `integrations.windows_dns`를 써요.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **30초마다**: 받은 쿼리(UDP, TCP, 버려진 것), 응답, 재귀 쿼리와 그 실패 및 타임아웃, 동적 업데이트(`windows_dns.*`). 거부된 업데이트, 실패한 보안 업데이트, 성공 및 실패한 영역 전송은 두 번의 읽기 사이에서 세요. 캐시와 데이터베이스 메모리도 수집해요.
- **30초마다** 에이전트가 서버에 실제 SOA 질의를 보내요. 서비스가 중지됐거나, 응답하지 않거나, 오류(REFUSED, SERVFAIL 등)로 응답하거나, 권한 없이 응답하면 `windows_dns.can_connect`가 심각 상태가 돼요. 응답 시간은 `windows_dns.response_time`이에요.
- **5분마다**, PowerShell 사용(DnsServer 모듈): 영역별 `windows_dns.zone` 점검(일시 중지됐거나 보조 영역의 마지막 전송이 실패했으면 경고, 종료됐거나 만료됐으면 심각 상태), 기본 영역의 일련 번호(`windows_dns.zone.serial`), 보조 영역의 마지막 성공한 전송 이후 경과 시간.
- **DNS Server** 로그가 수집에 추가돼요. 레코드 변경은 `Microsoft-Windows-DNSServer/Audit` 채널에 있어요. 남기고 싶다면 `logs.windows_eventlog`에 추가하세요(동적 업데이트가 많으면 양이 커져요).

모니터 템플릿(**DNS Microsoft** 패밀리): 응답하지 않는 DNS 서버, 실패하는 영역, 재귀 실패. 바로 쓸 수 있는 대시보드: "DNS Microsoft".

## WSUS

이 프로브는 **기본으로 꺼져** 있어요. WSUS 서버 자체에서 명시적으로 결정했을 때만 시작해요(`integrations.wsus.enabled: true`). WSUS 관리 API(PowerShell, `Microsoft.UpdateServices.Administration` 어셈블리, 역할 콘솔과 함께 설치돼요)를 읽기 전용으로 읽어요. 승인, 거부, 동기화, 정리는 아무것도 하지 않아요.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **60초마다**: 역할 서비스(`WsusService`, IIS `W3SVC`, 내부 데이터베이스 `MSSQL$MICROSOFT##WID`). 서비스마다 `wsus.service` 점검이 있어요.
- **5분마다**(장애가 보이는 동안은 매분): 컴퓨터(`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), 업데이트(`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), 동기화(마지막 성공 이후 경과 시간 `wsus.sync.age`, `wsus.sync.duration`, `wsus.sync.failed`), SUSDB 크기(내부 데이터베이스)와 콘텐츠 폴더의 여유 공간(`wsus.database.size`, `wsus.content.free`).
- 점검: `wsus.can_connect`(서비스 중지 또는 API 실패: CRIT), `wsus.sync`(마지막 동기화 실패: WSUS 메시지와 함께 CRIT. 성공한 동기화가 없거나, `sync_max_age`보다 오래됐거나, 취소됨: WARN. 실행 중: OK), `wsus.app_pool`(IIS `WsusPool` 풀 중지: CRIT).

모니터 템플릿: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. 바로 쓸 수 있는 대시보드: **WSUS**.

테스트용 WSUS 서버(프랑스어 Windows Server 2025, 내부 데이터베이스는 WID)에서 검증했고, HYPHA에서 다음 상태를 확인했어요. 한 번도 동기화하지 않은 상태(WARN), Microsoft Update와의 첫 동기화 실행 중(OK), WsusService와 WsusPool 풀 중지(CRIT, 복구되면 OK), 존재하지 않는 프록시 때문에 생긴 동기화 실패(WSUS 메시지와 함께 CRIT). 실제 서버에서는 아직 확인하지 못한 것이 동기화 성공(테스트 머신에서는 첫 범주 동기화에 1시간 넘게 걸렸어요)과 클라이언트 컴퓨터의 보고예요.

## 호환성

Windows Server 2016 이상이 대상이고, 로그, 카운터, WMI는 Windows 10과 11에서도 쓸 수 있어요. 프랑스어 Windows Server 2025에서 동작을 확인했어요. 디렉터리 통합 DNS가 있는 도메인의 유일한 도메인 컨트롤러 구성이에요. 여러 컨트롤러 간 복제와 보조 영역도 읽지만, 실제 서버에서는 아직 확인하지 못했어요.
