---
id: applications
path: /it/docs/applications-and-services/
title: "Applicazioni e servizi: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Applicazioni e servizi
section: Integrazioni
order: 27
updated: 2026-11-20
description: "Sonde dedicate dell’agente HYPHA per PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (server autoritativo e Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper e Ceph: impostazioni, permessi, metriche e controlli."
lead: Ogni software viene letto tramite la sua interfaccia nativa (pagina di stato, socket di amministrazione, comando di statistiche, API REST), in sola lettura.
---
## Principio

Queste sonde seguono le regole delle altre integrazioni ([Sistema, web e posta](/it/docs/integrations/)): in modalità `auto`, una sonda il cui software risponde all’indirizzo abituale si attiva da sola; quelle che richiedono un account, una chiave o un indirizzo senza valore predefinito si avviano solo quando ne ricevono uno. Una volta visto il software, il suo controllo `<name>.can_connect` diventa critico se smette di rispondere. I contatori cumulativi diventano differenze per intervallo. Più destinazioni di una stessa sonda si dichiarano con `instances` ([Configurazione](/it/docs/configuration/)).

Ogni sonda ha i suoi [modelli di monitor](/it/docs/monitors/) e la sua dashboard pronta all’uso (**Dashboard › Catalogo**).

## PHP-FPM

L’agente parla FastCGI direttamente con il socket del pool e legge la sua pagina di stato: nessuna pagina da aprire nel web server. Senza impostazioni, viene letto ogni socket `/run/php/php*-fpm.sock` o `/run/php-fpm/*.sock`, un pool per socket. Nella configurazione di ciascun pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metriche (tag `pool`): processi attivi, idle e totali, quota occupata (`php_fpm.processes.usage`), listen queue (`php_fpm.listen_queue.size`), richieste accettate e lente, limite `pm.max_children` raggiunto (`php_fpm.processes.max_reached`). Controlli `php_fpm.can_connect` e `php_fpm.can_ping`. Un pool trovato senza pagina di stato resta «inattivo» (`hypha-agent status` lo indica), senza generare avvisi.

## Gunicorn

L’agente riconosce i master Gunicorn in `/proc` (titolo `gunicorn: master [name]` quando setproctitle è installato, altrimenti `--name` o il modulo WSGI della riga di comando) e ne conta i worker, occupati o idle (`gunicorn.worker_processes`, tag `app` e `state`). Controllo `gunicorn.is_running`: critico se un’applicazione già vista (o elencata in `apps`) non ha più master o worker.

Le richieste provengono dallo StatsD nativo di Gunicorn, ricevuto dall’agente:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metriche StatsD di Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (forme di Varnish 6.5 e successive, e precedenti) e salute dei backend tramite `varnishadm backend.list -j`. Per un Varnish in un container o un’istanza con nome:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metriche: richieste dei client, cache hit, pass e miss, hit rate (`varnish.cache_hit_rate`), oggetti, scadenze ed eviction (`varnish.n_lru_nuked`), sessioni scartate, thread worker, connessioni, richieste e fallimenti per backend, storage usato e libero. Un controllo `varnish.backend_healthy` per backend (critico quando fallisce le sue sonde). Senza accesso al segreto di `varnishadm`, la salute dei backend non viene letta e il resto prosegue.

## Squid

Pagine del cache manager servite da Squid sulla sua porta (`http://127.0.0.1:3128/squid-internal-mgr/counters` e `info`); la configurazione predefinita (`http_access allow localhost manager`) basta dalla macchina stessa. Una `cachemgr_passwd` va indicata come `password`.

Metriche: richieste dei client, hit, errori, KiB scambiati con client e server, hit rate (`squid.cachemgr.client_http.hit_rate`), richieste interrotte, client, descrittori di file usati e massimi, storage.

## Lighttpd

Pagina `mod_status` (`status.status-url = "/server-status"`), letta come `?auto`. Poiché la porta 80 dell’host di solito appartiene ad Apache o nginx, l’indirizzo va indicato:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metriche: richieste e byte (totali, al secondo), connessioni attive e idle, uptime.

## Supervisor

