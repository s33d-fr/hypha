---
id: applications
path: /nb/docs/applications-and-services/
title: "Applikasjoner og tjenester: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Applikasjoner og tjenester
section: Integrasjoner
order: 27
updated: 2026-11-20
description: "Dedikerte probes i HYPHA-agenten for PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (autoritativ server og Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper og Ceph: innstillinger, tillatelser, metrikker og kontroller."
lead: Hver programvare leses via sitt eget grensesnitt (statusside, admin-socket, statistikkommando, REST API), skrivebeskyttet.
---
## Prinsipp

Disse probene følger reglene til de andre integrasjonene ([System, web og e-post](/nb/docs/integrations/)): i modusen `auto` slår en probe seg på selv hvis programvaren svarer på den vanlige adressen. De som trenger en konto, en nøkkel eller en adresse uten standardverdi, starter først når de har fått det. Når programvaren er oppdaget, blir kontrollen `<name>.can_connect` kritisk hvis den slutter å svare. Kumulative tellere blir til forskjeller per intervall. Flere mål for én probe deklareres med `instances` ([Konfigurasjon](/nb/docs/configuration/)).

Hver probe har sine [overvåkingsmaler](/nb/docs/monitors/) og sitt ferdige dashbord (**Dashbord › Katalog**).

## PHP-FPM

Agenten snakker FastCGI direkte med poolens socket og leser statussiden: du trenger ikke åpne noen side i webserveren. Uten innstillinger leses hver socket `/run/php/php*-fpm.sock` eller `/run/php-fpm/*.sock`, én pool per socket. I konfigurasjonen til hver pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrikker (taggen `pool`): aktive, inaktive og totale prosesser, andelen som er opptatt (`php_fpm.processes.usage`), lyttekø (`php_fpm.listen_queue.size`), aksepterte og trege forespørsler, grensen `pm.max_children` nådd (`php_fpm.processes.max_reached`). Kontrollene `php_fpm.can_connect` og `php_fpm.can_ping`. En pool som er funnet uten statusside, forblir «inaktiv» (`hypha-agent status` sier fra om det), uten å varsle.

## Gunicorn

Agenten gjenkjenner Gunicorn-mastere i `/proc` (tittelen `gunicorn: master [name]` når setproctitle er installert, ellers `--name` eller WSGI-modulen i kommandolinjen) og teller workerne deres, opptatte eller ledige (`gunicorn.worker_processes`, taggene `app` og `state`). Kontrollen `gunicorn.is_running`: kritisk hvis en applikasjon som er sett før (eller oppført i `apps`) ikke har noen master eller ingen worker igjen.

Forespørslene kommer fra Gunicorns innebygde StatsD, mottatt av agenten:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Gunicorns StatsD-metrikker: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (formene fra Varnish 6.5 og nyere, og de eldre), og backend-helse via `varnishadm backend.list -j`. For en Varnish i en container eller en navngitt instans:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrikker: klientforespørsler, cachetreff, pass og bom, treffrate (`varnish.cache_hit_rate`), objekter, utløp og fortrengninger (`varnish.n_lru_nuked`), droppede økter, worker-tråder, tilkoblinger, forespørsler og feil per backend, brukt og ledig lagring. Én kontroll `varnish.backend_healthy` per backend (kritisk når den feiler probene sine). Uten tilgang til hemmeligheten til `varnishadm` leses ikke backend-helsen, og resten fortsetter.

## Squid

Cache manager-sider som Squid serverer på sin egen port (`http://127.0.0.1:3128/squid-internal-mgr/counters` og `info`). Standardkonfigurasjonen (`http_access allow localhost manager`) er nok fra selve maskinen. Et `cachemgr_passwd` oppgis som `password`.

Metrikker: klientforespørsler, treff, feil, KiB utvekslet med klienter og servere, treffrate (`squid.cachemgr.client_http.hit_rate`), avbrutte forespørsler, klienter, brukte og maksimale filbeskrivere, lagring.

## Lighttpd

Siden `mod_status` (`status.status-url = "/server-status"`), lest som `?auto`. Siden port 80 på verten vanligvis tilhører Apache eller nginx, oppgis adressen:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrikker: forespørsler og byte (totaler, per sekund), aktive og inaktive tilkoblinger, oppetid.

## Supervisor

