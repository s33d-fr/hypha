---
id: windows
path: /pl/docs/windows/
title: "Windows: dzienniki zdarzeń, liczniki, WMI, Active Directory i DNS"
nav: Windows
section: Integracje
order: 28
updated: 2026-11-21
description: "Monitoruj Windows i Windows Server z HYPHA - dzienniki zdarzeń filtrowane według kanału, poziomu, źródła i identyfikatora zdarzenia, liczniki wydajności i zapytania WMI według Twojego wyboru, kontrolery domeny Active Directory i serwery Microsoft DNS."
lead: "Wybrane przez Ciebie dzienniki zdarzeń, liczniki i klasy WMI Twojego oprogramowania oraz dwie role Windows Server obserwowane od razu po instalacji - Active Directory i DNS."
---
Agent Windows ([instalacja](/pl/docs/agent-windows/)) działa jako usługa na koncie systemowym: czyta wszystkie dzienniki, w tym Security, oraz liczniki wydajności hosta. Wszystko poniżej odbywa się tylko do odczytu.

## Dzienniki zdarzeń

Domyślnie agent wysyła dzienniki **System** i **Application**. Lista `logs.windows_eventlog` przyjmuje nazwy kanałów albo obiekty z filtrami:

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

| Ustawienie | Efekt |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; puste = wszystkie |
| `event_ids`, `exclude_event_ids` | identyfikatory (`4625`) lub zakresy (`4624-4634`) zachowywane lub pomijane |
| `local_event_ids` | identyfikatory odczytywane przez agenta na potrzeby jego własnych kontroli (obrona hosta), nigdy niewysyłane; dodaj je też do `event_ids`, gdy ta lista jest ustawiona |
| `providers`, `exclude_providers` | źródła (providerzy) zachowywane lub pomijane, bez rozróżniania wielkości liter, dozwolone wzorce `*` i `?` |
| `service` | usługa HYPHA dla wierszy kanału (domyślnie: nazwa źródła) |
| `tags` | tagi dodawane do wierszy kanału |

Bez wpisu `Security` na liście agent domyślnie odczytuje zdarzenia 4624 i 4625 tego kanału na potrzeby [obrony hosta](/pl/docs/boxes-and-defense/), tylko na hoście: żaden z tych wierszy nie jest wysyłany. Wpis `Security` z Twojej listy ma pierwszeństwo, wraz z jego filtrami.

Zachowywane poziomy i identyfikatory trafiają do zapytania XPath wysyłanego do Windows: dziennik Security kontrolera domeny nie jest czytany w całości. Odfiltrowane zdarzenie nie jest wysyłane, ale pozycja odczytu przesuwa się: po restarcie nic nie jest czytane ponownie. Zdarzenia Security mają poziom 0; filtruj je przez `audit_success` i `audit_failure`, a nie `information`. Kanał nazwany (`…/Operational`, `…/Admin`) jest czytany jak każdy inny; `wevtutil el` je wylicza.

Każdy wiersz ma źródło `eventlog` i atrybuty `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 do 5), `.level_name` (nazwy z `levels` powyżej), `.audit` (`success` lub `failure`), `.task`, `.opcode`, `.keywords`, etykiety renderowane przez Windows w jego własnym języku (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` oraz dane zdarzenia (`@eventlog.data.TargetUserName`…). Przykład wyszukiwania: `source:eventlog @eventlog.event_id:4625`.

Metryka `windows.eventlog.events` liczy zebrane zdarzenia według kanału (`channel`) i statusu (`status`). Szablony monitorów (rodzina **Windows** katalogu): krytyczne zdarzenie Windows, nieoczekiwane wyłączenie (6008), nieudane logowania (4625, dodaj kanał Security), zablokowane konto (4740), błędy według dziennika. Gotowy pulpit: „Journaux d'événements Windows”.

## Liczniki wydajności

Liczniki Twojego oprogramowania, według Twojego wyboru, w `integrations.perf_counters`: jeden zestaw na oprogramowanie, odczytywany razem.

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

