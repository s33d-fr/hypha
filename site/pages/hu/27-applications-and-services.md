---
id: applications
path: /hu/docs/applications-and-services/
title: "Alkalmazások és szolgáltatások: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Alkalmazások és szolgáltatások
section: Integrációk
order: 27
updated: 2026-11-20
description: Dedikált HYPHA-ügynöksondák PHP-FPM-hez, Gunicornhoz, Varnishhez, Squidhez, Lighttpd-hez, Supervisorhoz, Fluentdhez, PowerDNS-hez (autoritatív szerver és Recursor), OpenLDAP-hoz, Keycloakhoz, Sonatype Nexushoz, Harborhoz, ZooKeeperhez és Cephhez: beállítások, jogosultságok, metrikák és ellenőrzések.
lead: Minden szoftvert a saját natív felületén keresztül olvasunk (állapotoldal, admin socket, statisztikaparancs, REST API), csak olvasási joggal.
---
## Alapelv

Ezek a sondák ugyanazokat a szabályokat követik, mint a többi integráció ([Rendszer, web és levelezés](/hu/docs/integrations/)): `auto` módban az a sonda, amelynek a szoftvere a szokásos címén válaszol, magától bekapcsol; azok, amelyekhez fiók, kulcs vagy alapértelmezés nélküli cím kell, csak akkor indulnak el, ha megkapják. Miután a szoftvert egyszer láttuk, a `<name>.can_connect` ellenőrzése kritikus lesz, ha nem válaszol többé. A kumulatív számlálók intervallumonkénti különbségekké alakulnak. Egy sonda több célpontját az `instances` kulccsal adod meg ([Konfiguráció](/hu/docs/configuration/)).

Minden sondához tartoznak [monitorsablonok](/hu/docs/monitors/) és egy kész irányítópult (**Irányítópultok › Katalógus**).

## PHP-FPM

Az ügynök közvetlenül FastCGI-n beszél a pool socketjével, és kiolvassa az állapotoldalát: a webszerveren nem kell megnyitni semmilyen oldalt. Beállítások nélkül minden `/run/php/php*-fpm.sock` vagy `/run/php-fpm/*.sock` socketet beolvas, socketenként egy poolt. Az egyes poolok konfigurációjában:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrikák (`pool` címke): aktív, tétlen és összes folyamat, foglaltsági arány (`php_fpm.processes.usage`), figyelési sor (`php_fpm.listen_queue.size`), elfogadott és lassú kérések, a `pm.max_children` korlát elérése (`php_fpm.processes.max_reached`). Ellenőrzések: `php_fpm.can_connect` és `php_fpm.can_ping`. Az a pool, amelyhez nem találunk állapotoldalt, „inactive” marad (a `hypha-agent status` ezt jelzi), riasztás nélkül.

## Gunicorn

Az ügynök a `/proc`-ban ismeri fel a Gunicorn masterfolyamatokat (a címük `gunicorn: master [name]`, ha a setproctitle telepítve van, különben a parancssor `--name` kapcsolója vagy WSGI-modulja), és megszámolja a workereiket, foglaltként vagy tétlenként (`gunicorn.worker_processes`, `app` és `state` címke). Ellenőrzés: `gunicorn.is_running`, kritikus, ha egy már látott (vagy az `apps` között felsorolt) alkalmazásnak nincs masterje vagy nem maradt workere.

A kéréseket a Gunicorn natív StatsD-je adja, az ügynök fogadja őket:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

A Gunicorn StatsD-metrikái: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (a Varnish 6.5 és újabb, valamint a korábbi kimeneti formák), a backendek állapota pedig a `varnishadm backend.list -j` parancson át. Konténerben futó vagy elnevezett példányú Varnishhez:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrikák: klienskérések, cache-találatok, passzok és elvétések, találati arány (`varnish.cache_hit_rate`), objektumok, lejáratok és kiszorítások (`varnish.n_lru_nuked`), eldobott munkamenetek, workerszálak, kapcsolatok, kérések és hibák backendenként, használt és szabad tárhely. Backendenként egy `varnish.backend_healthy` ellenőrzés (kritikus, ha a backend megbukik a próbákon). Ha nincs hozzáférésed a `varnishadm` titkához, a backendek állapotát nem olvassuk, a többi megy tovább.

## Squid

A Squid a saját portján kiszolgált cache manager oldalak (`http://127.0.0.1:3128/squid-internal-mgr/counters` és `info`); magáról a gépről az alapértelmezett konfiguráció (`http_access allow localhost manager`) elég. A `cachemgr_passwd` értékét `password` néven add meg.

Metrikák: klienskérések, találatok, hibák, a kliensekkel és a szerverekkel cserélt KiB, találati arány (`squid.cachemgr.client_http.hit_rate`), megszakított kérések, kliensek, használt és maximális fájlleírók, tárhely.

## Lighttpd

A `mod_status` oldal (`status.status-url = "/server-status"`), `?auto` formában olvasva. Mivel a gazdagép 80-as portja általában az Apache-é vagy az nginxé, a címet meg kell adni:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrikák: kérések és bájtok (összesen, másodpercenként), aktív és tétlen kapcsolatok, üzemidő.

## Supervisor

A Supervisor XML-RPC API-ja, a `[unix_http_server]` Unix socketjén át (magától megtalálja a `/run/supervisor.sock`, `/var/run/supervisor.sock`… helyen) vagy az `[inet_http_server]` szakaszon át (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). A `/tmp` alatti socketet az ügynök nem látja (a systemd-egység `PrivateTmp` beállítása miatt): tedd a `/run` alá.

