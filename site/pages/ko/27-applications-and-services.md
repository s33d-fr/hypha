---
id: applications
path: /ko/docs/applications-and-services/
title: "애플리케이션과 서비스: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: 애플리케이션과 서비스
section: 통합
order: 27
updated: 2026-11-20
description: "PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS(권한 서버와 Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper, Ceph용 HYPHA 에이전트 전용 프로브의 설정, 권한, 메트릭, 점검이에요."
lead: 각 소프트웨어는 고유 인터페이스(상태 페이지, 관리 소켓, 통계 명령, REST API)를 통해 읽기 전용으로 읽어요.
---
## 기본 원칙

이 프로브들은 다른 통합([시스템, 웹, 메일](/ko/docs/integrations/))과 같은 규칙을 따라요. `auto` 모드에서는 소프트웨어가 평소 주소에서 응답하면 프로브가 저절로 켜져요. 계정, 키, 기본값이 없는 주소가 필요한 프로브는 그것을 설정해야 비로소 시작해요. 소프트웨어를 한 번 확인하고 나면, 응답이 멈출 때 `<name>.can_connect` 점검이 심각(critical) 상태가 돼요. 누적 카운터는 간격별 차이값으로 바뀌어요. 한 프로브의 대상을 여러 개 지정하려면 `instances`를 써요([설정](/ko/docs/configuration/)).

각 프로브에는 [모니터 템플릿](/ko/docs/monitors/)과 바로 쓸 수 있는 대시보드(**대시보드 › 카탈로그**)가 있어요.

## PHP-FPM

에이전트는 풀 소켓에 FastCGI로 직접 접속해 상태 페이지를 읽어요. 웹 서버에서 따로 열어 둘 페이지는 없어요. 설정이 없으면 `/run/php/php*-fpm.sock`과 `/run/php-fpm/*.sock` 소켓을 모두 읽고, 소켓 하나를 풀 하나로 취급해요. 각 풀의 설정에 다음을 써요.

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

메트릭(`pool` 태그): 활성, 유휴, 전체 프로세스 수, 사용 중인 비율(`php_fpm.processes.usage`), 리슨 큐 크기(`php_fpm.listen_queue.size`), 수락된 요청과 느린 요청, `pm.max_children` 상한 도달(`php_fpm.processes.max_reached`). 점검은 `php_fpm.can_connect`와 `php_fpm.can_ping`이에요. 상태 페이지가 없는 풀은 "inactive"로 남고(`hypha-agent status`에 표시돼요), 경보는 울리지 않아요.

## Gunicorn

에이전트는 `/proc`에서 Gunicorn 마스터를 찾아내고(setproctitle이 설치되어 있으면 제목 `gunicorn: master [name]`, 아니면 명령줄의 `--name` 또는 WSGI 모듈), 워커 수를 사용 중인 것과 유휴인 것으로 나눠 세요(`gunicorn.worker_processes`, 태그는 `app`과 `state`). `gunicorn.is_running` 점검은 이미 확인한(또는 `apps`에 적은) 애플리케이션에 마스터나 워커가 남아 있지 않으면 심각 상태가 돼요.

요청 정보는 에이전트가 받는 Gunicorn 고유의 StatsD에서 가져와요.

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Gunicorn의 StatsD 메트릭: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j`(Varnish 6.5 이후 형식과 그 이전 형식 모두)를 읽고, 백엔드 상태는 `varnishadm backend.list -j`로 가져와요. 컨테이너 안의 Varnish나 이름이 있는 인스턴스라면 다음처럼 써요.

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

메트릭: 클라이언트 요청, 캐시 적중, 패스, 미스, 적중률(`varnish.cache_hit_rate`), 객체, 만료와 축출(`varnish.n_lru_nuked`), 버려진 세션, 워커 스레드, 연결, 백엔드별 요청과 실패, 사용 중인 스토리지와 남은 스토리지. 백엔드마다 `varnish.backend_healthy` 점검이 하나씩 있고, 프로브에 실패하면 심각 상태가 돼요. `varnishadm` 시크릿에 접근할 수 없으면 백엔드 상태는 읽지 않고, 나머지는 계속 수집해요.

## Squid

Squid가 자체 포트로 제공하는 캐시 관리자 페이지(`http://127.0.0.1:3128/squid-internal-mgr/counters`와 `info`)를 읽어요. 같은 머신에서는 기본 설정(`http_access allow localhost manager`)이면 충분해요. `cachemgr_passwd`를 설정했다면 `password`로 지정해요.

메트릭: 클라이언트 요청, 적중, 오류, 클라이언트 및 서버와 주고받은 KiB, 적중률(`squid.cachemgr.client_http.hit_rate`), 중단된 요청, 클라이언트, 사용 중인 파일 디스크립터와 최댓값, 스토리지.

## Lighttpd

`mod_status` 페이지(`status.status-url = "/server-status"`)를 `?auto`로 읽어요. 호스트의 80번 포트는 보통 Apache나 nginx가 쓰고 있으므로, 주소를 지정해요.

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

메트릭: 요청 수와 바이트 수(합계와 초당), 활성 및 유휴 연결, 가동 시간.

## Supervisor

Supervisor의 XML-RPC API를 `[unix_http_server]`의 Unix 소켓(`/run/supervisor.sock`, `/var/run/supervisor.sock` 등은 저절로 찾아요) 또는 `[inet_http_server]`(`url: http://127.0.0.1:9001/RPC2`, `username`, `password`)로 읽어요. `/tmp` 아래의 소켓은 에이전트에게 보이지 않아요(systemd 유닛의 `PrivateTmp` 때문이에요). `/run` 아래에 두세요.

