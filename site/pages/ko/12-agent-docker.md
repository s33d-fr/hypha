---
id: agent-docker
path: /ko/docs/agent-docker/
title: Docker 컨테이너에서 에이전트 실행하기
nav: Docker
section: 에이전트 설치
order: 12
updated: 2026-11-19
description: "호스트와 그 컨테이너를 지켜보는 Docker 컨테이너에서 hypha-agent를 실행해요. 볼륨, 권한, 로그 파일을 다뤄요."
lead: 에이전트 이미지는 자신이 실행되는 호스트와 그 프로세스, 네트워크, 컨테이너를 지켜봐요.
---
## 실행하기

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

**설정 › 에이전트 설치**의 **Docker** 탭에서 현재 게시된 버전이 들어간 명령을 볼 수 있어요.

| 옵션 | 이유 |
|---|---|
| `--network host`, `--pid host` | 컨테이너가 아니라 호스트의 네트워크와 프로세스를 보기 위해서예요 |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | 각 연결을 프로세스와 연결하기 위해서예요 |
| `/proc`, `/sys`, `/` 읽기 전용 | 호스트의 시스템과 디스크 메트릭을 위해서예요 |
| `docker.sock` 읽기 전용 | 컨테이너 목록과 메트릭을 위해서예요 |
| `hypha-agent` 볼륨 | 에이전트 ID와 전송 버퍼를 재시작 후에도 유지해요 |

## 로그 파일 따라가기

이 이미지는 호스트의 systemd 저널을 읽지 않아요. 읽으려면 호스트에 에이전트를 설치하세요([Linux](/ko/docs/agent-linux/)). 파일을 따라가려면 파일을 마운트하고, 그 파일을 선언한 설정도 마운트해요.

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

`-e`로 넘긴 `HYPHA_API_KEY`와 `HYPHA_URL`이 파일의 값보다 우선해요.

## 컨테이너에서 달라지는 점

- 업데이트는 이미지와 함께 와요(새 버전을 `docker pull` 해요). 에이전트가 스스로 업데이트하지는 않아요.
- 호스트 서비스에 대한 원격 조치는 쓸 수 없어요. 이미지에 `systemctl`이 없기 때문이에요.
- 비공개 신서틱 테스트, SNMP, 인벤토리, 통합은 호스트에서와 똑같이 동작해요. 그 설정은 `/etc/hypha/conf.d/`에 마운트해요.

## OpenTelemetry와 StatsD 릴레이

`--network host`를 쓰면 호스트의 애플리케이션이 에이전트의 OTLP 릴레이에는 `127.0.0.1:4318`로, StatsD에는 `127.0.0.1:8125/udp`로 접속할 수 있어요. 마운트한 설정에서 `otlp.enabled: true`를 켜세요. [트레이스](/ko/docs/traces/)를 참고하세요.
