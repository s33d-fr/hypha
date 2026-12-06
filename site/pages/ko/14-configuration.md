---
id: configuration
path: /ko/docs/configuration/
title: 에이전트 설정 레퍼런스
nav: 에이전트 설정
section: 에이전트 설치
order: 14
updated: 2026-12-04
description: "hypha.yaml과 conf.d의 모든 키를 설명해요. 키, 서버, 태그, 로그, 프로세스, 네트워크, 점검, 통합, SNMP, 조치, 업데이트예요."
lead: 메인 파일 하나와 conf.d의 추가 파일, 그리고 재시작 전에 모든 것을 검사하는 명령이 있어요.
---
## 설정 파일 위치

| 시스템 | 메인 파일 | 추가 파일 |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml`(600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | 컨테이너 안의 `/etc/hypha/hypha.yaml` | 마운트한 `/etc/hypha/conf.d/` |

읽기 규칙:

- `conf.d/*.yaml` 파일은 메인 파일 다음에 알파벳 순서로 읽고 키별로 병합해요. 객체는 병합되고, 목록은 통째로 바뀌고, 없는 키는 값이 그대로 유지돼요.
- `HYPHA_API_KEY`와 `HYPHA_URL` 변수가 파일보다 우선해요.
- 읽을 수 없거나 올바르지 않은 파일이 있으면 에이전트가 멈춰요. 절반만 읽은 설정으로 동작하는 일은 없어요. 알 수 없는 키는 경고일 뿐이에요.

재시작하기 전에는 항상 다음을 실행해요.

```bash
sudo hypha-agent check-config
```

이 명령은 병합된 설정을 비밀 값을 가린 채 보여 주고, 오류마다 원본 파일을 알려 줘요.

## 일반 키

| 키 | 기본값 | 용도 |
|---|---|---|
| `api_key` | (필수) | 수집 키. `hph_` 뒤에 40자가 와요 |
| `url` | `https://hypha.s33d.fr` | 수집 서버. 자체 호스팅이면 내 주소 |
| `hostname` | 시스템 이름 | HYPHA에서 쓰는 호스트 이름 |
| `language` | `fr` | 로컬 로그, `hypha-agent status` 및 기타 명령어의 언어: 22개 인터페이스 코드(`en`, `de`, `ja`…) 중 하나; `HYPHA_LANG`가 이를 재정의합니다. HYPHA로 전송되는 텍스트는 각 사용자의 언어를 따릅니다 |
| `tags` | `{}` | 에이전트가 보내는 모든 데이터에 붙는 태그. 키에 쓸 수 있는 문자는 `a-z 0-9 _ . - /` |
| `interval` | `15s` | 메트릭과 점검 간격(최소 1초) |
| `tls_skip_verify` | `false` | 사내 인증서를 쓰는 자체 호스팅 서버에서만 인증서 검증을 꺼요 |
| `proxy` | (비어 있음) | HTTP 프록시. 비어 있으면 `HTTPS_PROXY`와 `NO_PROXY` 변수를 써요 |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | 전송에 실패한 데이터를 담는 디스크 버퍼. 한도를 넘으면 오래된 것부터 지워져요 |

## 로그

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

JSON 줄은 디코딩돼요. `message` 또는 `msg`는 메시지가 되고, `level` 또는 `severity`는 상태가 되고, 나머지는 속성에 들어가요. 메시지는 32 KiB에서 잘려요. 서버 쪽에서 양을 줄이는 방법은 [제외 필터](/ko/docs/logs/#exclusion-filters-and-sampling)도 참고하세요.

## 프로세스, 네트워크, 컨테이너

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## 점검

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

HTTP와 TCP 점검은 호스트에서 시작되므로 내부 주소도 볼 수 있어요. 이력과 검증 조건이 있는 예약 테스트는 [신서틱 테스트](/ko/docs/synthetics/)를 참고하세요.

## 통합

각 통합은 해당 소프트웨어가 감지되면 자동으로 켜져요(`enabled: auto`). 강제로 켜거나(`true`) 끌 수(`false`)도 있어요. 상태는 **설정 › 에이전트**에 표시돼요. ok, 없음, 비활성, 또는 만난 오류 중 하나예요. 각각의 설명은 [통합](/ko/docs/integrations/), [데이터베이스](/ko/docs/databases/), [SNMP](/ko/docs/snmp/), [클라우드](/ko/docs/cloud/), [가상화](/ko/docs/virtualization/), [Kubernetes](/ko/docs/kubernetes/), [AI와 GPU](/ko/docs/ai-and-gpu/), [범용 수집](/ko/docs/generic-collection/) 페이지에 있어요(`integrations.openmetrics`, `integrations.plugins`는 목록이며 `conf.d` 파일에 걸쳐 합쳐져요).

### 여러 인스턴스

하나의 통합으로 여러 대상을 읽으려면(ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) `instances` 목록을 지정해요. 각 항목에는 `name`(소문자, 숫자, `-`, `_`)이 있고, 통합의 기본값에서 출발해 `conf.d` 파일에 걸쳐 합쳐져요. 이 데이터에는 `instance_name` 태그가 붙어요.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## 애플리케이션 메트릭과 트레이스

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

루프백 밖에서 수신하면 경고가 나와요. 포트가 네트워크에 열리기 때문이에요.

Syslog 수신(`syslog:`, 기본으로 꺼져 있음)은 [범용 수집](/ko/docs/generic-collection/#syslog-reception)에서 설명해요.

## 제어 채널, 업데이트, 조치

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

조치는 기본으로 꺼져 있어요. 목록에 무엇이 있든 에이전트 자신의 서비스는 절대 건드리지 않아요. 이름 붙은 스크립트는 절대 경로여야 하고, root 소유여야 하며, 그룹과 다른 사용자가 쓸 수 없어야 해요. 인자 없이 실행되고 출력은 64 KiB로 제한돼요. [설명과 복구](/ko/docs/explain-and-repair/)와 [플릿과 업데이트](/ko/docs/fleet/)를 참고하세요.

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

버전, 프로파일, SNMPv3 설정은 [SNMP](/ko/docs/snmp/) 페이지에 있어요. SNMP 비밀 값은 에이전트 설정 안에만 있고 서버로는 가지 않아요.
