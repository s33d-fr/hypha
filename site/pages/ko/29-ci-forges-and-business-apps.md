---
id: ci-forges
path: /ko/docs/ci-forges-and-business-apps/
title: "CI, 포지, 레지스트리, 업무 앱: Jenkins, GitHub, Zot, Odoo"
nav: CI, 포지, 업무 앱
section: 통합
order: 29
updated: 2026-11-21
description: "Jenkins(JSON API), GitHub와 GitHub Enterprise Cloud(읽기 전용 커넥터), Zot OCI 레지스트리(메트릭 확장), Odoo(상태, 버전, 워커)용 HYPHA 에이전트 통합이에요. 설정, 권한, 메트릭, 점검, 모니터 템플릿을 설명해요."
lead: 실패하는 빌드, 늘어나는 큐, 빨갛게 변한 워크플로, 레지스트리와 ERP를 에이전트가 읽기 전용으로 감시해요.
---
## 기본 원칙

이 통합들은 다른 통합([애플리케이션과 서비스](/ko/docs/applications-and-services/))과 같은 규칙을 따라요. `auto` 모드에서는 소프트웨어가 평소 주소에서 응답하면 프로브가 저절로 켜져요. 설정에 주소나 계정을 쓰면 그것이 의사 표시가 되고, 실패는 첫 실행부터 보고돼요. 소프트웨어를 한 번 확인하고 나면, 응답이 멈출 때 `<name>.can_connect` 점검이 심각 상태가 돼요. 여러 대상은 `instances`로 선언해요([설정](/ko/docs/configuration/)). 아무것도 쓰지 않아요. 빌드를 시작하지도, 워크플로를 다시 실행하지도, 이미지를 푸시하지도, Odoo 데이터베이스를 열지도 않아요.

각 통합에는 [모니터 템플릿](/ko/docs/monitors/)(패밀리 “CI et forges”, “Dépôts et registres”, “Applications métier”)과 바로 쓸 수 있는 대시보드(**대시보드 › 카탈로그**)가 있어요.

## Jenkins

에이전트는 60초마다 Jenkins JSON API를 읽어요. `/api/json`(작업과 최신 빌드, 폴더와 멀티브랜치 프로젝트는 3단계까지), `/queue/api/json`(빌드 큐), `/computer/api/json`(실행기와 노드), 그리고 Metrics 플러그인이 설치돼 있으면 그 상태 점검이에요. `auto` 모드에서는 `127.0.0.1:8080`에서 Jenkins가 응답하면(`X-Jenkins` 헤더) 프로브가 켜져요.

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

계정 권한(매트릭스 전략): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. 선택 사항: Metrics 플러그인의 상태 점검용 **Metrics/HealthCheck**. 노드의 여유 공간과 응답 시간용 **Agent/Connect**(Jenkins는 이 권한이 있어야만 보여 줘요). Agent/Connect는 빌드 에이전트 연결도 허용해요. 노드 디스크 공간이 그 위험보다 중요할 때만 부여하세요.

