---
id: applications
path: /de/docs/applications-and-services/
title: "Anwendungen und Dienste: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph …"
nav: Anwendungen und Dienste
section: Integrationen
order: 27
updated: 2026-11-20
description: "Eigene Sonden des HYPHA-Agents für PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (autoritativer Server und Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper und Ceph: Einstellungen, Berechtigungen, Metriken und Prüfungen."
lead: Jede Software wird über ihre native Schnittstelle (Statusseite, Admin-Socket, Statistikbefehl, REST-API) schreibgeschützt ausgelesen.
---
## Prinzip

Diese Sonden folgen den Regeln der übrigen Integrationen ([System, Web und Mail](/de/docs/integrations/)): Im Modus `auto` schaltet sich eine Sonde ein, deren Software unter der üblichen Adresse antwortet; Sonden, die ein Konto, einen Schlüssel oder eine Adresse ohne Standardwert brauchen, starten erst, wenn man ihnen eines davon gibt. Sobald die Software einmal gesehen wurde, wird ihre Prüfung `<name>.can_connect` kritisch, wenn sie nicht mehr antwortet. Kumulative Zähler werden zu Differenzen pro Intervall. Mehrere Ziele einer Sonde werden mit `instances` deklariert ([Konfiguration](/de/docs/configuration/)).

Jede Sonde hat ihre [Monitor-Vorlagen](/de/docs/monitors/) und ihr fertiges Dashboard (**Dashboards › Katalog**).

## PHP-FPM

Der Agent spricht FastCGI direkt mit dem Pool-Socket und liest dessen Statusseite: Im Webserver muss keine Seite geöffnet werden. Ohne Einstellungen wird jeder Socket `/run/php/php*-fpm.sock` oder `/run/php-fpm/*.sock` gelesen, ein Pool pro Socket. In der Konfiguration jedes Pools:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metriken (Tag `pool`): aktive, inaktive und gesamte Prozesse, Auslastungsanteil (`php_fpm.processes.usage`), Listen-Queue (`php_fpm.listen_queue.size`), angenommene und langsame Anfragen, Obergrenze `pm.max_children` erreicht (`php_fpm.processes.max_reached`). Prüfungen `php_fpm.can_connect` und `php_fpm.can_ping`. Ein Pool ohne Statusseite bleibt „inaktiv“ (`hypha-agent status` zeigt es an), ohne zu alarmieren.

## Gunicorn

Der Agent erkennt Gunicorn-Master in `/proc` (Titel `gunicorn: master [name]`, wenn setproctitle installiert ist, sonst `--name` oder das WSGI-Modul der Befehlszeile) und zählt ihre Worker, ausgelastet oder frei (`gunicorn.worker_processes`, Tags `app` und `state`). Prüfung `gunicorn.is_running`: kritisch, wenn eine bereits gesehene (oder in `apps` aufgeführte) Anwendung keinen Master oder keinen Worker mehr hat.

Die Anfragen stammen aus dem nativen StatsD von Gunicorn, das der Agent empfängt:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

StatsD-Metriken von Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (Formen ab Varnish 6.5 und ältere) sowie der Backend-Zustand über `varnishadm backend.list -j`. Für ein Varnish in einem Container oder eine benannte Instanz:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metriken: Client-Anfragen, Cache-Treffer, Passes und Misses, Trefferquote (`varnish.cache_hit_rate`), Objekte, Ablauf und Verdrängungen (`varnish.n_lru_nuked`), verworfene Sitzungen, Worker-Threads, Verbindungen, Anfragen und Fehler pro Backend, belegter und freier Speicher. Eine Prüfung `varnish.backend_healthy` pro Backend (kritisch, wenn es seine Probes nicht besteht). Ohne Zugriff auf das Secret von `varnishadm` wird der Backend-Zustand nicht gelesen, und der Rest läuft weiter.

## Squid

Cache-Manager-Seiten, die Squid auf seinem eigenen Port bereitstellt (`http://127.0.0.1:3128/squid-internal-mgr/counters` und `info`); die Standardkonfiguration (`http_access allow localhost manager`) genügt von der Maschine selbst aus. Ein `cachemgr_passwd` wird als `password` angegeben.

Metriken: Client-Anfragen, Treffer, Fehler, mit Clients und Servern ausgetauschte KiB, Trefferquote (`squid.cachemgr.client_http.hit_rate`), abgebrochene Anfragen, Clients, genutzte und maximale Dateideskriptoren, Speicher.

## Lighttpd

Seite `mod_status` (`status.status-url = "/server-status"`), als `?auto` gelesen. Da Port 80 des Hosts meist Apache oder nginx gehört, wird die Adresse angegeben:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metriken: Anfragen und Bytes (Summen, pro Sekunde), aktive und inaktive Verbindungen, Betriebszeit.

## Supervisor

