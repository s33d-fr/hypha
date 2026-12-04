---
id: applications
path: /sl/docs/applications-and-services/
title: "Aplikacije in storitve: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplikacije in storitve
section: Integracije
order: 27
updated: 2026-11-20
description: "Namenske sonde agenta HYPHA za PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (avtoritativni strežnik in Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper in Ceph: nastavitve, dovoljenja, metrike in preverjanja."
lead: Vsako programsko opremo beremo prek njenega izvornega vmesnika (stran stanja, skrbniški socket, ukaz za statistiko, REST API), samo za branje.
---
## Načelo

Te sonde sledijo pravilom drugih integracij ([Sistem, splet in pošta](/sl/docs/integrations/)): v načinu `auto` se sonda, katere programska oprema odgovarja na običajnem naslovu, vklopi sama; tiste, ki potrebujejo račun, ključ ali naslov brez privzete vrednosti, se zaženejo šele, ko jih dobijo. Ko je programska oprema enkrat opažena, preverjanje `<name>.can_connect` postane kritično, če preneha odgovarjati. Kumulativni števci postanejo razlike na interval. Več ciljev iste sonde se deklarira z `instances` ([Konfiguracija](/sl/docs/configuration/)).

Vsaka sonda ima svoje [predloge monitorjev](/sl/docs/monitors/) in svojo že pripravljeno nadzorno ploščo (**Nadzorne plošče › Katalog**).

## PHP-FPM

Agent govori FastCGI neposredno z vtičnico poola in prebere njegovo stran stanja: v spletnem strežniku ni treba odpirati nobene strani. Brez nastavitev se prebere vsaka vtičnica `/run/php/php*-fpm.sock` ali `/run/php-fpm/*.sock`, en pool na vtičnico. V konfiguraciji vsakega poola:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrike (oznaka `pool`): aktivni, prosti in skupni procesi, zasedeni delež (`php_fpm.processes.usage`), čakalna vrsta poslušanja (`php_fpm.listen_queue.size`), sprejete in počasne zahteve, dosežena omejitev `pm.max_children` (`php_fpm.processes.max_reached`). Preverjanji `php_fpm.can_connect` in `php_fpm.can_ping`. Pool, najden brez strani stanja, ostane „neaktiven“ (`hypha-agent status` to pove), brez alarma.

## Gunicorn

Agent prepozna glavne procese Gunicorn v `/proc` (naslov `gunicorn: master [name]`, če je nameščen setproctitle, sicer `--name` ali modul WSGI iz ukazne vrstice) in prešteje njihove delavce, zasedene ali proste (`gunicorn.worker_processes`, oznaki `app` in `state`). Preverjanje `gunicorn.is_running`: kritično, če aplikacija, ki je bila že opažena (ali navedena v `apps`), nima več glavnega procesa ali delavca.

Zahteve prihajajo iz izvornega StatsD strežnika Gunicorn, ki jih sprejema agent:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metrike StatsD strežnika Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (oblike Varnish 6.5 in novejših ter starejše) in zdravje zaledij prek `varnishadm backend.list -j`. Za Varnish v vsebniku ali imenovano instanco:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrike: zahteve odjemalcev, zadetki predpomnilnika, prehodi in zgrešitve, delež zadetkov (`varnish.cache_hit_rate`), objekti, izteki in izpodrivanja (`varnish.n_lru_nuked`), opuščene seje, delovne niti, povezave, zahteve in napake po zaledju, uporabljen in prost prostor za shranjevanje. Eno preverjanje `varnish.backend_healthy` na zaledje (kritično, ko ne uspe pri svojih sondah). Brez dostopa do skrivnosti `varnishadm` zdravje zaledij ni prebrano, ostalo pa teče naprej.

## Squid

Strani upravljalnika predpomnilnika, ki jih Squid streže na lastnih vratih (`http://127.0.0.1:3128/squid-internal-mgr/counters` in `info`); privzeta konfiguracija (`http_access allow localhost manager`) zadošča z istega računalnika. `cachemgr_passwd` se poda kot `password`.

Metrike: zahteve odjemalcev, zadetki, napake, KiB, izmenjani z odjemalci in strežniki, delež zadetkov (`squid.cachemgr.client_http.hit_rate`), prekinjene zahteve, odjemalci, uporabljeni in največji datotečni deskriptorji, shramba.

## Lighttpd

Stran `mod_status` (`status.status-url = "/server-status"`), prebrana kot `?auto`. Ker vrata 80 gostitelja običajno pripadajo Apachu ali nginxu, se naslov poda izrecno:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrike: zahteve in bajti (skupaj, na sekundo), aktivne in prostotekoče povezave, čas delovanja.

## Supervisor

