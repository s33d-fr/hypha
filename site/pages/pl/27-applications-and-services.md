---
id: applications
path: /pl/docs/applications-and-services/
title: "Aplikacje i usługi: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplikacje i usługi
section: Integracje
order: 27
updated: 2026-11-20
description: "Dedykowane sondy agenta HYPHA dla PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (serwer autorytatywny i Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper i Ceph: ustawienia, uprawnienia, metryki i kontrole."
lead: Każde oprogramowanie jest czytane przez swój natywny interfejs (strona statusu, gniazdo administracyjne, polecenie statystyk, REST API), tylko do odczytu.
---
## Zasada

Te sondy stosują zasady pozostałych integracji ([System, WWW i poczta](/pl/docs/integrations/)): w trybie `auto` sonda, której oprogramowanie odpowiada pod zwykłym adresem, włącza się sama; te, które wymagają konta, klucza lub adresu bez wartości domyślnej, startują dopiero po ich podaniu. Gdy oprogramowanie zostało już zobaczone, jego kontrola `<name>.can_connect` przechodzi w stan krytyczny, jeśli przestaje odpowiadać. Liczniki skumulowane stają się różnicami w danym odstępie. Kilka celów jednej sondy deklaruje się przez `instances` ([Konfiguracja](/pl/docs/configuration/)).

Każda sonda ma swoje [szablony monitorów](/pl/docs/monitors/) i gotowy pulpit (**Pulpity › Katalog**).

## PHP-FPM

Agent mówi FastCGI bezpośrednio do gniazda puli i czyta jej stronę statusu: nie trzeba udostępniać żadnej strony w serwerze WWW. Bez ustawień czytane jest każde gniazdo `/run/php/php*-fpm.sock` lub `/run/php-fpm/*.sock`, jedna pula na gniazdo. W konfiguracji każdej puli:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metryki (tag `pool`): procesy aktywne, bezczynne i łączne, udział zajętych (`php_fpm.processes.usage`), kolejka nasłuchu (`php_fpm.listen_queue.size`), żądania przyjęte i wolne, osiągnięty limit `pm.max_children` (`php_fpm.processes.max_reached`). Kontrole `php_fpm.can_connect` i `php_fpm.can_ping`. Pula znaleziona bez strony statusu pozostaje „nieaktywna” (mówi o tym `hypha-agent status`), bez alarmowania.

## Gunicorn

Agent rozpoznaje mastery Gunicorna w `/proc` (tytuł `gunicorn: master [name]`, gdy zainstalowano setproctitle, w przeciwnym razie `--name` lub moduł WSGI z wiersza poleceń) i liczy ich workery, zajęte lub bezczynne (`gunicorn.worker_processes`, tagi `app` i `state`). Kontrola `gunicorn.is_running`: krytyczna, jeśli aplikacja już widziana (lub wymieniona w `apps`) nie ma mastera albo żadnego workera.

Żądania pochodzą z natywnego StatsD Gunicorna, odbieranego przez agenta:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metryki StatsD Gunicorna: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (formy Varnish 6.5 i nowszych oraz wcześniejszych) i kondycja backendów przez `varnishadm backend.list -j`. Dla Varnisha w kontenerze lub nazwanej instancji:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metryki: żądania klientów, trafienia w pamięci podręcznej, pass i pudła, współczynnik trafień (`varnish.cache_hit_rate`), obiekty, wygaśnięcia i eksmisje (`varnish.n_lru_nuked`), odrzucone sesje, wątki robocze, połączenia, żądania i błędy dla każdego backendu, magazyn zajęty i wolny. Jedna kontrola `varnish.backend_healthy` na backend (krytyczna, gdy nie przechodzi swoich sond). Bez dostępu do sekretu `varnishadm` kondycja backendów nie jest czytana, a reszta działa dalej.

## Squid

Strony cache managera serwowane przez Squid na jego własnym porcie (`http://127.0.0.1:3128/squid-internal-mgr/counters` i `info`); konfiguracja domyślna (`http_access allow localhost manager`) wystarcza z samej maszyny. `cachemgr_passwd` podaje się jako `password`.

Metryki: żądania klientów, trafienia, błędy, KiB wymieniane z klientami i serwerami, współczynnik trafień (`squid.cachemgr.client_http.hit_rate`), żądania przerwane, klienci, deskryptory plików użyte i maksymalne, magazyn.

## Lighttpd

Strona `mod_status` (`status.status-url = "/server-status"`), czytana jako `?auto`. Ponieważ port 80 hosta zwykle należy do Apache lub nginx, adres podaje się jawnie:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metryki: żądania i bajty (sumy, na sekundę), połączenia aktywne i bezczynne, czas działania.

## Supervisor

