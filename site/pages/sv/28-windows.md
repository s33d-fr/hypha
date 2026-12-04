---
id: windows
path: /sv/docs/windows/
title: "Windows: händelseloggar, prestandaräknare, WMI, Active Directory och DNS"
nav: Windows
section: Integrationer
order: 28
updated: 2026-11-21
description: Övervaka Windows och Windows Server med HYPHA - händelseloggar filtrerade på kanal, nivå, källa och händelse-ID, prestandaräknare och WMI-frågor efter eget val, Active Directory-domänkontrollanter och Microsoft DNS-servrar.
lead: De händelseloggar du väljer, räknarna och WMI-klasserna för din programvara, och två Windows Server-roller som övervakas direkt - Active Directory och DNS.
---
Windows-agenten ([installation](/sv/docs/agent-windows/)) körs som en tjänst under systemkontot: den läser alla loggar, Security inräknad, och värdens prestandaräknare. Allt nedan är skrivskyddat.

## Händelseloggar

Som standard skickar agenten loggarna **System** och **Application**. Listan `logs.windows_eventlog` tar kanalnamn, eller objekt med filter:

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

| Inställning | Verkan |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; tom = alla |
| `event_ids`, `exclude_event_ids` | ID:n (`4625`) eller intervall (`4624-4634`) som behålls eller utelämnas |
| `local_event_ids` | ID:n som agenten läser för sina egna kontroller (skydd av värden), skickas aldrig; ange dem också i `event_ids` när den listan är satt |
| `providers`, `exclude_providers` | källor (providers) som behålls eller utelämnas, skiftlägesokänsligt, mönster med `*` och `?` tillåtna |
| `service` | HYPHA-tjänst för kanalens rader (standard: källans namn) |
| `tags` | taggar som läggs till på kanalens rader |

Utan en post `Security` i listan läser agenten som standard händelserna 4624 och 4625 i den kanalen för [värdskydd](/sv/docs/boxes-and-defense/), bara på värden: ingen av dessa rader skickas. En post `Security` i din lista har företräde, med sina filter.

Behållna nivåer och ID:n hamnar i den XPath-fråga som skickas till Windows: en domänkontrollants Security-logg läses inte i sin helhet. En bortfiltrerad händelse skickas inte, men läspositionen går framåt: ingenting läses om efter en omstart. Security-händelser ligger på nivå 0; filtrera dem med `audit_success` och `audit_failure`, inte `information`. En namngiven kanal (`…/Operational`, `…/Admin`) läses som vilken annan som helst; `wevtutil el` listar dem.

Varje rad har källan `eventlog` och attributen `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 till 5), `.level_name` (namnen i `levels` ovan), `.audit` (`success` eller `failure`), `.task`, `.opcode`, `.keywords`, de etiketter som Windows återger på sitt eget språk (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` och händelsens data (`@eventlog.data.TargetUserName`…). Sökexempel: `source:eventlog @eventlog.event_id:4625`.

Mätvärdet `windows.eventlog.events` räknar insamlade händelser per kanal (`channel`) och status (`status`). Övervakarmallar (familjen **Windows** i katalogen): kritisk Windows-händelse, oväntad avstängning (6008), misslyckade inloggningar (4625, lägg till kanalen Security), låst konto (4740), fel per logg. Färdig instrumentpanel: ”Journaux d'événements Windows”.

## Prestandaräknare

Räknarna för din programvara, efter eget val, i `integrations.perf_counters`: en uppsättning per programvara, lästa tillsammans.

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

