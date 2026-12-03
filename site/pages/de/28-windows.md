---
id: windows
path: /de/docs/windows/
title: "Windows: Ereignisprotokolle, Leistungsindikatoren, WMI, Active Directory und DNS"
nav: Windows
section: Integrationen
order: 28
updated: 2026-11-21
description: Windows und Windows Server mit HYPHA überwachen - Ereignisprotokolle gefiltert nach Kanal, Stufe, Quelle und Ereignis-ID, Leistungsindikatoren und WMI-Abfragen nach Ihrer Wahl, Active-Directory-Domänencontroller und Microsoft-DNS-Server.
lead: Die Ereignisprotokolle Ihrer Wahl, die Indikatoren und WMI-Klassen Ihrer Software und zwei Windows-Server-Rollen, die ab Werk überwacht werden - Active Directory und DNS.
---
Der Windows-Agent ([Installation](/de/docs/agent-windows/)) läuft als Dienst unter dem Systemkonto: Er liest jedes Protokoll, Sicherheit eingeschlossen, und die Leistungsindikatoren des Hosts. Alles Folgende ist schreibgeschützt.

## Ereignisprotokolle

Standardmäßig sendet der Agent die Protokolle **System** und **Anwendung**. Die Liste `logs.windows_eventlog` nimmt Kanalnamen oder Objekte mit Filtern auf:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| Einstellung | Wirkung |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; leer = alle |
| `event_ids`, `exclude_event_ids` | IDs (`4625`) oder Bereiche (`4624-4634`), die behalten oder ausgeschlossen werden |
| `local_event_ids` | IDs, die der Agent für seine eigenen Prüfungen (Host-Abwehr) liest und nie sendet; auch in `event_ids` aufnehmen, wenn diese Liste gesetzt ist |
| `providers`, `exclude_providers` | Quellen (Provider), die behalten oder ausgeschlossen werden, Groß-/Kleinschreibung egal, Muster mit `*` und `?` erlaubt |
| `service` | HYPHA-Dienst der Zeilen des Kanals (Standard: der Quellenname) |
| `tags` | Tags, die den Zeilen des Kanals hinzugefügt werden |

Ohne `Security`-Eintrag in der Liste liest der Agent die Ereignisse 4624 und 4625 dieses Kanals standardmäßig für die [Host-Abwehr](/de/docs/boxes-and-defense/), nur auf dem Host: Keine dieser Zeilen wird gesendet. Ein `Security`-Eintrag in Ihrer Liste hat Vorrang, mit seinen Filtern.

Die behaltenen Stufen und IDs fließen in die XPath-Abfrage ein, die an Windows geht: Das Sicherheitsprotokoll eines Domänencontrollers wird nicht vollständig gelesen. Ein herausgefiltertes Ereignis wird nicht gesendet, aber die Leseposition rückt weiter: Nach einem Neustart wird nichts erneut gelesen. Sicherheitsereignisse liegen auf Stufe 0; filtern Sie sie mit `audit_success` und `audit_failure`, nicht mit `information`. Ein benannter Kanal (`…/Operational`, `…/Admin`) wird wie jeder andere gelesen; `wevtutil el` listet sie auf.

Jede Zeile hat die Quelle `eventlog` und die Attribute `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 bis 5), `.level_name` (die oben genannten Namen aus `levels`), `.audit` (`success` oder `failure`), `.task`, `.opcode`, `.keywords`, die von Windows in seiner eigenen Sprache gerenderten Bezeichnungen (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` und die Ereignisdaten (`@eventlog.data.TargetUserName` …). Suchbeispiel: `source:eventlog @eventlog.event_id:4625`.

Die Metrik `windows.eventlog.events` zählt die erfassten Ereignisse pro Kanal (`channel`) und Status (`status`). Monitor-Vorlagen (Familie **Windows** des Katalogs): kritisches Windows-Ereignis, unerwartetes Herunterfahren (6008), Anmeldefehler (4625, Kanal Sicherheit hinzufügen), gesperrtes Konto (4740), Fehler pro Protokoll. Fertiges Dashboard: „Journaux d'événements Windows“.

## Leistungsindikatoren

Die Indikatoren Ihrer Software, nach Ihrer Wahl, in `integrations.perf_counters`: ein Satz pro Software, gemeinsam gelesen.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