API XML-RPC strežnika Supervisor, prek vtičnice Unix `[unix_http_server]` (najdena sama na `/run/supervisor.sock`, `/var/run/supervisor.sock`…) ali prek `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Vtičnica pod `/tmp` je agentu nevidna (`PrivateTmp` njegove enote systemd): postavite jo pod `/run`.

Eno preverjanje `supervisord.process.status` na program: RUNNING OK, STARTING UNKNOWN, STOPPED opozorilo, FATAL, EXITED in BACKOFF kritično, z razlogom, ki ga poda Supervisor. Metrike: programi po stanju, čas delovanja vsakega.

## Fluentd

Vtičnik `monitor_agent` strežnika Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Na vtičnik (oznake `plugin_id`, `type`, `plugin_category`): čakajoči koščki in bajti v čakalni vrsti, prost prostor medpomnilnika (`fluentd.buffer_available_buffer_space_ratios`), ponovni poskusi, oddani in zapisani zapisi, povratki, počasna izpraznjenja. Vsak vtičnik poimenujte (`@id`): brez tega se njegov identifikator spremeni ob vsakem ponovnem zagonu Fluentd.

## PowerDNS

API vgrajenega spletnega strežnika, s ključem API (`webserver=yes`, `api=yes`, `api-key=…`). Dve sondi: `powerdns` (avtoritativni strežnik, vrata 8081) in `powerdns_recursor` (vrata 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Avtoritativni strežnik: poizvedbe UDP in TCP, odgovori, zakasnitev, predpomnilnika paketov in poizvedb (delež zadetkov), SERVFAIL, časovne omejitve, pokvarjeni paketi, čakalna vrsta, podpisi. Recursor: vprašanja, odhodne poizvedbe, odgovori po razredu zakasnitve, predpomnilniki in delež zadetkov, SERVFAIL, NXDOMAIN, časovne omejitve, hkratne poizvedbe, zakasnitev. Preverjanji `powerdns.authoritative.security_status` in `powerdns.recursor.security_status`: opozorilo, kadar PowerDNS priporoča nadgradnjo, kritično, kadar je različica ranljiva.

## OpenLDAP

Zbirka podatkov `cn=Monitor` strežnika slapd: povezave, sprožene in dokončane operacije po vrsti, poslani bajti in vnosi, niti (`openldap.threads`, oznaka `status`), čakalci na branje in pisanje, čas delovanja. Zbirka `monitor` mora biti v slapd deklarirana z dostopom za branje za račun agenta:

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

Zdravje na upravljalnih vratih (`KC_HEALTH_ENABLED=true`, `/health/ready`, vključno z zbirko podatkov) in seje prek skrbniškega API. Za seje: zaupni odjemalec domene `master` z „Service accounts roles“, katerega storitveni račun ima pravici `view-realm` in `view-users` odjemalca `<realm>-realm` vsake domene, ki se bere:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrike: `keycloak.health.ready`, aktivne in nepovezane seje po domeni in po odjemalcu, uporabniki po domeni. Preverjanji `keycloak.can_connect` (DOWN: kritično, z navedbo neuspelih preverjanj) in `keycloak.admin_api`. Metrike JVM in HTTP strežnika Keycloak so objavljene samo v obliki Prometheus (`/metrics`): preberite jih z [bralnikom OpenMetrics](/sl/docs/generic-collection/).

## Sonatype Nexus

REST API: razpoložljivost (`/service/rest/v1/status`) in zapisljivost (`nexus.writable`, kritično, kadar je samo za branje) brez računa; z računom, katerega vloga ima `nx-metrics-all` in `nx-blobstores-read`: preverjanja zdravja sistema (`nexus.health`, opozorilo z imeni neuspelih preverjanj), kopica JVM, niti, zahteve in odgovori HTTP po razredu, zakasnitev, velikost in prost prostor shramb blob.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: zdravje vsake komponente (`harbor.component`, račun ni potreben) in celote (`harbor.status`), različica in zastavica samo za branje; s skrbniškim računom: projekti, repozitoriji, porabljen prostor, disk registra (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Štiričrkovna ukaza `mntr` in `ruok` na `127.0.0.1:2181`. Od različice ZooKeeper 3.5 morata biti navedena v `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` v uradni sliki Docker). Metrike: zakasnitve, neobdelane zahteve, povezave, znodi, opazovanja, efemerni vozli, velikost podatkov, datotečni deskriptorji, sledilci in sinhronizirani sledilci (na vodji), paketi, vloga (`zookeeper.server_state`). Preverjanji `zookeeper.can_connect` in `zookeeper.ruok`.

## Ceph

`ceph status` in `ceph df` kot JSON, na vozlišču gruče z orodjem `ceph` in berljivim obeskom ključev; v načinu auto samo, kadar obstaja `/etc/ceph/ceph.conf`. Zadošča odjemalec samo za branje (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrike (oznaka `ceph_fsid`): monitorji in kvorum, OSD-ji gor in noter, skupine umestitve po stanju in delež active+clean, zmogljivost in poraba, prepustnost in operacije, poraba in razpoložljiv prostor vsakega poola. Preverjanje `ceph.overall_status`: HEALTH_WARN kot opozorilo, HEALTH_ERR kot kritično, z neutišanimi preverjanji zdravja. Dovolj je en agent na gručo.
