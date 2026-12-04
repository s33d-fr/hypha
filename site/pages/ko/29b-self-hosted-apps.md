---
id: self-hosted-apps
path: /ko/docs/self-hosted-apps/
title: "자체 호스팅 앱: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: 자체 호스팅 앱
section: 통합
order: 29
updated: 2026-11-21
description: "HYPHA로 인기 있는 자체 호스팅 애플리케이션을 모니터링해요. Nextcloud, Jellyfin, Syncthing, Immich, Gitea와 Forgejo, Matrix Synapse, Home Assistant, Mastodon을 API나 Prometheus 메트릭으로 다뤄요."
lead: 직접 호스팅하는 애플리케이션 여덟 가지를 각각의 기본 인터페이스로 읽어요. 상태, 사용자, 작업 큐, 스토리지, 동기화를 대상으로 하고, 애플리케이션마다 모니터 템플릿과 바로 쓸 수 있는 대시보드를 제공해요.
---
## 한눈에 보기

각 애플리케이션은 가장 직접적인 방법으로 읽어요. Prometheus 메트릭만으로는 핵심이 부족한 경우(Nextcloud, Jellyfin, Syncthing, Immich)에는 API를 쓰고, 나머지는 [OpenMetrics 리더](/ko/docs/generic-collection/)의 프로필을 써요. 모두 S33D 테스트 환경에서 컨테이너로 실행한 실제 소프트웨어로 검증했어요(마지막 열).

| 애플리케이션 | 수집 | 활성화 | 네임스페이스 | 검증 환경 |
|---|---|---|---|---|
| Nextcloud | 프로브: `status.php`와 serverinfo API | `url`을 설정하면 | `nextcloud.*` | Nextcloud 35.0.3(serverinfo 7.0.0) |
| Jellyfin | 프로브: `/health`와 서버 API | `127.0.0.1:8096`에서 자동 | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | 프로브: REST API | `127.0.0.1:8384`에서 자동 | `syncthing.*` | Syncthing 2.1.7(연결된 장치 두 대) |
| Immich | 프로브: 서버 API | `url`을 설정하면 | `immich.*` | Immich 3.4.2 |
| Gitea와 Forgejo | `gitea` 또는 `forgejo` 프로필(`/metrics`) | 선언 필요 | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | `synapse` 프로필(`/_synapse/metrics`) | 선언 필요 | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | `homeassistant` 프로필(`/api/prometheus`) | 선언 필요 | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | `mastodon`과 `mastodon_streaming` 프로필 | 선언 필요 | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6(웹, Sidekiq, 스트리밍) |

프로브는 읽기만 해요. 쓰기도, 작업 시작도, 애플리케이션이 외부 서비스에 접속하게 만드는 호출도 없어요. 키는 에이전트만 읽을 수 있는 파일(`api_key_file`, `token_file`)에 두는 것이 가장 좋아요. 파일은 수집할 때마다 다시 읽으므로, 키를 바꿔도 에이전트를 재시작하지 않고 반영돼요. `hypha-agent check-config`에서는 키가 가려져서 표시돼요.

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

네 프로브는 `instances`를 받아요(한 머신에서 Nextcloud나 Syncthing을 여러 개 실행하는 경우로, 각각 `name`을 붙이고 태그 `instance_name`이 돼요).

## Nextcloud

프로브는 먼저 계정 없이 `status.php`를 읽어요(설치 여부, 유지보수 모드, 데이터베이스 업그레이드 대기, 버전). 그런 다음 **serverinfo** 앱(기본으로 포함되고 활성화돼 있어요)의 API를 읽어요. 가장 간단한 방법은 serverinfo 전용 토큰을 쓰는 거예요. 이 토큰으로는 이 통계에만 접근할 수 있어요.

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

같은 토큰을 `token_file`에 넣어요(헤더 `NC-Token`). 다른 방법으로는 관리자 계정과 앱 비밀번호(`username`, `password`)를 쓸 수 있어요.

- 점검: `nextcloud.can_connect`, `nextcloud.status`(유지보수 모드이거나, 데이터베이스가 `occ upgrade`를 기다리거나, 설치가 끝나지 않았으면 심각(critical). 이때는 serverinfo에 질의하지 않아요).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info`(태그 `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active`(태그 `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type`(`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free`(데이터 폴더의 여유 공간), `nextcloud.database.size`(태그 `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

