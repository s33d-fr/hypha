---
id: monitors
path: /ko/docs/monitors/
title: 모니터와 템플릿
nav: 모니터
section: 알림 및 대응
order: 40
updated: 2026-12-04
description: HYPHA 모니터의 유형(메트릭, 호스트, 점검, 로그, APM, 신서틱, 이상 탐지, 예측, 이상치, 복합, 변경, 이벤트, 프로세스, 오류, SLO)과 임계값, 옵션, 템플릿 카탈로그를 설명해요.
lead: 모니터는 데이터를 1분마다 평가하고 상태를 바꿔요. 90개가 넘는 카탈로그 템플릿에서 시작하거나, 라이브 미리 보기를 보면서 직접 만들 수 있어요.
---
{{video:5-moniteurs}}

## 상태

| 상태 | 의미 |
|---|---|
| OK | 임계값 미만 |
| 경고 | `warning` 임계값을 넘음 |
| 경보 | `critical` 임계값을 넘음 |
| 데이터 없음 | 윈도우 안에 데이터가 없음(`no_data_s`) |

그룹으로 나눈 모니터(`by {host}`)는 그룹마다 상태가 하나씩 있어요. 상태가 바뀔 때마다 기록되고, 모니터의 채널에 알림이 가고, 이벤트가 만들어져요.

## 유형

