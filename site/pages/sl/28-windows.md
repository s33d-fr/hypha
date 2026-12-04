---
id: windows
path: /sl/docs/windows/
title: "Windows: dnevniki dogodkov, števci, WMI, Active Directory in DNS"
nav: Windows
section: Integracije
order: 28
updated: 2026-11-21
description: "Nadzorujte Windows in Windows Server s HYPHA: dnevniki dogodkov, filtrirani po kanalu, ravni, viru in ID-ju dogodka, števci zmogljivosti in poizvedbe WMI po vaši izbiri, domenski krmilniki Active Directory in strežniki Microsoft DNS."
lead: Dnevniki dogodkov, ki jih izberete, števci in razredi WMI vaše programske opreme ter dve vlogi Windows Server, ki ju spremljamo takoj po namestitvi: Active Directory in DNS.
---
Agent za Windows ([namestitev](/sl/docs/agent-windows/)) teče kot storitev pod sistemskim računom: bere vse dnevnike, tudi Security, in števce zmogljivosti gostitelja. Vse spodaj je samo za branje.

## Dnevniki dogodkov

Privzeto agent pošilja dnevnika **System** in **Application**. Seznam `logs.windows_eventlog` sprejme imena kanalov ali objekte s filtri:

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

| Nastavitev | Učinek |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; prazno = vse |
| `event_ids`, `exclude_event_ids` | ID-ji (`4625`) ali razponi (`4624-4634`), ki se ohranijo ali izpustijo |
| `local_event_ids` | ID-ji, ki jih agent bere za lastna preverjanja (obramba gostitelja) in se nikoli ne pošljejo; vpišite jih tudi v `event_ids`, kadar je ta seznam nastavljen |
| `providers`, `exclude_providers` | viri (ponudniki), ki se ohranijo ali izpustijo, brez razlikovanja velikih in malih črk, dovoljeni vzorci `*` in `?` |
| `service` | storitev HYPHA za vrstice kanala (privzeto: ime vira) |
| `tags` | oznake, dodane vrsticam kanala |

Brez vnosa `Security` na seznamu agent privzeto bere dogodka 4624 in 4625 tega kanala za [obrambo gostitelja](/sl/docs/boxes-and-defense/), samo na gostitelju: nobena od teh vrstic se ne pošlje. Vnos `Security` na vašem seznamu ima prednost, z vašimi filtri.

Ohranjene ravni in ID-ji gredo v poizvedbo XPath, poslano sistemu Windows: dnevnik Security domenskega krmilnika se ne bere v celoti. Filtriran dogodek se ne pošlje, vendar se položaj branja premakne naprej: po ponovnem zagonu se nič ne prebere znova. Dogodki Security so na ravni 0; filtrirajte jih z `audit_success` in `audit_failure`, ne z `information`. Poimenovan kanal (`…/Operational`, `…/Admin`) se bere kot vsak drug; `wevtutil el` jih našteje.

Vsaka vrstica ima vir `eventlog` in atribute `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 do 5), `.level_name` (imena `levels` zgoraj), `.audit` (`success` ali `failure`), `.task`, `.opcode`, `.keywords`, oznake, ki jih Windows izpiše v svojem jeziku (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` in podatke dogodka (`@eventlog.data.TargetUserName`…). Primer iskanja: `source:eventlog @eventlog.event_id:4625`.

Metrika `windows.eventlog.events` šteje zbrane dogodke po kanalu (`channel`) in stanju (`status`). Predloge monitorjev (družina **Windows** kataloga): kritičen dogodek Windows, nepričakovana zaustavitev (6008), neuspele prijave (4625, dodajte kanal Security), zaklenjen račun (4740), napake po dnevniku. Že pripravljena nadzorna plošča: „Journaux d'événements Windows“.

## Števci zmogljivosti

Števci vaše programske opreme, po vaši izbiri, v `integrations.perf_counters`: en nabor na programsko opremo, brani skupaj.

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

