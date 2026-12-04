---
id: applications
path: /sk/docs/applications-and-services/
title: "Aplikácie a služby: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplikácie a služby
section: Integrácie
order: 27
updated: 2026-11-20
description: "Špecializované sondy agenta HYPHA pre PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (autoritatívny server aj Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper a Ceph: nastavenia, oprávnenia, metriky a kontroly."
lead: Každý softvér sa číta cez svoje natívne rozhranie (stavová stránka, administrátorský socket, príkaz so štatistikami, REST API), iba na čítanie.
---
## Princíp

Tieto sondy sa riadia pravidlami ostatných integrácií ([Systém, web a pošta](/sk/docs/integrations/)): v režime `auto` sa sonda, ktorej softvér odpovedá na zvyčajnej adrese, zapne sama. Sondy, ktoré potrebujú účet, kľúč alebo adresu bez predvolenej hodnoty, sa spustia až potom, čo ich dostanú. Keď bol softvér zaznamenaný, kontrola `<name>.can_connect` prejde do kritického stavu, ak prestane odpovedať. Kumulatívne počítadlá sa prevádzajú na rozdiely za interval. Viac cieľov jednej sondy sa deklaruje pomocou `instances` ([Konfigurácia](/sk/docs/configuration/)).

Každá sonda má svoje [šablóny monitorov](/sk/docs/monitors/) a hotový prístrojový panel (**Prístrojové panely › Katalóg**).

## PHP-FPM

Agent hovorí FastCGI priamo so socketom poolu a číta jeho stavovú stránku, takže vo webovom serveri netreba otvárať žiadnu stránku. Bez nastavení sa číta každý socket `/run/php/php*-fpm.sock` alebo `/run/php-fpm/*.sock`, jeden pool na socket. V konfigurácii každého poolu:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metriky (štítok `pool`): aktívne, nečinné a celkové procesy, podiel vyťažených (`php_fpm.processes.usage`), dĺžka fronty počúvania (`php_fpm.listen_queue.size`), prijaté a pomalé požiadavky, dosiahnutie limitu `pm.max_children` (`php_fpm.processes.max_reached`). Kontroly `php_fpm.can_connect` a `php_fpm.can_ping`. Pool nájdený bez stavovej stránky zostane „neaktívny“ (hlási to `hypha-agent status`), bez výstrahy.

## Gunicorn

Agent rozpozná hlavné procesy Gunicornu v `/proc` (názov `gunicorn: master [name]`, ak je nainštalovaný setproctitle, inak `--name` alebo modul WSGI z príkazového riadka) a spočíta ich workery, vyťažené alebo nečinné (`gunicorn.worker_processes`, štítky `app` a `state`). Kontrola `gunicorn.is_running`: kritická, ak aplikácia, ktorá už bola zaznamenaná (alebo je uvedená v `apps`), nemá žiadny hlavný proces alebo už nemá žiadny worker.

Požiadavky pochádzajú z natívneho StatsD Gunicornu, ktorý agent prijíma:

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

`varnishstat -j` (tvary Varnishu 6.5 a novších aj starších) a stav backendov cez `varnishadm backend.list -j`. Pre Varnish v kontajneri alebo pomenovanú inštanciu:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metriky: požiadavky klientov, zásahy vyrovnávacej pamäte, prechody (pass) a minutia, pomer zásahov (`varnish.cache_hit_rate`), objekty, vypršania a vytlačenia (`varnish.n_lru_nuked`), zahodené relácie, pracovné vlákna, spojenia, požiadavky a zlyhania podľa backendu, využité a voľné úložisko. Jedna kontrola `varnish.backend_healthy` na backend (kritická, keď neprechádza svojimi sondami). Bez prístupu k tajomstvu `varnishadm` sa stav backendov nečíta a zvyšok pokračuje.

## Squid

Stránky správcu vyrovnávacej pamäte, ktoré Squid poskytuje na vlastnom porte (`http://127.0.0.1:3128/squid-internal-mgr/counters` a `info`). Predvolená konfigurácia (`http_access allow localhost manager`) stačí priamo z daného stroja. `cachemgr_passwd` sa zadáva ako `password`.

Metriky: požiadavky klientov, zásahy, chyby, KiB vymenené s klientmi a servermi, pomer zásahov (`squid.cachemgr.client_http.hit_rate`), prerušené požiadavky, klienti, využité a maximálne deskriptory súborov, úložisko.

## Lighttpd

Stránka `mod_status` (`status.status-url = "/server-status"`), čítaná ako `?auto`. Keďže port 80 hostiteľa zvyčajne patrí Apachu alebo nginxu, adresa sa zadáva:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metriky: požiadavky a bajty (súčty, za sekundu), aktívne a nečinné spojenia, čas behu.

## Supervisor

