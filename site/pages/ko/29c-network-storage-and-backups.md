---
id: network-storage-backups
path: /ko/docs/network-storage-backups/
title: "자체 호스팅 네트워크, 스토리지, 백업: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: 네트워크, 스토리지, 백업
section: 통합
order: 29
updated: 2026-11-21
description: "HYPHA로 자체 호스팅 네트워크 서비스와 데이터 서비스를 모니터링해요. Pi-hole과 AdGuard Home(DNS 필터링), Unbound, Caddy, MinIO, MQTT 브로커인 Mosquitto, Proxmox Backup Server, Borg와 restic(마지막 백업의 경과 시간)을 다뤄요."
lead: DNS 쿼리와 차단, 업스트림 서버, 오브젝트 스토리지 용량, MQTT 클라이언트, 그리고 무엇보다 모든 그룹이나 저장소의 마지막 백업이 얼마나 지났는지와 상태를 읽기 전용으로 수집해요.
---
## 한눈에 보기

| 소프트웨어 | 수집 | 활성화 | 네임스페이스 | 검증 환경 |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST API(`/api`) | `/etc/pihole`가 있으면 자동, 또는 `password`를 설정하면 | `pihole.*` | Pi-hole 6.6(FTL 6.9) |
| AdGuard Home | `/control` API(웹 인터페이스 계정) | `username`과 `password`를 설정하는 즉시 | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | `/etc/unbound/unbound.conf`가 있으면 자동 | `unbound.*` | Unbound 1.26.2(Debian 13) |
| Caddy | 관리 API(`:2019`)와 OpenMetrics 프로필 `caddy` | 프로브는 `127.0.0.1:2019`에서 자동, 프로필은 선언 필요 | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics 프로필 `minio`와 `minio_bucket` | 선언 필요 | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | MQTT 3.1.1을 통한 `$SYS` 토픽 | `/etc/mosquitto`가 있으면 자동, 또는 `username`을 설정하면 | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API(`:8007`), Audit 역할의 토큰 | 토큰을 설정하는 즉시 | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json`(과 `borg info`) | 저장소를 선언하는 즉시 | `borg.*` | Borg 1.4.4(서버 1.4.0) |
| restic | `restic snapshots --json`(과 `restic stats`) | 저장소를 선언하는 즉시 | `restic.*` | restic 0.18.1, rest-server |

각 소프트웨어는 S33D 테스트 환경에서 컨테이너로, 실제 데이터를 써서 실행했어요. 실제 DNS 쿼리, 실제 백업, 그리고 일부러 일으킨 장애(중단된 백업, 손상된 청크, 멈춘 업스트림)예요. 프로브는 **인스턴스**(`instances:`, 서버를 추가할 때마다 이름을 붙인 항목 하나)와 **고정 태그**(`tags:`, 모든 메트릭과 점검에 붙어요)를 받아요. 이 소프트웨어에는 아무것도 쓰지 않아요.

## Pi-hole

Pi-hole 6은 자체 웹 서버(기본값은 80번과 443번 포트)에서 REST API를 제공해요. **앱 비밀번호**를 만드세요(Settings › Web interface / API › Configure app password). 앱 비밀번호는 2단계 인증을 건너뛸 수 있고, 인터페이스 비밀번호에 영향을 주지 않고 삭제할 수 있어요.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

에이전트는 첫 수집에서 세션을 열고, Pi-hole이 받아 주는 동안 유지하다가 멈출 때 닫아요. Pi-hole은 열려 있는 세션 수를 제한해요. 비밀번호가 없는 Pi-hole은 `password` 없이 읽어요.

| 메트릭 | 의미 |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | 최근 24시간(FTL 슬라이딩 윈도우) |
| `pihole.queries.percent_blocked` | 차단된 쿼리의 비율(%) |
| `pihole.queries.frequency` | 초당 쿼리 수(FTL의 최근 평균) |
| `pihole.queries.by_status`(`status`), `pihole.queries.by_reply`(`reply`) | 처리 방식(gravity, 캐시, 전달 등)별, 응답별 쿼리 수 |
| `pihole.clients.active`, `pihole.clients.total` | 클라이언트 |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | 목록에 등록된 도메인 수, 마지막 목록 갱신 이후 초 |
| `pihole.blocking.enabled` | 차단이 켜져 있으면 1 |
| `pihole.messages`, `pihole.messages.by_type` | FTL 경고(Tools › Diagnosis) |
| `pihole.updates_available` | Pi-hole이 더 새로운 버전을 알리는 구성 요소(core, web, FTL) |

점검: `pihole.can_connect`와 `pihole.blocking`(경고: 차단이 꺼져 있고 남은 시간이 표시됨, 심각(critical): 차단 실패).

## AdGuard Home

에이전트는 웹 인터페이스 계정으로 기본 인증을 사용해 `/control/status`, `/control/stats`, `/control/filtering/status`를 읽어요. `/control/version.json`(AdGuard 서버에 질의하는 경로)이나 쓰기 경로는 절대 호출하지 않아요.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| 메트릭 | 의미 |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | AdGuard Home 통계 윈도우 안(기본값 24시간) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | 세이프 브라우징, 세이프 서치, 자녀 보호로 바뀐 응답 |
| `adguard.processing_time` | 평균 처리 시간(ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time`(`upstream`) | 각 업스트림 서버의 응답 수와 평균 시간(ms) |
| `adguard.filter.rules`, `adguard.filter.age`(`filter`) | 활성화된 각 목록의 규칙 수와 경과 시간(초) |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | 활성화된 목록 수, 전체 규칙 수, 비어 있거나 내려받은 적 없는 목록, 가장 오래된 갱신 |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

