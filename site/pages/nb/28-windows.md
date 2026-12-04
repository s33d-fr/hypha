---
id: windows
path: /nb/docs/windows/
title: "Windows: hendelseslogger, tellere, WMI, Active Directory og DNS"
nav: Windows
section: Integrasjoner
order: 28
updated: 2026-11-21
description: "Overvåk Windows og Windows Server med HYPHA: hendelseslogger filtrert etter kanal, nivå, kilde og hendelses-ID, ytelsesteller og WMI-spørringer etter eget valg, Active Directory-domenekontrollere og Microsoft DNS-servere."
lead: "Hendelsesloggene du velger, tellerne og WMI-klassene til programvaren din, og to Windows Server-roller som overvåkes ut av boksen: Active Directory og DNS."
---
Windows-agenten ([installasjon](/nb/docs/agent-windows/)) kjører som en tjeneste under systemkontoen: den leser alle logger, Security inkludert, og vertens ytelsesteller. Alt nedenfor er skrivebeskyttet.

## Hendelseslogger

Som standard sender agenten loggene **System** og **Application**. Listen `logs.windows_eventlog` tar kanalnavn, eller objekter med filtre:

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

| Innstilling | Virkning |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`. Tom = alle |
| `event_ids`, `exclude_event_ids` | ID-er (`4625`) eller områder (`4624-4634`) som beholdes eller utelates |
| `local_event_ids` | ID-er agenten leser for sine egne kontroller (vertsforsvar), aldri sendt. Ta dem også med i `event_ids` når den listen er satt |
| `providers`, `exclude_providers` | kilder (providers) som beholdes eller utelates, uavhengig av store og små bokstaver, mønstrene `*` og `?` er tillatt |
| `service` | HYPHA-tjenesten for kanalens linjer (standard: kildenavnet) |
| `tags` | tagger som legges til kanalens linjer |

Uten en `Security`-oppføring i listen leser agenten som standard hendelsene 4624 og 4625 i den kanalen for [vertsforsvar](/nb/docs/boxes-and-defense/), bare på verten: ingen av disse linjene sendes. En `Security`-oppføring i listen din har forrang, med sine filtre.

Nivåene og ID-ene som beholdes, havner i XPath-spørringen som sendes til Windows: Security-loggen til en domenekontroller leses ikke i sin helhet. En hendelse som er filtrert bort, sendes ikke, men leseposisjonen flyttes videre: ingenting leses på nytt etter en omstart. Security-hendelser ligger på nivå 0. Filtrer dem med `audit_success` og `audit_failure`, ikke `information`. En navngitt kanal (`…/Operational`, `…/Admin`) leses som alle andre. `wevtutil el` lister dem.

Hver linje har kilden `eventlog` og attributtene `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 til 5), `.level_name` (navnene fra `levels` ovenfor), `.audit` (`success` eller `failure`), `.task`, `.opcode`, `.keywords`, etikettene som Windows gjengir på sitt eget språk (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` og hendelsesdataene (`@eventlog.data.TargetUserName`…). Eksempel på søk: `source:eventlog @eventlog.event_id:4625`.

Metrikken `windows.eventlog.events` teller innsamlede hendelser per kanal (`channel`) og status (`status`). Overvåkingsmaler (familien **Windows** i katalogen): kritisk Windows-hendelse, uventet nedstenging (6008), mislykkede pålogginger (4625, legg til Security-kanalen), utestengt konto (4740), feil per logg. Ferdig dashbord: «Journaux d'événements Windows».

## Ytelsesteller

Tellerne til programvaren din, slik du velger dem, i `integrations.perf_counters`: ett sett per programvare, lest samlet.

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

Stiene bruker de **engelske navnene** på objekter og tellere, uansett språket i Windows (PowerShell viser dem oversatt). Den engelske listen: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` leser alle instanser (én serie hver, filtrert av `instances` og `exclude_instances`, glob-mønstre). En navngitt instans (`(_Total)`) gir én enkelt serie. Uten `metric` kommer navnet fra telleren: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Tellere med «/sec» er allerede rater.

Sikkerhetsmekanismer: utover `max_series` forkastes flere serier. En lesing som overskrider `timeout`, oppgis, og ingen annen starter før den er tilbake. Kontrollen `perf_counters.can_collect` går til advarsel når en teller ikke finnes på verten eller serier forkastes, og til kritisk når ingenting kan leses. Lesemetrikker: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI-spørringer

For det tellere ikke forteller (tilstander, størrelser, programvarespesifikke klasser) kjører `integrations.wmi` skrivebeskyttede WQL-spørringer:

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

Hver numeriske egenskap i hver rad blir en serie `<namespace>.<metric>` (standard: egenskapsnavnet, `FreePhysicalMemory` → `free_physical_memory`), tagget med `tag_by` (`FriendlyName` → `friendly_name`). 64-bits heltall, som WMI returnerer som tekst, konverteres. En ikke-numerisk egenskap rapporteres (ta den med i `tag_by`). Intervall fra 15 s til 1 t (1 min som standard), samme sikkerhetsmekanismer `timeout` og `max_series` som for tellere. Kontrollen `wmi.can_query` går til advarsel når spørringen ikke returnerer noen rad, og til kritisk når den feiler. Metrikker: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. For en rate er det best å bruke ytelsestelleren: en `Win32_PerfFormattedData_*`-klasse som leses nå og da, gir upålitelige gjennomsnitt.

Listene `perf_counters` og `wmi` fra flere `conf.d`-filer legges sammen. Overvåkingsmaler (familien **Collecte générique**): ytelsesteller som ikke kan leses, WMI-spørring som feiler. Ferdig dashbord: «Compteurs de performance et WMI».

## Active Directory

På en domenekontroller (NTDS-tjenesten finnes) slår agenten seg på selv: `integrations.active_directory: {enabled: auto}` (`false` for å slå den av).

- **Hvert 30. s**, tellere: LDAP-økter, søk, skrivinger og binds og varigheten deres (`active_directory.ldap.*`), katalogens lesinger, skrivinger og søk (`.ds.*`), innkommende og utgående replikering og ventende operasjoner (`.dra.*`), ATQ-køen, Kerberos- og NTLM-autentiseringer (`.kerberos.*`, `.ntlm.authentications`), Netlogon-semaforer, flaskehalsen i NTLM-autentisering (`.netlogon.*`).
- **Hvert 30. s**, kontrollen `active_directory.service` for rolletjenestene som finnes: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (en deaktivert tjeneste ignoreres). `active_directory.can_connect` er kritisk når NTDS er stoppet eller tellerne ikke kan leses.
- **Hvert 5. min**, via PowerShell (ActiveDirectory-modulen, servert av ADWS): innkommende replikeringspartnere, kontrollen `active_directory.replication` per partner og partisjon (advarsel ved feil, kritisk uten suksess på 24 t eller aldri), alderen på siste suksess (`.replication.age`), FSMO-rollene som innehas (`.fsmo_roles`, og i meldingen til `can_connect`), kontrollen `active_directory.sysvol` (delingene SYSVOL og NETLOGON).
- Loggene **Directory Service** og **DFS Replication** legges til i innsamlingen (`logs: false` for å utelate dem. En oppføring for samme kanal i `logs.windows_eventlog` vinner, med sine filtre).

Overvåkingsmaler (familien **Active Directory**): domenekontroller nede, rolletjeneste stoppet, replikering som feiler, SYSVOL eller NETLOGON ikke delt, trege LDAP-binds, Netlogon-flaskehals (NTLM). Ferdig dashbord: «Active Directory». For mislykkede pålogginger og utestengte kontoer, legg til Security-kanalen (se ovenfor).

## Microsoft DNS

På en Windows DNS-server (DNS-tjenesten finnes), samme prinsipp: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Hvert 30. s**: mottatte spørringer (UDP, TCP, forkastede), svar, rekursive spørringer og feilene og tidsavbruddene deres, dynamiske oppdateringer (`windows_dns.*`). Avviste oppdateringer, mislykkede sikre oppdateringer, vellykkede og mislykkede soneoverføringer, talt mellom to lesinger. Cache- og databaseminne.
- **Hvert 30. s** stiller agenten serveren et ekte SOA-spørsmål: `windows_dns.can_connect` er kritisk når tjenesten er stoppet, ikke svarer, svarer med en feil (REFUSED, SERVFAIL…) eller uten autoritet. Svartid `windows_dns.response_time`.
- **Hvert 5. min**, via PowerShell (DnsServer-modulen): kontrollen `windows_dns.zone` per sone (advarsel når den er satt på pause eller siste overføring av en sekundær sone feilet, kritisk når den er stengt eller utløpt), serienummeret til primære soner (`windows_dns.zone.serial`), alderen på siste vellykkede overføring av sekundære soner.
- Loggen **DNS Server** legges til i innsamlingen. Endringer i oppføringer ligger i kanalen `Microsoft-Windows-DNSServer/Audit`. Legg den til i `logs.windows_eventlog` hvis du vil beholde dem (stor ved mange dynamiske oppdateringer).

Overvåkingsmaler (familien **DNS Microsoft**): stille DNS-server, sone som feiler, rekursjonsfeil. Ferdig dashbord: «DNS Microsoft».

## WSUS

Proben er **av som standard**: den starter bare etter en uttrykkelig beslutning, på selve WSUS-serveren (`integrations.wsus.enabled: true`). Den leser WSUS-administrasjons-API-et (PowerShell, assembly `Microsoft.UpdateServices.Administration`, installert med rollekonsollen), skrivebeskyttet: ingenting godkjennes, avslås, synkroniseres eller ryddes.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Hvert 60. s**: rolletjenester (`WsusService`, IIS `W3SVC`, intern database `MSSQL$MICROSOFT##WID`), kontrollen `wsus.service` per tjeneste.
- **Hvert 5. min**, hvert minutt så lenge det sees en feil: datamaskiner (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), oppdateringer (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synkronisering (`wsus.sync.age` siden siste vellykkede, `wsus.sync.duration`, `wsus.sync.failed`), størrelsen på SUSDB (intern database) og ledig plass i innholdsmappen (`wsus.database.size`, `wsus.content.free`).
- Kontroller: `wsus.can_connect` (tjeneste stoppet eller API som feiler: CRIT), `wsus.sync` (siste synkronisering feilet: CRIT, med WSUS-meldingen. Ingen vellykket, eldre enn `sync_max_age`, eller avbrutt: WARN. Pågår: OK), `wsus.app_pool` (IIS-poolen `WsusPool` stoppet: CRIT).

Overvåkingsmaler: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Ferdig dashbord: **WSUS**.

Testet på en WSUS-testserver (Windows Server 2025 på fransk, intern WID-database), sett i HYPHA: aldri synkronisert (WARN), første synkronisering med Microsoft Update pågår (OK), WsusService og poolen WsusPool stoppet (CRIT, så OK ved retur), synkroniseringsfeil forårsaket av en proxy som ikke finnes (CRIT, med WSUS-meldingen). Ennå ikke sett på en ekte server: en vellykket synkronisering (den første kategorisynkroniseringen tok mer enn en time på testmaskinen) og klientmaskiner som rapporterer.

## Kompatibilitet

Windows Server 2016 og nyere, pluss Windows 10 og 11 for logger, tellere og WMI. Bevist på Windows Server 2025 på fransk, eneste domenekontroller i et domene med katalogintegrert DNS: replikering mellom flere kontrollere og sekundære soner leses, men er ikke bevist på en ekte server ennå.
