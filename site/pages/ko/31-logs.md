---
id: logs
path: /ko/docs/logs/
title: 로그
nav: 로그
section: 관찰
order: 31
updated: 2026-11-19
description: "HYPHA에서 로그를 수집하고, 검색하고, 제어해요. 검색 구문, 패싯, 패턴, 라이브 보기, 제외 필터, 도착 시 파싱, 마스킹, 로그 기반 메트릭을 다뤄요."
lead: 플릿 전체의 모든 로그를 한곳에 모으고, 한 줄로 검색하고, 도착할 때 파싱과 마스킹을 하고, 볼륨도 제어할 수 있어요.
---
## 로그가 오는 곳

- **Linux**: systemd 저널과 `logs.files`에 선언한 파일.
- **Windows**: 이벤트 로그(기본은 System과 Application. 다른 채널과 필터는 [Windows](/ko/docs/windows/) 참고).
- **애플리케이션**: OpenTelemetry(`/v1/logs`). 직접, 또는 에이전트의 릴레이를 거쳐서.
- JSON 줄은 에이전트가 디코딩해요. `message` 또는 `msg`, `level` 또는 `severity`, 나머지는 속성이 돼요.

[로그 설정](/ko/docs/configuration/#logs)을 참고하세요.

{{video:2-journaux}}

## 검색

| 구문 | 효과 |
|---|---|
| `timeout connection` | 두 단어를 모두 포함하는 줄(암시적 논리곱, 대소문자 구분 없음) |
| `"exact phrase"` | 구문을 그대로 검색 |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | 필드 일치. 접두사 일치는 `service:shop*` |
| `@http.status_code:502` | 속성 값 |
| `-service:sshd` | 제외 |
| `status:error OR status:critical` | 둘 중 하나 |

상태: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

페이지에는 상태별 히스토그램과 패싯이 표시돼요. 패싯은 상태, 서비스, 호스트, 소스이고, HTTP 코드와 메서드가 있으면 그것도 표시돼요. 값을 클릭하면 쿼리에 추가돼요.

- **라이브**: 새 줄이 2초마다 도착해요.
- **컨텍스트**: 어떤 줄 앞뒤에 있는, 같은 호스트와 서비스의 줄.
- **패턴**: 비슷한 메시지를 템플릿으로 묶어요(숫자, 식별자, 주소, 경로는 치환돼요). 개수, 비율, 상태도 표시돼요. 클릭하면 그 패턴으로 필터링돼요.
- **보기**: 검색을 저장해 두었다가 보기 메뉴에서 다시 찾을 수 있어요.
- **설명**: 줄의 상세 정보에서 S33D의 AI가 무슨 일이 벌어지고 있는지 설명해 줘요([설명과 복구](/ko/docs/explain-and-repair/) 참고).

## 도착 시 파싱

HYPHA는 흔한 형식을 속성으로 파싱해요. 이미 있는 속성을 덮어쓰지는 않아요.

- uvicorn, nginx와 Apache 액세스 로그(combined 형식), HAProxy(httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`.
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

HTTP 코드가 500 이상인 info 줄은 error가 되고, 400 이상이면 warning이 돼요. 이미 설정된 더 심각한 상태가 낮아지는 일은 없어요.

## 제외 필터와 샘플링

액세스 로그와 상태 확인 프로브가 볼륨의 대부분을 차지하는 일이 많아요. **설정 › 로그**에서는 서비스별, 호스트별 볼륨을 확인하고, 도착할 때 기록하기 전에 적용할 필터를 설정할 수 있어요.

- **제외**: 쿼리에 일치하는 줄은 버려져요.
- **샘플링**: 줄의 일정 비율(예를 들어 10%)만 남겨요. 추출은 안정적인 방식으로 이뤄져요.
- 처음 일치하는 필터가 적용돼요. 끌어서 순서를 바꿀 수 있어요.
- 저장하기 전에 미리 보기에서, 대상이 되는 시간당 줄 수, 전체 대비 비율, 예시 다섯 건을 확인할 수 있어요.
- error 이상의 심각한 줄은 샘플링으로 버려지지 않아요. 상태를 지정한 명시적 제외만 버려요.

로그 페이지에서 **이 줄들 제외**를 누르면, 현재 쿼리가 미리 채워진 필터가 만들어져요. 버려진 줄은 사용량에 포함되지 않아요.

## 민감한 데이터 마스킹

도착할 때 기록하기 전에, 로그의 메시지와 텍스트 속성에 적용돼요. 그 밖에 비밀을 담고 있을 수 있는 데이터에도 적용돼요. 프로세스 명령줄, 스팬 메시지, 리소스와 속성, 데이터베이스 쿼리 텍스트(DBM), RUM 이벤트 주소, 이름, 속성, 이벤트 제목과 텍스트, 원격 작업 출력이에요. 모델로 보내는 컨텍스트(설명, 사후 분석)도 활성화된 규칙을 거쳐요. 오래된 데이터도 마찬가지예요. 로그 외에서는 규칙이 범위 없이 적용돼요(범위는 로그 쿼리예요). 마스킹된 데이터는 `[masqué:<rule>]`이 돼요.

| 규칙 | 마스킹 대상 | 새 작업 공간에서의 상태 |
|---|---|---|
| `secrets` | Bearer 토큰, `password=…`, 인수로 전달된 비밀번호(`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`)나 URL 안의 비밀번호(`postgresql://account:…@host`), AWS, GitHub, Slack 키, HYPHA 키, JWT, PEM 개인 키 | 켜짐 |
| `credit_card` | 카드 번호(Luhn 검사) | 선택 가능 |
| `iban` | IBAN | 선택 가능 |
| `email` | 이메일 주소 | 선택 가능 |
| `phone_fr` | 프랑스 전화번호 | 선택 가능 |
| `ipv4_public` | 공인 IPv4 주소 | 선택 가능 |
| `fr_nir` | 프랑스 사회보장번호 | 선택 가능 |

관리자는 **설정 › 로그**에서 규칙을 켜고 샘플 텍스트로 테스트할 수 있어요.

사용자 지정 규칙은 정규식이고, RE2 엔진이 선형 시간에 실행해요. 아무리 긴 줄이어도 수신이 느려지지 않아요. RE2에는 역참조(`\1`)도, 전방 탐색이나 후방 탐색(`(?=…)`, `(?<=…)`)도 없고, `\w`, `\d`, `\b`는 ASCII에만 일치해요. 받아들일 수 없는 식은 저장할 때 이유와 함께 거부돼요. 이미 저장된 규칙이 더 이상 컴파일되지 않으면 무시되고 이벤트(소스 `hypha`)로 알려 줘요. 신서틱 테스트의 어서션도 에이전트의 같은 엔진을 써요.

## 로그 기반 메트릭

로그 쿼리로 메트릭을 만들 수 있어요. 줄 수 카운트나 속성의 분포(`.avg`, `.p50`, `.p95`, `.p99`, `.max`)를 그룹별로 만들 수 있어요. 이 메트릭은 다른 메트릭처럼 그래프로 그리고 경보를 걸 수 있고, 로그의 보존 기간이 끝난 뒤에도 남아요.

## 애플리케이션 오류

스택 트레이스(Python, Java, Go, Node)나 속성 `error.kind`와 `error.stack`을 가진 오류 줄은, 트레이스와 브라우저의 오류와 함께 **오류** 페이지에 모여요. [트레이스](/ko/docs/traces/#error-tracking)를 참고하세요.

## 보존 기간

보존 기간은 요금제에 따라 달라요. [요금](/ko/pricing/)을 참고하세요. 자체 호스팅이라면 직접 설정해요.
