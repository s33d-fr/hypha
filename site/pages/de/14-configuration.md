---
id: configuration
path: /de/docs/configuration/
title: Referenz der Agent-Konfiguration
nav: Agent-Konfiguration
section: Agent installieren
order: 14
updated: 2026-12-04
description: "Alle Schlüssel von hypha.yaml und conf.d: Schlüssel, Server, Tags, Logs, Prozesse, Netzwerk, Prüfungen, Integrationen, SNMP, Aktionen, Updates."
lead: Eine Hauptdatei, Ergänzungen in conf.d und ein Befehl, der alles vor einem Neustart prüft.
---
## Wo die Konfiguration liegt

| System | Hauptdatei | Ergänzungen |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` im Container | eingebundenes `/etc/hypha/conf.d/` |

Lesereihenfolge:

- Die Dateien `conf.d/*.yaml` werden nach der Hauptdatei in alphabetischer Reihenfolge gelesen und Schlüssel für Schlüssel zusammengeführt: Ein Objekt wird zusammengeführt, eine Liste ersetzt die Liste, ein fehlender Schlüssel behält seinen Wert.
- Die Variablen `HYPHA_API_KEY` und `HYPHA_URL` haben Vorrang vor den Dateien.
- Eine unlesbare oder ungültige Datei stoppt den Agent: nie eine halb gelesene Konfiguration. Ein unbekannter Schlüssel ist nur eine Warnung.

Vor jedem Neustart:

```bash
sudo hypha-agent check-config
```

Der Befehl zeigt die zusammengeführte Konfiguration mit maskierten Secrets und nennt die Quelldatei jedes Fehlers.

## Allgemeine Schlüssel

| Schlüssel | Standard | Zweck |
|---|---|---|
| `api_key` | (erforderlich) | Ingestion-Schlüssel, `hph_` gefolgt von 40 Zeichen |
| `url` | `https://hypha.s33d.fr` | Eingangsserver; bei Selbst-Hosting Ihre eigene Adresse |
| `hostname` | Systemname | Hostname in HYPHA |
| `language` | `fr` | Sprache des lokalen Protokolls, von `hypha-agent status` und anderen Befehlen: einer der 22 Schnittstellencodes (`en`, `de`, `ja`…); `HYPHA_LANG` überschreibt ihn. An HYPHA gesendete Texte folgen der jeweiligen Sprache jedes Benutzers |
| `tags` | `{}` | Tags, die an alles angehängt werden, was der Agent sendet; Schlüssel `a-z 0-9 _ . - /` |
| `interval` | `15s` | Intervall für Metriken und Prüfungen (mindestens 1 s) |
| `tls_skip_verify` | `false` | Zertifikatsprüfung nur für einen selbst gehosteten Server mit internem Zertifikat deaktivieren |
| `proxy` | (leer) | HTTP-Proxy; leer = Variablen `HTTPS_PROXY` und `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | Festplattenpuffer für fehlgeschlagene Sendungen; die ältesten gehen über die Grenze hinaus verloren |

## Logs

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Eine JSON-Zeile wird dekodiert: `message` oder `msg` wird zur Nachricht, `level` oder `severity` zum Status, der Rest geht in die Attribute. Eine Nachricht wird bei 32 KiB abgeschnitten. Um das Volumen serverseitig zu verringern, siehe auch die [Ausschlussfilter](/de/docs/logs/#ausschlussfilter-und-sampling).

## Prozesse, Netzwerk, Container

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Prüfungen

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

HTTP- und TCP-Prüfungen starten vom Host aus: Sie sehen interne Adressen. Für geplante Tests mit Verlauf und Assertions siehe [Synthetic-Tests](/de/docs/synthetics/).

## Integrationen

Jede Integration schaltet sich selbst ein, wenn ihre Software erkannt wird (`enabled: auto`), oder wird erzwungen (`true`) oder abgeschaltet (`false`). Ihr Zustand erscheint unter **Einstellungen › Agents**: ok, nicht vorhanden, deaktiviert oder der aufgetretene Fehler. Jede ist auf den Seiten [Integrationen](/de/docs/integrations/), [Datenbanken](/de/docs/databases/), [SNMP](/de/docs/snmp/), [Clouds](/de/docs/cloud/), [Virtualisierung](/de/docs/virtualization/), [Kubernetes](/de/docs/kubernetes/), [KI und GPU](/de/docs/ai-and-gpu/) und [Generische Erfassung](/de/docs/generic-collection/) beschrieben (`integrations.openmetrics`, `integrations.plugins`: Listen, die sich auch über `conf.d`-Dateien hinweg addieren).

### Mehrere Instanzen

Um mehrere Ziele einer Integration auszulesen (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), geben Sie eine Liste `instances` an. Jeder Eintrag hat einen `name` (Kleinbuchstaben, Ziffern, `-` und `_`), geht von den Standardwerten der Integration aus und addiert sich über `conf.d`-Dateien hinweg. Seine Daten tragen den Tag `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Anwendungsmetriken und Traces

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Ein Lauschen außerhalb des Loopback löst eine Warnung aus: Es öffnet den Port zum Netzwerk.

Der Syslog-Empfang (`syslog:`, standardmäßig aus) ist unter [Generische Erfassung](/de/docs/generic-collection/#syslog-empfang) beschrieben.

## Steuerkanal, Updates, Aktionen

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Aktionen sind standardmäßig aus. Der eigene Dienst des Agents wird nie angetastet, unabhängig von der Liste. Ein benanntes Skript muss einen absoluten Pfad haben, root gehören und weder für die Gruppe noch für andere schreibbar sein; es läuft ohne Argumente, und seine Ausgabe ist auf 64 KiB begrenzt. Siehe [Erklären und reparieren](/de/docs/explain-and-repair/) und [Flotte und Updates](/de/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Versionen, Profile und SNMPv3-Einstellungen finden Sie auf der Seite [SNMP](/de/docs/snmp/). SNMP-Secrets bleiben in der Konfiguration des Agents: Sie gehen nie an den Server.
