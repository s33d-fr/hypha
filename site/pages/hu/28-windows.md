---
id: windows
path: /hu/docs/windows/
title: "Windows: eseménynaplók, számlálók, WMI, Active Directory és DNS"
nav: Windows
section: Integrációk
order: 28
updated: 2026-11-21
description: Figyeld a Windowst és a Windows Servert a HYPHA-val - csatorna, szint, forrás és eseményazonosító szerint szűrt eseménynaplók, tetszőleges teljesítményszámlálók és WMI-lekérdezések, Active Directory tartományvezérlők és Microsoft DNS-kiszolgálók.
lead: A kiválasztott eseménynaplók, a szoftvered számlálói és WMI-osztályai, valamint két Windows Server-szerep készen figyelve - az Active Directory és a DNS.
---
A Windows-ügynök ([telepítés](/hu/docs/agent-windows/)) szolgáltatásként fut a rendszerfiók alatt: minden naplót olvas, a Security naplót is, és a gazdagép teljesítményszámlálóit. Alább minden csak olvasási joggal történik.

## Eseménynaplók

Alapértelmezés szerint az ügynök a **System** és az **Application** naplót küldi. A `logs.windows_eventlog` lista csatornaneveket vagy szűrőkkel ellátott objektumokat fogad:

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

| Beállítás | Hatás |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; üresen = mind |
| `event_ids`, `exclude_event_ids` | megtartott vagy kihagyott azonosítók (`4625`) vagy tartományok (`4624-4634`) |
| `local_event_ids` | azonosítók, amelyeket az ügynök a saját ellenőrzéseihez olvas (gazdagép-védelem), és soha nem küld el; ha az `event_ids` meg van adva, ezeket oda is írd be |
| `providers`, `exclude_providers` | megtartott vagy kihagyott források (providerek), kis- és nagybetűre nem érzékeny, `*` és `?` minták megengedettek |
| `service` | a csatorna soraihoz tartozó HYPHA-szolgáltatás (alapértelmezés szerint a forrás neve) |
| `tags` | a csatorna sorai mellé kerülő címkék |

Ha a listában nincs `Security` bejegyzés, az ügynök alapértelmezés szerint a 4624-es és 4625-ös eseményeket olvassa abból a csatornából a [gazdagép védelméhez](/hu/docs/boxes-and-defense/), csak a gazdagépen: ezek közül egyetlen sor sem kerül elküldésre. A listádban szereplő `Security` bejegyzés elsőbbséget élvez a saját szűrőivel.

A megtartott szintek és azonosítók belekerülnek a Windowsnak küldött XPath-lekérdezésbe: egy tartományvezérlő Security naplóját nem olvassuk végig. A kiszűrt esemény nem kerül elküldésre, de az olvasási pozíció továbblép: újraindítás után semmit nem olvasunk újra. A Security események a 0-s szinten vannak; az `audit_success` és az `audit_failure` értékkel szűrd őket, ne az `information` értékkel. A megnevezett csatornát (`…/Operational`, `…/Admin`) ugyanúgy olvassuk, mint a többit; a `wevtutil el` felsorolja őket.

Minden sor forrása `eventlog`, attribútumai pedig: `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0-tól 5-ig), `.level_name` (a fenti `levels` nevek), `.audit` (`success` vagy `failure`), `.task`, `.opcode`, `.keywords`, a Windows által a saját nyelvén megjelenített feliratok (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer`, valamint az eseményadatok (`@eventlog.data.TargetUserName`…). Keresési példa: `source:eventlog @eventlog.event_id:4625`.

A `windows.eventlog.events` metrika csatornánként (`channel`) és állapotonként (`status`) számolja a gyűjtött eseményeket. Monitorsablonok (a katalógus **Windows** családja): kritikus Windows-esemény, váratlan leállás (6008), bejelentkezési hibák (4625, add hozzá a Security csatornát), zárolt fiók (4740), hibák naplónként. Kész irányítópult: „Journaux d'événements Windows”.

## Teljesítményszámlálók

A szoftvered számlálói, tetszés szerint, az `integrations.perf_counters` alatt: szoftverenként egy készlet, együtt olvasva.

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

Az útvonalak az objektumok és számlálók **angol neveit** használják, a Windows nyelvétől függetlenül (a PowerShell lefordítva mutatja őket). Az angol lista: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. A `(*)` minden példányt beolvas (példányonként egy adatsor, az `instances` és az `exclude_instances` szűri, glob-minták); a megnevezett példány (`(_Total)`) egyetlen adatsort ad. `metric` nélkül a név a számlálóból származik: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. A „/sec” számlálók már ráták.