Sökvägar använder de **engelska namnen** på objekt och räknare, oavsett Windows språk (PowerShell visar dem översatta). Den engelska listan: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` läser varje instans (en serie vardera, filtrerade med `instances` och `exclude_instances`, glob-mönster); en namngiven instans (`(_Total)`) ger en enda serie. Utan `metric` hämtas namnet från räknaren: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Räknare med ”/sec” är redan takter.

Skyddsåtgärder: utöver `max_series` utelämnas ytterligare serier; en avläsning som överskrider `timeout` överges, och ingen annan startar förrän den har kommit tillbaka. Kontrollen `perf_counters.can_collect` blir varning när en räknare saknas på värden eller serier utelämnas, och kritisk när ingenting kan läsas. Avläsningens mätvärden: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI-frågor

För det som räknare inte säger (tillstånd, storlekar, programvaruspecifika klasser) kör `integrations.wmi` skrivskyddade WQL-frågor:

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

Varje numerisk egenskap i varje rad blir en serie `<namespace>.<metric>` (standard: egenskapens namn, `FreePhysicalMemory` → `free_physical_memory`), taggad med `tag_by` (`FriendlyName` → `friendly_name`). 64-bitars heltal, som WMI returnerar som text, konverteras; en icke-numerisk egenskap rapporteras (lägg den i `tag_by`). Intervall från 15 s till 1 timme (1 min som standard), samma skydd `timeout` och `max_series` som för räknare. Kontrollen `wmi.can_query` blir varning när frågan inte ger någon rad, och kritisk när den misslyckas. Mätvärden: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. För en takt är prestandaräknaren att föredra: en klass `Win32_PerfFormattedData_*` som läses då och då ger opålitliga medelvärden.

Listorna `perf_counters` och `wmi` från flera filer `conf.d` läggs ihop. Övervakarmallar (familjen **Collecte générique**): oläsbara prestandaräknare, misslyckad WMI-fråga. Färdig instrumentpanel: ”Compteurs de performance et WMI”.

## Active Directory

På en domänkontrollant (tjänsten NTDS finns) slår agenten på sig själv: `integrations.active_directory: {enabled: auto}` (`false` för att stänga av).

- **Var 30:e s**, räknare: LDAP-sessioner, sökningar, skrivningar och binds och deras varaktighet (`active_directory.ldap.*`), läsningar, skrivningar och sökningar i katalogen (`.ds.*`), inkommande och utgående replikering och väntande operationer (`.dra.*`), ATQ-kön, Kerberos- och NTLM-autentiseringar (`.kerberos.*`, `.ntlm.authentications`), Netlogon-semaforer, flaskhalsen i NTLM-autentiseringen (`.netlogon.*`).
- **Var 30:e s**, kontrollen `active_directory.service` för de tjänster i rollen som finns: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (en inaktiverad tjänst ignoreras); `active_directory.can_connect` kritisk när NTDS är stoppad eller dess räknare oläsbara.
- **Var 5:e min**, via PowerShell (modulen ActiveDirectory, som levereras av ADWS): inkommande replikeringspartner, kontrollen `active_directory.replication` per partner och partition (varning vid fel, kritisk utan framgång på 24 timmar eller någonsin), ålder på senaste framgång (`.replication.age`), innehavda FSMO-roller (`.fsmo_roles`, och i meddelandet från `can_connect`), kontrollen `active_directory.sysvol` (resurserna SYSVOL och NETLOGON).
- Loggarna **Directory Service** och **DFS Replication** läggs till i insamlingen (`logs: false` för att utelämna dem; en post för samma kanal i `logs.windows_eventlog` har företräde, med sina filter).

Övervakarmallar (familjen **Active Directory**): domänkontrollant nere, rolltjänst stoppad, replikering misslyckas, SYSVOL eller NETLOGON inte delad, långsamma LDAP-binds, flaskhals i Netlogon (NTLM). Färdig instrumentpanel: ”Active Directory”. För misslyckade inloggningar och låsta konton, lägg till kanalen Security (se ovan).

## Microsoft DNS

På en Windows DNS-server (tjänsten DNS finns) gäller samma princip: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Var 30:e s**: mottagna frågor (UDP, TCP, tappade), svar, rekursiva frågor och deras fel och timeouter, dynamiska uppdateringar (`windows_dns.*`); avvisade uppdateringar, misslyckade säkra uppdateringar, lyckade och misslyckade zonöverföringar, räknade mellan två avläsningar; cache och databasminne.
- **Var 30:e s** ställer agenten en riktig SOA-fråga till servern: `windows_dns.can_connect` kritisk när tjänsten är stoppad, inte svarar, svarar med ett fel (REFUSED, SERVFAIL…) eller utan auktoritet; svarstid `windows_dns.response_time`.
- **Var 5:e min**, via PowerShell (modulen DnsServer): kontrollen `windows_dns.zone` per zon (varning när den är pausad eller när en sekundär zons senaste överföring misslyckades, kritisk när den är avstängd eller utgången), serienummer för primära zoner (`windows_dns.zone.serial`), ålder på den senaste lyckade överföringen av sekundära zoner.
- Loggen **DNS Server** läggs till i insamlingen. Poständringar finns i kanalen `Microsoft-Windows-DNSServer/Audit`; lägg till den i `logs.windows_eventlog` om du vill behålla dem (stor vid många dynamiska uppdateringar).

Övervakarmallar (familjen **DNS Microsoft**): tyst DNS-server, misslyckad zon, rekursionsfel. Färdig instrumentpanel: ”DNS Microsoft”.

## WSUS

Sonden är **avstängd som standard**: den startar bara efter ett uttryckligt beslut, på själva WSUS-servern (`integrations.wsus.enabled: true`). Den läser WSUS administrations-API (PowerShell, assemblyn `Microsoft.UpdateServices.Administration`, installerad med rollens konsol), skrivskyddat: ingenting godkänns, avslås, synkroniseras eller rensas.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Var 60:e s**: rollens tjänster (`WsusService`, IIS `W3SVC`, intern databas `MSSQL$MICROSOFT##WID`), kontrollen `wsus.service` per tjänst.
- **Var 5:e min**, varje minut så länge ett fel syns: datorer (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), uppdateringar (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synkronisering (`wsus.sync.age` sedan den senaste lyckade, `wsus.sync.duration`, `wsus.sync.failed`), storlek på SUSDB (intern databas) och ledigt utrymme i innehållsmappen (`wsus.database.size`, `wsus.content.free`).
- Kontroller: `wsus.can_connect` (tjänsten stoppad eller API:et felar: CRIT), `wsus.sync` (senaste synkroniseringen misslyckades: CRIT, med WSUS-meddelandet; ingen lyckad, äldre än `sync_max_age`, eller avbruten: WARN; pågår: OK), `wsus.app_pool` (IIS-poolen `WsusPool` stoppad: CRIT).

Övervakarmallar: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Färdig instrumentpanel: **WSUS**.

Testad på en WSUS-testserver (Windows Server 2025 på franska, intern databas WID), sedd i HYPHA: aldrig synkroniserad (WARN), första synkroniseringen med Microsoft Update pågår (OK), WsusService och poolen WsusPool stoppade (CRIT, sedan OK vid återgång), synkroniseringsfel orsakat av en obefintlig proxy (CRIT, med WSUS-meddelandet). Inte sett på en riktig server ännu: en lyckad synkronisering (den första kategorisynkroniseringen tog mer än en timme på testmaskinen) och klientdatorer som rapporterar.

## Kompatibilitet

Windows Server 2016 och senare, samt Windows 10 och 11 för loggar, räknare och WMI. Beprövad på Windows Server 2025 på franska, enda domänkontrollant i en domän med katalogintegrerad DNS: replikering mellan flera kontrollanter och sekundära zoner läses men har ännu inte beprövats på en riktig server.
