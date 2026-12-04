---
id: applications
path: /sv/docs/applications-and-services/
title: "Applikationer och tjänster: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Applikationer och tjänster
section: Integrationer
order: 27
updated: 2026-11-20
description: Dedikerade sonder i HYPHA-agenten för PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (auktoritativ server och Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper och Ceph: inställningar, behörigheter, mätvärden och kontroller.
lead: Varje programvara läses skrivskyddat via sitt eget gränssnitt (statussida, adminsocket, statistikkommando, REST-API).
---
## Princip

Dessa sonder följer reglerna för de övriga integrationerna ([System, webb och e-post](/sv/docs/integrations/)): i läget `auto` slår en sond på sig själv om programvaran svarar på sin vanliga adress; de som behöver ett konto, en nyckel eller en adress utan standardvärde startar först när du har gett dem det. När programvaran väl har setts blir kontrollen `<name>.can_connect` kritisk om den slutar svara. Kumulativa räknare blir skillnader per intervall. Flera mål för en och samma sond deklarerar du med `instances` ([Konfiguration](/sv/docs/configuration/)).

Varje sond har sina [övervakarmallar](/sv/docs/monitors/) och sin färdiga instrumentpanel (**Instrumentpaneler › Katalog**).

## PHP-FPM

Agenten talar FastCGI direkt med poolens socket och läser dess statussida: ingen sida behöver öppnas i webbservern. Utan inställningar läses varje socket `/run/php/php*-fpm.sock` eller `/run/php-fpm/*.sock`, en pool per socket. I varje pools konfiguration:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Mätvärden (taggen `pool`): aktiva, lediga och totala processer, upptagen andel (`php_fpm.processes.usage`), lyssningskö (`php_fpm.listen_queue.size`), accepterade och långsamma förfrågningar, gränsen `pm.max_children` nådd (`php_fpm.processes.max_reached`). Kontrollerna `php_fpm.can_connect` och `php_fpm.can_ping`. En pool som saknar statussida förblir ”inaktiv” (`hypha-agent status` anger det), utan att larma.

## Gunicorn

Agenten känner igen Gunicorn-masters i `/proc` (titeln `gunicorn: master [name]` om setproctitle är installerat, annars `--name` eller WSGI-modulen på kommandoraden) och räknar deras workers, upptagna eller lediga (`gunicorn.worker_processes`, taggarna `app` och `state`). Kontroll `gunicorn.is_running`: kritisk om en tidigare sedd applikation (eller en som anges i `apps`) inte längre har någon master eller worker.

Förfrågningarna kommer från Gunicorns egen StatsD, som agenten tar emot:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Mätvärden från Gunicorns StatsD: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (former från Varnish 6.5 och senare, samt äldre) och backendarnas hälsa via `varnishadm backend.list -j`. För en Varnish i en container eller en namngiven instans:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Mätvärden: klientförfrågningar, cacheträffar, passes och missar, träffandel (`varnish.cache_hit_rate`), objekt, utgångna och utträngda objekt (`varnish.n_lru_nuked`), tappade sessioner, worker-trådar, anslutningar, förfrågningar och fel per backend, använd och ledig lagring. En kontroll `varnish.backend_healthy` per backend (kritisk när den misslyckas med sina sonder). Utan åtkomst till hemligheten för `varnishadm` läses inte backendarnas hälsa, och resten fortsätter som vanligt.

## Squid

Cache manager-sidor som Squid serverar på sin egen port (`http://127.0.0.1:3128/squid-internal-mgr/counters` och `info`); från själva maskinen räcker standardkonfigurationen (`http_access allow localhost manager`). Ett `cachemgr_passwd` anger du som `password`.

Mätvärden: klientförfrågningar, träffar, fel, utbytta KiB med klienter och servrar, träffandel (`squid.cachemgr.client_http.hit_rate`), avbrutna förfrågningar, klienter, använda och maximala filbeskrivare, lagring.

## Lighttpd

Sidan för `mod_status` (`status.status-url = "/server-status"`), läst som `?auto`. Eftersom värdens port 80 oftast tillhör Apache eller nginx anger du adressen:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Mätvärden: förfrågningar och byte (totaler, per sekund), aktiva och lediga anslutningar, drifttid.

## Supervisor

Supervisors XML-RPC-API, via Unix-socketen för `[unix_http_server]` (hittas automatiskt på `/run/supervisor.sock`, `/var/run/supervisor.sock`…) eller via `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). En socket under `/tmp` är osynlig för agenten (`PrivateTmp` i dess systemd-enhet): lägg den under `/run`.

En kontroll `supervisord.process.status` per program: RUNNING OK, STARTING UNKNOWN, STOPPED varning, FATAL, EXITED och BACKOFF kritisk, med den orsak som Supervisor anger. Mätvärden: program per tillstånd, drifttid för varje.

## Fluentd

Fluentds plugin `monitor_agent`:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Per plugin (taggarna `plugin_id`, `type`, `plugin_category`): köade chunks och byte, ledigt buffertutrymme (`fluentd.buffer_available_buffer_space_ratios`), nya försök, skickade och skrivna poster, rollbacks, långsamma flushar. Ge varje plugin ett namn (`@id`): utan namn ändras dess identifierare vid varje omstart av Fluentd.

## PowerDNS

API:et i den inbyggda webbservern, med API-nyckeln (`webserver=yes`, `api=yes`, `api-key=…`). Två sonder: `powerdns` (auktoritativ server, port 8081) och `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Auktoritativ server: UDP- och TCP-frågor, svar, latens, paket- och frågecacher (träffandel), SERVFAIL, timeouter, korrupta paket, kö, signaturer. Recursor: frågor, utgående frågor, svar per latensklass, cacher och träffandel, SERVFAIL, NXDOMAIN, timeouter, samtidiga frågor, latens. Kontrollerna `powerdns.authoritative.security_status` och `powerdns.recursor.security_status`: varning när PowerDNS rekommenderar en uppgradering, kritisk när versionen är sårbar.

## OpenLDAP

slapds databas `cn=Monitor`: anslutningar, påbörjade och slutförda operationer per typ, skickade byte och poster, trådar (`openldap.threads`, taggen `status`), väntande läsare och skrivare, drifttid. Databasen `monitor` måste deklareras i slapd med läsbehörighet för agentens konto:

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

Hälsa på hanteringsporten (`KC_HEALTH_ENABLED=true`, `/health/ready`, databasen inräknad) och sessioner via admin-API:et. För sessionerna behövs en konfidentiell klient i realmen `master` med ”Service accounts roles”, vars tjänstkonto har `view-realm` och `view-users` i klienten `<realm>-realm` för varje realm som läses:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Mätvärden: `keycloak.health.ready`, aktiva och offlinesessioner per realm och per klient, användare per realm. Kontrollerna `keycloak.can_connect` (DOWN: kritisk, med de kontroller som misslyckas) och `keycloak.admin_api`. Keycloaks JVM- och HTTP-mätvärden publiceras bara i Prometheus-formatet (`/metrics`): läs dem med [OpenMetrics-läsaren](/sv/docs/generic-collection/).

## Sonatype Nexus

REST-API: tillgänglighet (`/service/rest/v1/status`) och skrivbarhet (`nexus.writable`, kritisk när skrivskyddad) utan konto; med ett konto vars roll har `nx-metrics-all` och `nx-blobstores-read`: systemets hälsokontroller (`nexus.health`, varning med namnen på de kontroller som misslyckas), JVM-heap, trådar, HTTP-förfrågningar och -svar per klass, latens, storlek och ledigt utrymme för blobstores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: hälsa för varje komponent (`harbor.component`, inget konto behövs) och för helheten (`harbor.status`), version och skrivskyddsflagga; med ett administratörskonto: projekt, repositorier, förbrukad lagring, registrets disk (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

De fyrabokstavskommandon `mntr` och `ruok` på `127.0.0.1:2181`. Sedan ZooKeeper 3.5 måste de listas i `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` i den officiella Docker-avbilden). Mätvärden: latenser, utestående förfrågningar, anslutningar, znodes, watches, ephemerals, datastorlek, filbeskrivare, followers och synkade followers (på leadern), paket, roll (`zookeeper.server_state`). Kontrollerna `zookeeper.can_connect` och `zookeeper.ruok`.

## Ceph

`ceph status` och `ceph df` som JSON, på en klusternod med verktyget `ceph` och en läsbar keyring; i autoläget bara när `/etc/ceph/ceph.conf` finns. En skrivskyddad klient räcker (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Mätvärden (taggen `ceph_fsid`): monitorer och kvorum, OSD:er up och in, placement groups per tillstånd och andel active+clean, kapacitet och användning, genomströmning och operationer, användning och tillgängligt utrymme för varje pool. Kontroll `ceph.overall_status`: HEALTH_WARN som varning, HEALTH_ERR som kritisk, med de hälsokontroller som inte är tystade. En agent per kluster räcker.
