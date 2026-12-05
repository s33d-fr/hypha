---
id: monitors
path: /de/docs/monitors/
title: Monitore und Vorlagen
nav: Monitore
section: Alarmieren und handeln
order: 40
updated: 2026-12-04
description: Die Monitor-Typen von HYPHA (Metrik, Host, Prüfung, Logs, APM, Synthetic, Anomalie, Prognose, Ausreißer, zusammengesetzt, Änderung, Ereignis, Prozess, Fehler, SLO), ihre Schwellenwerte, Optionen und der Vorlagenkatalog.
lead: Ein Monitor wertet Daten jede Minute aus und ändert seinen Zustand. Beginnen Sie mit einer Vorlage aus dem Katalog, es gibt mehr als 90, oder schreiben Sie Ihre eigene mit Live-Vorschau.
---
{{video:5-moniteurs}}

## Zustände

| Zustand | Bedeutung |
|---|---|
| OK | unter den Schwellenwerten |
| Warnung | Schwellenwert `warning` überschritten |
| Alarm | Schwellenwert `critical` überschritten |
| Keine Daten | keine Daten im Zeitfenster (`no_data_s`) |

Ein gruppierter Monitor (`by {host}`) hat pro Gruppe einen Zustand. Jeder Zustandswechsel wird aufgezeichnet, benachrichtigt die Kanäle des Monitors und erzeugt ein Ereignis.

## Typen