| 유형 | 평가 대상 |
|---|---|
| `metric` | 윈도우 안의 메트릭 쿼리(평균, 최댓값, 최솟값, 합계, 마지막 값) |
| `host` | 정해진 시간 동안 에이전트가 아무것도 보내지 않은 호스트 |
| `service_check` | 점검(`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…)의 최근 가장 나쁜 상태 |
| `log` | 윈도우 안에서 검색에 일치한 줄 수. 필드나 속성으로 그룹화할 수 있어요 |
| `apm` | 서비스의 오류율, p95 지연 시간, 처리량 |
| `synthetic` | 신서틱 테스트의 N번 연속 실패 |
| `anomaly` | 평소 범위를 벗어난 포인트의 비율(이동 평균, 최근 7일의 같은 시간대, 또는 계절성 분해) |
| `forecast` | 곡선이 임계값을 넘을 때까지 남은 시간(로버스트 회귀 사용. 예를 들어 48시간 안에 디스크 가득 참) |
| `outlier` | 다른 그룹에서 벗어난 그룹(중앙 절대 편차) |
| `composite` | 다른 모니터에 대한 논리식: `12 && (13 \|\| !14)` |
| `change` | 쿼리의 변화를 이전의 같은 윈도우와 비교 |
| `event` | 검색에 일치한 이벤트 수(예를 들어 SNMP 트랩) |
| `process` | 각 호스트에서 지정한 이름을 가진 프로세스 수 |
| `error_tracking` | 오류 페이지의 새 이슈 또는 재발한 이슈 |
| `slo` | SLO의 남은 오류 예산 또는 소진율 |

폼에는 라이브 미리 보기가 표시돼요. 그룹, 그 상태, 그래프, 그리고 유형에 따라 이상 범위나 예측도 나와요.

## 임계값과 옵션

- `critical`과 `warning`. 선택적으로 복구 임계값(`critical_recovery`, `warning_recovery`)을 설정하면 어떤 값 근처에서 상태가 오락가락하는 것을 막을 수 있어요.
- **우선순위**: P1(심각)부터 P5(정보)까지.
- 경보를 보내기 전, 그리고 OK로 돌아가기 전의 **연속 평가 횟수**.
- 데이터가 늦게 도착할 때를 위한 **평가 지연**.
- **호스트 의존**(기본으로 켜짐): 호스트가 응답하지 않으면 그 호스트의 다른 경보는 보류되고 알림이 가지 않아요. 모니터가 다른 모니터에 의존하게 할 수도 있어요.
- **플래핑**: 30분 안에 5번을 넘게 바뀌면 “불안정”이라는 알림이 한 번만 가고, 그 뒤로는 상태가 안정될 때까지 알림이 가지 않아요.
- 경보가 이어지는 동안의 **재알림**과, 확인 처리 없이 일정 시간이 지났을 때 다른 채널로 보내는 **에스컬레이션**.
- 지정한 날짜까지, 또는 무기한 **음소거**.

## 메시지

알림 메시지에는 변수와 조건 블록을 쓸 수 있어요.

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

변수: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}`, 예측일 때는 `{{eta}}`. 블록: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. 멘션 `@canal-<id>`를 쓰면 그 메시지에 채널이 추가돼요.

## 템플릿 카탈로그

**모니터 › 새 모니터 › 템플릿에서**: 패밀리별로 180개가 넘는 템플릿이 있고, 각각 변수(대상 태그, 임계값, 서비스)가 있어요. 템플릿의 이름과 설명, 그리고 그 템플릿으로 만들어지는 모니터는 지금은 프랑스어로 쓰여 있어요. 어떤 모니터든 이름을 바꿀 수 있어요.

| 패밀리 | 예시 |
|---|---|
| 시스템 | CPU나 메모리 포화, 디스크 I/O 대기, 디스크 거의 가득 참, 48시간 안에 디스크 가득 참, inode, 스왑, 비정상 부하, 호스트가 보고하지 않음, 재부팅 필요 |
| 서비스 | systemd 유닛 실패, Windows 서비스 중지, launchd 데몬 중지, Supervisor 프로그램 실패 |
| 보안 | 인증서 만료 임박, 대기 중인 보안 업데이트, SSH 무차별 대입 공격, SSH 도달 불가, Wazuh 데몬 중지, Wazuh 에이전트 연결 끊김, Suricata 무응답, Suricata가 버린 패킷, Suricata 심각도 1 경보 |
| 애플리케이션 | HTTP 5xx 오류, p95 지연 시간, 새 애플리케이션 오류 |
| 데이터베이스, 메시지 큐, 검색 | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| 웹 | PHP-FPM(리슨 큐, 프로세스 상한 도달), Varnish(비정상 백엔드, 버려진 세션), Squid, Lighttpd, Gunicorn |
| 스토리지 | ZooKeeper, Ceph 클러스터 상태, Ceph 풀 거의 가득 참, Btrfs 성능 저하 또는 미할당 공간 부족, NFS 마운트 멈춤, NFS 서버 중지, NFS 재전송 |
| 디렉터리와 ID, DNS | OpenLDAP, Keycloak, PowerDNS와 그 Recursor(취약한 버전, SERVFAIL) |
| 저장소와 레지스트리, 로그 | Nexus(읽기 전용, 상태), Harbor(구성 요소 다운, 디스크), Fluentd(버퍼 가득 참, 출력 정체) |
| 네트워크 | 인터페이스 다운, 장치 도달 불가 |
| 메일 | Postfix 큐 |
| 신서틱 | 신서틱 테스트 실패 |
| Kubernetes, 클라우드, 가상화 | 클러스터, 노드, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| 범용 수집 | OpenMetrics 대상 도달 불가, 시리즈 수 상한 도달, 플러그인 경보, syslog 수신 실패, 무응답 syslog 장치, 버려진 syslog 줄, syslog로 받은 심각한 오류 |
| AI와 GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: 도달 불가, 큐, 지연 시간. NVIDIA GPU 과열, 포화, 메모리 가득 참, 결함 |

새 작업 공간에는 카탈로그 모니터 여섯 개가 마련되고, 계정 주소로 가는 이메일 채널에 연결돼 있어요. 호스트가 보고하지 않음, 디스크 거의 가득 참, 메모리 포화, systemd 유닛 실패, Windows 서비스 중지, 인증서 만료 임박, 이렇게 여섯 가지예요.
