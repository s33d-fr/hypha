---
id: windows
path: /nl/docs/windows/
title: "Windows: gebeurtenislogboeken, tellers, WMI, Active Directory en DNS"
nav: Windows
section: Integraties
order: 28
updated: 2026-11-21
description: Monitor Windows en Windows Server met HYPHA - gebeurtenislogboeken gefilterd op kanaal, niveau, bron en gebeurtenis-ID, prestatiemeters en WMI-query's naar keuze, Active Directory-domeincontrollers en Microsoft DNS-servers.
lead: De gebeurtenislogboeken die je kiest, de tellers en WMI-klassen van je software, en twee Windows Server-rollen die standaard worden bewaakt - Active Directory en DNS.
---
De Windows-agent ([installatie](/nl/docs/agent-windows/)) draait als service onder het systeemaccount: hij leest elk logboek, ook Security, en de prestatiemeters van de host. Alles hieronder is alleen-lezen.

## Gebeurtenislogboeken

Standaard verstuurt de agent de logboeken **System** en **Application**. De lijst `logs.windows_eventlog` accepteert kanaalnamen, of objecten met filters:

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

| Instelling | Effect |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; leeg = alle |
| `event_ids`, `exclude_event_ids` | ID's (`4625`) of reeksen (`4624-4634`) die behouden of weggelaten worden |
| `local_event_ids` | ID's die de agent leest voor zijn eigen controles (bescherming van de host), nooit verzonden; zet ze ook in `event_ids` als die lijst is ingesteld |
| `providers`, `exclude_providers` | bronnen (providers) die behouden of weggelaten worden, hoofdletterongevoelig, patronen met `*` en `?` toegestaan |
| `service` | HYPHA-service van de regels van het kanaal (standaard: de naam van de bron) |
| `tags` | tags die aan de regels van het kanaal worden toegevoegd |

Zonder item `Security` in de lijst leest de agent standaard de gebeurtenissen 4624 en 4625 van dat kanaal voor de [bescherming van de host](/nl/docs/boxes-and-defense/), alleen op de host: geen van deze regels wordt verzonden. Een item `Security` in je lijst heeft voorrang, met zijn filters.

Behouden niveaus en ID's komen in de XPath-query die naar Windows gaat: het Security-logboek van een domeincontroller wordt niet helemaal gelezen. Een weggefilterde gebeurtenis wordt niet verzonden, maar de leespositie schuift door: na een herstart wordt niets opnieuw gelezen. Security-gebeurtenissen staan op niveau 0; filter ze met `audit_success` en `audit_failure`, niet met `information`. Een benoemd kanaal (`…/Operational`, `…/Admin`) wordt gelezen als elk ander; `wevtutil el` toont ze.

Elke regel heeft de bron `eventlog` en de attributen `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 tot 5), `.level_name` (de namen van `levels` hierboven), `.audit` (`success` of `failure`), `.task`, `.opcode`, `.keywords`, de labels die Windows in zijn eigen taal weergeeft (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` en de gegevens van de gebeurtenis (`@eventlog.data.TargetUserName`…). Voorbeeldzoekopdracht: `source:eventlog @eventlog.event_id:4625`.

De metriek `windows.eventlog.events` telt de verzamelde gebeurtenissen per kanaal (`channel`) en status (`status`). Monitorsjablonen (familie **Windows** van de catalogus): kritieke Windows-gebeurtenis, onverwachte afsluiting (6008), mislukte aanmeldingen (4625, voeg het kanaal Security toe), geblokkeerd account (4740), fouten per logboek. Kant-en-klaar dashboard: “Journaux d'événements Windows”.

## Prestatiemeters

De tellers van je software, naar keuze, in `integrations.perf_counters`: één set per stuk software, samen gelezen.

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

