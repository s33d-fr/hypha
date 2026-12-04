---
id: generic-collection
path: /ko/docs/generic-collection/
title: "범용 수집: OpenMetrics, 플러그인, syslog"
nav: OpenMetrics, 플러그인, syslog
section: 통합
order: 25
updated: 2026-11-23
description: "HYPHA 에이전트의 OpenMetrics 리더와 그 프로파일, 에이전트가 실행하는 플러그인(점검 스크립트와 프로그램), 네트워크 장비의 syslog 수신을 설명해요."
lead: 전용 통합이 없는 대상을 모니터링하는 세 가지 방법이에요. OpenMetrics 형식으로 메트릭을 게시하는 모든 소프트웨어, 점검 스크립트와 프로그램, syslog로 보내는 로그를 다뤄요.
---
## OpenMetrics 리더

에이전트는 Prometheus 노출 형식(텍스트 0.0.4) 또는 OpenMetrics 1.0(텍스트)으로 된 `/metrics` 페이지를 읽어요. 대상마다 항목 하나를 `integrations.openmetrics` 아래에 써요.

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

여러 `conf.d` 파일의 목록은 합쳐져요. 애플리케이션마다 파일 하나씩 두세요. 그 밖의 헤더는 `headers`에 쓰고, `username`과 `password`로 기본 인증을 지정해요. 헤더 값과 비밀번호는 `hypha-agent check-config`에 표시되지 않아요.

### 메트릭이 변환되는 방식

| Prometheus 유형 | HYPHA가 받는 것 |
|---|---|
| gauge, unknown | 값 그대로 |
| counter | 초당 비율(`_bytes`는 `byte_per_second`). 처음 읽을 때와 리셋 뒤에는 아무것도 나오지 않아요 |
| histogram | `<name>.count`와 `<name>.sum`(비율), `<name>.avg`, `histogram_quantile`과 같은 방식으로 추정한 백분위수 `<name>.p50`, `.p95`, `.p99`. `histogram_buckets: true`로 버킷도 내보내요 |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg`와 게시된 모든 분위수(`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA에서의 이름은 `<namespace>.<name>`(카운터는 `_total` 접미사가 빠져요) 또는 `<namespace>.<rename>`이에요. `labels`에 없는 Prometheus 레이블은 버려지고, 그 레이블만 다른 시리즈는 **합산**돼요(예를 들어 `cpu` 레이블이 없는 `node_cpu_seconds_total`은 모든 코어의 시간이 돼요). 모든 시리즈에 `instance_name`과 `endpoint`가 붙어요.

### 카디널리티 보호

한 대상에서 시리즈가 `max_series`(기본값 2,000)를 넘으면 에이전트는 알파벳 순서로 앞쪽 시리즈만 남기고 나머지는 버리고, 에이전트 상태와 로그에 이를 기록하고, `openmetrics.series.dropped`를 게시해요. 이 상태가 계속되면 “OpenMetrics 시리즈 한도 도달” 모니터 템플릿이 경고해요.

### 내장 프로파일

프로파일은 포트, 경로, 선택한 메트릭, 그 이름, 유용한 레이블을 함께 제공해요. 항목에서 추가하는 내용(`metrics`, `rename`, `labels`, `tags`)은 프로파일을 보완해요.

| 프로파일 | 포트 | 메트릭(네임스페이스) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, 모드별 `node.cpu.seconds`, `node.memory.*`, 마운트 지점별 `node.filesystem.*`, 장치별 `node.network.*`와 `node.disk.*`, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, 코드별 `.http.requests`, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

프로파일 29개가 더 있어요(Consul, Vault, etcd, Traefik, JMX 익스포터를 통한 Kafka, GitLab, Argo CD 등). [Prometheus를 노출하는 소프트웨어](/ko/docs/prometheus-software/)에서 설명해요.

### 에이전트 점검과 메트릭

- `openmetrics.can_connect`: 대상이 응답하지 않거나, 오류로 응답하거나, 읽을 수 없는 형식을 돌려주면 심각이 돼요(protobuf 형식은 읽지 못해요).
- 대상별 `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration`.

## 플러그인

플러그인은 점검용 프로그램이나 스크립트예요. 종료 코드(0은 OK, 1은 WARNING, 2는 CRITICAL, 3은 UNKNOWN), 한 줄의 텍스트, 그리고 `|` 뒤에 성능 데이터를 돌려줘요. 에이전트가 일정한 간격으로 이를 실행해서 점검과 메트릭으로 바꿔요.

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- 종료 코드 0, 1, 2, 3: `plugin.check` 점검이 OK, WARNING, CRITICAL, UNKNOWN이 돼요. `plugin` 태그(항목의 이름)가 붙고 플러그인의 텍스트가 함께 와요. 그 밖의 코드는 UNKNOWN, 타임아웃은 CRITICAL로 처리해요.
- 성능 데이터(`'label'=value[unit];warn;crit;min;max`): `perf_label` 태그가 붙은 `plugin.perfdata` 메트릭이 되고, 플러그인이 값을 주면 `plugin.perfdata.warn`, `.crit`, `.min`, `.max`도 붙어요. 변환되는 단위는 `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`예요. `perfdata: false`로 하면 꺼져요.
- `plugin.duration`: 실행마다의 소요 시간.