파일 수와 스토리지 수는 serverinfo가 백그라운드 작업으로 갱신해 두는 값이에요(`occ serverinfo:update-storage-statistics`로 갱신할 수 있어요). 앱 업데이트는 읽지 않아요. 프로브가 serverinfo의 기본값(`skipApps`, `skipUpdate`)을 유지하기 때문에 Nextcloud가 앱 스토어에 질의하는 일은 없어요.

Nextcloud 35(테스트에서 확인했어요)는 OpenMetrics 형식의 `/metrics`도 공개해요(활성 사용자, 세션, 백그라운드 작업). 기본으로는 루프백으로 제한돼 있어요(`config.php`의 `openmetrics_allowed_clients`). 범용 리더로도 읽을 수 있지만, 핵심은 프로브가 다뤄요.

## Jellyfin

키가 없으면 프로브는 `/health`(`Healthy`, `Degraded`, `Unhealthy`)와 공개 버전을 읽어요. API 키(**Dashboard › API Keys**)가 있으면 세션, 라이브러리, 예약된 작업도 읽어요. Jellyfin 12.4는 헤더 `Authorization: MediaBrowser Token="…"`로만 키를 받아요(`X-Emby-Token`과 `?api_key=`는 거부돼요). 에이전트는 이 형식으로 보내요.