점검: `adguard.can_connect`와 `adguard.protection`(경고: 보호가 꺼져 있음, 심각(critical): DNS 서버 중지).

## Unbound

컨트롤 채널을 활성화하세요(Debian 패키지는 이미 Unix 소켓으로 활성화해 둬요). 가능하면 확장 통계도 켜 두세요.

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

에이전트는 30초마다 셸을 거치지 않고 `unbound-control stats_noreset`을 실행해요. 카운터는 초기화되지 않아요. 카운터는 간격별 차이값을 알려 줘요. 다른 도구가 `stats`(초기화돼요)를 읽으면 한 구간이 사라져요.

- 카운터: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode`(`rcode`), `unbound.num.query.type`(`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- 게이지: `unbound.cache.hit_rate`(%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median`(초), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

점검 `unbound.can_connect`: `unbound-control`이 실패하면 심각(critical)이에요(Unbound 중지, 컨트롤 채널 비활성화, 읽을 수 없는 키).

## Caddy

Caddy는 Prometheus 메트릭을 관리 API(`/metrics`, 2019번 포트)에서 제공해요. HTTP 서버 메트릭에는 전역 옵션 `metrics`가 필요해요.

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

프로필 `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors`(`server`와 `handler`별), `caddy.http.request.duration`(히스토그램: `code`별 `.count` = 코드마다의 응답 수, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy`(`upstream`마다 1/0), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

`caddy` 프로브가 읽는(GET) 것은 `/config/apps/http/servers`(`caddy.servers`, `caddy.routes`)와 `/reverse_proxy/upstreams`(`caddy.upstream.requests`: 처리 중인 요청, `caddy.upstream.fails`: 패시브 상태 점검이 센 실패, `caddy.upstreams`, `caddy.upstreams.failing`)뿐이에요. 점검은 `caddy.can_connect`예요. 관리 API는 절대로 네트워크에 열어 두지 마세요.

## MinIO

MinIO는 메트릭을 `/minio/v2/metrics/cluster`(클러스터)와 `/minio/v2/metrics/bucket`(버킷별)에서 제공해요. MinIO의 Prometheus 토큰을 만든 다음, `bearer_token` 값을 에이전트만 읽을 수 있는 파일에 저장하세요.

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

토큰이 없으면 `MINIO_PROMETHEUS_AUTH_TYPE=public`이 아닌 한 MinIO는 403으로 응답해요. 클러스터에서는 에이전트 하나면 충분해요(클러스터 엔드포인트가 모든 노드를 합쳐 줘요. 태그 `server`).

- 상태: `minio.cluster.health.status`(1 = 정상), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum`(`pool`, `set`).
- 용량: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total`(바이트).
- 사용량(MinIO 스캐너가 첫 순회를 마친 뒤): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`, 버킷별: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent`(`bucket`).
- S3 API: `minio.s3.requests`(`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- 노드: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO는 무료 에디션의 이미지와 바이너리를 더 이상 공개하지 않아요. 검증한 버전은 공식 소스에서 직접 빌드한 것이에요.

## Mosquitto

에이전트는 MQTT 3.1.1로 브로커에 접속해 QoS 0으로 `$SYS/broker/#`를 구독하고, 유지되는 값을 읽은 다음 연결을 끊어요. 발행은 절대 하지 않아요. `$SYS` 읽기만 허용한 계정을 만들어 주세요.

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- 게이지: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- 카운터(간격별 차이값): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

점검 `mosquitto.can_connect`: 계정 거부(CONNACK 4 또는 5), ACL의 구독 거부, 또는 `$SYS` 토픽을 하나도 받지 못한 경우(`sys_interval 0`)예요.

## Proxmox Backup Server

**Audit** 역할을 가진 사용자와 API 토큰을 경로 `/`에 대해 만드세요. 사용자와 토큰 모두에 지정해야 해요(토큰의 권한은 둘의 교집합이에요).

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

구독 정보는 읽지 않아요. 수집할 때마다 다음을 가져와요.

- 데이터스토어: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage`(%), `.days_until_full`(PBS의 추정값), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age`(`datastore`).
- 백업 그룹(VM, 컨테이너, 호스트. 모든 네임스페이스): `proxmox_backup.group.last_backup.age`(마지막 백업 이후 초)와 `proxmox_backup.group.snapshots`. 태그는 `datastore`, `backup_type`, `backup_id`, `pbs_namespace`예요.
- 검증(15분마다): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- 이전 수집 이후 실패한 작업: `proxmox_backup.tasks.failed`(`pbs_task`)와 작업마다 이벤트 하나.
- 서버: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

점검: `proxmox_backup.can_connect`, `proxmox_backup.datastore`(심각(critical): 오류 상태의 데이터스토어), `proxmox_backup.job`(모든 검증, 프루닝, 동기화, 가비지 컬렉션 작업의 마지막 실행. 실패하면 심각), `proxmox_backup.backup`(모든 그룹의 7일 안 마지막 백업 작업. 5분마다 다시 읽어요. 실패하면 심각이고, 다음 백업이 성공하는 즉시 해제돼요).

## Borg와 restic

에이전트는 머신에 설치된 도구를 셸을 거치지 않고 **잠금 없이** 실행해요(`borg --bypass-lock`, `restic --no-lock`). 진행 중인 백업, 프루닝, 검사가 모니터링 때문에 방해받거나 늦어지는 일은 절대 없어요. 각 저장소는 15분마다 다시 읽어요.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- 암호 구문은 명령줄에도, 눈에 보이는 환경 변수에도 절대 두지 않아요. Borg에는 표준 입력으로 넘기고(`BORG_PASSPHRASE_FD=0`), restic은 `--password-file`을 직접 읽어요. 그룹이나 모든 사용자에게 열려 있거나 root 소유가 아닌 암호 구문, 비밀번호, 주소 파일은 거부돼요.
- `env:`는 비밀이 없는 변수를 전달해요(예를 들어 root만 읽을 수 있는 파일을 가리키는 `AWS_SHARED_CREDENTIALS_FILE`). 저장소 주소 안에 들어 있는 비밀번호는 거부돼요(`repository_file`을 쓰세요).
- systemd에서는 도구가 자체 제한 유닛(512 MiB, 코어 절반, 낮은 I/O 우선순위, `timeout`으로 제한)에서 실행돼요. 큰 저장소도 에이전트에 부담을 주지 않아요. Borg는 작업 디렉터리를 `/var/lib/hypha/borg`에 둬요.
- restic은 도달할 수 없는 서버에 몇 분 동안 재시도해요. 수집은 `timeout`에서 멈추고 점검은 심각(critical)이 돼요.

| 메트릭 | 의미 |
|---|---|
| `borg.last_archive.age` | 마지막 완전한 아카이브가 시작된 이후 초 |
| `borg.archives`, `borg.checkpoints` | 완전한 아카이브, 체크포인트(`.checkpoint`) |
| `borg.repository.last_modified.age` | 저장소에 마지막으로 쓴 이후 초 |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | `stats: true`일 때: 저장 크기(중복 제거와 압축 후), 중복 제거 후, 전체 |
| `restic.last_snapshot.age` | 마지막 스냅샷 이후 초 |
| `restic.snapshots`, `restic.host.last_snapshot.age`(`restic_host`) | 스냅샷 수, 머신별 마지막 스냅샷의 경과 시간 |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | 마지막 스냅샷(restic 0.17 이상) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | `stats: true`일 때 |

태그 `repository`(저장소의 `name`). 점검: `borg.can_connect`와 `restic.can_connect`(저장소를 읽을 수 있어야 해요. 그렇지 않으면 심각(critical): 서버 도달 불가, 암호 구문 거부, 보호가 부실한 파일), `borg.backup`(경고: 마지막 백업이 중간에 멈춤, 마지막 완전한 아카이브보다 새로운 체크포인트가 있음, 심각: 아카이브 없음)과 `restic.backup`(심각: 스냅샷 없음).

## 모니터 템플릿

- **DNS**: Pi-hole 도달 불가, Pi-hole 차단 꺼짐, 오래된 Pi-hole 차단 목록, Pi-hole 경고, AdGuard Home 도달 불가, AdGuard Home 보호 꺼짐, 오래되었거나 빈 필터 목록, Unbound 도달 불가, Unbound SERVFAIL 응답, Unbound가 버린 쿼리, 유효하지 않은 DNSSEC 응답.
- **웹**: Caddy 관리 API 도달 불가, Caddy 업스트림 다운, Caddy 설정 리로드 실패, Caddy 5xx 응답.
- **스토리지**: MinIO 클러스터 비정상, MinIO 드라이브나 노드 오프라인, 복구 중인 드라이브, MinIO 여유 공간 부족, S3 API 5xx 오류.
- **메시지 큐**: Mosquitto 도달 불가, 버려진 MQTT 메시지, 보이지 않는 MQTT 클라이언트.
- **백업**: Proxmox Backup Server 도달 불가, 데이터스토어 사용 불가 또는 거의 가득 참, PBS 백업 실패, PBS 작업 실패, 검증에 실패하는 스냅샷, 읽을 수 없는 Borg나 restic 저장소, 중단된 마지막 Borg 백업, 스냅샷이 없는 restic 저장소, 그리고 PBS(그룹별), Borg와 restic(저장소별)의 **마지막 백업이 너무 오래됨**. 임계값은 시간 단위예요(기본값은 심각 48시간, 경고 26시간).

## 바로 쓸 수 있는 대시보드

**대시보드 › 카탈로그**: Pi-hole, AdGuard Home, Unbound(**DNS** 패밀리), Caddy(**웹**), MinIO(**스토리지**), Mosquitto(**메시지 큐**), Proxmox Backup Server, Borg, restic(**백업**).

## 검증하지 못한 것

- 노드가 여러 개인 MinIO 클러스터(노드 하나, 드라이브 하나로 검증)와 드라이브 복구.
- Proxmox Backup Server: 서버 두 대 사이의 동기화, 테이프, 이동식 데이터스토어, 네임스페이스(API로 읽지만 실제 테스트는 하지 않았어요).
- HTTPS를 통한 Pi-hole 6과 2단계 인증, 리버스 프록시 뒤의 AdGuard Home.
- TLS(`mqtts://`)를 통한 Mosquitto, 다른 MQTT 브로커(EMQX, HiveMQ: `$SYS` 토픽이 달라요).
- Borg 2(새 형식과 명령), S3나 SFTP 위의 restic 저장소.