| 메트릭 | 의미 |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | 추적 중인 작업, 마지막 빌드 실패, 불안정, 비활성, 실행 중 |
| `jenkins.job.health`(`job`) | 작업 상태(0에서 100, Jenkins의 날씨 아이콘) |
| `jenkins.job.last_build.duration`(`job`) | 마지막으로 완료된 빌드의 소요 시간(초) |
| `jenkins.job.last_success.age`(`job`) | 마지막으로 성공한 빌드 이후 경과 시간 |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | 빌드 큐: 대기 중, 차단됨, 실행 가능, “stuck” 표시가 붙은 것, 가장 오래된 것의 대기 시간 |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | 실행기, 사용 중, 유휴, 사용 비율(%) |
| `jenkins.nodes.total`, `.offline`, `jenkins.node.offline`, `.executors`(`node`) | 노드와 오프라인 노드 |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time`(`node`) | 노드의 여유 공간과 응답 시간(Agent/Connect 권한 필요) |
| `jenkins.health_check`(`check`) | Metrics 플러그인 점검(1은 정상, 0은 실패) |
| `jenkins.quieting_down` | 종료를 준비하는 동안 1 |

점검: `jenkins.can_connect`. 작업별 `jenkins.job.status`(마지막 빌드가 실패하면 CRIT, 불안정하거나 중단되면 WARN. 한 번도 빌드되지 않았거나 비활성인 작업은 판정하지 않아요). 노드별 `jenkins.node.status`(오프라인이면 CRIT, 관리자가 오프라인으로 돌렸으면 WARN). `jenkins.queue`(Jenkins가 빌드를 stuck으로 표시하면 WARN. 이유로 해당 레이블을 가진 노드가 없다는 점 등이 함께 표시돼요). `jenkins.health`(Metrics 플러그인 점검이 실패하면 CRIT, 종료를 준비하는 동안은 WARN).

템플릿: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. 바로 쓸 수 있는 대시보드: **Jenkins**.

Jenkins 2.580.2 LTS(이미지 `jenkins/jenkins:lts-jdk21`, Folders와 Metrics 플러그인)에서 위 권한을 가진 계정으로 검증했어요. 성공, 실패, 불안정, 중첩된 작업, 레이블에 맞는 노드가 없어 멈춘 빌드, 한 번도 연결되지 않은 노드(CRIT), Jenkins 중지(CRIT, 이후 정상으로 복귀)를 확인했어요.

## GitHub

**github.com** 또는 **GitHub Enterprise Cloud**(`*.ghe.com`)에 접속하는 읽기 전용 커넥터예요. [클라우드 커넥터](/ko/docs/cloud/)와 같은 구조로, 에이전트 하나가 폴링하고 그 메트릭에는 해당 에이전트의 이름이 붙어요. `interval`마다(기본값 5분), 이름을 지정한 리포지토리별로 다음을 가져와요.

- 기본 브랜치(6시간마다 다시 읽어요).
- 최근 GitHub Actions 실행 100건: 기본 브랜치에서 각 워크플로의 마지막으로 완료된 실행(풀 리퀘스트와 태그는 제외), 대기 중인 실행과 실행 중인 실행.
- 허용된 토큰이 있으면 열려 있는 Dependabot, 코드 스캔, 시크릿 스캔 경고(종류별로 최대 100건).
- API 할당량(`/rate_limit`. 할당량에 포함되지 않아요).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

토큰이 없으면 공개 리포지토리만 읽을 수 있고, GitHub는 머신의 공개 주소에 **시간당 60건의 요청**을 허용해요(리포지토리마다, 폴링마다 2건). 그래서 간격은 최소 5분이고, 이름을 지정한 리포지토리가 이 할당량을 넘을 것 같으면 에이전트가 경고해요. 토큰이 있으면(시간당 5,000건) 최소 1분이에요. 권장하는 토큰은 추적할 리포지토리로 한정한 **세분화된 토큰(fine-grained token)** 이고 읽기 전용이에요. **Actions**, **Metadata**, 그리고 경고용으로 **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**를 부여해요. 토큰으로 읽을 수 없는 종류의 경고는 건너뛰고, `github.can_connect` 메시지에 이름이 나와요.

| 메트릭 | 의미 |
|---|---|
| `github.workflows.failing`(`repo`) | 기본 브랜치의 최신 실행이 실패한 워크플로 |
| `github.workflow.run.duration`(`repo`, `workflow`) | 마지막으로 완료된 실행의 소요 시간 |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age`(`repo`) | 대기 중인 실행, 실행 중인 실행, 가장 오래된 대기 실행의 대기 시간(초) |
| `github.dependabot.alerts`, `github.code_scanning.alerts`(`repo`, `severity`) | 심각도별(critical, high, medium, low) 열려 있는 경고 |
| `github.secret_scanning.alerts`(`repo`) | 노출된 시크릿, 열려 있는 경고 |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API 할당량 |

점검: `github.can_connect`. 워크플로별 `github.workflow.status`(실패하거나 시간 초과면 CRIT, 취소되었거나 작업을 기다리면 WARN). 리포지토리별 `github.security`(critical 경고나 노출된 시크릿이 열려 있으면 CRIT, high 경고면 WARN). `github.rate_limit`(할당량의 10 % 미만이면 WARN, 소진되면 CRIT). GitHub 자체 워크플로(Dependabot, 종속성 그래프)는 경로로 표시돼요(`dependabot/update-graph`).

템플릿: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. 바로 쓸 수 있는 대시보드: **GitHub**.