- 점검: `jellyfin.can_connect`, `jellyfin.health`(`Degraded`면 경고, `Unhealthy`면 심각(critical)), `jellyfin.scheduled_tasks`(작업의 마지막 실행이 실패하면 경고. 작업 이름과 메시지 포함).
- `jellyfin.healthy`, `jellyfin.info`(`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- 최근 16분 안에 활성이었던 세션: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`, `jellyfin.streams`(태그 `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items`(태그 `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Jellyfin의 `/metrics`(`system.xml`의 `EnableMetrics`)가 공개하는 것은 .NET 런타임과 HTTP 요청 메트릭뿐이에요. 이것도 범용 리더로 읽을 수 있어요.

## Syncthing

키가 없으면 프로브는 `/rest/noauth/health`를 읽어요. GUI 키(**Actions › Settings › GUI › API Key**, 헤더 `X-API-Key`)가 있으면 장치, 연결, 폴더, 오류를 매분 읽어요. `/rest/db/status`는 Syncthing에 부담이 크기 때문에, 프로브는 폴더마다 1분에 한 번만 요청하고 폴더가 100개가 되면 멈춰요.

- 점검: `syncthing.can_connect`, 폴더별 `syncthing.folder`(태그 `folder`, `folder_label`, `folder_type`): 오류(`.stfolder` 마커 누락, 권한, 디스크)면 심각(critical), 파일을 받을 수 없거나 변경 감시기가 실패하면 경고, 일시 중지 상태면 OK. 원격 장치별 `syncthing.device`(태그 `device`, `device_id`(7자)): 연결됨 또는 일시 중지면 OK, 연결 끊김이면 경고이고 마지막으로 확인한 날짜를 표시해요.
- 폴더: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion`(%), `.pull_errors`, `.error`, `syncthing.folders`(태그 `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- 장치: `syncthing.device.connected`, `syncthing.device.last_seen_age`(초, 연결되어 있는 동안은 0), `syncthing.device.transfer.in`과 `.transfer.out`(바이트), `syncthing.devices`(태그 `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info`(`version`).

Syncthing 2.1도 `/metrics`를 공개해요(키 필요). 폴더 상태와 용량이 코드로 나오고, 오류나 빠진 장치는 없어요. REST 프로브는 이것들을 알아보기 쉬운 말로 알려 줘요.

## Immich

키가 없으면 프로브는 `/api/server/ping`과 버전을 읽어요. `server.storage`, `server.statistics`, `job.read` 권한만 가진 API 키(**Account Settings › API Keys**)가 있으면 라이브러리 디스크, 사진과 동영상 수, 작업 큐도 읽어요.

- 점검: `immich.can_connect`, `immich.queues`(큐가 일시 중지됐거나 실패한 작업이 있으면 경고. 큐 이름 포함).
- `immich.storage.size`, `.storage.used`, `.storage.available`(바이트), `immich.storage.usage`(%).
- `immich.assets`와 `immich.usage.by_type`(태그 `type`: `photo`, `video`), `immich.usage`, `immich.users`, 계정별(태그 `user`): `immich.user.usage`, `immich.user.assets`, 할당량이 있으면 `immich.user.quota`, `immich.user.quota_usage`(%).
- `immich.jobs`(태그 `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… 와 `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info`(`version`).

Immich의 Prometheus 메트릭(`IMMICH_TELEMETRY_INCLUDE=all`, 포트 8081과 8082)은 대부분 내부 처리 시간과 큐 활동만 알려 주고, 디스크나 큐 상태는 없어요. 이것도 범용 리더로 읽을 수 있어요. Immich 3.4.2에서 발견한 함정: 기본 수신 주소(`::`) 그대로면 두 포트가 모든 요청에 “잘못된 요청” 오류(HTTP 400)로 응답해요. `IMMICH_HOST=0.0.0.0`으로 설정하면 읽을 수 있어요.

## Gitea와 Forgejo

`app.ini`에 `[metrics] ENABLED = true`를 설정해요(컨테이너에서는 `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true`). `[metrics] TOKEN = …`을 설정했다면 그 토큰을 `bearer_token_file`에 넣어요. Forgejo는 Gitea와 같은 `gitea_*` 패밀리를 공개하므로 `gitea` 프로필과 `forgejo` 프로필은 똑같고, 같은 `gitea.*` 이름이 나와요. 그래서 대시보드와 모니터도 같아요(둘의 구분은 `instance_name`으로 해요).

- `gitea.repositories`, `gitea.users`(태그 `state`: Gitea에서는 `active`, `inactive`), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info`(태그 `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

이 값들은 데이터베이스 개수(게이지)예요. 포지의 상태는 `openmetrics.can_connect`와 웹 인터페이스에 대한 HTTP 신서틱 테스트로 추적해요.

## Matrix Synapse

`homeserver.yaml`에 `enable_metrics: true`와, 루프백에 바인딩한 전용 리스너를 설정해요.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests`(태그 `method`, `servlet`), `synapse.http.responses`(`code`), `synapse.http.response_time`(초, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag`(밀리초, 태그 `name`: `federation_sender`, `appservice_sender`…).
- 페더레이션: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- 사용자: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time`(데이터베이스 연결 대기 시간), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info`(`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Synapse의 공개 상태는 클라이언트 리스너의 `/health`(응답은 `OK`)에 대한 HTTP 신서틱 테스트로도 추적할 수 있어요.

## Home Assistant

`configuration.yaml`에 `prometheus:`를 설정해요(기본 제공 Prometheus 통합). `/api/prometheus` 경로에는 장기 액세스 토큰(**Profile › Security › Long-lived access tokens**)이 필요하고, 이를 `bearer_token_file`에 설정해요.

- 엔티티별(태그 `entity`, `domain`, `friendly_name`): `homeassistant.entity.available`(0 = 사용 불가), `homeassistant.entity.state_changes`.
- 센서: `homeassistant.sensor.temperature`(°C), `.sensor.humidity`(%), `.sensor.battery`(%), `.sensor.power`(W), `.sensor.energy`(kWh), `.sensor.co2`(ppm), `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state`(태그 `state`).
- 온도조절기: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action`(태그 `action`).
- `homeassistant.update.available`(1 = 대기 중인 업데이트가 있음), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

엔티티가 수백 개인 집에서는 대상당 시리즈 2,000개라는 상한을 넘어요(엔티티마다 시리즈가 적어도 두 개). 그럴 때는 항목의 `max_series`를 올리거나, Home Assistant의 Prometheus 통합 설정(`filter`)에서 도메인을 빼 주세요. 다른 패밀리(`homeassistant_sensor_unit_*`, 업데이트 시각)는 `metrics`와 `rename`으로 추가할 수 있어요.

## Mastodon

Mastodon 환경 변수(4.7.6에서 확인): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`에 더해 다음 중 하나를 설정해요. `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true`(웹과 Sidekiq가 각자 `MASTODON_PROMETHEUS_EXPORTER_PORT`, 기본값 9394에서 자기 `/metrics`를 제공해요. 같은 머신에서 실행하면 서비스마다 포트를 따로 써요), 또는 이들을 모아 주는 `bin/prometheus_exporter` 프로세스예요. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true`는 Sidekiq 큐(크기, 지연 시간)를, `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true`는 HTTP 요청을 추가해요. 스트리밍 서버는 아무 설정 없이 자기 포트(4000)에 `/metrics`를 공개해요.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP(상세): `mastodon.http.requests`(태그 `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration`(초 단위 요약: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration`(리버스 프록시의 `X-Request-Start` 헤더 사용).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs`(태그 `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog`와 `.queue.latency`(초, `queue`별), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss`(태그 `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- 스트리밍: `mastodon_streaming.clients`와 `.messages_sent`(태그 `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Puma와 Sidekiq 큐 메트릭은 Mastodon이 일정 간격으로 모아요. 재시작 직후에는 잠시 동안 나타나지 않아요. 공개 상태는 `/health`(응답은 `OK`)와 `/api/v1/streaming/health`에 대한 HTTP 신서틱 테스트로도 추적할 수 있어요.

## 모니터 템플릿

**모니터 › 새 모니터 › 템플릿에서**의 **Applications auto-hébergées**(자체 호스팅 앱) 패밀리:

- **Nextcloud**: 도달 불가, 서비스 중단(유지보수, 업그레이드 대기), 여유 공간(GiB), OPcache 가득 참.
- **Jellyfin**: 도달 불가, 비정상, 예약된 작업 실패, 동시 트랜스코딩.
- **Syncthing**: 도달 불가, 결함이 있는 폴더, 연결이 끊긴 장치, N시간 동안 보이지 않는 장치, 한 시간 뒤처진 폴더.
- **Immich**: 도달 불가, 막힌 작업 큐(일시 중지, 실패), 라이브러리 디스크, 대기 중인 작업.
- **Gitea와 Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: 대상 도달 불가(`instance_name`별). Synapse는 이벤트 처리 지연, 페더레이션 큐, 느린 요청. Home Assistant는 사용 불가 엔티티, 배터리 부족, 업데이트 알림. Mastodon은 Sidekiq 큐 지연, 재시도할 작업, Puma에서 대기 중인 요청.

## 바로 쓸 수 있는 대시보드

**대시보드 › 카탈로그**의 **Applications auto-hébergées**(자체 호스팅 앱) 패밀리: Nextcloud, Jellyfin, Syncthing, Immich, Gitea와 Forgejo, Matrix Synapse, Home Assistant, Mastodon(스트리밍 포함). 한 번 클릭으로 설치할 수 있고, 그 뒤에는 다른 대시보드처럼 편집할 수 있어요.

## 검증한 내용

각 애플리케이션은 S33D 테스트 환경에서 컨테이너로 실행했고, 이를 위해 만든 테스트 계정과 데이터를 썼어요. 먼저 에이전트를 드라이 런 모드로 실행해 읽기를 확인했고, 그다음 테스트 호스트의 0.11 에이전트가 메트릭을 HYPHA로 보냈어요. 바로 쓸 수 있는 대시보드의 모든 점검과 모든 메트릭을 확인했어요. 예외는 `synapse.push.processed`와 `synapse.push.failed`예요(테스트에는 푸시 게이트웨이가 없었어요).

일부러 일으킨 장애는 확인한 뒤 정상으로 되돌렸어요. Nextcloud 유지보수 모드(`nextcloud.status`가 심각(critical)), Jellyfin, Home Assistant, Mastodon의 Sidekiq 중지(심각), 두 번째 Syncthing 중지(`syncthing.can_connect`가 심각이고, 첫 번째 쪽에서는 장치 연결 끊김이 경고로 나오며 마지막 연결 날짜가 표시), `.stfolder` 마커가 없는 Syncthing 폴더(심각), Immich 큐 일시 중지(경고)예요.

실제 설치 환경에서 아직 확인하지 못한 것: Jellyfin 트랜스코딩, Synapse 푸시와 Matrix 서버 두 대 사이의 페더레이션, 엔티티가 수백 개인 Home Assistant 집(테스트에서는 127개), 부하가 걸린 페더레이션 Mastodon, Immich 할당량. Jellyfin의 예약된 작업 실패와 Immich의 작업 실패는 테스트에서 가공한 실제 응답으로만 검증했어요.
