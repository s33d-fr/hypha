---
id: security
path: /de/docs/security/
title: Sicherheit
nav: Sicherheit
section: Verwalten
order: 54
updated: 2026-12-02
description: "Sicherheitsmaßnahmen von HYPHA: Agent ohne offenen Port, signierte Updates, schreibgeschützte Konnektoren, Reparaturen per Allowlist, gehashte Schlüssel, Maskierung, Audit, Hosting in Frankreich."
lead: Was HYPHA tut, um zu begrenzen, was ein Agent, ein Schlüssel oder ein Konto darf, und wohin Ihre Daten gehen.
---
## Der Agent

- **Kein offener Port** standardmäßig auf dem Host: Der Agent sendet seine Daten über HTTPS und fragt den Server selbst nach Anweisungen ab. StatsD und das OTLP-Relay lauschen nur auf dem Loopback; jede andere Adresse löst eine Warnung aus.
- **Netzwerkempfänger, standardmäßig aus**: Zwei Empfänger öffnen einen Port auf allen Adressen des Hosts, sobald Sie sie aktivieren. SNMP-Traps (`snmp.traps`) lauschen auf UDP-Port 162. Der Syslog-Empfang (`syslog`) lauscht auf Port 514 über UDP und TCP. Zur Eingrenzung legen Sie eine bestimmte Lauschadresse fest (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), beschränken die zugelassenen Syslog-Absender mit `syslog.allowed_sources` und filtern diese Ports in der Firewall.
- **Router und Abwehr**: Der Agent liest den Router schreibgeschützt und ändert nichts daran; von den verbundenen Geräten verlässt nur ihre Anzahl das Netz, und jede Öffnung des Routers wird mit ihrem Port und der angesteuerten lokalen Adresse gesendet. Web-Zugriffslogs werden vor Ort gelesen und nie gesendet. Windows-Anmeldungen (4624, 4625), die der Agent standardmäßig für die Abwehr liest, bleiben auf dem Host, außer Sie listen den Kanal Security auf. Um bereits gesehene Geräte wiederzuerkennen, behält der Agent auf dem Host einen gesalzenen Hash ihrer MAC-Adressen; dieser Hash ist nicht anonym und verlässt den Host nie. Die Abwehr erkennt, blockiert aber nichts. Siehe [Router und Abwehr](/de/docs/boxes-and-defense/).
- **Serverzertifikat geprüft**; das Abschalten der Prüfung (`tls_skip_verify`) löst eine Warnung aus.
- **Berechtigungen**: Unter Linux läuft der Agent als root, um jedes Log und `/proc` zu lesen. Die systemd-Unit härtet ihn ab: `/usr`, `/boot` und `/etc` sind für ihn schreibgeschützt, `/home` schreibgeschützt, privates `/tmp`, keine Rechteausweitung, Schreibzugriff nur unter `/var/lib/hypha`, Obergrenzen für CPU und Speicher. Unter Windows läuft er als LocalSystem-Dienst.
- **Konfiguration**: `hypha.yaml` im Modus 600. Secrets (SNMP, Datenbanken, Clouds) bleiben in der Konfiguration des Agents und gehen nie an den Server; `check-config` zeigt sie maskiert.

## Signierte Updates

Jede veröffentlichte Binärdatei ist in `SHA256SUMS` aufgeführt, signiert mit **ed25519**. Der Agent prüft die Signatur mit dem in ihn eingebauten öffentlichen Schlüssel, dann die Summe der Binärdatei und führt sie anschließend aus, um ihre Version und die Konfiguration zu prüfen, bevor er sie installiert. Eine fehlende oder falsche Signatur stoppt das Update. Siehe [Flotte und Updates](/de/docs/fleet/).

Die Skriptinstallation prüft die SHA-256-Summe der heruntergeladenen Binärdatei.

## Schreibgeschützte Konnektoren

Jeder Konnektor verlangt die kleinste Leseberechtigung, die der Anbieter bietet:

| Konnektor | Verlangte Berechtigung |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | Rolle Reader auf dem Abonnement |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | „Consumer“-Schlüssel, beschränkt auf `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | Rolle ReadOnly |
| Proxmox VE | Token mit der Rolle PVEAuditor |
| Kubernetes | `get`, `list`, `watch` auf Nodes, Pods, Events, Workloads; keine Secrets, Logs oder `exec` |
| Datenbanken | `pg_monitor`, `PROCESS` und `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ-Tag `monitoring`; schreibgeschützte Sitzungen |
| SNMP | schreibgeschütztes v3-Konto, `authPriv` empfohlen |

## Reparaturen per Allowlist

Remote-Aktionen sind standardmäßig aus. Wenn sie an sind, lassen sie nur benannte Aktionen zu, auf den von der Konfiguration des Hosts erlaubten Diensten, mit einer Sperrliste (SSH, der Agent selbst, systemd). Kein freier Befehl; ein Skript wird über seinen Namen bezeichnet, sein Pfad stammt vom Host. Eine Aktion muss von einem Administrator freigegeben werden und läuft ab, wenn niemand sie abholt. Siehe [Erklären und reparieren](/de/docs/explain-and-repair/).

## Konten, Schlüssel und Protokolle

- Vier Rollen (nur lesen, Mitglied, Administrator, Eigentümer).
- Schlüssel aus 40 zufälligen Zeichen; HYPHA behält nur ihren SHA-256-Fingerabdruck und zeigt sie nur einmal. Ein Ingestion-Schlüssel öffnet die API der Oberfläche nicht.
- Secrets von Benachrichtigungskanälen werden nie wieder angezeigt.
- Das [Audit-Log](/de/docs/accounts-and-roles/#audit-log) bewahrt jeden Schreibvorgang, seinen Urheber und seine IP-Adresse 13 Monate lang auf.

## Daten

- Gehosteter Dienst: auf der eigenen Infrastruktur von S33D, in Frankreich. Verschlüsselung bei der Übertragung (HTTPS).
- Erklärungen und Postmortems werden vom Modell von S33D auf dessen eigenen Servern geschrieben: Nichts geht an einen KI-Anbieter.
- Die [Maskierung](/de/docs/logs/#sensible-daten-maskieren) entfernt Secrets aus Logs, bevor sie geschrieben werden, standardmäßig für die Regel `secrets`.
- Von S33D aus ausgeführte Synthetic-Tests und Webhooks zielen nur auf öffentliche Adressen: Das interne Netzwerk von S33D ist ihnen verschlossen.
- Öffentliche Statusseiten und freigegebene Dashboards zeigen nur, was Sie gewählt haben.
- Selbst hosten: Nichts verlässt Ihren Server.

Die Verarbeitung personenbezogener Daten ist in der [Datenschutzerklärung](/de/privacy/) beschrieben.

## Eine Schwachstelle melden

Schreiben Sie an [contact@s33d.fr](mailto:contact@s33d.fr) mit den Schritten zur Reproduktion. Bitte geben Sie uns vor einer Veröffentlichung Zeit, sie zu beheben.