프로그램마다 `supervisord.process.status` 점검이 하나씩 있어요. RUNNING은 OK, STARTING은 UNKNOWN, STOPPED는 경고, FATAL, EXITED, BACKOFF는 심각 상태이고, Supervisor가 알려 주는 이유가 함께 표시돼요. 메트릭: 상태별 프로그램 수, 각 프로그램의 가동 시간.

## Fluentd

Fluentd의 `monitor_agent` 플러그인을 써요.

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

플러그인별(`plugin_id`, `type`, `plugin_category` 태그)로 큐에 쌓인 청크와 바이트 수, 버퍼 여유 공간(`fluentd.buffer_available_buffer_space_ratios`), 재시도, 내보낸 레코드와 기록한 레코드 수, 롤백, 느린 플러시를 수집해요. 플러그인마다 이름(`@id`)을 붙이세요. 붙이지 않으면 Fluentd를 다시 시작할 때마다 식별자가 바뀌어요.

## PowerDNS

내장 웹 서버의 API를 API 키로 읽어요(`webserver=yes`, `api=yes`, `api-key=…`). 프로브는 두 가지예요. `powerdns`(권한 서버, 포트 8081)와 `powerdns_recursor`(포트 8082)예요.

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

권한 서버: UDP와 TCP 쿼리, 응답, 지연 시간, 패킷 캐시와 쿼리 캐시(적중률), SERVFAIL, 타임아웃, 손상된 패킷, 큐, 서명. Recursor: 질문, 나가는 쿼리, 지연 시간 구간별 응답, 캐시와 적중률, SERVFAIL, NXDOMAIN, 타임아웃, 동시 쿼리, 지연 시간. `powerdns.authoritative.security_status`와 `powerdns.recursor.security_status` 점검은 PowerDNS가 업그레이드를 권장하면 경고, 해당 버전에 취약점이 있으면 심각 상태가 돼요.

## OpenLDAP

slapd의 `cn=Monitor` 데이터베이스를 읽어요. 연결, 유형별로 시작된 작업과 완료된 작업, 보낸 바이트 수와 엔트리 수, 스레드(`openldap.threads`, 태그는 `status`), 읽기 및 쓰기 대기자, 가동 시간을 수집해요. `monitor` 데이터베이스는 slapd에 선언하고, 에이전트 계정에 읽기 권한을 줘야 해요.

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

관리 포트의 상태(`KC_HEALTH_ENABLED=true`, `/health/ready`, 데이터베이스 포함)와 관리 API를 통한 세션 정보를 읽어요. 세션을 읽으려면 `master` 렐름에 "Service accounts roles"를 켠 기밀 클라이언트를 만들어요. 그 서비스 계정에는 읽을 각 렐름의 `<realm>-realm` 클라이언트가 가진 `view-realm`과 `view-users`를 부여해요.

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

메트릭: `keycloak.health.ready`, 렐름별 및 클라이언트별 활성 세션과 오프라인 세션, 렐름별 사용자 수. 점검은 `keycloak.can_connect`(DOWN이면 심각 상태이고 실패한 점검이 함께 표시돼요)와 `keycloak.admin_api`예요. Keycloak의 JVM 및 HTTP 메트릭은 Prometheus 형식(`/metrics`)으로만 공개돼요. [OpenMetrics 리더](/ko/docs/generic-collection/)로 읽으세요.

## Sonatype Nexus

REST API를 써요. 계정이 없어도 가용성(`/service/rest/v1/status`)과 쓰기 가능 여부(`nexus.writable`, 읽기 전용이면 심각 상태)를 확인해요. 역할에 `nx-metrics-all`과 `nx-blobstores-read`가 있는 계정을 쓰면 시스템 상태 점검(`nexus.health`, 실패한 점검 이름과 함께 경고), JVM 힙, 스레드, 클래스별 HTTP 요청과 응답, 지연 시간, 블롭 스토어의 크기와 남은 공간도 가져와요.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0을 써요. 각 구성 요소(`harbor.component`, 계정 불필요)와 전체(`harbor.status`)의 상태, 버전, 읽기 전용 플래그를 가져와요. 관리자 계정을 쓰면 프로젝트, 리포지토리, 사용 중인 스토리지, 레지스트리 디스크(`harbor.disk.usage`)도 가져와요.

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

`127.0.0.1:2181`에 4글자 명령 `mntr`와 `ruok`를 실행해요. ZooKeeper 3.5부터는 이 명령들을 `4lw.commands.whitelist=mntr,ruok,srvr`에 나열해야 해요(공식 Docker 이미지에서는 `ZOO_4LW_COMMANDS_WHITELIST`). 메트릭: 지연 시간, 처리 대기 중인 요청, 연결, znode, 워치, 임시 노드, 데이터 크기, 파일 디스크립터, 팔로워와 동기화된 팔로워(리더에서), 패킷, 역할(`zookeeper.server_state`). 점검은 `zookeeper.can_connect`와 `zookeeper.ruok`예요.

## Ceph

`ceph status`와 `ceph df`를 JSON으로 실행해요. `ceph` 도구와 읽을 수 있는 키링이 있는 클러스터 노드에서 돌려요. auto 모드에서는 `/etc/ceph/ceph.conf`가 있을 때만 켜져요. 읽기 전용 클라이언트면 충분해요(`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`).

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

메트릭(`ceph_fsid` 태그): 모니터와 쿼럼, up 및 in 상태의 OSD, 상태별 배치 그룹과 active+clean 비율, 용량과 사용량, 처리량과 작업 수, 각 풀의 사용량과 남은 공간. `ceph.overall_status` 점검은 HEALTH_WARN이 경고, HEALTH_ERR이 심각 상태이고, 음소거되지 않은 상태 점검이 함께 표시돼요. 클러스터당 에이전트 하나면 충분해요.
