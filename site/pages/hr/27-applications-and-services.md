---
id: applications
path: /hr/docs/applications-and-services/
title: "Aplikacije i servisi: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplikacije i servisi
section: Integracije
order: 27
updated: 2026-11-20
description: "Namjenske sonde HYPHA agenta za PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (autoritativni poslužitelj i Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper i Ceph: postavke, dopuštenja, metrike i provjere."
lead: Svaki softver čita se kroz svoje izvorno sučelje (stranica statusa, administratorski socket, naredba za statistiku, REST API), samo za čitanje.
---
## Načelo

Te sonde slijede pravila drugih integracija ([Sustav, web i pošta](/hr/docs/integrations/)): u načinu `auto` sonda čiji softver odgovara na uobičajenoj adresi uključuje se sama; one kojima treba račun, ključ ili adresa bez zadane vrijednosti pokreću se tek kad ih dobiju. Kad je softver jednom viđen, provjera `<name>.can_connect` postaje kritična ako prestane odgovarati. Kumulativni brojači postaju razlike po intervalu. Više ciljeva iste sonde deklarira se s `instances` ([Konfiguracija](/hr/docs/configuration/)).

Svaka sonda ima svoje [predloške monitora](/hr/docs/monitors/) i gotovu nadzornu ploču (**Nadzorne ploče › Katalog**).

## PHP-FPM

Agent govori FastCGI izravno sa socketom poola i čita njegovu stranicu statusa: nijednu stranicu ne treba otvarati na web poslužitelju. Bez postavki čita se svaki socket `/run/php/php*-fpm.sock` ili `/run/php-fpm/*.sock`, jedan pool po socketu. U konfiguraciji svakog poola:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrike (oznaka `pool`): aktivni, slobodni i ukupni procesi, udio zauzetosti (`php_fpm.processes.usage`), red slušanja (`php_fpm.listen_queue.size`), prihvaćeni i spori zahtjevi, dosegnuto ograničenje `pm.max_children` (`php_fpm.processes.max_reached`). Provjere `php_fpm.can_connect` i `php_fpm.can_ping`. Pool pronađen bez stranice statusa ostaje „neaktivan” (`hypha-agent status` to kaže), bez alarma.

## Gunicorn

Agent prepoznaje Gunicorn master procese u `/proc` (naslov `gunicorn: master [name]` ako je instaliran setproctitle, inače `--name` ili WSGI modul iz naredbenog retka) i broji njihove workere, zauzete ili slobodne (`gunicorn.worker_processes`, oznake `app` i `state`). Provjera `gunicorn.is_running`: kritična ako aplikacija koja je već viđena (ili navedena u `apps`) nema više master procesa ili workera.

Zahtjevi dolaze iz izvornog StatsD-a Gunicorna, a prima ih agent:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

StatsD metrike Gunicorna: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (oblici Varnisha 6.5 i novijih te stariji) i zdravlje backenda preko `varnishadm backend.list -j`. Za Varnish u spremniku ili imenovanu instancu:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrike: zahtjevi klijenata, pogoci predmemorije, prolazi i promašaji, udio pogodaka (`varnish.cache_hit_rate`), objekti, istjecanja i izbacivanja (`varnish.n_lru_nuked`), odbačene sesije, radne niti, veze, zahtjevi i neuspjesi po backendu, iskorištena i slobodna pohrana. Jedna provjera `varnish.backend_healthy` po backendu (kritična kad ne prolazi svoje sonde). Bez pristupa tajni `varnishadm` zdravlje backenda se ne čita, a ostalo se nastavlja.

## Squid

Stranice upravitelja predmemorije koje Squid poslužuje na vlastitom portu (`http://127.0.0.1:3128/squid-internal-mgr/counters` i `info`); zadana konfiguracija (`http_access allow localhost manager`) dovoljna je s samog stroja. `cachemgr_passwd` zadaje se kao `password`.

Metrike: zahtjevi klijenata, pogoci, pogreške, KiB razmijenjeni s klijentima i poslužiteljima, udio pogodaka (`squid.cachemgr.client_http.hit_rate`), prekinuti zahtjevi, klijenti, iskorišteni i maksimalni deskriptori datoteka, pohrana.

## Lighttpd

Stranica `mod_status` (`status.status-url = "/server-status"`), čita se kao `?auto`. Budući da port 80 hosta obično pripada Apacheu ili nginxu, adresa se zadaje izričito:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrike: zahtjevi i bajtovi (ukupno, po sekundi), aktivne i neaktivne veze, vrijeme rada.

## Supervisor

