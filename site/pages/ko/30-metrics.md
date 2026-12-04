---
id: metrics
path: /ko/docs/metrics/
title: 메트릭과 대시보드
nav: 메트릭과 대시보드
section: 관찰
order: 30
updated: 2026-11-20
description: HYPHA의 메트릭 쿼리 언어, 수식과 함수, 탐색기, 대시보드와 위젯, 읽기 전용 공개 공유를 설명해요.
lead: 짧은 쿼리, 수식, 함수, 그리고 팀 전체가 함께 쓰는 위젯 그리드예요.
---
## 쿼리 언어

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **집계**(시리즈 전체에 걸쳐): `avg`, `sum`, `min`, `max`, `count`.
- **필터**: `key:value`, 제외는 `!key:value`, 접두사 일치는 `key:prefix*`, 전부를 대상으로 하려면 `*`.
- **그룹화**: `by {host}`, `by {host,mount}`.
- **시간 집계**(선택): `.rollup(avg|sum|min|max|last, <seconds>)`.

예시:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA는 2일 전까지는 원본 포인트를, 60일 전까지는 5분 단위 집계를, 그보다 이전은 1시간 단위 집계를 읽어요.

### 수식과 함수

각 쿼리에는 식별자(`a`, `b`…)가 있고, 수식으로 이들을 조합해요(`a / b * 100`). 함수는 쿼리에도 수식에도 쓸 수 있어요.

| 패밀리 | 함수 |
|---|---|
| 산술 | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| 평활화 | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| 비교 | `timeshift(x, -86400)`(하루 전의 같은 곡선) |
| 선택 | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| 분석 | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## 탐색기

**메트릭** 페이지에서는 메트릭을 찾고, 태그를 추천받고, 쿼리와 수식을 그래프로 그리고, 보기를 저장할 수 있어요. 각 메트릭에는 단위와 설명을 붙일 수 있어요(`system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`는 카탈로그가 제공돼요).

## 대시보드

대시보드 두 개가 기본으로 들어 있어요. **Vue système**(시스템)와 **Vue réseau**(네트워크)로, 프랑스어 제목으로 만들어져 있고 이름을 바꿀 수 있어요. 직접 만드는 대시보드는 12열 그리드에 배치해요.

위젯: 시계열, 쿼리 값, 순위, 로그 스트림, 모니터 요약, 메모, 호스트 맵, 점검 상태, 히트맵, 분포, 표, 변경, 산점도, 원형 차트, 이벤트 타임라인, 임계값이 있는 모니터 그래프, 모니터 값, 서비스 맵, 네트워크 맵, 문제, SLO 목록, 이미지, 임베드 프레임(같은 출처), 그룹.

대시보드 기능:

- 템플릿 변수(여러 값 지원. `$host`, `$env`).
- 이벤트 겹쳐 보기(예를 들어 배포: `source:deploy`).
- 이전 기간과의 비교, 로그 축, 색이 있는 임계값.
- 복제, 폴더, 자동 새로 고침, 전체 화면 TV 모드.
- JSON 내보내기와 가져오기.

### 바로 쓸 수 있는 대시보드 카탈로그

**대시보드 › 카탈로그**: 패밀리별로 정리된 약 서른 개의 바로 쓸 수 있는 대시보드를 한 번 클릭으로 작업 공간에 설치할 수 있어요. 설치한 대시보드는 일반 대시보드가 되고(편집, 복제, 내보내기 가능), 두 번 설치하면 대시보드가 두 개 생겨요. 쿼리의 대상은 에이전트가 공개하는 메트릭이므로, 통합이 활성화되기 전까지 대시보드는 비어 있어요. 대시보드 제목은 지금은 프랑스어이지만, 어떤 대시보드든 이름을 바꿀 수 있어요.

| 패밀리 | 대시보드 |
|---|---|
| 시스템 | 시스템 보기, 네트워크 보기, 시스템 상세, 하드웨어(SMART, 센서), Windows(IIS, SQL Server) |
| 데이터베이스, 검색, 큐 | PostgreSQL, MySQL과 MariaDB, Redis와 Valkey, Memcached, MongoDB, OpenSearch와 Elasticsearch, RabbitMQ |
| 웹, 메일, 네트워크, 보안 | nginx와 Apache, HAProxy, 메일(Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP 장치, 인증서와 접근 |
| 컨테이너, 가상화, 클라우드 | Docker, Kubernetes, KVM과 VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, 클라우드(AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| 범용 수집 | OpenMetrics 대상, node_exporter, Prometheus 서버, 플러그인, syslog로 받은 로그([범용 수집](/ko/docs/generic-collection/) 참고) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### 읽기 전용 공개 공유

관리자는 비밀 링크(`/share/?t=…`)로 대시보드를 공개할 수 있어요. 이 링크로 실행되는 것은 대시보드 위젯의 쿼리뿐이고, 읽기 전용이에요. 링크는 언제든 철회할 수 있어요.

## 메트릭 보내기

- StatsD: [통합](/ko/docs/integrations/#your-own-metrics)을 참고하세요.
- Prometheus나 OpenMetrics 형식의 `/metrics` 페이지: [범용 수집](/ko/docs/generic-collection/)을 참고하세요.
- OpenTelemetry: `/v1/metrics`로 보내는 OTLP 메트릭. [트레이스](/ko/docs/traces/)를 참고하세요.
- 배포 이벤트: [API](/ko/docs/api/#events)를 참고하세요.