Programonként egy `supervisord.process.status` ellenőrzés: RUNNING OK, STARTING UNKNOWN, STOPPED figyelmeztetés, FATAL, EXITED és BACKOFF kritikus, az okkal, amelyet a Supervisor megad. Metrikák: programok állapotonként, mindegyik üzemideje.

## Fluentd

A Fluentd `monitor_agent` pluginja:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Pluginenként (`plugin_id`, `type`, `plugin_category` címke): sorban álló chunkok és bájtok, szabad pufferterület (`fluentd.buffer_available_buffer_space_ratios`), újrapróbálkozások, kibocsátott és kiírt rekordok, visszagörgetések, lassú flushek. Nevezd el az összes plugint (`@id`): enélkül az azonosítója a Fluentd minden újraindításakor megváltozik.

## PowerDNS

A beépített webszerver API-ja, az API-kulccsal (`webserver=yes`, `api=yes`, `api-key=…`). Két sonda: `powerdns` (autoritatív szerver, 8081-es port) és `powerdns_recursor` (8082-es port).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritatív szerver: UDP- és TCP-lekérdezések, válaszok, késleltetés, csomag- és lekérdezés-gyorsítótárak (találati arány), SERVFAIL, időtúllépések, sérült csomagok, sor, aláírások. Recursor: kérdések, kimenő lekérdezések, válaszok késleltetési sáv szerint, gyorsítótárak és találati arány, SERVFAIL, NXDOMAIN, időtúllépések, párhuzamos lekérdezések, késleltetés. Ellenőrzések: `powerdns.authoritative.security_status` és `powerdns.recursor.security_status`: figyelmeztetés, ha a PowerDNS frissítést javasol, kritikus, ha a verzió sebezhető.

## OpenLDAP

A slapd `cn=Monitor` adatbázisa: kapcsolatok, megkezdett és befejezett műveletek típusonként, elküldött bájtok és bejegyzések, szálak (`openldap.threads`, `status` címke), olvasásra és írásra várakozók, üzemidő. A `monitor` adatbázist deklarálni kell a slapdban, olvasási joggal az ügynök fiókjának:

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

Az állapot a management porton (`KC_HEALTH_ENABLED=true`, `/health/ready`, az adatbázissal együtt), a munkamenetek pedig az admin API-n át érhetők el. A munkamenetekhez a `master` realm egy bizalmas kliensre van szükség „Service accounts roles” beállítással, amelynek szolgáltatásfiókja megkapja a `view-realm` és a `view-users` jogot minden beolvasott realm `<realm>-realm` kliensén:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrikák: `keycloak.health.ready`, aktív és offline munkamenetek realmenként és kliensenként, felhasználók realmenként. Ellenőrzések: `keycloak.can_connect` (DOWN: kritikus, a hibázó ellenőrzésekkel) és `keycloak.admin_api`. A Keycloak JVM- és HTTP-metrikái csak Prometheus formátumban érhetők el (`/metrics`): olvasd őket az [OpenMetrics-olvasóval](/hu/docs/generic-collection/).

## Sonatype Nexus

REST API: a rendelkezésre állás (`/service/rest/v1/status`) és az írhatóság (`nexus.writable`, kritikus, ha csak olvasható) fiók nélkül is elérhető; olyan fiókkal, amelynek szerepe tartalmazza az `nx-metrics-all` és az `nx-blobstores-read` jogot: a rendszer egészségügyi ellenőrzései (`nexus.health`, figyelmeztetés a hibázó ellenőrzések nevével), JVM-heap, szálak, HTTP-kérések és -válaszok osztályonként, késleltetés, a blobtárolók mérete és szabad helye.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: minden komponens (`harbor.component`, fiók nélkül) és az egész (`harbor.status`) állapota, verzió és a csak olvasható jelző; rendszergazdai fiókkal: projektek, repók, felhasznált tárhely, a registry lemeze (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Az `mntr` és `ruok` négybetűs parancsok a `127.0.0.1:2181` címen. A ZooKeeper 3.5 óta fel kell őket sorolni a `4lw.commands.whitelist=mntr,ruok,srvr` beállításban (a hivatalos Docker-képben `ZOO_4LW_COMMANDS_WHITELIST`). Metrikák: késleltetések, függő kérések, kapcsolatok, znode-ok, watchek, ephemeralok, adatméret, fájlleírók, followerek és szinkronban lévő followerek (a leaderen), csomagok, szerep (`zookeeper.server_state`). Ellenőrzések: `zookeeper.can_connect` és `zookeeper.ruok`.

## Ceph

A `ceph status` és a `ceph df` JSON-ként, egy fürtcsomóponton, ahol megvan a `ceph` eszköz és egy olvasható keyring; auto módban csak akkor, ha létezik az `/etc/ceph/ceph.conf`. Elég egy csak olvasási jogú kliens (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrikák (`ceph_fsid` címke): monitorok és kvórum, up és in állapotú OSD-k, placement groupok állapotonként és az active+clean arány, kapacitás és használat, átbocsátás és műveletek, az egyes poolok használata és szabad helye. Ellenőrzés: `ceph.overall_status`: a HEALTH_WARN figyelmeztetésként, a HEALTH_ERR kritikusként jelenik meg, a nem némított egészségügyi ellenőrzésekkel. Fürtönként egy ügynök elég.