Paden gebruiken de **Engelse namen** van objecten en tellers, ongeacht de taal van Windows (PowerShell toont ze vertaald). De Engelse lijst: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` leest elke instantie (één reeks per instantie, gefilterd met `instances` en `exclude_instances`, patronen met glob); een benoemde instantie (`(_Total)`) geeft één enkele reeks. Zonder `metric` komt de naam van de teller: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Tellers met “/sec” zijn al snelheden.

Beveiligingen: boven `max_series` worden verdere reeksen weggelaten; een meting die `timeout` overschrijdt wordt afgebroken, en er start geen andere tot ze terugkeert. De controle `perf_counters.can_collect` wordt waarschuwing wanneer een teller op de host niet bestaat of reeksen worden weggelaten, en kritiek wanneer niets kan worden gelezen. Metrieken van de meting: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI-query's

Voor wat tellers niet vertellen (statussen, groottes, softwarespecifieke klassen) voert `integrations.wmi` alleen-lezen WQL-query's uit:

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

Elke numerieke eigenschap van elke rij wordt een reeks `<namespace>.<metric>` (standaard: de naam van de eigenschap, `FreePhysicalMemory` → `free_physical_memory`), getagd met `tag_by` (`FriendlyName` → `friendly_name`). 64-bits gehele getallen, die WMI als tekst teruggeeft, worden omgezet; een niet-numerieke eigenschap wordt gemeld (zet haar in `tag_by`). Interval van 15 s tot 1 uur (standaard 1 min), dezelfde beveiligingen `timeout` en `max_series` als bij tellers. De controle `wmi.can_query` wordt waarschuwing wanneer de query geen rij oplevert, en kritiek wanneer hij mislukt. Metrieken: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Voor een snelheid verdient de prestatiemeter de voorkeur: een klasse `Win32_PerfFormattedData_*` die af en toe wordt gelezen geeft onbetrouwbare gemiddelden.

De lijsten `perf_counters` en `wmi` uit meerdere bestanden `conf.d` worden samengevoegd. Monitorsjablonen (familie **Collecte générique**): onleesbare prestatiemeters, mislukte WMI-query. Kant-en-klaar dashboard: “Compteurs de performance et WMI”.

## Active Directory

Op een domeincontroller (service NTDS aanwezig) schakelt de agent zichzelf in: `integrations.active_directory: {enabled: auto}` (`false` om uit te schakelen).

- **Elke 30 s**, tellers: LDAP-sessies, zoekopdrachten, schrijfacties en binds en hun duur (`active_directory.ldap.*`), leesacties, schrijfacties en zoekopdrachten in de directory (`.ds.*`), inkomende en uitgaande replicatie en openstaande bewerkingen (`.dra.*`), ATQ-wachtrij, Kerberos- en NTLM-authenticaties (`.kerberos.*`, `.ntlm.authentications`), Netlogon-semaforen, het knelpunt van de NTLM-authenticatie (`.netlogon.*`).
- **Elke 30 s**, controle `active_directory.service` van de aanwezige services van de rol: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (een uitgeschakelde service wordt genegeerd); `active_directory.can_connect` kritiek wanneer NTDS is gestopt of zijn tellers onleesbaar zijn.
- **Elke 5 min**, via PowerShell (module ActiveDirectory, geleverd door ADWS): inkomende replicatiepartners, controle `active_directory.replication` per partner en partitie (waarschuwing bij een fout, kritiek zonder succes gedurende 24 uur of ooit), leeftijd van het laatste succes (`.replication.age`), de FSMO-rollen die worden gehouden (`.fsmo_roles`, en in het bericht van `can_connect`), controle `active_directory.sysvol` (shares SYSVOL en NETLOGON).
- De logboeken **Directory Service** en **DFS Replication** worden aan de verzameling toegevoegd (`logs: false` om ze weg te laten; een item voor hetzelfde kanaal in `logs.windows_eventlog` wint, met zijn filters).

Monitorsjablonen (familie **Active Directory**): domeincontroller down, rolservice gestopt, replicatie mislukt, SYSVOL of NETLOGON niet gedeeld, trage LDAP-binds, Netlogon-knelpunt (NTLM). Kant-en-klaar dashboard: “Active Directory”. Voor mislukte aanmeldingen en geblokkeerde accounts voeg je het kanaal Security toe (zie hierboven).

## Microsoft DNS

Op een Windows DNS-server (service DNS aanwezig) hetzelfde principe: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Elke 30 s**: ontvangen query's (UDP, TCP, weggevallen), antwoorden, recursieve query's en hun fouten en time-outs, dynamische updates (`windows_dns.*`); geweigerde updates, mislukte beveiligde updates, geslaagde en mislukte zone-overdrachten, geteld tussen twee metingen; cache en databasegeheugen.
- **Elke 30 s** stelt de agent de server een echte SOA-vraag: `windows_dns.can_connect` kritiek wanneer de service is gestopt, niet antwoordt, met een fout antwoordt (REFUSED, SERVFAIL…) of zonder autoriteit; antwoordtijd `windows_dns.response_time`.
- **Elke 5 min**, via PowerShell (module DnsServer): controle `windows_dns.zone` per zone (waarschuwing wanneer gepauzeerd of wanneer de laatste overdracht van een secundaire zone mislukte, kritiek wanneer afgesloten of verlopen), serienummer van primaire zones (`windows_dns.zone.serial`), leeftijd van de laatste geslaagde overdracht van secundaire zones.
- Het logboek **DNS Server** wordt aan de verzameling toegevoegd. Wijzigingen van records staan in het kanaal `Microsoft-Windows-DNSServer/Audit`; voeg het toe aan `logs.windows_eventlog` als je ze wilt bewaren (groot bij veel dynamische updates).

Monitorsjablonen (familie **DNS Microsoft**): zwijgende DNS-server, mislukte zone, recursiefouten. Kant-en-klaar dashboard: “DNS Microsoft”.

## WSUS

De probe staat **standaard uit**: hij start alleen na een uitdrukkelijk besluit, op de WSUS-server zelf (`integrations.wsus.enabled: true`). Hij leest de beheer-API van WSUS (PowerShell, assembly `Microsoft.UpdateServices.Administration`, geïnstalleerd met de rolconsole), alleen-lezen: er wordt niets goedgekeurd, geweigerd, gesynchroniseerd of opgeruimd.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Elke 60 s**: de services van de rol (`WsusService`, IIS `W3SVC`, interne database `MSSQL$MICROSOFT##WID`), controle `wsus.service` per service.
- **Elke 5 min**, elke minuut zolang een storing wordt gezien: computers (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), updates (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synchronisatie (`wsus.sync.age` sinds de laatste geslaagde, `wsus.sync.duration`, `wsus.sync.failed`), grootte van SUSDB (interne database) en vrije ruimte van de inhoudsmap (`wsus.database.size`, `wsus.content.free`).
- Controles: `wsus.can_connect` (service gestopt of API mislukt: CRIT), `wsus.sync` (laatste synchronisatie mislukt: CRIT, met het bericht van WSUS; geen enkele geslaagd, ouder dan `sync_max_age`, of geannuleerd: WARN; bezig: OK), `wsus.app_pool` (IIS-pool `WsusPool` gestopt: CRIT).

Monitorsjablonen: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Kant-en-klaar dashboard: **WSUS**.

Getest op een test-WSUS-server (Windows Server 2025 in het Frans, interne database WID), gezien in HYPHA: nooit gesynchroniseerd (WARN), eerste synchronisatie met Microsoft Update bezig (OK), WsusService en de pool WsusPool gestopt (CRIT, daarna OK na herstel), synchronisatiefout door een niet-bestaande proxy (CRIT, met het bericht van WSUS). Nog niet gezien op een echte server: een geslaagde synchronisatie (de eerste categoriesynchronisatie duurde op de testmachine meer dan een uur) en client-computers die rapporteren.

## Compatibiliteit

Windows Server 2016 en later, plus Windows 10 en 11 voor logboeken, tellers en WMI. Beproefd op Windows Server 2025 in het Frans, enige domeincontroller van een domein met in de directory geïntegreerde DNS: replicatie tussen meerdere controllers en secundaire zones worden gelezen maar zijn nog niet op een echte server beproefd.
