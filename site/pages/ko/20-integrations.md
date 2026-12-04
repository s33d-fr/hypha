---
id: integrations
path: /ko/docs/integrations/
title: 시스템, 웹, 메일 통합
nav: 시스템, 웹, 메일
section: 통합
order: 20
updated: 2026-12-02
description: "HYPHA 에이전트 통합: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, 인증서, SMART, 센서, 시계, 업데이트, systemd 타이머, VirtualBox, Btrfs, NFS."
lead: 에이전트는 설치된 소프트웨어를 알아보고 Datadog 호환 이름으로 메트릭을 수집해요. 대부분의 통합은 저절로 켜져요.
---
## 동작 방식

- `enabled: auto`: 처음 읽기에 성공하면 통합이 켜져요. 소프트웨어가 없으면 “absent” 상태가 되고, 점검은 하지 않으며, 10분마다 다시 시도해요.
- `enabled: true`는 통합을 강제로 켜고, `enabled: false`는 꺼요.
- 각 통합은 `<name>.can_connect` 점검을 게시하고, 도구가 없어도 에이전트가 망가지지 않아요.
- 각 통합의 상태는 **설정 › 에이전트**에 표시돼요.

설정은 [설정 파일](/ko/docs/configuration/)의 `integrations.<name>` 아래에 써요. 데이터베이스는 전용 페이지가 있어요. [데이터베이스](/ko/docs/databases/)를 참고하세요.

## 웹 서버와 로드 밸런서

| 통합 | 소스 | 주요 메트릭 | 활성화 |
|---|---|---|---|
| `nginx` | `stub_status` 페이지 | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true`와 `url` |
| `apache` | `mod_status`(`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | 자동 |
| `haproxy` | 관리 소켓(`show stat`) 또는 CSV 페이지 | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | 자동 |
| `iis`(Windows) | 성능 카운터 | `iis.requests_per_s`, `iis.current_connections` | 자동 |

nginx에서는 상태 페이지를 루프백에만 열어요.

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