API XML-RPC Supervisoru cez unixový socket `[unix_http_server]` (nájdený sám na `/run/supervisor.sock`, `/var/run/supervisor.sock`…) alebo cez `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Socket pod `/tmp` agent nevidí (`PrivateTmp` jeho jednotky systemd), preto ho umiestnite pod `/run`.

Jedna kontrola `supervisord.process.status` na program: RUNNING OK, STARTING UNKNOWN, STOPPED upozornenie, FATAL, EXITED a BACKOFF kritická, s dôvodom, ktorý uvádza Supervisor. Metriky: programy podľa stavu, čas behu každého z nich.

## Fluentd

Plugin `monitor_agent` Fluentdu:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Na každý plugin (štítky `plugin_id`, `type`, `plugin_category`): zaradené bloky (chunks) a bajty vo fronte, voľné miesto v buffri (`fluentd.buffer_available_buffer_space_ratios`), opakovania, odoslané a zapísané záznamy, rollbacky, pomalé vyprázdnenia buffra. Každý plugin pomenujte (`@id`), inak sa jeho identifikátor mení pri každom reštarte Fluentdu.

## PowerDNS

API vstavaného webového servera s kľúčom API (`webserver=yes`, `api=yes`, `api-key=…`). Dve sondy: `powerdns` (autoritatívny server, port 8081) a `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritatívny server: dopyty UDP a TCP, odpovede, latencia, vyrovnávacie pamäte paketov a dopytov (pomer zásahov), SERVFAIL, vypršania časového limitu, poškodené pakety, fronta, podpisy. Recursor: otázky, odchádzajúce dopyty, odpovede podľa pásma latencie, vyrovnávacie pamäte a pomer zásahov, SERVFAIL, NXDOMAIN, vypršania časového limitu, súbežné dopyty, latencia. Kontroly `powerdns.authoritative.security_status` a `powerdns.recursor.security_status`: upozornenie, keď PowerDNS odporúča aktualizáciu, kritická, keď je verzia zraniteľná.

## OpenLDAP

Databáza `cn=Monitor` démona slapd: spojenia, začaté a dokončené operácie podľa typu, odoslané bajty a položky, vlákna (`openldap.threads`, štítok `status`), čakajúce na čítanie a zápis, čas behu. Databáza `monitor` musí byť v slapd deklarovaná s prístupom na čítanie pre účet agenta:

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

Stav zdravia na porte správy (`KC_HEALTH_ENABLED=true`, `/health/ready`, vrátane databázy) a relácie cez administrátorské API. Pre relácie je potrebný dôverný klient (confidential client) realmu `master` s „Service accounts roles“, ktorého servisný účet má `view-realm` a `view-users` klienta `<realm>-realm` každého čítaného realmu:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metriky: `keycloak.health.ready`, aktívne a offline relácie podľa realmu a klienta, používatelia podľa realmu. Kontroly `keycloak.can_connect` (DOWN: kritická, s uvedením zlyhávajúcich kontrol) a `keycloak.admin_api`. Metriky JVM a HTTP Keycloaku sa publikujú iba vo formáte Prometheus (`/metrics`): čítajte ich [čítačkou OpenMetrics](/sk/docs/generic-collection/).

## Sonatype Nexus

REST API: dostupnosť (`/service/rest/v1/status`) a zapisovateľnosť (`nexus.writable`, kritická, ak je iba na čítanie) bez účtu. S účtom, ktorého rola má `nx-metrics-all` a `nx-blobstores-read`: kontroly zdravia systému (`nexus.health`, upozornenie s menami zlyhávajúcich kontrol), halda JVM, vlákna, požiadavky a odpovede HTTP podľa triedy, latencia, veľkosť a voľné miesto úložísk blobov.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: stav každého komponentu (`harbor.component`, bez účtu) aj celku (`harbor.status`), verzia a príznak iba na čítanie. S účtom správcu: projekty, repozitáre, spotrebované úložisko, disk registra (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Štvorpísmenové príkazy `mntr` a `ruok` na `127.0.0.1:2181`. Od ZooKeeperu 3.5 musia byť uvedené v `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` v oficiálnom obraze Dockeru). Metriky: latencie, nevybavené požiadavky, spojenia, znody, watche, efemérne znody, veľkosť údajov, deskriptory súborov, followeri a synchronizovaní followeri (na leaderovi), pakety, rola (`zookeeper.server_state`). Kontroly `zookeeper.can_connect` a `zookeeper.ruok`.

## Ceph

`ceph status` a `ceph df` ako JSON, na uzle clustra s nástrojom `ceph` a čitateľným zväzkom kľúčov. V režime auto iba vtedy, keď existuje `/etc/ceph/ceph.conf`. Stačí klient iba na čítanie (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metriky (štítok `ceph_fsid`): monitory a kvórum, OSD up a in, placement groups podľa stavu a podiel active+clean, kapacita a využitie, priepustnosť a operácie, využitie a dostupné miesto každého poolu. Kontrola `ceph.overall_status`: HEALTH_WARN ako upozornenie, HEALTH_ERR ako kritická, s nestlmenými kontrolami zdravia. Stačí jeden agent na cluster.