XML-RPC-API von Supervisor, über den Unix-Socket von `[unix_http_server]` (wird von selbst unter `/run/supervisor.sock`, `/var/run/supervisor.sock` … gefunden) oder den `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Ein Socket unter `/tmp` ist für den Agent unsichtbar (`PrivateTmp` seiner systemd-Unit): Legen Sie ihn unter `/run` ab.

Eine Prüfung `supervisord.process.status` pro Programm: RUNNING OK, STARTING UNKNOWN, STOPPED Warnung, FATAL, EXITED und BACKOFF kritisch, mit dem von Supervisor genannten Grund. Metriken: Programme pro Zustand, Betriebszeit jedes Programms.

## Fluentd

Das Plugin `monitor_agent` von Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Pro Plugin (Tags `plugin_id`, `type`, `plugin_category`): Chunks und Bytes in der Warteschlange, freier Pufferplatz (`fluentd.buffer_available_buffer_space_ratios`), Wiederholungen, gesendete und geschriebene Records, Rollbacks, langsame Flushes. Benennen Sie jedes Plugin (`@id`): Ohne `@id` ändert sich sein Bezeichner bei jedem Neustart von Fluentd.

## PowerDNS

API des eingebauten Webservers, mit dem API-Schlüssel (`webserver=yes`, `api=yes`, `api-key=…`). Zwei Sonden: `powerdns` (autoritativer Server, Port 8081) und `powerdns_recursor` (Port 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Autoritativer Server: UDP- und TCP-Anfragen, Antworten, Latenz, Paket- und Abfrage-Caches (Trefferquote), SERVFAIL, Timeouts, fehlerhafte Pakete, Queue, Signaturen. Recursor: Fragen, ausgehende Abfragen, Antworten nach Latenz-Bucket, Caches und Trefferquote, SERVFAIL, NXDOMAIN, Timeouts, gleichzeitige Abfragen, Latenz. Prüfungen `powerdns.authoritative.security_status` und `powerdns.recursor.security_status`: Warnung, wenn PowerDNS ein Upgrade empfiehlt, kritisch, wenn die Version verwundbar ist.

## OpenLDAP

Die Datenbank `cn=Monitor` von slapd: Verbindungen, begonnene und abgeschlossene Operationen pro Typ, gesendete Bytes und Einträge, Threads (`openldap.threads`, Tag `status`), Lese- und Schreibwartende, Betriebszeit. Die Datenbank `monitor` muss in slapd deklariert sein, mit Lesezugriff für das Konto des Agents:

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

Gesundheitszustand am Management-Port (`KC_HEALTH_ENABLED=true`, `/health/ready`, Datenbank eingeschlossen) und Sitzungen über die Admin-API. Für die Sitzungen ein vertraulicher Client des Realms `master` mit „Service accounts roles“, dessen Service Account `view-realm` und `view-users` des Clients `<realm>-realm` jedes gelesenen Realms besitzt:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metriken: `keycloak.health.ready`, aktive und Offline-Sitzungen pro Realm und pro Client, Benutzer pro Realm. Prüfungen `keycloak.can_connect` (DOWN: kritisch, mit den fehlschlagenden Prüfungen) und `keycloak.admin_api`. Die JVM- und HTTP-Metriken von Keycloak werden nur im Prometheus-Format (`/metrics`) veröffentlicht: Lesen Sie sie mit dem [OpenMetrics-Reader](/de/docs/generic-collection/).

## Sonatype Nexus

REST-API: Verfügbarkeit (`/service/rest/v1/status`) und Schreibbarkeit (`nexus.writable`, kritisch bei schreibgeschütztem Zustand) ohne Konto; mit einem Konto, dessen Rolle `nx-metrics-all` und `nx-blobstores-read` besitzt: Systemgesundheitsprüfungen (`nexus.health`, Warnung mit den Namen der fehlschlagenden Prüfungen), JVM-Heap, Threads, HTTP-Anfragen und -Antworten pro Klasse, Latenz, Größe und freier Platz der Blob Stores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: Zustand jeder Komponente (`harbor.component`, kein Konto nötig) und des Ganzen (`harbor.status`), Version und Schreibschutz-Flag; mit einem Administratorkonto: Projekte, Repositories, belegter Speicher, Registry-Datenträger (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Four-Letter-Befehle `mntr` und `ruok` auf `127.0.0.1:2181`. Seit ZooKeeper 3.5 müssen sie in `4lw.commands.whitelist=mntr,ruok,srvr` aufgeführt sein (`ZOO_4LW_COMMANDS_WHITELIST` im offiziellen Docker-Image). Metriken: Latenzen, ausstehende Anfragen, Verbindungen, Znodes, Watches, Ephemerals, Datengröße, Dateideskriptoren, Follower und synchronisierte Follower (auf dem Leader), Pakete, Rolle (`zookeeper.server_state`). Prüfungen `zookeeper.can_connect` und `zookeeper.ruok`.

## Ceph

`ceph status` und `ceph df` als JSON, auf einem Cluster-Node mit dem Werkzeug `ceph` und einem lesbaren Keyring; im Modus auto nur, wenn `/etc/ceph/ceph.conf` existiert. Ein schreibgeschützter Client genügt (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metriken (Tag `ceph_fsid`): Monitore und Quorum, OSDs up und in, Placement Groups pro Zustand und Anteil active+clean, Kapazität und Belegung, Durchsatz und Operationen, Belegung und verfügbarer Platz jedes Pools. Prüfung `ceph.overall_status`: HEALTH_WARN als Warnung, HEALTH_ERR als kritisch, mit den nicht stummgeschalteten Gesundheitsprüfungen. Ein Agent pro Cluster genügt.