Pfade verwenden die **englischen Namen** der Objekte und Indikatoren, unabhängig von der Sprache von Windows (PowerShell zeigt sie übersetzt an). Die englische Liste: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` liest jede Instanz (je eine Serie, gefiltert durch `instances` und `exclude_instances`, Glob-Muster); eine benannte Instanz (`(_Total)`) ergibt eine einzelne Serie. Ohne `metric` stammt der Name vom Indikator: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Indikatoren mit „/sec“ sind bereits Raten.

Schutzmechanismen: Über `max_series` hinaus werden weitere Serien verworfen; ein Lesevorgang, der `timeout` überschreitet, wird abgebrochen, und kein weiterer beginnt, bevor er zurückkehrt. Die Prüfung `perf_counters.can_collect` wird zur Warnung, wenn ein Indikator auf dem Host nicht existiert oder Serien verworfen werden, und kritisch, wenn nichts gelesen werden kann. Metriken zum Lesen: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI-Abfragen

Für das, was Indikatoren nicht verraten (Zustände, Größen, softwarespezifische Klassen), führt `integrations.wmi` schreibgeschützte WQL-Abfragen aus:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

Jede numerische Eigenschaft jeder Zeile wird zu einer Serie `<namespace>.<metric>` (Standard: der Eigenschaftsname, `FreePhysicalMemory` → `free_physical_memory`), mit Tags aus `tag_by` (`FriendlyName` → `friendly_name`). 64-Bit-Ganzzahlen, die WMI als Text liefert, werden umgewandelt; eine nicht numerische Eigenschaft wird gemeldet (setzen Sie sie in `tag_by`). Intervall von 15 s bis 1 h (standardmäßig 1 Min.), dieselben Schutzmechanismen `timeout` und `max_series` wie bei Indikatoren. Die Prüfung `wmi.can_query` wird zur Warnung, wenn die Abfrage keine Zeile liefert, und kritisch, wenn sie fehlschlägt. Metriken: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Für eine Rate bevorzugen Sie den Leistungsindikator: Eine Klasse `Win32_PerfFormattedData_*`, die ab und zu gelesen wird, liefert unzuverlässige Mittelwerte.

Die Listen `perf_counters` und `wmi` aus mehreren `conf.d`-Dateien addieren sich. Monitor-Vorlagen (Familie **Collecte générique**): unlesbare Leistungsindikatoren, fehlschlagende WMI-Abfrage. Fertiges Dashboard: „Compteurs de performance et WMI“.

## Active Directory

Auf einem Domänencontroller (Dienst NTDS vorhanden) schaltet sich der Agent selbst ein: `integrations.active_directory: {enabled: auto}` (`false` schaltet ihn ab).

- **Alle 30 s**, Indikatoren: LDAP-Sitzungen, Suchen, Schreibvorgänge und Binds samt Dauer (`active_directory.ldap.*`), Lese-, Schreib- und Suchvorgänge im Verzeichnis (`.ds.*`), eingehende und ausgehende Replikation und ausstehende Operationen (`.dra.*`), ATQ-Queue, Kerberos- und NTLM-Authentifizierungen (`.kerberos.*`, `.ntlm.authentications`), Netlogon-Semaphore, der Engpass bei der NTLM-Authentifizierung (`.netlogon.*`).
- **Alle 30 s**, Prüfung `active_directory.service` der vorhandenen Dienste der Rolle: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (ein deaktivierter Dienst wird ignoriert); `active_directory.can_connect` kritisch, wenn NTDS gestoppt ist oder seine Indikatoren unlesbar sind.
- **Alle 5 Min.**, über PowerShell (Modul ActiveDirectory, bereitgestellt von ADWS): eingehende Replikationspartner, Prüfung `active_directory.replication` pro Partner und Partition (Warnung bei Fehler, kritisch ohne Erfolg seit 24 h oder nie), Alter des letzten Erfolgs (`.replication.age`), gehaltene FSMO-Rollen (`.fsmo_roles` und in der Nachricht von `can_connect`), Prüfung `active_directory.sysvol` (Freigaben SYSVOL und NETLOGON).
- Die Protokolle **Directory Service** und **DFS Replication** werden der Erfassung hinzugefügt (`logs: false`, um sie auszulassen; ein Eintrag für denselben Kanal in `logs.windows_eventlog` hat Vorrang, mit seinen Filtern).

Monitor-Vorlagen (Familie **Active Directory**): Domänencontroller ausgefallen, Rollendienst gestoppt, Replikation fehlerhaft, SYSVOL oder NETLOGON nicht freigegeben, langsame LDAP-Binds, Netlogon-Engpass (NTLM). Fertiges Dashboard: „Active Directory“. Für Anmeldefehler und gesperrte Konten fügen Sie den Kanal Sicherheit hinzu (siehe oben).

## Microsoft DNS

Auf einem Windows-DNS-Server (Dienst DNS vorhanden) gilt dasselbe Prinzip: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Alle 30 s**: empfangene Abfragen (UDP, TCP, verworfen), Antworten, rekursive Abfragen samt Fehlern und Timeouts, dynamische Updates (`windows_dns.*`); abgelehnte Updates, fehlgeschlagene sichere Updates, erfolgreiche und fehlgeschlagene Zonentransfers, zwischen zwei Messungen gezählt; Cache- und Datenbankspeicher.
- **Alle 30 s** stellt der Agent dem Server eine echte SOA-Frage: `windows_dns.can_connect` kritisch, wenn der Dienst gestoppt ist, nicht antwortet, mit einem Fehler (REFUSED, SERVFAIL …) oder ohne Autorität antwortet; Antwortzeit `windows_dns.response_time`.
- **Alle 5 Min.**, über PowerShell (Modul DnsServer): Prüfung `windows_dns.zone` pro Zone (Warnung, wenn pausiert oder wenn der letzte Transfer einer sekundären Zone fehlgeschlagen ist, kritisch, wenn heruntergefahren oder abgelaufen), Seriennummer der primären Zonen (`windows_dns.zone.serial`), Alter des letzten erfolgreichen Transfers sekundärer Zonen.
- Das Protokoll **DNS Server** wird der Erfassung hinzugefügt. Änderungen an Einträgen stehen im Kanal `Microsoft-Windows-DNSServer/Audit`; fügen Sie ihn `logs.windows_eventlog` hinzu, wenn Sie sie behalten möchten (groß bei vielen dynamischen Updates).

Monitor-Vorlagen (Familie **DNS Microsoft**): stummer DNS-Server, fehlerhafte Zone, Rekursionsfehler. Fertiges Dashboard: „DNS Microsoft“.

## WSUS

Die Sonde ist **standardmäßig aus**: Sie startet nur nach ausdrücklicher Entscheidung, auf dem WSUS-Server selbst (`integrations.wsus.enabled: true`). Sie liest die WSUS-Administrations-API (PowerShell, Assembly `Microsoft.UpdateServices.Administration`, mit der Rollenkonsole installiert) schreibgeschützt: Nichts wird genehmigt, abgelehnt, synchronisiert oder bereinigt.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Alle 60 s**: Rollendienste (`WsusService`, IIS `W3SVC`, interne Datenbank `MSSQL$MICROSOFT##WID`), Prüfung `wsus.service` pro Dienst.
- **Alle 5 Min.**, jede Minute, solange ein Fehler gesehen wird: Computer (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), Updates (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), Synchronisation (`wsus.sync.age` seit der letzten erfolgreichen, `wsus.sync.duration`, `wsus.sync.failed`), Größe von SUSDB (interne Datenbank) und freier Platz des Inhaltsordners (`wsus.database.size`, `wsus.content.free`).
- Prüfungen: `wsus.can_connect` (Dienst gestoppt oder API fehlerhaft: CRIT), `wsus.sync` (letzte Synchronisation fehlgeschlagen: CRIT, mit der WSUS-Meldung; keine erfolgreiche, älter als `sync_max_age` oder abgebrochen: WARN; laufend: OK), `wsus.app_pool` (IIS-Pool `WsusPool` gestoppt: CRIT).

Monitor-Vorlagen: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Fertiges Dashboard: **WSUS**.

Getestet auf einem Test-WSUS-Server (Windows Server 2025 auf Französisch, interne WID-Datenbank) und in HYPHA beobachtet: nie synchronisiert (WARN), erste Synchronisation mit Microsoft Update läuft (OK), WsusService und Pool WsusPool gestoppt (CRIT, bei Rückkehr dann OK), Synchronisationsfehler durch einen nicht existierenden Proxy (CRIT, mit der WSUS-Meldung). Auf einem echten Server noch nicht gesehen: eine erfolgreiche Synchronisation (die erste Kategorien-Synchronisation dauerte auf der Testmaschine mehr als eine Stunde) und meldende Client-Computer.

## Kompatibilität

Windows Server 2016 und neuer sowie Windows 10 und 11 für Protokolle, Indikatoren und WMI. Bewährt auf Windows Server 2025 auf Französisch, einzigem Domänencontroller einer Domäne mit verzeichnisintegriertem DNS: Die Replikation zwischen mehreren Controllern und sekundäre Zonen werden gelesen, sind aber auf einem echten Server noch nicht erprobt.
