---
id: self-hosting
path: /ko/docs/self-hosting/
title: 자체 호스팅
nav: 자체 호스팅
section: 관리
order: 53
updated: 2026-11-21
description: Docker Compose로 내 서버에 HYPHA(Libre 요금제)를 설치해요. 요구 사항, 설치, 계정, 로컬 AI, 업데이트, 백업을 설명해요. 데이터는 내 곁에 남아요.
lead: hypha.s33d.fr과 같은 소프트웨어를 내 컴퓨터에서 무료로, 제한 없이 쓸 수 있어요. 메트릭, 로그, 트레이스는 내 PostgreSQL 데이터베이스에 저장돼요.
---
## 요구 사항

- Docker와 Docker Compose가 있는 64비트 Linux 서버(amd64 또는 arm64).
- 모니터링하는 호스트 수와 로그 보존 기간에 맞는 메모리와 디스크.
- DNS 이름과 그 TLS 인증서(`fullchain.pem`, `privkey.pem`). 체험용이라면 자체 서명 인증서도 괜찮아요([로컬 네트워크에서 체험하기](#trial-on-a-local-network) 참고). 공개하는 것은 HTTPS 포트뿐이에요.

## 설치

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

`.env`를 채워요. 꼭 필요한 값은 네 가지예요.

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

인증서를 설치한 다음 시작해요.

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

처음 시작하면 HYPHA가 데이터베이스, 조직(`HYPHA_ORG_NAME`), 관리 계정(`HYPHA_ADMIN_LOGIN`, 기본값은 `admin`), 그리고 기본 모니터 6개를 만들어요. `HYPHA_PUBLIC_URL`을 열고 로그인하세요. 이 주소는 인터페이스에서 보내는 쓰기 요청의 출처로 기대되는 주소이기도 해요(요청 위조 방지). 반드시 이 주소로 HYPHA를 여세요.

그다음 **설정 › 에이전트 설치**에서 에이전트를 설치해요. 명령은 내 서버에서 에이전트를 내려받고 그 서버에 연결해요(`HYPHA_URL`).

## 로컬 네트워크에서 체험하기

DNS 이름도 인증 기관도 없다면 서버 주소용 자체 서명 인증서면 충분해요(여기서는 `192.0.2.20`을 썼으니 내 주소로 바꾸세요).

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

이 경우 `HYPHA_PUBLIC_URL`은 `https://192.0.2.20`이에요. 처음 접속할 때 브라우저가 이 인증서에 경고를 표시해요. **설정 › 에이전트 설치** 페이지는 이 인증서를 알아봐요. 명령이 서버의 공개 키를 고정하고(`HYPHA_TLS_PIN`), 설치 프로그램과 그다음 에이전트가 연결할 때마다 이를 확인해요. Windows에서는 명령이 `curl.exe`로 내려받아요. curl.exe는 Windows Server 2019와 Windows 10 1803부터 들어 있어요.

에이전트를 건드리지 않고 이 인증서를 갱신하려면 같은 키를 계속 써요. `-key certs/privkey.pem`을 지정하고(`-newkey rsa:2048 -nodes -keyout certs/privkey.pem`은 쓰지 않아요), 그다음 `docker compose restart nginx`를 실행해요.

## 키트의 구성

| 서비스 | 역할 |
|---|---|
| `db` | PostgreSQL 18. 데이터는 `hypha-db` 볼륨에 저장 |
| `migrate` | 스키마를 업데이트한 뒤 종료 |
| `api` | HYPHA API와 에이전트 수집 |
| `worker` | 모니터, 신서틱 테스트, 알림, 데이터베이스 파티션 |
| `nginx` | 인터페이스, 서명된 에이전트 바이너리. 공개되는 유일한 포트(HTTPS) |

공개 이미지: `registre-vm.s33d.fr/hypha/server`와 `registre-vm.s33d.fr/hypha/web`. amd64와 arm64를 지원해요.

## 유용한 설정

| 변수 | 용도 |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | 경보를 이메일로 보내기 |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | 로컬 계정에 더해 OpenID Connect로 로그인. 초대받은 계정만 들어올 수 있어요 |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | 휴대폰과 컴퓨터로 보내는 푸시 알림: 키는 `docker compose exec api python -m hypha vapid-key`로 만들어요([모바일 앱](/ko/docs/mobile-app/) 참고). 비어 있으면 채널이 꺼져요 |
| `HYPHA_PUSH_RELAY` | iPhone 및 Android용 HYPHA 앱의 알림: `https://hypha.s33d.fr`로 설정하면 S33D 중계를 거쳐 전송되며, 중계는 기기 티켓과 자신이 읽을 수 없는 종단 간 암호화 알림만 받습니다. 비워 두면(기본값) 이 알림은 꺼지지만 앱에서의 로그인과 조회는 그대로 작동합니다 |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | `api` 컨테이너에서 접근할 수 있는 Ollama 방식의 내 모델 서버와 그 서버의 모델 이름. 장애 설명과 사후 분석에 쓰여요. 비어 있으면 이 기능이 꺼져요 |
| `HYPHA_LLM_TIMEOUT_S` | 모델의 응답을 기다리는 최대 시간(초). 기본값은 90이에요. GPU가 없으면 작은 모델도 장애 컨텍스트를 읽는 데 몇 분이 걸려요. 600으로 지정하세요(키트의 nginx 뒤에서는 최대 900) |
| `HYPHA_INGEST_RATE_PER_MIN` | 수집 키마다, API 프로세스마다 분당 요청 수. 0(자체 호스팅 기본값)은 제한이 없어요. 넘으면 429 응답이 돌아오고 에이전트가 나중에 다시 보내요 |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | 신서틱 테스트와 웹훅이 내부 주소로 접근하는 것을 허용 |
| `HYPHA_LOG_LEVEL` | 서버 로그 수준 |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | 서버 자체의 트레이스. 에이전트의 OTLP 릴레이를 거쳐요 |

## 계정

자체 호스팅에서는 계정이 로컬이에요. **설정 › 멤버**에서, 또는 명령줄로 추가해요.

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## 업데이트

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

`migrate` 서비스는 API가 다시 시작되기 전에 마이그레이션을 실행해요. 키트는 서명된 에이전트 바이너리와 그 서명을 제공해요. 에이전트는 내 서버에서 업데이트돼요([플릿과 업데이트](/ko/docs/fleet/) 참고).

## 백업

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## 라이선스

서버와 인터페이스는 **AGPL v3** 라이선스로, 에이전트는 **Apache 2.0** 라이선스로 배포돼요. Libre 요금제에는 한도도 결제도 없어요. 응답 시간을 보장하는 지원은 호스팅 서비스의 Entreprise 요금제에 포함돼요.
