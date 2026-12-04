---
id: traces
path: /ko/docs/traces/
title: 트레이스, OpenTelemetry, 오류, RUM
nav: 트레이스와 OpenTelemetry
section: 관찰
order: 32
updated: 2026-11-19
description: OpenTelemetry 트레이스, 메트릭, 로그를 HYPHA로 보내요. APM, 서비스 맵, 오류 추적, 실제 사용자 모니터링(RUM)을 다뤄요.
lead: HYPHA는 OpenTelemetry를 지원해요. 애플리케이션은 트레이스를 직접, 또는 호스트의 에이전트를 거쳐 보내고, HYPHA는 거기서 서비스, 지연 시간, 오류, 의존성 맵을 만들어 내요.
---
## OpenTelemetry 데이터 보내기

HYPHA는 HTTP 위의 OTLP를 protobuf나 JSON으로 받아요.

| 신호 | 주소 |
|---|---|
| 트레이스 | `https://hypha.s33d.fr/v1/traces` |
| 메트릭 | `https://hypha.s33d.fr/v1/metrics` |
| 로그 | `https://hypha.s33d.fr/v1/logs` |

수집 키는 `X-Hypha-Api-Key` 헤더나 `Authorization: Bearer <key>`에 넣어요.

### 에이전트를 거쳐서(권장)

에이전트의 릴레이를 켜세요. 애플리케이션은 루프백으로 보내고, 에이전트가 키를 붙이고, 서버에 닿지 않으면 다시 보내요.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### 직접 보내기

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### HYPHA가 보관하는 것

- `service.name`이 서비스를 정해요. `host.name`으로 트레이스가 같은 이름의 호스트에 연결돼요.
- 스팬의 리소스는 `http.route`에서 가져오고, 없으면 `url.path`, 그것도 없으면 `db.statement`(200자)를 써요.
- OTLP 상태가 error인 스팬은 오류로 취급돼요.
- OTLP 메트릭: 게이지와 합계는 포인트가 돼요(누적 합계는 비율이 돼요). 히스토그램에서는 `.count`, `.sum`, `.avg`와 근사 분위수 `.p50`, `.p95`, `.p99`가 나와요.

## APM

{{video:3-traces}}

- **서비스**: 각 서비스의 처리량, 오류율, p50, p95, p99 지연 시간.
- **서비스 페이지**: 오퍼레이션, 리소스, 그래프, 겹쳐 보이는 배포, 연결된 로그와 모니터.
- **트레이스**: 서비스, 오퍼레이션, 상태, 최소 소요 시간으로 필터링해요. 트레이스는 스팬, 속성, 이벤트, 연결된 로그와 함께 워터폴로 표시돼요.
- **서비스 맵**: 스팬에서 그려지는 의존 관계(다른 서비스를 호출하는 서비스, 데이터베이스, 외부 서비스)를 상태별로 색을 달리해 보여 줘요.
- **서비스 카탈로그**: 각 서비스의 팀, 티어, 링크(런북, 저장소, 문서, 채팅), 모니터, SLO, 오류. 런북 링크는 해당 모니터의 알림에 나타나요.

모니터 템플릿: 서비스의 HTTP 5xx 오류, p95 지연 시간, 새 애플리케이션 오류.

## 오류 추적

**오류** 페이지에서는 비슷한 오류가 이슈로 묶여요.

- `exception` 이벤트(`exception.type`, `exception.message`, `exception.stacktrace`)를 가진 오류 스팬.
- 스택 트레이스(Python, Java, Go, Node)나 `error.kind`와 `error.stack`을 가진 오류 로그 줄.
- RUM이 보고한 JavaScript 오류.

이슈의 핑거프린트는 발생 위치, 서비스, 유형, 스택의 처음 다섯 프레임으로 만들어지고, 줄 번호나 값은 포함하지 않아요. 각 이슈에는 스택, 히스토그램, 최근 발생이 해당 트레이스나 로그 줄과 함께 표시돼요. 해결된 이슈가 다시 나타나면 다시 열리고 “regressed”(재발) 표시가 붙어요. 버튼은 **해결**, **무시**, **설명**이에요.

## RUM: 실제 사용자 모니터링

**RUM** 페이지에서 애플리케이션을 만든 다음, 그 스크립트를 페이지에 추가하세요.

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

선택 속성: `data-env`, `data-version`, `data-sample`(추적할 세션의 비율, 0에서 1), `data-full-url`(`true`로 하면 쿼리를 포함한 전체 주소를 유지해요).

의존성이 없는 이 스크립트는 페이지 뷰와 로드 시간, LCP, CLS, INP 웹 바이탈, JavaScript 오류, 1초보다 느린 리소스를 수집해요. 쿠키는 설정하지 않아요. 세션은 탭 안(`sessionStorage`)에 유지되고 30분 동안 활동이 없으면 만료돼요. RUM 페이지에는 뷰, 세션, 오류, 웹 바이탈의 75번째 백분위수, 가장 느린 페이지가 표시돼요.

클라이언트 토큰으로 열 수 있는 것은 RUM 이벤트 전송뿐이에요. 공개 페이지에 넣어도 돼요. 다만 다른 사이트에서 데이터를 채워 넣지 못하도록, 애플리케이션의 **허용된 출처**를 선언하세요(설치 탭, 한 줄에 하나, `https://www.example.com`). 선언하면 다른 출처에서 오는 전송은 거부돼요. 호스팅 서비스에서는 애플리케이션마다 하루 최대 500만 건의 이벤트를 받아요.