API XML-RPC di Supervisor, tramite il socket Unix `[unix_http_server]` (trovato da solo in `/run/supervisor.sock`, `/var/run/supervisor.sock`…) o `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Un socket sotto `/tmp` è invisibile all’agente (`PrivateTmp` della sua unit systemd): mettilo sotto `/run`.

Un controllo `supervisord.process.status` per programma: RUNNING OK, STARTING UNKNOWN, STOPPED avvertimento, FATAL, EXITED e BACKOFF critico, con il motivo fornito da Supervisor. Metriche: programmi per stato, uptime di ciascuno.

## Fluentd

Plugin `monitor_agent` di Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Per plugin (tag `plugin_id`, `type`, `plugin_category`): chunk e byte in coda, spazio libero nel buffer (`fluentd.buffer_available_buffer_space_ratios`), retry, record emessi e scritti, rollback, flush lenti. Dai un nome a ogni plugin (`@id`): senza, il suo identificatore cambia a ogni riavvio di Fluentd.

## PowerDNS

API del web server integrato, con la chiave API (`webserver=yes`, `api=yes`, `api-key=…`). Due sonde: `powerdns` (server autoritativo, porta 8081) e `powerdns_recursor` (porta 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Server autoritativo: query UDP e TCP, risposte, latenza, cache dei pacchetti e delle query (hit rate), SERVFAIL, timeout, pacchetti corrotti, coda, firme. Recursor: domande, query in uscita, risposte per fascia di latenza, cache e hit rate, SERVFAIL, NXDOMAIN, timeout, query concorrenti, latenza. Controlli `powerdns.authoritative.security_status` e `powerdns.recursor.security_status`: avvertimento quando PowerDNS raccomanda un aggiornamento, critico quando la versione è vulnerabile.

## OpenLDAP

Database `cn=Monitor` di slapd: connessioni, operazioni avviate e completate per tipo, byte ed entry inviati, thread (`openldap.threads`, tag `status`), waiter di lettura e scrittura, uptime. Il database `monitor` deve essere dichiarato in slapd con accesso in lettura per l’account dell’agente:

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

Salute sulla porta di gestione (`KC_HEALTH_ENABLED=true`, `/health/ready`, database incluso) e sessioni tramite l’API di amministrazione. Per le sessioni, un client confidential del realm `master` con «Service accounts roles», il cui service account possiede `view-realm` e `view-users` del client `<realm>-realm` di ogni realm letto:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metriche: `keycloak.health.ready`, sessioni attive e offline per realm e per client, utenti per realm. Controlli `keycloak.can_connect` (DOWN: critico, con i controlli in errore) e `keycloak.admin_api`. Le metriche JVM e HTTP di Keycloak sono pubblicate solo nel formato Prometheus (`/metrics`): leggile con il [lettore OpenMetrics](/it/docs/generic-collection/).

## Sonatype Nexus

API REST: disponibilità (`/service/rest/v1/status`) e scrivibilità (`nexus.writable`, critico se in sola lettura) senza account; con un account il cui ruolo possiede `nx-metrics-all` e `nx-blobstores-read`: controlli di salute del sistema (`nexus.health`, avvertimento con i nomi dei controlli in errore), heap JVM, thread, richieste e risposte HTTP per classe, latenza, dimensione e spazio libero dei blob store.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: salute di ogni componente (`harbor.component`, nessun account necessario) e dell’insieme (`harbor.status`), versione e flag di sola lettura; con un account amministratore: progetti, repository, storage consumato, disco del registry (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Comandi a quattro lettere `mntr` e `ruok` su `127.0.0.1:2181`. Da ZooKeeper 3.5 devono essere elencati in `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` nell’immagine Docker ufficiale). Metriche: latenze, richieste in sospeso, connessioni, znode, watch, ephemeral, dimensione dei dati, descrittori di file, follower e follower sincronizzati (sul leader), pacchetti, ruolo (`zookeeper.server_state`). Controlli `zookeeper.can_connect` e `zookeeper.ruok`.

## Ceph

`ceph status` e `ceph df` in JSON, su un nodo del cluster con lo strumento `ceph` e un keyring leggibile; in modalità auto, solo quando esiste `/etc/ceph/ceph.conf`. Basta un client in sola lettura (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metriche (tag `ceph_fsid`): monitor e quorum, OSD up e in, placement group per stato e quota active+clean, capacità e utilizzo, throughput e operazioni, utilizzo e spazio disponibile di ogni pool. Controllo `ceph.overall_status`: HEALTH_WARN come avvertimento, HEALTH_ERR come critico, con i health check non silenziati. Basta un agente per cluster.
