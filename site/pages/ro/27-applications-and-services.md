---
id: applications
path: /ro/docs/applications-and-services/
title: "Aplicații și servicii: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplicații și servicii
section: Integrări
order: 27
updated: 2026-11-20
description: Sonde dedicate ale agentului HYPHA pentru PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (server autoritativ și Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper și Ceph: setări, permisiuni, metrici și verificări.
lead: Fiecare software este citit prin interfața sa nativă (pagină de stare, socket de administrare, comandă de statistici, API REST), doar în citire.
---
## Principiu

Aceste sonde urmează regulile celorlalte integrări ([Sistem, web și poștă](/ro/docs/integrations/)): în modul `auto`, o sondă al cărei software răspunde la adresa obișnuită se pornește singură; cele care au nevoie de un cont, de o cheie sau de o adresă fără valoare implicită pornesc abia după ce le primesc. Odată ce software-ul a fost văzut, verificarea sa `<name>.can_connect` devine critică dacă nu mai răspunde. Contoarele cumulative devin diferențe pe interval. Mai multe ținte ale aceleiași sonde se declară cu `instances` ([Configurare](/ro/docs/configuration/)).

Fiecare sondă are [șabloanele sale de monitor](/ro/docs/monitors/) și un panou de control gata făcut (**Panouri de control › Catalog**).

## PHP-FPM

Agentul vorbește FastCGI direct cu socketul pool-ului și citește pagina lui de stare: nu trebuie deschisă nicio pagină în serverul web. Fără setări, citește fiecare socket `/run/php/php*-fpm.sock` sau `/run/php-fpm/*.sock`, câte un pool pe socket. În configurația fiecărui pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrici (eticheta `pool`): procese active, inactive și totale, ponderea de ocupare (`php_fpm.processes.usage`), coada de ascultare (`php_fpm.listen_queue.size`), solicitări acceptate și lente, atingerea plafonului `pm.max_children` (`php_fpm.processes.max_reached`). Verificări: `php_fpm.can_connect` și `php_fpm.can_ping`. Un pool găsit fără pagină de stare rămâne „inactive” (`hypha-agent status` o spune), fără alertă.

## Gunicorn

Agentul recunoaște procesele master Gunicorn în `/proc` (titlul `gunicorn: master [name]` când setproctitle este instalat, altfel `--name` sau modulul WSGI din linia de comandă) și le numără workerii, ocupați sau liberi (`gunicorn.worker_processes`, etichetele `app` și `state`). Verificarea `gunicorn.is_running`: critică dacă o aplicație deja văzută (sau listată în `apps`) nu mai are master sau worker.

Solicitările vin din StatsD-ul nativ al Gunicorn, primit de agent:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Metricile StatsD ale Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (formele Varnish 6.5 și ulterioare, precum și cele anterioare), iar starea backend-urilor prin `varnishadm backend.list -j`. Pentru un Varnish într-un container sau o instanță cu nume:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrici: solicitări ale clienților, accesări în cache, pass-uri și ratări, rata de accesare (`varnish.cache_hit_rate`), obiecte, expirări și evacuări (`varnish.n_lru_nuked`), sesiuni abandonate, fire worker, conexiuni, solicitări și eșecuri pe backend, spațiu de stocare folosit și liber. O verificare `varnish.backend_healthy` pe backend (critică atunci când acesta pică sondările). Fără acces la secretul `varnishadm`, starea backend-urilor nu este citită, iar restul continuă.

## Squid

Paginile cache manager servite de Squid pe portul propriu (`http://127.0.0.1:3128/squid-internal-mgr/counters` și `info`); configurația implicită (`http_access allow localhost manager`) ajunge de pe mașina însăși. Un `cachemgr_passwd` se dă ca `password`.

Metrici: solicitări ale clienților, accesări, erori, KiB schimbați cu clienții și cu serverele, rata de accesare (`squid.cachemgr.client_http.hit_rate`), solicitări abandonate, clienți, descriptori de fișier folosiți și maximi, stocare.

## Lighttpd

Pagina `mod_status` (`status.status-url = "/server-status"`), citită ca `?auto`. Cum portul 80 al gazdei aparține de obicei Apache sau nginx, adresa se indică explicit:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrici: solicitări și octeți (totaluri, pe secundă), conexiuni active și inactive, timp de funcționare.

## Supervisor

API-ul XML-RPC al Supervisor, prin socketul Unix `[unix_http_server]` (găsit singur la `/run/supervisor.sock`, `/var/run/supervisor.sock`…) sau prin `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Un socket sub `/tmp` este invizibil pentru agent (`PrivateTmp` din unitatea sa systemd): pune-l sub `/run`.

O verificare `supervisord.process.status` pe program: RUNNING OK, STARTING UNKNOWN, STOPPED avertisment, FATAL, EXITED și BACKOFF critic, cu motivul dat de Supervisor. Metrici: programe pe stare, timpul de funcționare al fiecăruia.

## Fluentd

Pluginul `monitor_agent` al Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Pe plugin (etichetele `plugin_id`, `type`, `plugin_category`): chunk-uri și octeți în coadă, spațiu liber în buffer (`fluentd.buffer_available_buffer_space_ratios`), reîncercări, înregistrări emise și scrise, rollback-uri, flush-uri lente. Dă un nume fiecărui plugin (`@id`): fără el, identificatorul se schimbă la fiecare repornire a Fluentd.

## PowerDNS

API-ul serverului web încorporat, cu cheia API (`webserver=yes`, `api=yes`, `api-key=…`). Două sonde: `powerdns` (server autoritativ, portul 8081) și `powerdns_recursor` (portul 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Server autoritativ: interogări UDP și TCP, răspunsuri, latență, cache-uri de pachete și de interogări (rata de accesare), SERVFAIL, expirări de timp, pachete corupte, coadă, semnături. Recursor: întrebări, interogări de ieșire, răspunsuri pe interval de latență, cache-uri și rata de accesare, SERVFAIL, NXDOMAIN, expirări de timp, interogări concurente, latență. Verificările `powerdns.authoritative.security_status` și `powerdns.recursor.security_status`: avertisment când PowerDNS recomandă o actualizare, critic când versiunea este vulnerabilă.

## OpenLDAP

Baza de date `cn=Monitor` a slapd: conexiuni, operații inițiate și terminate pe tip, octeți și intrări trimise, fire (`openldap.threads`, eticheta `status`), cititori și scriitori în așteptare, timp de funcționare. Baza de date `monitor` trebuie declarată în slapd, cu drept de citire pentru contul agentului:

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

Starea pe portul de management (`KC_HEALTH_ENABLED=true`, `/health/ready`, baza de date inclusă) și sesiunile prin API-ul de administrare. Pentru sesiuni, un client confidențial al realm-ului `master` cu „Service accounts roles”, al cărui cont de serviciu deține `view-realm` și `view-users` ale clientului `<realm>-realm` din fiecare realm citit:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrici: `keycloak.health.ready`, sesiuni active și offline pe realm și pe client, utilizatori pe realm. Verificările `keycloak.can_connect` (DOWN: critic, cu verificările care eșuează) și `keycloak.admin_api`. Metricile JVM și HTTP ale Keycloak sunt publicate doar în formatul Prometheus (`/metrics`): citește-le cu [cititorul OpenMetrics](/ro/docs/generic-collection/).

## Sonatype Nexus

API REST: disponibilitatea (`/service/rest/v1/status`) și posibilitatea de scriere (`nexus.writable`, critic când este doar în citire) fără cont; cu un cont al cărui rol deține `nx-metrics-all` și `nx-blobstores-read`: verificările de sănătate ale sistemului (`nexus.health`, avertisment cu numele verificărilor care eșuează), heap-ul JVM, fire, solicitări și răspunsuri HTTP pe clasă, latență, dimensiunea și spațiul liber al blob store-urilor.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: starea fiecărei componente (`harbor.component`, fără cont) și a întregului (`harbor.status`), versiunea și indicatorul de citire exclusivă; cu un cont de administrator: proiecte, depozite, stocare consumată, discul registry-ului (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Comenzile de patru litere `mntr` și `ruok` pe `127.0.0.1:2181`. Începând cu ZooKeeper 3.5 trebuie listate în `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` în imaginea Docker oficială). Metrici: latențe, solicitări în așteptare, conexiuni, znode-uri, watch-uri, ephemerals, dimensiunea datelor, descriptori de fișier, followeri și followeri sincronizați (pe leader), pachete, rol (`zookeeper.server_state`). Verificările `zookeeper.can_connect` și `zookeeper.ruok`.

## Ceph

`ceph status` și `ceph df` ca JSON, pe un nod al clusterului care are instrumentul `ceph` și un keyring lizibil; în modul auto, doar când există `/etc/ceph/ceph.conf`. Un client doar în citire ajunge (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrici (eticheta `ceph_fsid`): monitoare și cvorum, OSD-uri up și in, placement group-uri pe stare și ponderea active+clean, capacitate și utilizare, debit și operații, utilizarea și spațiul disponibil al fiecărui pool. Verificarea `ceph.overall_status`: HEALTH_WARN ca avertisment, HEALTH_ERR drept critic, cu verificările de sănătate nesilențiate. Un singur agent per cluster este suficient.