Védelmi korlátok: a `max_series` fölött a további adatsorokat eldobjuk; a `timeout`-ot túllépő olvasást elhagyjuk, és más addig nem indul, amíg az vissza nem tér. A `perf_counters.can_collect` ellenőrzés figyelmeztetésre vált, ha egy számláló nem létezik a gazdagépen vagy adatsorok vesznek el, és kritikusra, ha semmi sem olvasható. Az olvasás metrikái: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI-lekérdezések

Arra, amit a számlálók nem mondanak meg (állapotok, méretek, szoftverspecifikus osztályok), az `integrations.wmi` csak olvasási jogú WQL-lekérdezéseket futtat:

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

Minden sor minden numerikus tulajdonsága egy `<namespace>.<metric>` adatsor lesz (alapértelmezés szerint a tulajdonság neve, `FreePhysicalMemory` → `free_physical_memory`), a `tag_by` szerint címkézve (`FriendlyName` → `friendly_name`). A WMI által szövegként visszaadott 64 bites egészeket átalakítjuk; a nem numerikus tulajdonságot jelezzük (tedd a `tag_by` alá). Az intervallum 15 mp-től 1 óráig terjed (alapértelmezés szerint 1 perc), ugyanazok a `timeout` és `max_series` védelmek, mint a számlálóknál. A `wmi.can_query` ellenőrzés figyelmeztetésre vált, ha a lekérdezés nem ad vissza sort, és kritikusra, ha meghiúsul. Metrikák: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Rátához inkább a teljesítményszámlálót használd: a `Win32_PerfFormattedData_*` osztály időnkénti olvasása megbízhatatlan átlagokat ad.

Több `conf.d` fájl `perf_counters` és `wmi` listái összeadódnak. Monitorsablonok (a **Collecte générique** család): olvashatatlan teljesítményszámlálók, meghiúsuló WMI-lekérdezés. Kész irányítópult: „Compteurs de performance et WMI”.

## Active Directory

Tartományvezérlőn (ha az NTDS szolgáltatás jelen van) az ügynök magától bekapcsol: `integrations.active_directory: {enabled: auto}` (`false` a kikapcsoláshoz).

- **30 másodpercenként**, számlálók: LDAP-munkamenetek, keresések, írások és bindek és azok időtartama (`active_directory.ldap.*`), címtár-olvasások, -írások és -keresések (`.ds.*`), bejövő és kimenő replikáció és függő műveletek (`.dra.*`), ATQ-sor, Kerberos- és NTLM-hitelesítések (`.kerberos.*`, `.ntlm.authentications`), Netlogon-szemaforok, az NTLM-hitelesítés szűk keresztmetszete (`.netlogon.*`).
- **30 másodpercenként**, `active_directory.service` ellenőrzés a szerep jelen lévő szolgáltatásaira: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (a letiltott szolgáltatást figyelmen kívül hagyjuk); az `active_directory.can_connect` kritikus, ha az NTDS leállt vagy a számlálói olvashatatlanok.
- **5 percenként**, PowerShellen át (ActiveDirectory modul, az ADWS szolgálja ki): bejövő replikációs partnerek, `active_directory.replication` ellenőrzés partnerenként és partíciónként (hiba esetén figyelmeztetés, kritikus, ha 24 órája vagy soha nem volt sikeres), az utolsó siker kora (`.replication.age`), a birtokolt FSMO-szerepek (`.fsmo_roles`, és a `can_connect` üzenetében), `active_directory.sysvol` ellenőrzés (a SYSVOL és a NETLOGON megosztás).
- A **Directory Service** és a **DFS Replication** napló bekerül a gyűjtésbe (`logs: false` a kihagyáshoz; ugyanarra a csatornára a `logs.windows_eventlog` alatt megadott bejegyzés nyer a saját szűrőivel).

Monitorsablonok (az **Active Directory** család): leállt tartományvezérlő, leállt szerepszolgáltatás, meghiúsuló replikáció, nem megosztott SYSVOL vagy NETLOGON, lassú LDAP-bindek, Netlogon szűk keresztmetszet (NTLM). Kész irányítópult: „Active Directory”. A bejelentkezési hibákhoz és a zárolt fiókokhoz add hozzá a Security csatornát (lásd fent).

## Microsoft DNS