XML-RPC API Supervisora, preko Unix socketa `[unix_http_server]` (pronalazi se sam na `/run/supervisor.sock`, `/var/run/supervisor.sock`…) ili preko `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Socket pod `/tmp` agentu je nevidljiv (`PrivateTmp` njegove systemd jedinice): stavite ga pod `/run`.

Jedna provjera `supervisord.process.status` po programu: RUNNING OK, STARTING UNKNOWN, STOPPED upozorenje, FATAL, EXITED i BACKOFF kritično, s razlogom koji navodi Supervisor. Metrike: programi po stanju, vrijeme rada svakog.

## Fluentd

Dodatak `monitor_agent` za Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Po dodatku (oznake `plugin_id`, `type`, `plugin_category`): komadi i bajtovi u redu, slobodan prostor međuspremnika (`fluentd.buffer_available_buffer_space_ratios`), ponovni pokušaji, emitirani i zapisani zapisi, povrati, spora pražnjenja. Imenujte svaki dodatak (`@id`): bez toga se njegov identifikator mijenja pri svakom ponovnom pokretanju Fluentda.

## PowerDNS

API ugrađenog web poslužitelja, s API ključem (`webserver=yes`, `api=yes`, `api-key=…`). Dvije sonde: `powerdns` (autoritativni poslužitelj, port 8081) i `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritativni poslužitelj: UDP i TCP upiti, odgovori, latencija, predmemorije paketa i upita (udio pogodaka), SERVFAIL, istek vremena, oštećeni paketi, red, potpisi. Recursor: pitanja, odlazni upiti, odgovori po razredu latencije, predmemorije i udio pogodaka, SERVFAIL, NXDOMAIN, istek vremena, istodobni upiti, latencija. Provjere `powerdns.authoritative.security_status` i `powerdns.recursor.security_status`: upozorenje kad PowerDNS preporučuje nadogradnju, kritično kad je verzija ranjiva.

## OpenLDAP

Baza `cn=Monitor` poslužitelja slapd: veze, pokrenute i dovršene operacije po vrsti, poslani bajtovi i unosi, niti (`openldap.threads`, oznaka `status`), čekači za čitanje i pisanje, vrijeme rada. Baza `monitor` mora biti deklarirana u slapd-u s pravom čitanja za račun agenta:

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

Zdravlje na upravljačkom portu (`KC_HEALTH_ENABLED=true`, `/health/ready`, baza podataka uključena) i sesije preko administratorskog API-ja. Za sesije: povjerljivi klijent realma `master` s „Service accounts roles”, čiji servisni račun ima `view-realm` i `view-users` klijenta `<realm>-realm` svakog realma koji se čita:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrike: `keycloak.health.ready`, aktivne i offline sesije po realmu i po klijentu, korisnici po realmu. Provjere `keycloak.can_connect` (DOWN: kritično, s neuspjelim provjerama) i `keycloak.admin_api`. JVM i HTTP metrike Keycloaka objavljuju se samo u formatu Prometheus (`/metrics`): čitajte ih [OpenMetrics čitačem](/hr/docs/generic-collection/).

## Sonatype Nexus

REST API: dostupnost (`/service/rest/v1/status`) i mogućnost pisanja (`nexus.writable`, kritično kad je samo za čitanje) bez računa; s računom čija uloga ima `nx-metrics-all` i `nx-blobstores-read`: provjere zdravlja sustava (`nexus.health`, upozorenje s nazivima neuspjelih provjera), JVM heap, niti, HTTP zahtjevi i odgovori po klasi, latencija, veličina i slobodan prostor blob storeova.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: zdravlje svake komponente (`harbor.component`, račun nije potreban) i cjeline (`harbor.status`), verzija i oznaka samo za čitanje; s administratorskim računom: projekti, repozitoriji, potrošena pohrana, disk registra (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Naredbe od četiri slova `mntr` i `ruok` na `127.0.0.1:2181`. Od ZooKeepera 3.5 moraju biti navedene u `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` u službenoj Docker slici). Metrike: latencije, neobrađeni zahtjevi, veze, znodeovi, watchevi, efemerni čvorovi, veličina podataka, deskriptori datoteka, followeri i sinkronizirani followeri (na leaderu), paketi, uloga (`zookeeper.server_state`). Provjere `zookeeper.can_connect` i `zookeeper.ruok`.

## Ceph

`ceph status` i `ceph df` kao JSON, na čvoru klastera s alatom `ceph` i čitljivim keyringom; u načinu auto samo kad postoji `/etc/ceph/ceph.conf`. Dovoljan je klijent samo za čitanje (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrike (oznaka `ceph_fsid`): monitori i kvorum, OSD-ovi up i in, placement grupe po stanju i udio active+clean, kapacitet i iskorištenost, propusnost i operacije, iskorištenost i slobodan prostor svakog poola. Provjera `ceph.overall_status`: HEALTH_WARN kao upozorenje, HEALTH_ERR kao kritično, s neutišanim provjerama zdravlja. Dovoljan je jedan agent po klasteru.