| Typ | Was er auswertet |
|---|---|
| `metric` | eine Metrikabfrage über ein Zeitfenster (Mittelwert, Maximum, Minimum, Summe, letzter Wert) |
| `host` | ein Host, dessen Agent seit der eingestellten Frist nichts gesendet hat |
| `service_check` | der schlechteste jüngste Zustand einer Prüfung (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry` …) |
| `log` | die Zeilenzahl einer Suche über ein Zeitfenster, gruppiert nach Feld oder Attribut |
| `apm` | Fehlerrate, p95-Latenz oder Durchsatz eines Services |
| `synthetic` | N aufeinanderfolgende Fehlschläge eines Synthetic-Tests |
| `anomaly` | der Anteil der Punkte außerhalb der üblichen Grenzen (gleitender Mittelwert, gleiche Zeitfenster der letzten 7 Tage oder saisonale Zerlegung) |
| `forecast` | die Zeit, bis eine Kurve einen Schwellenwert überschreitet, per robuster Regression (zum Beispiel Datenträger in 48 h voll) |
| `outlier` | die Gruppe, die von den anderen abweicht (Median Absolute Deviation) |
| `composite` | ein logischer Ausdruck über andere Monitore: `12 && (13 \|\| !14)` |
| `change` | die Änderung einer Abfrage gegenüber dem gleichen Zeitfenster zuvor |
| `event` | die Anzahl der Ereignisse einer Suche (zum Beispiel SNMP-Traps) |
| `process` | die Anzahl der Prozesse mit einem bestimmten Namen auf jedem Host |
| `error_tracking` | neue oder zurückgekehrte Issues der Seite Fehler |
| `slo` | das verbleibende Fehlerbudget oder die Burn Rate eines SLO |

Das Formular zeigt eine Live-Vorschau: die Gruppen, ihren Zustand, das Diagramm und je nach Typ die Anomaliegrenzen oder die Prognose.

## Schwellenwerte und Optionen

- `critical` und `warning`, mit optionalem Erholungsschwellenwert (`critical_recovery`, `warning_recovery`), um Flattern um einen Wert zu vermeiden.
- **Priorität** von P1 (kritisch) bis P5 (Information).
- **Aufeinanderfolgende Auswertungen** vor dem Alarmieren und vor der Rückkehr zu OK.
- **Auswertungsverzögerung** für verspätete Daten.
- **Host-Abhängigkeit** (standardmäßig an): Antwortet ein Host nicht mehr, werden die übrigen Alarme dieses Hosts zurückgehalten und benachrichtigen nicht. Ein Monitor kann auch von anderen Monitoren abhängen.
- **Flapping**: Ab mehr als 5 Wechseln in 30 Minuten gibt es eine einzige Benachrichtigung „instabil“, danach Stille, bis sich die Lage beruhigt.
- **Erneute Benachrichtigung**, solange der Alarm andauert, und **Eskalationen** an andere Kanäle nach einer Frist ohne Quittierung.
- **Stummschalten** bis zu einem Datum oder unbefristet.

## Die Nachricht

Die Benachrichtigungsnachricht akzeptiert Variablen und bedingte Blöcke:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variablen: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` und `{{eta}}` für eine Prognose. Blöcke: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Die Erwähnung `@canal-<id>` fügt für diese Nachricht einen Kanal hinzu.

## Der Vorlagenkatalog

**Monitore › Neuer Monitor › Aus einer Vorlage**: mehr als 180 Vorlagen nach Familie, jede mit ihren Variablen (Ziel-Tags, Schwellenwerte, Service). Namen und Beschreibungen der Vorlagen und die von ihnen erzeugten Monitore sind vorerst französisch; jeder Monitor lässt sich umbenennen.

| Familie | Beispiele |
|---|---|
| System | CPU oder Speicher ausgelastet, E/A-Wartezeit der Datenträger, Datenträger fast voll, Datenträger in 48 h voll, Inodes, Swap, ungewöhnliche Last, Host meldet sich nicht, Neustart erforderlich |
| Dienste | systemd-Unit fehlgeschlagen, Windows-Dienst beendet, launchd-Daemon beendet, Supervisor-Programm fehlgeschlagen |
| Sicherheit | Zertifikat läuft bald ab, ausstehende Sicherheitsupdates, SSH-Brute-Force-Angriff, SSH nicht erreichbar, Wazuh-Daemon gestoppt, Wazuh-Agents getrennt, Suricata stumm, von Suricata verworfene Pakete, Suricata-Alarme mit Schweregrad 1 |
| Anwendungen | HTTP-5xx-Fehler, p95-Latenz, neuer Anwendungsfehler |
| Datenbanken, Message Queues, Suche | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (Listen-Queue, Prozesslimit erreicht), Varnish (kranker Backend, verworfene Sitzungen), Squid, Lighttpd, Gunicorn |
| Speicher | ZooKeeper, Ceph-Cluster-Gesundheit, Ceph-Pool fast voll, Btrfs beeinträchtigt oder ohne nicht zugewiesenen Platz, hängender NFS-Mount, NFS-Server gestoppt, NFS-Wiederholungen |
| Verzeichnis und Identität, DNS | OpenLDAP, Keycloak, PowerDNS und sein Recursor (verwundbare Version, SERVFAIL) |
| Repositories und Registries, Logs | Nexus (schreibgeschützt, Zustand), Harbor (Komponente ausgefallen, Datenträger), Fluentd (Puffer voll, Ausgabe hängt) |
| Netzwerk | Schnittstelle ausgefallen, Gerät nicht erreichbar |
| Mail | Postfix-Queue |
| Synthetic | Synthetic-Test schlägt fehl |
| Kubernetes, Cloud, Virtualisierung | Cluster, Nodes, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Generische Erfassung | OpenMetrics-Ziel nicht erreichbar, Serienlimit erreicht, Plugin alarmiert, Syslog-Empfang fehlerhaft, stummes Syslog-Gerät, verworfene Syslog-Zeilen, über Syslog empfangene schwere Fehler |
| KI und GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nicht erreichbar, Queue, Latenz; NVIDIA-GPU zu heiß, ausgelastet, Speicher voll, gestört |

Ein neuer Workspace erhält sechs Katalog-Monitore, die mit einem E-Mail-Kanal an die Adresse des Kontos verknüpft sind: Host meldet sich nicht, Datenträger fast voll, Speicher ausgelastet, systemd-Unit fehlgeschlagen, Windows-Dienst beendet, Zertifikat läuft bald ab.
