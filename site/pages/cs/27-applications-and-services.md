---
id: applications
path: /cs/docs/applications-and-services/
title: "Aplikace a služby: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplikace a služby
section: Integrace
order: 27
updated: 2026-11-20
description: "Specializované sondy agenta HYPHA pro PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (autoritativní server i Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper a Ceph: nastavení, oprávnění, metriky a kontroly."
lead: Každý software se čte přes své nativní rozhraní (stavová stránka, administrátorský socket, příkaz se statistikami, REST API), pouze pro čtení.
---
## Princip

Tyto sondy se řídí pravidly ostatních integrací ([Systém, web a pošta](/cs/docs/integrations/)): v režimu `auto` se sonda, jejíž software odpovídá na obvyklé adrese, zapne sama. Sondy, které potřebují účet, klíč nebo adresu bez výchozí hodnoty, se spustí teprve poté, co je dostanou. Jakmile byl software spatřen, kontrola `<name>.can_connect` přejde do kritického stavu, pokud přestane odpovídat. Kumulativní čítače se převádějí na rozdíly za interval. Několik cílů jedné sondy se deklaruje pomocí `instances` ([Konfigurace](/cs/docs/configuration/)).

Každá sonda má své [šablony monitorů](/cs/docs/monitors/) a hotový řídicí panel (**Řídicí panely › Katalog**).

## PHP-FPM

Agent mluví FastCGI přímo se socketem poolu a čte jeho stavovou stránku, takže ve webovém serveru není třeba otevírat žádnou stránku. Bez nastavení se čte každý socket `/run/php/php*-fpm.sock` nebo `/run/php-fpm/*.sock`, jeden pool na socket. V konfiguraci každého poolu:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metriky (štítek `pool`): aktivní, nečinné a celkové procesy, podíl vytížených (`php_fpm.processes.usage`), délka fronty naslouchání (`php_fpm.listen_queue.size`), přijaté a pomalé požadavky, dosažení limitu `pm.max_children` (`php_fpm.processes.max_reached`). Kontroly `php_fpm.can_connect` a `php_fpm.can_ping`. Pool nalezený bez stavové stránky zůstane „neaktivní“ (uvádí to `hypha-agent status`), bez výstrahy.

## Gunicorn

Agent rozpozná hlavní procesy Gunicornu v `/proc` (název `gunicorn: master [name]`, je-li nainstalován setproctitle, jinak `--name` nebo modul WSGI z příkazového řádku) a spočítá jejich workery, vytížené nebo nečinné (`gunicorn.worker_processes`, štítky `app` a `state`). Kontrola `gunicorn.is_running`: kritická, pokud aplikace, která už byla spatřena (nebo je uvedena v `apps`), nemá žádný hlavní proces nebo už nemá žádný worker.

Požadavky pocházejí z nativního StatsD Gunicornu, který agent přijímá:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metriky StatsD Gunicornu: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (tvary Varnishe 6.5 a novějších i starších) a stav backendů přes `varnishadm backend.list -j`. Pro Varnish v kontejneru nebo pojmenovanou instanci:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metriky: požadavky klientů, zásahy mezipaměti, průchody (pass) a minutí, poměr zásahů (`varnish.cache_hit_rate`), objekty, vypršení a vytlačení (`varnish.n_lru_nuked`), zahozené relace, pracovní vlákna, spojení, požadavky a selhání podle backendu, využité a volné úložiště. Jedna kontrola `varnish.backend_healthy` na backend (kritická, když neprochází svými sondami). Bez přístupu k tajemství `varnishadm` se stav backendů nečte a zbytek pokračuje.

## Squid

Stránky správce mezipaměti, které Squid poskytuje na vlastním portu (`http://127.0.0.1:3128/squid-internal-mgr/counters` a `info`). Výchozí konfigurace (`http_access allow localhost manager`) stačí přímo z daného stroje. `cachemgr_passwd` se zadává jako `password`.

Metriky: požadavky klientů, zásahy, chyby, KiB vyměněné s klienty a servery, poměr zásahů (`squid.cachemgr.client_http.hit_rate`), přerušené požadavky, klienti, využité a maximální popisovače souborů, úložiště.

## Lighttpd

Stránka `mod_status` (`status.status-url = "/server-status"`), čtená jako `?auto`. Protože port 80 hostitele obvykle patří Apachi nebo nginxu, adresa se zadává:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metriky: požadavky a bajty (součty, za sekundu), aktivní a nečinná spojení, doba běhu.

## Supervisor