토큰 없이 공개 리포지토리로, 공개된 github.com API에서 검증했어요(성공한 워크플로, Dependabot 동적 워크플로). 토큰, 보안 경고, GitHub Enterprise Cloud는 GitHub REST API 문서(버전 2022-11-28)와 그 응답 형식을 따르고 에이전트 테스트에서 재현했지만, 실제 계정에서는 아직 읽어 보지 못했어요.

## Zot

[Zot](https://zotregistry.dev) OCI 레지스트리는 `metrics` 확장을 통해 Prometheus 형식으로 메트릭을 공개해요(전체 이미지. “minimal” 이미지에는 없어요). Zot의 `config.json`에 다음을 써요.

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

그다음 [OpenMetrics 리더](/ko/docs/prometheus-software/)의 `zot` 프로필을 써요.

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| 메트릭 | 의미 |
|---|---|
| `zot.http.requests`(`code`, `method`) | 초당 요청 수 |
| `zot.http.latency`(`method`) | 지연 시간(히스토그램: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads`(`repo`) | 초당 이미지 다운로드와 업로드 |
| `zot.repo.storage`(`repo`) | 리포지토리별 사용 공간(바이트) |
| `zot.storage.lock_latency`(`locktype`) | 스토리지 락 대기(히스토그램) |
| `zot.gc.duration` | 스토리지 가비지 컬렉션(서머리) |
| `zot.scheduler.queue`(`priority`), `zot.scheduler.workers`(`state`), `.workers_total`, `zot.scheduler.generators` | 백그라운드 작업: 큐, 사용 중이거나 유휴인 워커 |

템플릿: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. 바로 쓸 수 있는 대시보드: **Zot**.

Zot v2.1.23(이미지 `zot-linux-amd64`, 컨테이너 안)에서 검증했어요. 이미지 푸시 후 풀, 레지스트리 중지(`openmetrics.can_connect`가 CRIT, 이후 정상으로 복귀)를 확인했어요.

## Odoo

에이전트는 30초마다 계정 없이 Odoo(17 이상)를 읽어요.

- `/web/health`. Odoo 18부터는 `?db_server_status=1`로 PostgreSQL 서버가 응답하는지도 확인해요. 실패하면 “fail”이 돌아와요.
- XML-RPC(`/xmlrpc/2/common`, `version` 메서드)로 가져온 버전. XML-RPC가 비활성화됐거나 제거됐으면 `/web/webclient/version_info`로 대신해요.
- 각각의 응답 시간.
- URL이 머신 자신을 가리킬 때: `/proc`에 있는 Odoo 프로세스(마스터 또는 스레드형 서버, 워커, 실시간 알림용 gevent 프로세스)와 상주 메모리. `setproctitle`이 설치돼 있으면 HTTP 워커와 cron 워커를 구분해요. 없으면(공식 이미지) 둘 다 “worker”예요.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| 메트릭 | 의미 |
|---|---|
| `odoo.response_time`(`endpoint`: `health`, `xmlrpc`, `version_info`) | 응답 시간(밀리초) |
| `odoo.database.reachable` | Odoo의 PostgreSQL 서버가 응답하면 1(Odoo 18 이상) |
| `odoo.processes`, `odoo.processes.memory`(`role`: `main`, `worker`, `http`, `cron`, `gevent`) | 역할별 프로세스와 상주 메모리 |
| `odoo.workers` | 실행 중인 워커(멀티 프로세스 모드, `workers` > 0) |

점검: `odoo.can_connect`(버전 포함)와 `odoo.health`(`/web/health`가 “fail”을 돌려주면 CRIT). PostgreSQL 자체는 [PostgreSQL 통합](/ko/docs/databases/)이 따라가요.

템플릿: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. 바로 쓸 수 있는 대시보드: **Odoo**.

Odoo 19.0(공식 이미지 `odoo:19`, HTTP 워커 2개와 cron 1개의 멀티 프로세스 모드, PostgreSQL 17)에서 검증했어요. XML-RPC로 버전 읽기, 프로세스 5개(마스터, 워커 3개, gevent) 확인, 데이터베이스 연결 금지(`odoo.health`가 CRIT, 이후 정상으로 복귀), Odoo 중지(CRIT)를 확인했어요.