Ścieżki używają **angielskich nazw** obiektów i liczników, niezależnie od języka Windows (PowerShell pokazuje je przetłumaczone). Lista angielska: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` czyta każdą instancję (po jednej serii, filtrowane przez `instances` i `exclude_instances`, wzorce glob); instancja nazwana (`(_Total)`) daje jedną serię. Bez `metric` nazwa pochodzi z licznika: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Liczniki „/sec” są już tempami.

Zabezpieczenia: powyżej `max_series` kolejne serie są odrzucane; odczyt przekraczający `timeout` jest porzucany i żaden inny nie startuje, dopóki nie wróci. Kontrola `perf_counters.can_collect` przechodzi w ostrzeżenie, gdy licznik nie istnieje na hoście lub serie są odrzucane, a w stan krytyczny, gdy nic nie da się odczytać. Metryki odczytu: `perf_counters.series`, `.series.dropped`, `.duration`.

## Zapytania WMI

Dla tego, czego liczniki nie mówią (stany, rozmiary, klasy właściwe dla oprogramowania), `integrations.wmi` wykonuje zapytania WQL tylko do odczytu:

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

Każda właściwość liczbowa każdego wiersza staje się serią `<namespace>.<metric>` (domyślnie: nazwa właściwości, `FreePhysicalMemory` → `free_physical_memory`), oznaczoną tagami z `tag_by` (`FriendlyName` → `friendly_name`). Liczby całkowite 64-bitowe, zwracane przez WMI jako tekst, są konwertowane; właściwość nieliczbowa jest zgłaszana (umieść ją w `tag_by`). Odstęp od 15 s do 1 h (domyślnie 1 min), te same zabezpieczenia `timeout` i `max_series` co dla liczników. Kontrola `wmi.can_query` przechodzi w ostrzeżenie, gdy zapytanie nie zwraca żadnego wiersza, a w stan krytyczny, gdy się nie powiedzie. Metryki: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Dla tempa wybierz raczej licznik wydajności: klasa `Win32_PerfFormattedData_*` odczytywana od czasu do czasu daje zawodne średnie.

Listy `perf_counters` i `wmi` z kilku plików `conf.d` sumują się. Szablony monitorów (rodzina **Collecte générique**): nieczytelne liczniki wydajności, zapytanie WMI w błędzie. Gotowy pulpit: „Compteurs de performance et WMI”.

## Active Directory

Na kontrolerze domeny (obecna usługa NTDS) agent włącza się sam: `integrations.active_directory: {enabled: auto}` (`false`, aby wyłączyć).

- **Co 30 s**, liczniki: sesje LDAP, wyszukiwania, zapisy i bindy oraz ich czas trwania (`active_directory.ldap.*`), odczyty, zapisy i wyszukiwania katalogu (`.ds.*`), replikacja przychodząca i wychodząca oraz operacje oczekujące (`.dra.*`), kolejka ATQ, uwierzytelnienia Kerberos i NTLM (`.kerberos.*`, `.ntlm.authentications`), semafory Netlogon, wąskie gardło uwierzytelniania NTLM (`.netlogon.*`).
- **Co 30 s**, kontrola `active_directory.service` obecnych usług roli: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (usługa wyłączona jest ignorowana); `active_directory.can_connect` krytyczna, gdy NTDS jest zatrzymany lub jego liczniki są nieczytelne.
- **Co 5 min**, przez PowerShell (moduł ActiveDirectory, obsługiwany przez ADWS): partnerzy replikacji przychodzącej, kontrola `active_directory.replication` dla każdego partnera i partycji (ostrzeżenie przy niepowodzeniu, stan krytyczny, gdy przez 24 h lub w ogóle nie było sukcesu), wiek ostatniego sukcesu (`.replication.age`), posiadane role FSMO (`.fsmo_roles` oraz w komunikacie `can_connect`), kontrola `active_directory.sysvol` (udziały SYSVOL i NETLOGON).
- Dzienniki **Directory Service** i **DFS Replication** dodane do zbierania (`logs: false`, aby je pominąć; wpis dla tego samego kanału w `logs.windows_eventlog` wygrywa, wraz ze swoimi filtrami).

Szablony monitorów (rodzina **Active Directory**): kontroler domeny niedostępny, usługa roli zatrzymana, replikacja w błędzie, SYSVOL lub NETLOGON nieudostępniony, wolne bindy LDAP, wąskie gardło Netlogon (NTLM). Gotowy pulpit: „Active Directory”. Dla nieudanych logowań i zablokowanych kont dodaj kanał Security (zobacz wyżej).

## Microsoft DNS

Na serwerze DNS Windows (obecna usługa DNS) obowiązuje ta sama zasada: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Co 30 s**: zapytania odebrane (UDP, TCP, odrzucone), odpowiedzi, zapytania rekurencyjne oraz ich błędy i przekroczenia czasu, aktualizacje dynamiczne (`windows_dns.*`); aktualizacje odrzucone, nieudane aktualizacje zabezpieczone, udane i nieudane transfery stref, liczone między dwoma odczytami; pamięć podręczna i pamięć bazy danych.
- **Co 30 s** agent zadaje serwerowi prawdziwe pytanie SOA: `windows_dns.can_connect` krytyczna, gdy usługa jest zatrzymana, nie odpowiada, odpowiada błędem (REFUSED, SERVFAIL…) lub bez autorytatywności; czas odpowiedzi `windows_dns.response_time`.
- **Co 5 min**, przez PowerShell (moduł DnsServer): kontrola `windows_dns.zone` dla każdej strefy (ostrzeżenie, gdy wstrzymana lub gdy ostatni transfer strefy wtórnej się nie powiódł, stan krytyczny, gdy wyłączona lub wygasła), numer seryjny stref podstawowych (`windows_dns.zone.serial`), wiek ostatniego udanego transferu stref wtórnych.
- Dziennik **DNS Server** dodany do zbierania. Zmiany rekordów znajdują się w kanale `Microsoft-Windows-DNSServer/Audit`; dodaj go do `logs.windows_eventlog`, jeśli chcesz je zachować (duży przy wielu aktualizacjach dynamicznych).

Szablony monitorów (rodzina **DNS Microsoft**): milczący serwer DNS, strefa w błędzie, błędy rekurencji. Gotowy pulpit: „DNS Microsoft”.

## WSUS

Sonda jest **domyślnie wyłączona**: startuje tylko po jawnej decyzji, na samym serwerze WSUS (`integrations.wsus.enabled: true`). Czyta API administracyjne WSUS (PowerShell, zestaw `Microsoft.UpdateServices.Administration`, instalowany z konsolą roli), tylko do odczytu: nic nie jest zatwierdzane, odrzucane, synchronizowane ani czyszczone.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Co 60 s**: usługi roli (`WsusService`, IIS `W3SVC`, wewnętrzna baza danych `MSSQL$MICROSOFT##WID`), kontrola `wsus.service` dla każdej usługi.
- **Co 5 min**, co minutę, gdy widoczna jest usterka: komputery (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), aktualizacje (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), synchronizacja (`wsus.sync.age` od ostatniej udanej, `wsus.sync.duration`, `wsus.sync.failed`), rozmiar SUSDB (baza wewnętrzna) i wolne miejsce w katalogu zawartości (`wsus.database.size`, `wsus.content.free`).
- Kontrole: `wsus.can_connect` (usługa zatrzymana lub API w błędzie: CRIT), `wsus.sync` (ostatnia synchronizacja nieudana: CRIT, z komunikatem WSUS; żadna udana, starsza niż `sync_max_age` lub anulowana: WARN; w toku: OK), `wsus.app_pool` (pula IIS `WsusPool` zatrzymana: CRIT).

Szablony monitorów: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Gotowy pulpit: **WSUS**.

Przetestowano na testowym serwerze WSUS (Windows Server 2025 po francusku, wewnętrzna baza WID), obserwowano w HYPHA: nigdy niesynchronizowany (WARN), pierwsza synchronizacja z Microsoft Update w toku (OK), WsusService i pula WsusPool zatrzymane (CRIT, a po powrocie OK), niepowodzenie synchronizacji spowodowane nieistniejącym proxy (CRIT, z komunikatem WSUS). Jeszcze niewidziane na prawdziwym serwerze: udana synchronizacja (pierwsza synchronizacja kategorii trwała na maszynie testowej ponad godzinę) oraz raportujące komputery klienckie.

## Zgodność

Windows Server 2016 i nowszy, a także Windows 10 i 11 dla dzienników, liczników i WMI. Sprawdzone na Windows Server 2025 po francusku, jedynym kontrolerze domeny w domenie z DNS zintegrowanym z katalogiem: replikacja między kilkoma kontrolerami i strefy wtórne są czytane, ale nie zostały jeszcze sprawdzone na prawdziwym serwerze.