API XML-RPC Supervisoru přes unixový socket `[unix_http_server]` (nalezený sám na `/run/supervisor.sock`, `/var/run/supervisor.sock`…) nebo přes `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Socket pod `/tmp` agent nevidí (`PrivateTmp` jeho jednotky systemd), proto jej umístěte pod `/run`.

Jedna kontrola `supervisord.process.status` na program: RUNNING OK, STARTING UNKNOWN, STOPPED upozornění, FATAL, EXITED a BACKOFF kritická, s důvodem, který uvádí Supervisor. Metriky: programy podle stavu, doba běhu každého z nich.

## Fluentd

Plugin `monitor_agent` Fluentdu:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Na každý plugin (štítky `plugin_id`, `type`, `plugin_category`): zařazené bloky (chunks) a bajty ve frontě, volné místo v bufferu (`fluentd.buffer_available_buffer_space_ratios`), opakování, odeslané a zapsané záznamy, rollbacky, pomalé vyprázdnění bufferu. Každý plugin pojmenujte (`@id`), jinak se jeho identifikátor mění při každém restartu Fluentdu.

## PowerDNS

API vestavěného webového serveru s klíčem API (`webserver=yes`, `api=yes`, `api-key=…`). Dvě sondy: `powerdns` (autoritativní server, port 8081) a `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritativní server: dotazy UDP a TCP, odpovědi, latence, mezipaměti paketů a dotazů (poměr zásahů), SERVFAIL, vypršení časového limitu, poškozené pakety, fronta, podpisy. Recursor: otázky, odchozí dotazy, odpovědi podle pásma latence, mezipaměti a poměr zásahů, SERVFAIL, NXDOMAIN, vypršení časového limitu, souběžné dotazy, latence. Kontroly `powerdns.authoritative.security_status` a `powerdns.recursor.security_status`: upozornění, když PowerDNS doporučuje aktualizaci, kritická, když je verze zranitelná.

## OpenLDAP

Databáze `cn=Monitor` démona slapd: spojení, zahájené a dokončené operace podle typu, odeslané bajty a položky, vlákna (`openldap.threads`, štítek `status`), čekající na čtení a zápis, doba běhu. Databáze `monitor` musí být ve slapd deklarována s přístupem pro čtení pro účet agenta:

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

Stav zdraví na portu správy (`KC_HEALTH_ENABLED=true`, `/health/ready`, včetně databáze) a relace přes administrátorské API. Pro relace je třeba důvěrný klient (confidential client) realmu `master` s „Service accounts roles“, jehož servisní účet má `view-realm` a `view-users` klienta `<realm>-realm` každého čteného realmu:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metriky: `keycloak.health.ready`, aktivní a offline relace podle realmu a klienta, uživatelé podle realmu. Kontroly `keycloak.can_connect` (DOWN: kritická, s uvedením selhávajících kontrol) a `keycloak.admin_api`. Metriky JVM a HTTP Keycloaku se publikují jen ve formátu Prometheus (`/metrics`): čtěte je [čtečkou OpenMetrics](/cs/docs/generic-collection/).

## Sonatype Nexus

REST API: dostupnost (`/service/rest/v1/status`) a zapisovatelnost (`nexus.writable`, kritická, je-li jen pro čtení) bez účtu. S účtem, jehož role má `nx-metrics-all` a `nx-blobstores-read`: kontroly zdraví systému (`nexus.health`, upozornění se jmény selhávajících kontrol), halda JVM, vlákna, požadavky a odpovědi HTTP podle třídy, latence, velikost a volné místo úložišť blobů.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: stav každé komponenty (`harbor.component`, bez účtu) i celku (`harbor.status`), verze a příznak jen pro čtení. S účtem správce: projekty, repozitáře, spotřebované úložiště, disk registru (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Čtyřpísmenné příkazy `mntr` a `ruok` na `127.0.0.1:2181`. Od ZooKeeperu 3.5 musí být uvedeny v `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` v oficiálním obrazu Dockeru). Metriky: latence, nevyřízené požadavky, spojení, znody, watche, efemerní znody, velikost dat, popisovače souborů, followeři a synchronizovaní followeři (na leaderovi), pakety, role (`zookeeper.server_state`). Kontroly `zookeeper.can_connect` a `zookeeper.ruok`.

## Ceph

`ceph status` a `ceph df` jako JSON, na uzlu clusteru s nástrojem `ceph` a čitelným svazkem klíčů. V režimu auto jen tehdy, když existuje `/etc/ceph/ceph.conf`. Stačí klient jen pro čtení (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metriky (štítek `ceph_fsid`): monitory a kvorum, OSD up a in, placement groups podle stavu a podíl active+clean, kapacita a využití, propustnost a operace, využití a dostupné místo každého poolu. Kontrola `ceph.overall_status`: HEALTH_WARN jako upozornění, HEALTH_ERR jako kritická, s neztlumenými kontrolami zdraví. Stačí jeden agent na cluster.
