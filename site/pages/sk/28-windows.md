---
id: windows
path: /sk/docs/windows/
title: "Windows: protokoly udalostí, počítadlá, WMI, Active Directory a DNS"
nav: Windows
section: Integrácie
order: 28
updated: 2026-11-21
description: Sledujte Windows a Windows Server pomocou HYPHA - protokoly udalostí filtrované podľa kanála, úrovne, zdroja a ID udalosti, počítadlá výkonu a dopyty WMI podľa vášho výberu, radiče domény Active Directory a servery Microsoft DNS.
lead: Protokoly udalostí, ktoré si zvolíte, počítadlá a triedy WMI vášho softvéru a dve roly Windows Servera sledované hneď po inštalácii - Active Directory a DNS.
---
Agent pre Windows ([inštalácia](/sk/docs/agent-windows/)) beží ako služba pod systémovým účtom. Číta všetky protokoly vrátane Security a počítadlá výkonu hostiteľa. Všetko nižšie je iba na čítanie.

## Protokoly udalostí

V predvolenom stave agent odosiela protokoly **System** a **Application**. Zoznam `logs.windows_eventlog` prijíma názvy kanálov alebo objekty s filtrami:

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

| Nastavenie | Účinok |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`. Prázdne = všetky |
| `event_ids`, `exclude_event_ids` | ID (`4625`) alebo rozsahy (`4624-4634`), ktoré sa ponechajú alebo vynechajú |
| `local_event_ids` | ID, ktoré agent číta pre svoje vlastné kontroly (obrana hostiteľa) a nikdy ich neodosiela. Uveďte ich aj v `event_ids`, ak je tento zoznam nastavený |
| `providers`, `exclude_providers` | zdroje (poskytovatelia), ktoré sa ponechajú alebo vynechajú, bez rozlišovania veľkosti písmen, povolené sú vzory `*` a `?` |
| `service` | služba HYPHA pre riadky kanála (predvolené: názov zdroja) |
| `tags` | štítky pridané k riadkom kanála |

Ak vo vašom zozname chýba položka `Security`, agent v predvolenom stave číta udalosti 4624 a 4625 tohto kanála pre [obranu hostiteľa](/sk/docs/boxes-and-defense/), a to len na hostiteľovi: žiadny z týchto riadkov sa neodosiela. Položka `Security` vo vašom zozname má prednosť, vrátane svojich filtrov.

Ponechané úrovne a ID sa premietnu do dopytu XPath odoslaného systému Windows: protokol Security radiča domény sa nečíta celý. Odfiltrovaná udalosť sa neodošle, ale pozícia čítania sa posunie: po reštarte sa nič nečíta znova. Udalosti Security majú úroveň 0, filtrujte ich pomocou `audit_success` a `audit_failure`, nie `information`. Pomenovaný kanál (`…/Operational`, `…/Admin`) sa číta ako každý iný, `wevtutil el` ich vypíše.

Každý riadok má zdroj `eventlog` a atribúty `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 až 5), `.level_name` (názvy z `levels` vyššie), `.audit` (`success` alebo `failure`), `.task`, `.opcode`, `.keywords`, popisky vykreslené systémom Windows v jeho vlastnom jazyku (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` a údaje udalosti (`@eventlog.data.TargetUserName`…). Príklad hľadania: `source:eventlog @eventlog.event_id:4625`.

Metrika `windows.eventlog.events` počíta zhromaždené udalosti podľa kanála (`channel`) a stavu (`status`). Šablóny monitorov (rodina **Windows** v katalógu): kritická udalosť Windows, neočakávané vypnutie (6008), neúspešné prihlásenia (4625, pridajte kanál Security), uzamknutý účet (4740), chyby podľa protokolu. Hotový prístrojový panel: „Journaux d'événements Windows“.

## Počítadlá výkonu

Počítadlá vášho softvéru podľa vášho výberu v `integrations.perf_counters`: jedna sada na softvér, čítaná naraz.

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

Cesty používajú **anglické názvy** objektov a počítadiel bez ohľadu na jazyk Windows (PowerShell ich zobrazuje preložené). Anglický zoznam: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` číta všetky inštancie (jeden rad na inštanciu, filtrovaný pomocou `instances` a `exclude_instances`, vzory glob). Pomenovaná inštancia (`(_Total)`) dáva jediný rad. Bez `metric` sa názov odvodí z počítadla: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Počítadlá „/sec“ už sú rýchlosti.

Poistky: nad `max_series` sa ďalšie rady zahadzujú. Čítanie presahujúce `timeout` sa opustí a žiadne ďalšie nezačne, kým sa nevráti. Kontrola `perf_counters.can_collect` prejde do stavu upozornenia, keď počítadlo na hostiteľovi neexistuje alebo sa rady zahadzujú, a do kritického stavu, keď sa nedá prečítať nič. Metriky čítania: `perf_counters.series`, `.series.dropped`, `.duration`.

## Dopyty WMI

Pre to, čo počítadlá nehovoria (stavy, veľkosti, triedy špecifické pre softvér), spúšťa `integrations.wmi` dopyty WQL iba na čítanie:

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

Každá číselná vlastnosť každého riadka sa stane radom `<namespace>.<metric>` (predvolené: názov vlastnosti, `FreePhysicalMemory` → `free_physical_memory`) so štítkami podľa `tag_by` (`FriendlyName` → `friendly_name`). 64-bitové celé čísla, ktoré WMI vracia ako text, sa prevádzajú. Nečíselná vlastnosť sa ohlási (dajte ju do `tag_by`). Interval od 15 s do 1 h (v predvolenom stave 1 min), rovnaké poistky `timeout` a `max_series` ako pri počítadlách. Kontrola `wmi.can_query` prejde do stavu upozornenia, keď dopyt nevráti žiadny riadok, a do kritického stavu, keď zlyhá. Metriky: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Pre rýchlosť uprednostnite počítadlo výkonu: trieda `Win32_PerfFormattedData_*` čítaná raz za čas dáva nespoľahlivé priemery.

Zoznamy `perf_counters` a `wmi` z viacerých súborov `conf.d` sa sčítavajú. Šablóny monitorov (rodina **Collecte générique**): nečitateľné počítadlá výkonu, zlyhávajúci dopyt WMI. Hotový prístrojový panel: „Compteurs de performance et WMI“.

## Active Directory

Na radiči domény (prítomná služba NTDS) sa agent zapne sám: `integrations.active_directory: {enabled: auto}` (`false` ho vypne).

- **Každých 30 s**, počítadlá: relácie LDAP, hľadania, zápisy a bindy a ich trvanie (`active_directory.ldap.*`), čítania, zápisy a hľadania v adresári (`.ds.*`), prichádzajúca a odchádzajúca replikácia a čakajúce operácie (`.dra.*`), fronta ATQ, overenia Kerberos a NTLM (`.kerberos.*`, `.ntlm.authentications`), semafory Netlogon, úzke miesto overovania NTLM (`.netlogon.*`).
- **Každých 30 s**, kontrola `active_directory.service` prítomných služieb roly: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (zakázaná služba sa ignoruje). `active_directory.can_connect` je kritická, keď je NTDS zastavená alebo sú jej počítadlá nečitateľné.
- **Každých 5 min**, cez PowerShell (modul ActiveDirectory, obsluhovaný ADWS): partneri prichádzajúcej replikácie, kontrola `active_directory.replication` na partnera a oddiel (upozornenie pri zlyhaní, kritická bez úspechu počas 24 h alebo nikdy), vek posledného úspechu (`.replication.age`), držané roly FSMO (`.fsmo_roles` a v správe `can_connect`), kontrola `active_directory.sysvol` (zdieľané priečinky SYSVOL a NETLOGON).
- Protokoly **Directory Service** a **DFS Replication** pridané do zberu (`logs: false` ich vynechá). Položka pre rovnaký kanál v `logs.windows_eventlog` má prednosť, vrátane svojich filtrov.

Šablóny monitorov (rodina **Active Directory**): radič domény nedostupný, služba roly zastavená, replikácia zlyháva, SYSVOL alebo NETLOGON nezdieľaný, pomalé bindy LDAP, úzke miesto Netlogon (NTLM). Hotový prístrojový panel: „Active Directory“. Pre neúspešné prihlásenia a uzamknuté účty pridajte kanál Security (pozri vyššie).

## Microsoft DNS

Na serveri Windows DNS (prítomná služba DNS) rovnaký princíp: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Každých 30 s**: prijaté dopyty (UDP, TCP, zahodené), odpovede, rekurzívne dopyty a ich zlyhania a vypršania časového limitu, dynamické aktualizácie (`windows_dns.*`). Odmietnuté aktualizácie, neúspešné zabezpečené aktualizácie, úspešné a neúspešné prenosy zón, počítané medzi dvoma čítaniami. Pamäť vyrovnávacej pamäte a databázy.
- **Každých 30 s** agent položí serveru skutočnú otázku SOA: `windows_dns.can_connect` je kritická, keď je služba zastavená, neodpovedá, odpovie chybou (REFUSED, SERVFAIL…) alebo bez autority. Čas odozvy `windows_dns.response_time`.
- **Každých 5 min**, cez PowerShell (modul DnsServer): kontrola `windows_dns.zone` na zónu (upozornenie, keď je pozastavená alebo keď posledný prenos sekundárnej zóny zlyhal, kritická, keď je vypnutá alebo vypršala), sériové číslo primárnych zón (`windows_dns.zone.serial`), vek posledného úspešného prenosu sekundárnych zón.
- Protokol **DNS Server** pridaný do zberu. Zmeny záznamov sú v kanáli `Microsoft-Windows-DNSServer/Audit`. Pridajte ho do `logs.windows_eventlog`, ak ich chcete uchovávať (pri mnohých dynamických aktualizáciách objemný).

Šablóny monitorov (rodina **DNS Microsoft**): mlčiaci server DNS, zlyhávajúca zóna, zlyhania rekurzie. Hotový prístrojový panel: „DNS Microsoft“.

## WSUS

Sonda je **v predvolenom stave vypnutá**: spustí sa len na výslovné rozhodnutie, na samotnom serveri WSUS (`integrations.wsus.enabled: true`). Číta administračné API WSUS (PowerShell, zostavenie `Microsoft.UpdateServices.Administration`, inštalované s konzolou roly), iba na čítanie: nič sa neschvaľuje, nezamieta, nesynchronizuje ani nečistí.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Každých 60 s**: služby roly (`WsusService`, IIS `W3SVC`, interná databáza `MSSQL$MICROSOFT##WID`), kontrola `wsus.service` na službu.
- **Každých 5 min**, každú minútu, kým je zaznamenaná porucha: počítače (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), aktualizácie (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synchronizácia (`wsus.sync.age` od poslednej úspešnej, `wsus.sync.duration`, `wsus.sync.failed`), veľkosť SUSDB (interná databáza) a voľné miesto priečinka obsahu (`wsus.database.size`, `wsus.content.free`).
- Kontroly: `wsus.can_connect` (služba zastavená alebo API zlyháva: CRIT), `wsus.sync` (posledná synchronizácia zlyhala: CRIT, so správou WSUS. Žiadna úspešná, staršia ako `sync_max_age` alebo zrušená: WARN. Prebiehajúca: OK), `wsus.app_pool` (fond aplikácií IIS `WsusPool` zastavený: CRIT).

Šablóny monitorov: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Hotový prístrojový panel: **WSUS**.

Testované na testovacom serveri WSUS (Windows Server 2025 vo francúzštine, interná databáza WID), videné v HYPHA: nikdy nesynchronizované (WARN), prvá synchronizácia s Microsoft Update prebieha (OK), WsusService a fond WsusPool zastavené (CRIT, po návrate OK), zlyhanie synchronizácie spôsobené neexistujúcou proxy (CRIT, so správou WSUS). Zatiaľ nevidené na skutočnom serveri: úspešná synchronizácia (prvá synchronizácia kategórií trvala na testovacom stroji viac ako hodinu) a hlásenia klientskych počítačov.

## Kompatibilita

Windows Server 2016 a novší, plus Windows 10 a 11 pre protokoly, počítadlá a WMI. Overené na Windows Serveri 2025 vo francúzštine, jedinom radiči domény domény s DNS integrovaným v adresári: replikácie medzi viacerými radičmi a sekundárne zóny sa čítajú, ale na skutočnom serveri zatiaľ overené neboli.
