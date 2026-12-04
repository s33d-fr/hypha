---
id: api
path: /ko/docs/api/
title: HYPHA API
nav: API
section: 관리
order: 52
updated: 2026-11-19
description: HYPHA REST API를 설명해요. 키 인증, 데이터 수집, OpenTelemetry, 배포 이벤트, 모니터, 다운타임, 메트릭, 로그, 조치를 다뤄요.
lead: 인터페이스에서 할 수 있는 일은 모두 JSON API를 거쳐요. 애플리케이션 키만 있으면 자동화할 수 있어요.
---
## 인증

| 용도 | 키 | 헤더 |
|---|---|---|
| 인터페이스와 똑같이 읽고 쓰기 | 애플리케이션 | `X-Hypha-App-Key: hph_…` |
| 데이터 보내기 | 수집 | `X-Hypha-Api-Key: hph_…`(OTLP는 `Authorization: Bearer hph_…`도 가능) |

키는 **설정 › API 키**에서 만들어요([계정과 역할](/ko/docs/accounts-and-roles/#keys) 참고). 애플리케이션 키는 그 키를 만든 사람의 역할로 동작해요. 기본 주소: `https://hypha.s33d.fr/api/v1`(자체 호스팅이면 내 주소).

## 규칙

- 요청과 응답의 본문은 JSON이에요. 타임스탬프는 Unix 밀리초예요(`ts`, `from`, `to`). `from`이나 `to`가 없으면 최근 1시간이에요.
- 오류: HTTP 상태와 `{"error": "short_code", "detail": "readable sentence"}`.
- 빈 목록은 `[]`를 돌려줘요. 작업 공간 밖의 객체는 404 `not_found`를 돌려줘요.
- 페이지 나누기: `limit`(기본값 100, 최대 1,000)과, 데이터가 많을 때 쓰는 `cursor`.
- 요금제 한도에 도달하면 상세 내용과 함께 402 `plan_limit`이 돌아와요.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## 읽기

| 경로 | 반환하는 것 |
|---|---|
| `GET /hosts` | 호스트, 상태, 최근 2분 동안의 값(`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | 호스트 하나, 그 에이전트, 최근 점검 |
| `GET /problems` | OK가 아닌 그룹(우선순위 순) |
| `GET /monitors`, `GET /monitors/{id}/history` | 모니터와 모니터의 이력 |
| `POST /metrics/query` | 하나 이상의 쿼리에 대한 시리즈(수식 포함) |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | 로그 검색 |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | 서비스, 트레이스, 트레이스 상세 |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | 인벤토리와 플릿 전체의 패키지 검색 |
| `GET /certificates` | 수집한 인증서(만료일 순) |
| `GET /usage` | 날짜별 사용량 |

메트릭 쿼리 예시:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## 쓰기

| 경로 | 효과 |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | 모니터 |
| `POST /monitors/from-template` | 템플릿으로 모니터 만들기: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | `until`(밀리초)까지 또는 무기한(`null`) 음소거 |
| `POST /monitors/{id}/groups/ack` | 코멘트와 함께 그룹을 확인 처리 |
| `POST /downtimes` | 다운타임. `{"duration_s": 3600, "scope": {…}}`은 바로 시작돼요 |
| `POST /incidents`, `POST /incidents/from-alert` | 인시던트 |
| `POST /synthetics`, `POST /synthetics/{id}/run` | 신서틱 테스트, 즉시 실행 |
| `POST /dashboards`, `POST /dashboards/import` | 대시보드 |
| `POST /actions` | 원격 조치 제안. 승인이나 거부에는 인터페이스에서 연 세션이 필요하고, 키로는 할 수 없어요 |
| `POST /explain` | AI 설명: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`. `kind`에는 `host`, `log`, `trace`, `error`도 쓸 수 있어요 |

## 이벤트

이벤트는 타임라인에 표시되고, 차트에 겹쳐 표시되며, 모니터를 작동시킬 수도 있어요. 배포가 끝날 때 보내는 예시예요.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM 차트와 서비스 페이지에는 `source:deploy` 이벤트가 겹쳐 표시돼요.

## 데이터 보내기

| 경로 | 내용 |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | 에이전트 프로토콜(JSON 본문, gzip 가능, 최대 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry(OTLP/HTTP, protobuf 또는 JSON) |
| `POST /api/v1/intake/rum?token=…` | 브라우저(RUM 스크립트) |

직접 만든 애플리케이션에서는 에이전트를 거치는 OpenTelemetry나 StatsD를 권장해요. [트레이스](/ko/docs/traces/)와 [통합](/ko/docs/integrations/#your-own-metrics)을 참고하세요. 서버는 14일 전부터 10분 뒤까지의 타임스탬프를 받아요.

수집 응답: `202 {"status":"ok","accepted":N,"dropped":M}`. 401은 알 수 없는 키, 403은 폐기된 키 또는 애플리케이션 키, 413은 본문이 너무 큼, 429는 요청 속도 제한, 402는 요금제 한도예요.

## 공개 페이지

- `GET /api/public/status/{slug}`: 게시된 상태 페이지의 상태를 인증 없이 가져와요.
- `GET /api/public/dashboards/{token}`: 읽기 전용으로 공유된 대시보드.