API XML-RPC Supervisora, przez gniazdo Unix z `[unix_http_server]` (znajdowane samo pod `/run/supervisor.sock`, `/var/run/supervisor.sock`…) lub `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Gniazdo pod `/tmp` jest niewidoczne dla agenta (`PrivateTmp` jego jednostki systemd): umieść je pod `/run`.

Jedna kontrola `supervisord.process.status` na program: RUNNING OK, STARTING UNKNOWN, STOPPED ostrzeżenie, FATAL, EXITED i BACKOFF stan krytyczny, z przyczyną podaną przez Supervisora. Metryki: programy według stanu, czas działania każdego.

## Fluentd

Wtyczka `monitor_agent` Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Dla każdej wtyczki (tagi `plugin_id`, `type`, `plugin_category`): chunki i bajty w kolejce, wolne miejsce w buforze (`fluentd.buffer_available_buffer_space_ratios`), ponowienia, rekordy wyemitowane i zapisane, rollbacki, wolne flushe. Nazwij każdą wtyczkę (`@id`): bez tego jej identyfikator zmienia się przy każdym restarcie Fluentd.

## PowerDNS

API wbudowanego serwera WWW, z kluczem API (`webserver=yes`, `api=yes`, `api-key=…`). Dwie sondy: `powerdns` (serwer autorytatywny, port 8081) i `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Serwer autorytatywny: zapytania UDP i TCP, odpowiedzi, opóźnienie, pamięci podręczne pakietów i zapytań (współczynnik trafień), SERVFAIL, przekroczenia czasu, pakiety uszkodzone, kolejka, sygnatury. Recursor: pytania, zapytania wychodzące, odpowiedzi według przedziału opóźnienia, pamięci podręczne i współczynnik trafień, SERVFAIL, NXDOMAIN, przekroczenia czasu, zapytania współbieżne, opóźnienie. Kontrole `powerdns.authoritative.security_status` i `powerdns.recursor.security_status`: ostrzeżenie, gdy PowerDNS zaleca aktualizację, stan krytyczny, gdy wersja jest podatna.

## OpenLDAP

Baza `cn=Monitor` slapd: połączenia, operacje zainicjowane i zakończone według typu, bajty i wpisy wysłane, wątki (`openldap.threads`, tag `status`), oczekujący na odczyt i zapis, czas działania. Baza `monitor` musi być zadeklarowana w slapd z prawem odczytu dla konta agenta:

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

Kondycja na porcie zarządzania (`KC_HEALTH_ENABLED=true`, `/health/ready`, z bazą danych) i sesje przez API administracyjne. Dla sesji potrzebny jest klient poufny realmu `master` z „Service accounts roles”, którego konto usługi ma `view-realm` i `view-users` klienta `<realm>-realm` każdego czytanego realmu:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metryki: `keycloak.health.ready`, sesje aktywne i offline według realmu i klienta, użytkownicy według realmu. Kontrole `keycloak.can_connect` (DOWN: krytyczna, z nazwami kontroli w błędzie) i `keycloak.admin_api`. Metryki JVM i HTTP Keycloak są publikowane wyłącznie w formacie Prometheus (`/metrics`): czytaj je [czytnikiem OpenMetrics](/pl/docs/generic-collection/).

## Sonatype Nexus

REST API: dostępność (`/service/rest/v1/status`) i możliwość zapisu (`nexus.writable`, krytyczna, gdy tylko do odczytu) bez konta; z kontem, którego rola ma `nx-metrics-all` i `nx-blobstores-read`: kontrole kondycji systemu (`nexus.health`, ostrzeżenie z nazwami kontroli w błędzie), sterta JVM, wątki, żądania i odpowiedzi HTTP według klasy, opóźnienie, rozmiar i wolne miejsce blob store'ów.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: kondycja każdego komponentu (`harbor.component`, konto niepotrzebne) i całości (`harbor.status`), wersja i flaga tylko do odczytu; z kontem administratora: projekty, repozytoria, zużyty magazyn, dysk rejestru (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Czteroliterowe polecenia `mntr` i `ruok` na `127.0.0.1:2181`. Od ZooKeepera 3.5 muszą być wymienione w `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` w oficjalnym obrazie Docker). Metryki: opóźnienia, żądania oczekujące, połączenia, znody, watche, efemeryczne, rozmiar danych, deskryptory plików, followerzy i zsynchronizowani followerzy (na liderze), pakiety, rola (`zookeeper.server_state`). Kontrole `zookeeper.can_connect` i `zookeeper.ruok`.

## Ceph

`ceph status` i `ceph df` jako JSON, na węźle klastra z narzędziem `ceph` i czytelnym keyringiem; w trybie auto tylko gdy istnieje `/etc/ceph/ceph.conf`. Wystarczy klient tylko do odczytu (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metryki (tag `ceph_fsid`): monitory i kworum, OSD-y up i in, grupy umieszczania (placement groups) według stanu i udział active+clean, pojemność i zajętość, przepustowość i operacje, zajętość i wolne miejsce każdej puli. Kontrola `ceph.overall_status`: HEALTH_WARN jako ostrzeżenie, HEALTH_ERR jako stan krytyczny, z niewyciszonymi kontrolami kondycji. Wystarczy jeden agent na klaster.