Windows DNS-kiszolgálón (ha a DNS szolgáltatás jelen van) ugyanez az elv: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **30 másodpercenként**: fogadott lekérdezések (UDP, TCP, eldobott), válaszok, rekurzív lekérdezések és azok hibái és időtúllépései, dinamikus frissítések (`windows_dns.*`); két olvasás között számolt elutasított frissítések, meghiúsult biztonságos frissítések, sikeres és meghiúsult zónaátvitelek; gyorsítótár- és adatbázis-memória.
- **30 másodpercenként** az ügynök valódi SOA-kérdést tesz fel a kiszolgálónak: a `windows_dns.can_connect` kritikus, ha a szolgáltatás leállt, nem válaszol, hibával válaszol (REFUSED, SERVFAIL…) vagy autoritás nélkül; a válaszidő: `windows_dns.response_time`.
- **5 percenként**, PowerShellen át (DnsServer modul): `windows_dns.zone` ellenőrzés zónánként (figyelmeztetés, ha szüneteltetett vagy ha egy másodlagos zóna utolsó átvitele meghiúsult, kritikus, ha leállították vagy lejárt), az elsődleges zónák sorozatszáma (`windows_dns.zone.serial`), a másodlagos zónák utolsó sikeres átvitelének kora.
- A **DNS Server** napló bekerül a gyűjtésbe. A rekordváltozások a `Microsoft-Windows-DNSServer/Audit` csatornában vannak; ha meg akarod őrizni őket, add hozzá a `logs.windows_eventlog` listához (sok dinamikus frissítésnél nagy).

Monitorsablonok (a **DNS Microsoft** család): hallgató DNS-kiszolgáló, meghiúsuló zóna, rekurziós hibák. Kész irányítópult: „DNS Microsoft”.

## WSUS

A sonda **alapértelmezés szerint ki van kapcsolva**: csak kifejezett döntésre indul el, magán a WSUS-kiszolgálón (`integrations.wsus.enabled: true`). A WSUS adminisztrációs API-ját olvassa (PowerShell, `Microsoft.UpdateServices.Administration` assembly, a szerepkör konzoljával települ), csak olvasási joggal: semmit nem hagy jóvá, nem utasít el, nem szinkronizál és nem takarít.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **60 másodpercenként**: a szerep szolgáltatásai (`WsusService`, az IIS `W3SVC`, a belső adatbázis `MSSQL$MICROSOFT##WID`), `wsus.service` ellenőrzés szolgáltatásonként.
- **5 percenként**, hiba észlelése esetén percenként: számítógépek (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), frissítések (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), szinkronizáció (`wsus.sync.age` az utolsó sikeres óta, `wsus.sync.duration`, `wsus.sync.failed`), a SUSDB mérete (belső adatbázis) és a tartalommappa szabad helye (`wsus.database.size`, `wsus.content.free`).
- Ellenőrzések: `wsus.can_connect` (leállt szolgáltatás vagy hibázó API: CRIT), `wsus.sync` (az utolsó szinkronizáció meghiúsult: CRIT, a WSUS üzenetével; nincs sikeres, a `sync_max_age`-nél régebbi vagy megszakított: WARN; fut: OK), `wsus.app_pool` (az IIS `WsusPool` készlete leállt: CRIT).

Monitorsablonok: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Kész irányítópult: **WSUS**.

Egy teszt WSUS-kiszolgálón próbáltuk ki (francia nyelvű Windows Server 2025, WID belső adatbázis), a HYPHA-ban látva: soha nem szinkronizált (WARN), az első szinkronizáció a Microsoft Update-tel fut (OK), a WsusService és a WsusPool készlet leállt (CRIT, majd OK a visszatéréskor), nem létező proxy okozta szinkronizációs hiba (CRIT, a WSUS üzenetével). Valódi kiszolgálón még nem láttuk: a sikeres szinkronizációt (az első kategóriaszinkronizáció a tesztgépen több mint egy órát tartott) és a jelentő kliensszámítógépeket.

## Kompatibilitás

Windows Server 2016 és újabb, valamint Windows 10 és 11 a naplókhoz, számlálókhoz és WMI-hez. Bizonyítottan működik francia nyelvű Windows Server 2025-ön, egy tartomány egyetlen tartományvezérlőjén, címtárba integrált DNS-sel: a több vezérlő közötti replikációt és a másodlagos zónákat olvassuk, de valódi kiszolgálón még nem bizonyítottuk.