nginx, Apache, HAProxy의 액세스 로그는 도착할 때 파싱돼요. 메서드, 경로, HTTP 코드, 소요 시간, 클라이언트 주소예요. [로그](/ko/docs/logs/#parsing-on-arrival)를 참고하세요.

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn, Supervisor, 그리고 PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper, Ceph에는 전용 프로브가 있어요. [애플리케이션과 서비스](/ko/docs/applications-and-services/)를 참고하세요.

Jenkins, GitHub(와 GitHub Enterprise Cloud), Zot 레지스트리, Odoo는 [CI, 포지, 업무 앱](/ko/docs/ci-forges-and-business-apps/)을 참고하세요.

## DNS

`bind`는 JSON 통계 채널(`statistics-channels { inet 127.0.0.1 port 8053; };`)을 읽고, 없으면 `rndc status`를 써요. 메트릭: 유형별 `bind.queries`, `bind.responses.nxdomain`, `bind.responses.servfail`, 영역별 `bind.zone.serial`, `bind.recursive_clients`.

Pi-hole, AdGuard Home, Unbound, 그리고 Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic에는 전용 페이지가 있어요. [네트워크, 스토리지, 백업](/ko/docs/network-storage-backups/)을 참고하세요.

Freebox와 Livebox(공유기를 읽기 전용으로 조회)와 호스트 방어(수신 대기 포트, 인증 실패, 웹 탐색 시도 감지)에도 전용 페이지가 있어요. [공유기와 방어](/ko/docs/boxes-and-defense/)를 참고하세요.

## 메일

| 통합 | 소스 | 메트릭과 점검 |
|---|---|---|
| `postfix` | `postqueue -j`와 전달 로그 | 큐별 `postfix.queue.size`(active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | 로컬 `/stat` 페이지 | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, 조치별 `rspamd.actions`, `rspamd.connections` |
| `exchange`(Windows) | 성능 카운터 | 전송 저장소별 `exchange.queue.<state>`, `exchange.database.mounted`(와 점검), `exchange.imap.connections`. 포이즌 메시지와 보류된 메시지 점검 |

메일을 처음부터 끝까지 확인하려면(SMTP 배너, IMAP, 보낸 뒤 가져오기, SPF, DKIM, DMARC, 차단 목록) [메일 신서틱 테스트](/ko/docs/synthetics/#mail)를 참고하세요.

## 보안과 접근

- `openvpn`: 상태 파일(서버: 연결된 클라이언트, 클라이언트: 터널 처리량): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. 파일이 10분 동안 갱신되지 않으면 `openvpn.can_connect`가 심각 상태가 돼요.
- `fail2ban`: `fail2ban-client status`를 5분마다 읽어요. jail별 `fail2ban.banned`, `fail2ban.failed`.
- 인증 로그: `sshd`, `sudo`, `su`, `fail2ban` 줄은 도착할 때 분석돼요(`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). “SSH 무차별 대입 공격” 템플릿이 이를 활용해요.
- `ssh`: 인증 없이 SSH 서버의 가용성과 배너를 확인해요(에이전트는 배너를 읽고 자기 배너를 보낸 뒤 연결을 닫아요. 서버 로그에는 인증 전에 닫힌 연결이 남아요). 대상마다 `ssh.can_connect` 점검이 하나씩 있어요. 포트가 응답하지 않거나 SSH로 말하지 않으면 심각, 배너가 `expect_banner`와 맞지 않거나 프로토콜 1을 알리면 경고예요. 메트릭은 `ssh.response_time`이에요. 대상을 지정하기 전에는 꺼져 있어요.

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: Wazuh 매니저의 REST API(포트 55000)를 `readonly` 역할이 있는 API 계정으로 읽어요(`url`, `username`, `password`, 자체 서명 인증서라면 `insecure: true`). 매니저 데몬(`wazuh.manager.daemons`: analysisd, remoted, wazuh-db, modulesd 등이 멈추면 심각), 연결 상태별 에이전트(`wazuh.agents`, `status` 태그), 수신하고 처리하고 버린 이벤트, 기록된 경보, analysisd와 remoted의 큐 사용량, remoted 세션과 바이트 수.
- `suricata`: `eve.json` 파일(기본값 `/var/log/suricata/eve.json`)을 커지는 대로 따라가요. 최신 `stats` 레코드(캡처한 패킷과 버린 패킷, 버린 비율 `suricata.capture.drop_rate`, 디코딩, 플로, TCP, 탐지, 애플리케이션 프로토콜별 플로, 메모리)와 심각도와 조치별로 센 경보(`suricata.alerts`)예요. `suricata.can_read` 점검은 최신 `stats` 레코드가 `stale_after`(5분)보다 오래되면 심각이에요(Suricata가 멈췄거나 `eve-log` 유형에 `stats`가 없을 때). 처음 읽을 때는 파일의 마지막 4 MiB만 읽어요.

## 인증서

`x509`는 호스트에 설치된 인증서를 감시해요. `tls.cert.days_left`와 `tls.cert.expiry` 점검(21일 미만이면 경고, 7일 미만이면 심각)을 한 시간마다 읽어요.

- 기본으로 읽는 경로: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- 디스커버리(`discover`, 기본으로 켜짐): Apache, nginx, Postfix, Dovecot, HAProxy가 선언한 인증서.
- Windows: 컴퓨터 저장소(`stores: [My]`). 더 새로운 인증서로 교체된 것과 만료된 지 30일이 넘은 것은 제외해요.

화면의 **인증서** 페이지에는 에이전트와 신서틱 테스트가 수집한 모든 인증서가 만료가 가까운 순서로 모여 있어요.

## 하드웨어와 시스템

| 통합 | 소스 | 메트릭과 점검 |
|---|---|---|
| `smart` | `smartctl`, 30분마다. 절전 중인 디스크는 깨우지 않아요 | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` 또는 `ntpq`. Windows에서는 `w32tm` | `ntp.offset`, `ntp.in_sync` 점검 |
| `updates` | 패키지 관리자 캐시(`apt update`는 실행하지 않아요), 한 시간마다 읽어요 | `system.updates.pending`, `.security`, `system.reboot_required`. Windows: `windows.updates.pending` 점검 |
| `systemd_timers` | `systemctl` | `systemd.timer` 점검: 마지막 실행이 실패하면 심각, 활성 타이머가 두 주기 동안 실행되지 않았으면 경고 |
| `virtualbox` | 계정의 `VirtualBox.xml`과 프로세스 | `virtualbox.vms.running`, `.total`, 자동 시작 VM의 `virtualbox.vm.running` 점검 |
| `btrfs` | `/sys/fs/btrfs`(오류 카운터: 커널 5.14 이상, 그 이전은 `btrfs device stats`) | 마운트된 파일 시스템별: `btrfs.allocated`, `.used`, 유형(`usage_type`)과 프로파일(`replication_type`)별 `.usage`, `btrfs.unallocated`와 `.unallocated.pct`, `btrfs.device.errors`. `btrfs.health` 점검: 장치가 빠지면 심각, 오류 카운터가 0이 아니면 경고 |
| `nfs` | 클라이언트: `/proc/1/mountstats`, 서버: `/proc/net/rpc/nfsd` | 클라이언트는 마운트별로 작업, 읽고 쓴 바이트, 평균 왕복 시간과 실행 시간, 재전송, 타임아웃, 사용량. `nfs.mount` 점검(`statfs`가 `timeout`(5초) 안에 응답하지 않으면 심각. 마운트 멈춤). 서버는 nfsd 스레드, RPC 호출과 잘못된 호출, 바이트, 버전별 작업, 익스포트. `nfs.server` 점검 |

컨테이너 안의 NFS 서버는 통계를 자기 네트워크 네임스페이스에 보관해요. `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`로 지정하세요. `nfs.mounts`로 추적할 마운트를 패턴으로 제한할 수 있어요.

## 프로세스, 포트, 페이지

특정 통합이 없어도 에이전트는 다음을 점검할 수 있어요.

- 프로세스가 있는지(`checks.processes`): `process.up` 점검과 `process.count` 메트릭.
- HTTP 페이지(`checks.http`)나 TCP 포트(`checks.tcp`)를 호스트의 네트워크에서.

## 나만의 메트릭

에이전트는 `127.0.0.1:8125/udp`에서 DogStatsD 형식의 StatsD를 수신하고, 15초 동안 집계해서 모두 일반 메트릭으로 보내요.

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

이미 OpenMetrics 형식의 메트릭을 게시하는 애플리케이션, 점검 스크립트나 프로그램(플러그인), syslog로 보내는 로그는 [범용 수집](/ko/docs/generic-collection/)을 참고하세요.

카운터(`c`)는 합계가 되고, 게이지(`g`)는 값이 되고, 타이머(`ms`, `h`)는 분포(`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`)가 돼요. OpenTelemetry 메트릭은 [트레이스](/ko/docs/traces/)를 참고하세요.