Supervisors XML-RPC API, via Unix-socketen `[unix_http_server]` (finnes av seg selv på `/run/supervisor.sock`, `/var/run/supervisor.sock`…) eller `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). En socket under `/tmp` er usynlig for agenten (`PrivateTmp` i systemd-enheten dens): legg den under `/run`.

Én kontroll `supervisord.process.status` per program: RUNNING OK, STARTING UNKNOWN, STOPPED advarsel, FATAL, EXITED og BACKOFF kritisk, med årsaken som Supervisor oppgir. Metrikker: programmer per tilstand, oppetid for hvert.

## Fluentd

Pluginen `monitor_agent` i Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Per plugin (taggene `plugin_id`, `type`, `plugin_category`): chunker og byte i kø, ledig bufferplass (`fluentd.buffer_available_buffer_space_ratios`), nye forsøk, sendte og skrevne poster, tilbakerullinger, trege flush. Gi hver plugin et navn (`@id`): uten det endres identifikatoren for hver omstart av Fluentd.

## PowerDNS

API-et i den innebygde webserveren, med API-nøkkelen (`webserver=yes`, `api=yes`, `api-key=…`). To prober: `powerdns` (autoritativ server, port 8081) og `powerdns_recursor` (port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritativ server: UDP- og TCP-spørringer, svar, ventetid, pakke- og spørringscacher (treffrate), SERVFAIL, tidsavbrudd, korrupte pakker, kø, signaturer. Recursor: spørsmål, utgående spørringer, svar per ventetidsklasse, cacher og treffrate, SERVFAIL, NXDOMAIN, tidsavbrudd, samtidige spørringer, ventetid. Kontrollene `powerdns.authoritative.security_status` og `powerdns.recursor.security_status`: advarsel når PowerDNS anbefaler en oppgradering, kritisk når versjonen er sårbar.

## OpenLDAP

Databasen `cn=Monitor` i slapd: tilkoblinger, startede og fullførte operasjoner per type, byte og oppføringer sendt, tråder (`openldap.threads`, taggen `status`), lese- og skriveventer, oppetid. Databasen `monitor` må deklareres i slapd med lesetilgang for agentens konto:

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

Helse på administrasjonsporten (`KC_HEALTH_ENABLED=true`, `/health/ready`, databasen inkludert) og økter via admin-API-et. For øktene trengs en konfidensiell klient i realmen `master` med «Service accounts roles», der tjenestekontoen har `view-realm` og `view-users` i klienten `<realm>-realm` for hver realm som leses:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrikker: `keycloak.health.ready`, aktive og offline-økter per realm og per klient, brukere per realm. Kontrollene `keycloak.can_connect` (DOWN: kritisk, med kontrollene som feiler) og `keycloak.admin_api`. Keycloaks JVM- og HTTP-metrikker publiseres bare i Prometheus-formatet (`/metrics`): les dem med [OpenMetrics-leseren](/nb/docs/generic-collection/).

## Sonatype Nexus

REST API: tilgjengelighet (`/service/rest/v1/status`) og skrivbarhet (`nexus.writable`, kritisk når den er skrivebeskyttet) uten konto. Med en konto hvis rolle har `nx-metrics-all` og `nx-blobstores-read`: systemets helsekontroller (`nexus.health`, advarsel med navnene på kontrollene som feiler), JVM-heap, tråder, HTTP-forespørsler og -svar per klasse, ventetid, størrelse og ledig plass i blob stores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: helsen til hver komponent (`harbor.component`, ingen konto nødvendig) og til helheten (`harbor.status`), versjon og skrivebeskyttet-flagg. Med en administratorkonto: prosjekter, repositorier, brukt lagring, registrets disk (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

De firebokstavs kommandoene `mntr` og `ruok` på `127.0.0.1:2181`. Siden ZooKeeper 3.5 må de oppføres i `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` i det offisielle Docker-imaget). Metrikker: ventetider, ventende forespørsler, tilkoblinger, znodes, watches, ephemerals, datastørrelse, filbeskrivere, followere og synkroniserte followere (på lederen), pakker, rolle (`zookeeper.server_state`). Kontrollene `zookeeper.can_connect` og `zookeeper.ruok`.

## Ceph

`ceph status` og `ceph df` som JSON, på en klyngenode med verktøyet `ceph` og en lesbar keyring. I auto-modus bare når `/etc/ceph/ceph.conf` finnes. En skrivebeskyttet klient er nok (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrikker (taggen `ceph_fsid`): monitorer og quorum, OSD-er oppe og inne, placement groups per tilstand og andelen active+clean, kapasitet og bruk, gjennomstrømning og operasjoner, bruk og ledig plass i hver pool. Kontrollen `ceph.overall_status`: HEALTH_WARN som advarsel, HEALTH_ERR som kritisk, med helsekontrollene som ikke er dempet. Én agent per klynge er nok.