Poti uporabljajo **angleška imena** objektov in števcev, ne glede na jezik sistema Windows (PowerShell jih prikaže prevedena). Angleški seznam: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` prebere vse instance (ena serija na instanco, filtrirane z `instances` in `exclude_instances`, vzorci glob); poimenovana instanca (`(_Total)`) da eno samo serijo. Brez `metric` ime izhaja iz števca: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Števci „/sec“ so že stopnje.

Zaščite: nad `max_series` se nadaljnje serije zavržejo; branje, ki preseže `timeout`, se opusti in nobeno drugo se ne začne, dokler se ne vrne. Preverjanje `perf_counters.can_collect` preide v opozorilo, kadar števec na gostitelju ne obstaja ali so serije zavržene, in v kritično, kadar ni mogoče brati ničesar. Metrike branja: `perf_counters.series`, `.series.dropped`, `.duration`.

## Poizvedbe WMI

Za tisto, česar števci ne povedo (stanja, velikosti, razredi, specifični za programsko opremo), `integrations.wmi` izvaja poizvedbe WQL samo za branje:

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

Vsaka številska lastnost vsake vrstice postane serija `<namespace>.<metric>` (privzeto: ime lastnosti, `FreePhysicalMemory` → `free_physical_memory`), označena z `tag_by` (`FriendlyName` → `friendly_name`). 64-bitna cela števila, ki jih WMI vrne kot besedilo, se pretvorijo; nenumerična lastnost je prijavljena (vpišite jo v `tag_by`). Interval od 15 s do 1 h (privzeto 1 min), enaki zaščiti `timeout` in `max_series` kot pri števcih. Preverjanje `wmi.can_query` preide v opozorilo, kadar poizvedba ne vrne nobene vrstice, in v kritično, kadar ne uspe. Metrike: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Za stopnjo raje uporabite števec zmogljivosti: razred `Win32_PerfFormattedData_*`, prebran občasno, daje nezanesljiva povprečja.

Seznami `perf_counters` in `wmi` iz več datotek `conf.d` se seštejejo. Predloge monitorjev (družina **Collecte générique**): nebralni števci zmogljivosti, neuspešna poizvedba WMI. Že pripravljena nadzorna plošča: „Compteurs de performance et WMI“.

## Active Directory

Na domenskem krmilniku (prisotna storitev NTDS) se agent vklopi sam: `integrations.active_directory: {enabled: auto}` (`false` za izklop).

- **Vsakih 30 s**, števci: seje LDAP, iskanja, pisanja in povezave (bind) ter njihovo trajanje (`active_directory.ldap.*`), branja, pisanja in iskanja v imeniku (`.ds.*`), vhodna in izhodna replikacija ter čakajoče operacije (`.dra.*`), čakalna vrsta ATQ, overitve Kerberos in NTLM (`.kerberos.*`, `.ntlm.authentications`), semaforji Netlogon, ozko grlo overjanja NTLM (`.netlogon.*`).
- **Vsakih 30 s**, preverjanje `active_directory.service` prisotnih storitev vloge: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (onemogočena storitev se prezre); `active_directory.can_connect` kritično, kadar je NTDS ustavljen ali njegovi števci nebralni.
- **Vsakih 5 min**, prek PowerShell (modul ActiveDirectory, ki ga streže ADWS): vhodni replikacijski partnerji, preverjanje `active_directory.replication` na partnerja in particijo (opozorilo ob neuspehu, kritično brez uspeha 24 ur ali nikoli), starost zadnjega uspeha (`.replication.age`), imetniki vlog FSMO (`.fsmo_roles` in v sporočilu `can_connect`), preverjanje `active_directory.sysvol` (skupni mapi SYSVOL in NETLOGON).
- Dnevnika **Directory Service** in **DFS Replication** dodana zbiranju (`logs: false`, da ju izpustite; vnos za isti kanal v `logs.windows_eventlog` ima prednost, s svojimi filtri).

Predloge monitorjev (družina **Active Directory**): domenski krmilnik nedosegljiv, storitev vloge ustavljena, replikacija ne uspeva, SYSVOL ali NETLOGON ni v skupni rabi, počasne povezave LDAP, ozko grlo Netlogon (NTLM). Že pripravljena nadzorna plošča: „Active Directory“. Za neuspele prijave in zaklenjene račune dodajte kanal Security (glejte zgoraj).

## Microsoft DNS

Na strežniku Windows DNS (prisotna storitev DNS) enako načelo: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Vsakih 30 s**: prejete poizvedbe (UDP, TCP, zavržene), odgovori, rekurzivne poizvedbe in njihovi neuspehi ter časovne omejitve, dinamične posodobitve (`windows_dns.*`); zavrnjene posodobitve, neuspele varne posodobitve, uspeli in neuspeli prenosi con, šteti med dvema branjema; pomnilnik predpomnilnika in zbirke podatkov.
- **Vsakih 30 s** agent strežniku zastavi pravo vprašanje SOA: `windows_dns.can_connect` kritično, kadar je storitev ustavljena, ne odgovarja, odgovori z napako (REFUSED, SERVFAIL…) ali brez avtoritete; odzivni čas `windows_dns.response_time`.
- **Vsakih 5 min**, prek PowerShell (modul DnsServer): preverjanje `windows_dns.zone` na cono (opozorilo, kadar je začasno ustavljena ali je zadnji prenos sekundarne cone spodletel, kritično, kadar je ugasnjena ali potekla), serijska številka primarnih con (`windows_dns.zone.serial`), starost zadnjega uspešnega prenosa sekundarnih con.
- Dnevnik **DNS Server** dodan zbiranju. Spremembe zapisov so v kanalu `Microsoft-Windows-DNSServer/Audit`; dodajte ga v `logs.windows_eventlog`, če jih želite ohraniti (velik pri številnih dinamičnih posodobitvah).

Predloge monitorjev (družina **DNS Microsoft**): tih strežnik DNS, cona v okvari, napake rekurzije. Že pripravljena nadzorna plošča: „DNS Microsoft“.

## WSUS

Sonda je **privzeto izklopljena**: zažene se samo na izrecno odločitev, na samem strežniku WSUS (`integrations.wsus.enabled: true`). Bere skrbniški API WSUS (PowerShell, sklop `Microsoft.UpdateServices.Administration`, nameščen s konzolo vloge), samo za branje: nič se ne odobri, zavrne, sinhronizira ali počisti.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Vsakih 60 s**: storitve vloge (`WsusService`, IIS `W3SVC`, notranja zbirka podatkov `MSSQL$MICROSOFT##WID`), preverjanje `wsus.service` na storitev.
- **Vsakih 5 min**, vsako minuto, dokler je opažena napaka: računalniki (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), posodobitve (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sinhronizacija (`wsus.sync.age` od zadnje uspešne, `wsus.sync.duration`, `wsus.sync.failed`), velikost SUSDB (notranja zbirka podatkov) in prost prostor mape z vsebino (`wsus.database.size`, `wsus.content.free`).
- Preverjanja: `wsus.can_connect` (storitev ustavljena ali API ne uspe: CRIT), `wsus.sync` (zadnja sinhronizacija ni uspela: CRIT, s sporočilom WSUS; nobena uspešna, starejša od `sync_max_age` ali preklicana: WARN; v teku: OK), `wsus.app_pool` (skupina aplikacij IIS `WsusPool` ustavljena: CRIT).

Predloge monitorjev: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Že pripravljena nadzorna plošča: **WSUS**.

Preizkušeno na preizkusnem strežniku WSUS (Windows Server 2025 v francoščini, notranja zbirka podatkov WID), viden v HYPHA: nikoli sinhroniziran (WARN), prva sinhronizacija z Microsoft Update v teku (OK), WsusService in skupina WsusPool ustavljena (CRIT, nato OK ob vrnitvi), neuspešna sinhronizacija zaradi neobstoječega posrednika (CRIT, s sporočilom WSUS). Na pravem strežniku še ni videno: uspešna sinhronizacija (prva sinhronizacija kategorij je na preizkusnem računalniku trajala več kot uro) in poročanje odjemalskih računalnikov.

## Združljivost

Windows Server 2016 in novejši ter Windows 10 in 11 za dnevnike, števce in WMI. Dokazano na Windows Server 2025 v francoščini, edinem domenskem krmilniku domene z DNS, integriranim v imenik: replikacija med več krmilniki in sekundarne cone se berejo, vendar na pravem strežniku še niso dokazane.
