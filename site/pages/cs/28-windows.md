---
id: windows
path: /cs/docs/windows/
title: "Windows: protokoly událostí, čítače, WMI, Active Directory a DNS"
nav: Windows
section: Integrace
order: 28
updated: 2026-11-21
description: Sledujte Windows a Windows Server pomocí HYPHA - protokoly událostí filtrované podle kanálu, úrovně, zdroje a ID události, čítače výkonu a dotazy WMI podle vašeho výběru, řadiče domény Active Directory a servery Microsoft DNS.
lead: Protokoly událostí, které si zvolíte, čítače a třídy WMI vašeho softwaru a dvě role Windows Serveru sledované hned po instalaci - Active Directory a DNS.
---
Agent pro Windows ([instalace](/cs/docs/agent-windows/)) běží jako služba pod systémovým účtem. Čte všechny protokoly včetně Security a čítače výkonu hostitele. Vše níže je pouze pro čtení.

## Protokoly událostí

Ve výchozím stavu agent odesílá protokoly **System** a **Application**. Seznam `logs.windows_eventlog` přijímá názvy kanálů nebo objekty s filtry:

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

| Nastavení | Účinek |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`. Prázdné = všechny |
| `event_ids`, `exclude_event_ids` | ID (`4625`) nebo rozsahy (`4624-4634`), které se ponechají nebo vynechají |
| `local_event_ids` | ID, která agent čte pro své vlastní kontroly (obrana hostitele) a nikdy je neodesílá. Uveďte je také v `event_ids`, pokud je tento seznam nastaven |
| `providers`, `exclude_providers` | zdroje (poskytovatelé), které se ponechají nebo vynechají, bez rozlišení velikosti písmen, povoleny jsou vzory `*` a `?` |
| `service` | služba HYPHA pro řádky kanálu (výchozí: název zdroje) |
| `tags` | štítky přidané k řádkům kanálu |

Pokud ve vašem seznamu chybí položka `Security`, agent ve výchozím stavu čte události 4624 a 4625 tohoto kanálu pro [obranu hostitele](/cs/docs/boxes-and-defense/), a to jen na hostiteli: žádný z těchto řádků se neodesílá. Položka `Security` ve vašem seznamu má přednost, včetně svých filtrů.

Ponechané úrovně a ID se promítnou do dotazu XPath odeslaného systému Windows: protokol Security řadiče domény se nečte celý. Odfiltrovaná událost se neodešle, ale pozice čtení se posune: po restartu se nic nečte znovu. Události Security mají úroveň 0, filtrujte je pomocí `audit_success` a `audit_failure`, ne `information`. Pojmenovaný kanál (`…/Operational`, `…/Admin`) se čte jako každý jiný, `wevtutil el` je vypíše.

Každý řádek má zdroj `eventlog` a atributy `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 až 5), `.level_name` (názvy z `levels` výše), `.audit` (`success` nebo `failure`), `.task`, `.opcode`, `.keywords`, popisky vykreslené systémem Windows v jeho vlastním jazyce (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` a data události (`@eventlog.data.TargetUserName`…). Příklad hledání: `source:eventlog @eventlog.event_id:4625`.

Metrika `windows.eventlog.events` počítá shromážděné události podle kanálu (`channel`) a stavu (`status`). Šablony monitorů (rodina **Windows** v katalogu): kritická událost Windows, neočekávané vypnutí (6008), neúspěšná přihlášení (4625, přidejte kanál Security), uzamčený účet (4740), chyby podle protokolu. Hotový řídicí panel: „Journaux d'événements Windows“.

## Čítače výkonu

Čítače vašeho softwaru podle vašeho výběru v `integrations.perf_counters`: jedna sada na software, čtená najednou.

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

Cesty používají **anglické názvy** objektů a čítačů bez ohledu na jazyk Windows (PowerShell je zobrazuje přeložené). Anglický seznam: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` čte všechny instance (jedna řada na instanci, filtrovaná pomocí `instances` a `exclude_instances`, vzory glob). Pojmenovaná instance (`(_Total)`) dává jedinou řadu. Bez `metric` se název odvodí z čítače: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Čítače „/sec“ už jsou rychlosti.

Pojistky: nad `max_series` se další řady zahazují. Čtení překračující `timeout` se opustí a žádné další nezačne, dokud se nevrátí. Kontrola `perf_counters.can_collect` přejde do stavu upozornění, když čítač na hostiteli neexistuje nebo se řady zahazují, a do kritického stavu, když nelze přečíst nic. Metriky čtení: `perf_counters.series`, `.series.dropped`, `.duration`.

## Dotazy WMI

Pro to, co čítače neříkají (stavy, velikosti, třídy specifické pro software), spouští `integrations.wmi` dotazy WQL pouze pro čtení:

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

Každá číselná vlastnost každého řádku se stane řadou `<namespace>.<metric>` (výchozí: název vlastnosti, `FreePhysicalMemory` → `free_physical_memory`) se štítky podle `tag_by` (`FriendlyName` → `friendly_name`). 64bitová celá čísla, která WMI vrací jako text, se převádějí. Nečíselná vlastnost se ohlásí (dejte ji do `tag_by`). Interval od 15 s do 1 h (ve výchozím stavu 1 min), stejné pojistky `timeout` a `max_series` jako u čítačů. Kontrola `wmi.can_query` přejde do stavu upozornění, když dotaz nevrátí žádný řádek, a do kritického stavu, když selže. Metriky: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Pro rychlost dávejte přednost čítači výkonu: třída `Win32_PerfFormattedData_*` čtená čas od času dává nespolehlivé průměry.

Seznamy `perf_counters` a `wmi` z několika souborů `conf.d` se sčítají. Šablony monitorů (rodina **Collecte générique**): nečitelné čítače výkonu, selhávající dotaz WMI. Hotový řídicí panel: „Compteurs de performance et WMI“.

## Active Directory

Na řadiči domény (přítomná služba NTDS) se agent zapne sám: `integrations.active_directory: {enabled: auto}` (`false` jej vypne).

- **Každých 30 s**, čítače: relace LDAP, hledání, zápisy a bindy a jejich doba trvání (`active_directory.ldap.*`), čtení, zápisy a hledání v adresáři (`.ds.*`), příchozí a odchozí replikace a čekající operace (`.dra.*`), fronta ATQ, ověření Kerberos a NTLM (`.kerberos.*`, `.ntlm.authentications`), semafory Netlogon, úzké hrdlo ověřování NTLM (`.netlogon.*`).
- **Každých 30 s**, kontrola `active_directory.service` přítomných služeb role: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (zakázaná služba se ignoruje). `active_directory.can_connect` je kritická, když je NTDS zastavena nebo jsou její čítače nečitelné.
- **Každých 5 min**, přes PowerShell (modul ActiveDirectory, obsluhovaný ADWS): partneři příchozí replikace, kontrola `active_directory.replication` na partnera a oddíl (upozornění při selhání, kritická bez úspěchu po dobu 24 h nebo nikdy), stáří posledního úspěchu (`.replication.age`), držené role FSMO (`.fsmo_roles` a ve zprávě `can_connect`), kontrola `active_directory.sysvol` (sdílené složky SYSVOL a NETLOGON).
- Protokoly **Directory Service** a **DFS Replication** přidané do sběru (`logs: false` je vynechá). Položka pro stejný kanál v `logs.windows_eventlog` má přednost, včetně svých filtrů.

Šablony monitorů (rodina **Active Directory**): řadič domény nedostupný, služba role zastavena, replikace selhává, SYSVOL nebo NETLOGON nesdílen, pomalé bindy LDAP, úzké hrdlo Netlogon (NTLM). Hotový řídicí panel: „Active Directory“. Pro neúspěšná přihlášení a uzamčené účty přidejte kanál Security (viz výše).

## Microsoft DNS

Na serveru Windows DNS (přítomná služba DNS) stejný princip: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Každých 30 s**: přijaté dotazy (UDP, TCP, zahozené), odpovědi, rekurzivní dotazy a jejich selhání a vypršení časového limitu, dynamické aktualizace (`windows_dns.*`). Odmítnuté aktualizace, neúspěšné zabezpečené aktualizace, úspěšné a neúspěšné přenosy zón, počítané mezi dvěma čteními. Paměť mezipaměti a databáze.
- **Každých 30 s** agent položí serveru skutečnou otázku SOA: `windows_dns.can_connect` je kritická, když je služba zastavena, neodpovídá, odpoví chybou (REFUSED, SERVFAIL…) nebo bez autority. Doba odezvy `windows_dns.response_time`.
- **Každých 5 min**, přes PowerShell (modul DnsServer): kontrola `windows_dns.zone` na zónu (upozornění, když je pozastavena nebo když poslední přenos sekundární zóny selhal, kritická, když je vypnuta nebo vypršela), sériové číslo primárních zón (`windows_dns.zone.serial`), stáří posledního úspěšného přenosu sekundárních zón.
- Protokol **DNS Server** přidaný do sběru. Změny záznamů jsou v kanálu `Microsoft-Windows-DNSServer/Audit`. Přidejte jej do `logs.windows_eventlog`, chcete-li je uchovávat (při mnoha dynamických aktualizacích objemný).

Šablony monitorů (rodina **DNS Microsoft**): mlčící server DNS, selhávající zóna, selhání rekurze. Hotový řídicí panel: „DNS Microsoft“.

## WSUS

Sonda je **ve výchozím stavu vypnutá**: spustí se jen na výslovné rozhodnutí, na samotném serveru WSUS (`integrations.wsus.enabled: true`). Čte administrační API WSUS (PowerShell, sestavení `Microsoft.UpdateServices.Administration`, instalované s konzolí role), pouze pro čtení: nic se neschvaluje, nezamítá, nesynchronizuje ani nečistí.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Každých 60 s**: služby role (`WsusService`, IIS `W3SVC`, interní databáze `MSSQL$MICROSOFT##WID`), kontrola `wsus.service` na službu.
- **Každých 5 min**, každou minutu, dokud je spatřena porucha: počítače (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), aktualizace (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synchronizace (`wsus.sync.age` od poslední úspěšné, `wsus.sync.duration`, `wsus.sync.failed`), velikost SUSDB (interní databáze) a volné místo složky obsahu (`wsus.database.size`, `wsus.content.free`).
- Kontroly: `wsus.can_connect` (služba zastavena nebo API selhává: CRIT), `wsus.sync` (poslední synchronizace selhala: CRIT, se zprávou WSUS. Žádná úspěšná, starší než `sync_max_age` nebo zrušená: WARN. Probíhající: OK), `wsus.app_pool` (fond aplikací IIS `WsusPool` zastaven: CRIT).

Šablony monitorů: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Hotový řídicí panel: **WSUS**.

Testováno na testovacím serveru WSUS (Windows Server 2025 ve francouzštině, interní databáze WID), viděno v HYPHA: nikdy nesynchronizováno (WARN), první synchronizace s Microsoft Update probíhá (OK), WsusService a fond WsusPool zastaveny (CRIT, po návratu OK), selhání synchronizace způsobené neexistující proxy (CRIT, se zprávou WSUS). Dosud neviděno na skutečném serveru: úspěšná synchronizace (první synchronizace kategorií trvala na testovacím stroji přes hodinu) a hlášení klientských počítačů.

## Kompatibilita

Windows Server 2016 a novější, plus Windows 10 a 11 pro protokoly, čítače a WMI. Ověřeno na Windows Serveru 2025 ve francouzštině, jediném řadiči domény domény s DNS integrovaným v adresáři: replikace mezi více řadiči a sekundární zóny se čtou, ale na skutečném serveru zatím ověřeny nebyly.
