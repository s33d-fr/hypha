---
id: agent-linux
path: /ko/docs/agent-linux/
title: Linux에 에이전트 설치하기
nav: Linux
section: 에이전트 설치
order: 10
updated: 2026-11-19
description: "hypha-agent를 Linux에 명령 하나로, 또는 .deb와 .rpm 패키지로 설치하고, 확인하고, 업데이트하고, 제거하는 방법이에요."
lead: 의존성이 없는 단일 바이너리로, amd64와 arm64를 지원해요. systemd 서비스로 실행되고 코어 하나의 1%도 쓰지 않아요.
---
## 요구 사항

- systemd를 쓰는 배포판이고 amd64 또는 arm64일 것(Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64비트 Raspberry Pi OS 등).
- `hypha.s33d.fr`로 나가는 HTTPS 접속이 가능할 것. 직접 접속해도 프록시를 거쳐도 돼요. 에이전트는 호스트의 포트를 열지 않아요.
- 수집 키: **설정 › API 키**, 또는 **에이전트 설치** 페이지의 **키를 만들어 넣기** 버튼으로 만들 수 있어요.

## 명령 하나로 설치하기

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

스크립트는 아키텍처에 맞는 바이너리를 내려받아 SHA-256 합계를 확인하고, `/etc/hypha/hypha.yaml`(모드 600)을 쓴 다음, `hypha-agent.service` 유닛을 설치하고 시작해요. 질문은 하나도 하지 않아요. 다시 실행해도 되고, 같은 버전이면 서비스를 다시 시작하지 않아요.

사용할 수 있는 변수:

| 변수 | 용도 |
|---|---|
| `HYPHA_API_KEY` | 수집 키. 처음 설치할 때 필수예요 |
| `HYPHA_URL` | 대상 서버. 기본값은 `https://hypha.s33d.fr`이고, 자체 호스팅이면 내 주소를 지정해요 |
| `HYPHA_TAGS` | 에이전트가 보내는 모든 데이터에 붙는 태그: `env:prod,role:web` 또는 `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | HYPHA에서 쓰는 호스트 이름(기본값은 시스템 이름) |
| `HYPHA_LANG` | 에이전트의 로컬 로그 및 명령줄 언어(`en`, `de`, `ja`…), 파일 생성 시 설정; **설정 › 에이전트 설치**에 표시되는 명령에는 인터페이스의 언어가 적용됨; 기본값은 `fr` |
| `HYPHA_FORCE_CONF` | `1`이면 기존 설정의 `api_key`와 `url`을 다시 써요 |
| `HYPHA_TLS_PIN` | 자체 서명 인증서나 사내 인증 기관 인증서를 쓰는 자체 호스팅 서버용: 공개 키의 `sha256//…` 지문이고 **설정 › 에이전트 설치**에 표시돼요. 내려받을 때 이 값을 확인하고, 설정에도 저장돼요(`tls_pin`) |

`HYPHA_TAGS`와 `HYPHA_HOSTNAME`은 파일을 새로 만들 때만 적용돼요. 기존 설정은 다시 쓰지 않아요. 예외는 `HYPHA_FORCE_CONF=1`일 때의 `api_key`와 `url`이에요.

## 패키지로 설치하기

`.deb`와 `.rpm` 패키지는 바이너리와 같은 곳인 [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS)에 게시돼 있어요.

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

패키지에는 설정 예시가 들어 있어요. `/etc/hypha/hypha.yaml`에 `api_key`를 지정한 다음 실행해요.

```bash
sudo systemctl start hypha-agent
```

패키지로 설치한 에이전트는 패키지 관리자가 업데이트해요. 이때 설치 스크립트는 교체를 거부해요.

## 확인하기

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

호스트는 1분 안에 **인프라**에 나타나요. **설정 › 에이전트**에서 버전, 수집기별 상태, 마지막 오류를 볼 수 있어요.

## 기본으로 수집하는 항목

- 15초마다 시스템 메트릭: CPU, 메모리, 스왑, 디스크, I/O, 네트워크, 부하, 프로세스.
- systemd 저널(`journalctl`). 마지막으로 전송에 성공한 지점부터 이어서 읽어요.
- 1분마다 프로세스와 네트워크 연결의 스냅샷.
- `/var/run/docker.sock`이 있으면 Docker 컨테이너.
- 하드웨어와 소프트웨어 인벤토리. 시작할 때 한 번, 그 뒤로 6시간마다예요.
- 실패한 systemd 유닛과 늦은 타이머, 대기 중인 업데이트, 시계, 인증서, 센서, SMART 디스크(도구가 있을 때).
- 감지된 소프트웨어: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix와 그 밖의 [통합](/ko/docs/integrations/).

모든 설정은 `/etc/hypha/hypha.yaml`과 `/etc/hypha/conf.d/*.yaml`에서 해요. [설정 레퍼런스](/ko/docs/configuration/)를 참고하세요.

## 권한과 자원 사용량

- 에이전트는 모든 로그와 각 프로세스의 `/proc`을 읽으려고 `root`로 실행돼요.
- systemd 유닛이 보호를 강화해요. `/usr`, `/boot`, `/etc`는 읽기 전용, `/home`도 읽기 전용, `/tmp`는 전용이고 권한 상승은 안 돼요. 쓰는 곳은 `/var/lib/hypha` 아래뿐이에요.
- 낮은 우선순위(`Nice=10`, 유휴 I/O 클래스)로 실행되고, 폭주에 대비해 코어 하나의 25%, 메모리 256 MB로 제한해요.
- 서버에 연결할 수 없으면 전송할 데이터가 디스크 버퍼(기본 256 MB)에 쌓였다가 다시 전송돼요.

## 업데이트

- 스크립트: 설치 명령을 다시 실행해요. 새 버전일 때만 서비스가 다시 시작돼요.
- 자동: `auto_update: true`로 두면 에이전트가 **설정 › 에이전트**에서 지정한 목표 버전을 따르고, 바이너리마다 서명을 확인해요. [플릿과 업데이트](/ko/docs/fleet/)를 참고하세요.
- 패키지: 새 패키지를 내려받은 뒤 `apt upgrade` 또는 `dnf upgrade`를 실행해요.

## 제거하기

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

설정(`/etc/hypha`)과 상태(`/var/lib/hypha`)는 남아 있어요. 전부 지우려면 `sudo rm -rf /etc/hypha /var/lib/hypha`를 실행하세요. 패키지로 설치한 에이전트는 `apt remove hypha-agent` 또는 `dnf remove hypha-agent`로 제거해요.
