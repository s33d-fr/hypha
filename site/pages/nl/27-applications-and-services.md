---
id: applications
path: /nl/docs/applications-and-services/
title: "Applicaties en diensten: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Applicaties en diensten
section: Integraties
order: 27
updated: 2026-11-20
description: Speciale probes van de HYPHA-agent voor PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (authoritative server en Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper en Ceph: instellingen, rechten, metrieken en controles.
lead: Elk stuk software wordt alleen-lezen uitgelezen via zijn eigen interface (statuspagina, beheersocket, statistiekopdracht, REST-API).
---
## Principe

Deze probes volgen de regels van de andere integraties ([Systeem, web en mail](/nl/docs/integrations/)): in de modus `auto` schakelt een probe zichzelf in als de software antwoordt op het gebruikelijke adres; probes die een account, een sleutel of een adres zonder standaardwaarde nodig hebben, starten pas zodra je ze die geeft. Zodra de software is gezien, wordt de controle `<name>.can_connect` kritiek als hij niet meer antwoordt. Cumulatieve tellers worden verschillen per interval. Meerdere doelen van één probe declareer je met `instances` ([Configuratie](/nl/docs/configuration/)).

Elke probe heeft zijn [monitorsjablonen](/nl/docs/monitors/) en zijn kant-en-klare dashboard (**Dashboards › Catalogus**).

## PHP-FPM

De agent spreekt FastCGI rechtstreeks met de socket van de pool en leest de statuspagina: je hoeft in de webserver geen pagina te openen. Zonder instellingen wordt elke socket `/run/php/php*-fpm.sock` of `/run/php-fpm/*.sock` gelezen, één pool per socket. In de configuratie van elke pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrieken (tag `pool`): actieve, inactieve en totale processen, bezettingsgraad (`php_fpm.processes.usage`), luisterwachtrij (`php_fpm.listen_queue.size`), geaccepteerde en trage verzoeken, bereikte limiet `pm.max_children` (`php_fpm.processes.max_reached`). Controles `php_fpm.can_connect` en `php_fpm.can_ping`. Een pool zonder statuspagina blijft “inactief” (`hypha-agent status` meldt dat), zonder alarm te geven.

## Gunicorn

De agent herkent Gunicorn-masters in `/proc` (titel `gunicorn: master [name]` als setproctitle is geïnstalleerd, anders `--name` of de WSGI-module van de opdrachtregel) en telt hun workers, bezig of inactief (`gunicorn.worker_processes`, tags `app` en `state`). Controle `gunicorn.is_running`: kritiek als een eerder geziene applicatie (of een applicatie uit `apps`) geen master of geen worker meer heeft.

De verzoeken komen van de eigen StatsD van Gunicorn, die de agent ontvangt:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metrieken van de StatsD van Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (vormen van Varnish 6.5 en later, en ook oudere) en de gezondheid van de backends via `varnishadm backend.list -j`. Voor een Varnish in een container of een benoemde instantie:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrieken: clientverzoeken, cachehits, passes en misses, hitpercentage (`varnish.cache_hit_rate`), objecten, verlopen en verwijderde objecten (`varnish.n_lru_nuked`), weggevallen sessies, workerthreads, verbindingen, verzoeken en fouten per backend, gebruikte en vrije opslag. Eén controle `varnish.backend_healthy` per backend (kritiek zodra hij zijn probes niet haalt). Zonder toegang tot het geheim van `varnishadm` wordt de gezondheid van de backends niet gelezen en gaat de rest gewoon door.

## Squid

Cachemanagerpagina's die Squid op zijn eigen poort serveert (`http://127.0.0.1:3128/squid-internal-mgr/counters` en `info`); vanaf de machine zelf volstaat de standaardconfiguratie (`http_access allow localhost manager`). Een `cachemgr_passwd` geef je op als `password`.

Metrieken: clientverzoeken, hits, fouten, uitgewisselde KiB met clients en servers, hitpercentage (`squid.cachemgr.client_http.hit_rate`), afgebroken verzoeken, clients, gebruikte en maximale bestandsdescriptors, opslag.

## Lighttpd

Pagina van `mod_status` (`status.status-url = "/server-status"`), gelezen als `?auto`. Poort 80 van de host is meestal van Apache of nginx, dus geef je het adres op:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrieken: verzoeken en bytes (totalen, per seconde), actieve en inactieve verbindingen, uptime.

## Supervisor

De XML-RPC-API van Supervisor, via de Unix-socket van `[unix_http_server]` (wordt vanzelf gevonden op `/run/supervisor.sock`, `/var/run/supervisor.sock`…) of via `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Een socket onder `/tmp` is onzichtbaar voor de agent (`PrivateTmp` van zijn systemd-unit): zet hem onder `/run`.

Eén controle `supervisord.process.status` per programma: RUNNING OK, STARTING UNKNOWN, STOPPED waarschuwing, FATAL, EXITED en BACKOFF kritiek, met de reden die Supervisor opgeeft. Metrieken: programma's per status, uptime van elk.

## Fluentd

De plugin `monitor_agent` van Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Per plugin (tags `plugin_id`, `type`, `plugin_category`): wachtende chunks en bytes, vrije bufferruimte (`fluentd.buffer_available_buffer_space_ratios`), nieuwe pogingen, verzonden en geschreven records, rollbacks, trage flushes. Geef elke plugin een naam (`@id`): zonder naam verandert zijn identificatie bij elke herstart van Fluentd.

## PowerDNS

API van de ingebouwde webserver, met de API-sleutel (`webserver=yes`, `api=yes`, `api-key=…`). Twee probes: `powerdns` (authoritative server, poort 8081) en `powerdns_recursor` (poort 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Authoritative server: UDP- en TCP-query's, antwoorden, latentie, pakket- en querycaches (hitpercentage), SERVFAIL, time-outs, beschadigde pakketten, wachtrij, handtekeningen. Recursor: vragen, uitgaande query's, antwoorden per latentieklasse, caches en hitpercentage, SERVFAIL, NXDOMAIN, time-outs, gelijktijdige query's, latentie. Controles `powerdns.authoritative.security_status` en `powerdns.recursor.security_status`: waarschuwing als PowerDNS een upgrade aanraadt, kritiek als de versie kwetsbaar is.

## OpenLDAP

De database `cn=Monitor` van slapd: verbindingen, gestarte en voltooide bewerkingen per type, verzonden bytes en items, threads (`openldap.threads`, tag `status`), wachtende lezers en schrijvers, uptime. De database `monitor` moet in slapd zijn gedeclareerd, met leestoegang voor het account van de agent:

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

Gezondheid op de beheerpoort (`KC_HEALTH_ENABLED=true`, `/health/ready`, database inbegrepen) en sessies via de beheer-API. Voor de sessies is een vertrouwelijke client van de realm `master` nodig met “Service accounts roles”, waarvan het serviceaccount `view-realm` en `view-users` bezit van de client `<realm>-realm` van elke gelezen realm:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrieken: `keycloak.health.ready`, actieve en offline sessies per realm en per client, gebruikers per realm. Controles `keycloak.can_connect` (DOWN: kritiek, met de falende controles) en `keycloak.admin_api`. De JVM- en HTTP-metrieken van Keycloak worden alleen in het Prometheus-formaat gepubliceerd (`/metrics`): lees ze met de [OpenMetrics-lezer](/nl/docs/generic-collection/).

## Sonatype Nexus

REST-API: beschikbaarheid (`/service/rest/v1/status`) en schrijfbaarheid (`nexus.writable`, kritiek als alleen-lezen) zonder account; met een account waarvan de rol `nx-metrics-all` en `nx-blobstores-read` bevat: gezondheidscontroles van het systeem (`nexus.health`, waarschuwing met de namen van de falende controles), JVM-heap, threads, HTTP-verzoeken en -antwoorden per klasse, latentie, grootte en vrije ruimte van de blobstores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: gezondheid van elk onderdeel (`harbor.component`, geen account nodig) en van het geheel (`harbor.status`), versie en vlag voor alleen-lezen; met een beheerdersaccount: projecten, repositories, verbruikte opslag, schijf van het register (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

De vierletterige opdrachten `mntr` en `ruok` op `127.0.0.1:2181`. Sinds ZooKeeper 3.5 moeten ze worden vermeld in `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` in de officiële Docker-image). Metrieken: latenties, openstaande verzoeken, verbindingen, znodes, watches, ephemerals, datagrootte, bestandsdescriptors, followers en gesynchroniseerde followers (op de leader), pakketten, rol (`zookeeper.server_state`). Controles `zookeeper.can_connect` en `zookeeper.ruok`.

## Ceph

`ceph status` en `ceph df` als JSON, op een clusterknooppunt met de tool `ceph` en een leesbare keyring; in de automodus alleen als `/etc/ceph/ceph.conf` bestaat. Een alleen-lezen client volstaat (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrieken (tag `ceph_fsid`): monitors en quorum, OSD's up en in, placement groups per status en aandeel active+clean, capaciteit en gebruik, doorvoer en bewerkingen, gebruik en beschikbare ruimte van elke pool. Controle `ceph.overall_status`: HEALTH_WARN als waarschuwing, HEALTH_ERR als kritiek, met de niet gedempte gezondheidscontroles. Eén agent per cluster volstaat.