다른 모니터링 도구용으로 이미 만든 플러그인도 이 규약을 따르면 그대로 실행돼요. 자주 쓰는 패키지는 `monitoring-plugins`(Debian, Ubuntu), `nagios-plugins-all`(EPEL), 공개된 `centreon-plugins` 저장소(Perl, `libjson-xs-perl` 필요)예요.

### 보안

- 명령은 호스트의 설정 파일**에서만** 가져와요. HYPHA 서버는 명령을 보내거나 바꿀 수 없어요.
- Linux에서는 플러그인을 선언한 파일이나 실행 파일 자체가 root 소유가 아니거나 그룹 또는 모든 사용자가 쓸 수 있으면 에이전트가 아무것도 실행하지 않아요(UNKNOWN 점검으로 알려 줘요).
- 직접 실행이고 셸은 쓰지 않아요. `$`, `*`, `|`, `;`는 일반 문자로 취급돼요. 이름만 지정한 플러그인은 먼저 `/usr/lib/hypha/plugins`에서, 그다음 위 패키지가 설치하는 폴더(`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`)에서 찾고, `PATH`는 쓰지 않아요.
- 환경은 최소로 줄여요(시스템 `PATH`, `LANG=C`). 에이전트의 변수는 넘기지 않아요. 출력은 64 KiB까지이고, 타임아웃이 나면 플러그인과 그 자식 프로세스가 중지되며, 동시에 실행되는 플러그인은 최대 네 개예요.
- Windows에서는 절대 경로가 필요해요. 에이전트의 설정 폴더는 권한으로 보호하세요(관리자만).

0.14.0 이전 에이전트는 이 항목들을 `integrations.nagios` 키로 읽었어요. 지금의 에이전트도 그 키를 읽고, 서버는 결과를 위의 이름으로 저장해요.

## Syslog 수신

에이전트는 장비(방화벽, 스위치, 라우터, NAS, 프린터)와 서버의 로그를 받을 수 있어요. **기본으로 꺼져 있어요.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- 형식: RFC 3164(BSD)와 RFC 5424, rsyslog의 ISO 8601 타임스탬프. TCP에서는 길이가 앞에 붙는 프레임(옥텟 카운팅, RFC 6587) 또는 줄바꿈으로 끝나는 프레임이에요. 어떤 형식에도 맞지 않는 줄은 텍스트를 모두 유지해요.
- 에이전트는 방화벽을 열지 않아요. 포트 허용은 직접 하고, 장비에서 오는 것만 허용하세요. 80번 포트는 거부돼요.
- 각 줄은 HYPHA 로그가 돼요. 소스는 `syslog`, 서비스는 애플리케이션 이름(없으면 `syslog`), 상태는 심각도에서 정해져요(0 `emergency` ~ 7 `debug`). 태그 `syslog_host`는 헤더의 호스트 이름이고, 없으면 보낸 쪽 주소예요. 속성: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. 기록되는 시간은 수신 시간이에요(장비의 시계는 틀릴 수 있어요).
- 파싱 모델: `parsers`로 주소, 네트워크, 호스트 이름별로 서버가 도착할 때 적용할 모델을 지정해요(속성 `syslog.parser`). 기본으로 제공하는 `kv`는 `key=value` 쌍을 나눠요(`action=deny srcip=203.0.113.9`는 `@action`, `@srcip`가 돼요). 일반적인 파서(sshd, sudo, HTTP 액세스)도 함께 적용돼요.
- 메트릭: `syslog_host`별 `syslog.messages`(지난 24시간 안에 보인 송신처가 조용해지면 0), 이유별 `syslog.dropped`, `syslog.connections`. 점검 `syslog.can_receive`.

받은 로그도 다른 로그와 똑같이 검색해요. `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`처럼요.

방화벽과 라우터(Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti)용 모델은 [네트워크 및 보안 장비(syslog)](/ko/docs/syslog-devices/)를 참고하세요.

## 모니터 템플릿과 대시보드

모니터 카탈로그의 **Collecte générique** 계열: OpenMetrics 대상 접속 불가, 시리즈 한도 도달, 플러그인 경보, syslog 수신 실패, 조용해진 syslog 장비, 버려진 syslog 줄, syslog로 받은 심각한 오류.

[대시보드 카탈로그](/ko/docs/metrics/#ready-made-dashboard-catalogue)에는 “Cibles OpenMetrics”, “node_exporter (système Linux)”, “Serveur Prometheus”, “Greffons”, “Journaux reçus par syslog”가 있어요.
