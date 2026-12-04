---
id: windows
path: /ro/docs/windows/
title: "Windows: jurnale de evenimente, contoare, WMI, Active Directory și DNS"
nav: Windows
section: Integrări
order: 28
updated: 2026-11-21
description: Monitorizează Windows și Windows Server cu HYPHA - jurnale de evenimente filtrate după canal, nivel, sursă și ID de eveniment, contoare de performanță și interogări WMI la alegere, controlere de domeniu Active Directory și servere Microsoft DNS.
lead: Jurnalele de evenimente alese de tine, contoarele și clasele WMI ale software-ului tău și două roluri Windows Server urmărite din start - Active Directory și DNS.
---
Agentul Windows ([instalare](/ro/docs/agent-windows/)) rulează ca serviciu sub contul de sistem: citește toate jurnalele, inclusiv Security, și contoarele de performanță ale gazdei. Tot ce urmează este doar în citire.

## Jurnale de evenimente

Implicit, agentul trimite jurnalele **System** și **Application**. Lista `logs.windows_eventlog` primește nume de canale sau obiecte cu filtre:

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

| Setare | Efect |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; gol = toate |
| `event_ids`, `exclude_event_ids` | ID-uri (`4625`) sau intervale (`4624-4634`) păstrate sau excluse |
| `local_event_ids` | ID-uri pe care agentul le citește pentru propriile verificări (apărarea gazdei), niciodată trimise; pune-le și în `event_ids` când lista aceea este setată |
| `providers`, `exclude_providers` | surse (provideri) păstrate sau excluse, fără deosebire între majuscule și minuscule, cu tipare `*` și `?` permise |
| `service` | serviciul HYPHA al liniilor canalului (implicit: numele sursei) |
| `tags` | etichete adăugate liniilor canalului |

Fără o intrare `Security` în listă, agentul citește implicit evenimentele 4624 și 4625 ale acelui canal pentru [apărarea gazdei](/ro/docs/boxes-and-defense/), doar pe gazdă: niciuna dintre aceste linii nu este trimisă. O intrare `Security` din lista ta are prioritate, cu filtrele ei.

Nivelurile și ID-urile păstrate intră în interogarea XPath trimisă către Windows: jurnalul Security al unui controler de domeniu nu este citit în întregime. Un eveniment filtrat nu este trimis, dar poziția de citire avansează: nimic nu este citit din nou după o repornire. Evenimentele Security sunt la nivelul 0; filtrează-le cu `audit_success` și `audit_failure`, nu cu `information`. Un canal cu nume (`…/Operational`, `…/Admin`) este citit ca oricare altul; `wevtutil el` le listează.

Fiecare linie are sursa `eventlog` și atributele `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 la 5), `.level_name` (numele din `levels` de mai sus), `.audit` (`success` sau `failure`), `.task`, `.opcode`, `.keywords`, etichetele redate de Windows în propria limbă (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` și datele evenimentului (`@eventlog.data.TargetUserName`…). Exemplu de căutare: `source:eventlog @eventlog.event_id:4625`.

Metrica `windows.eventlog.events` numără evenimentele colectate pe canal (`channel`) și pe stare (`status`). Șabloane de monitor (familia **Windows** din catalog): eveniment Windows critic, oprire neașteptată (6008), eșecuri de autentificare (4625, adaugă canalul Security), cont blocat (4740), erori pe jurnal. Panou de control gata făcut: „Journaux d'événements Windows”.

## Contoare de performanță

Contoarele software-ului tău, la alegere, în `integrations.perf_counters`: un set per software, citite împreună.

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

Căile folosesc **numele în engleză** ale obiectelor și contoarelor, indiferent de limba Windows (PowerShell le arată traduse). Lista în engleză: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` citește toate instanțele (câte o serie fiecare, filtrate de `instances` și `exclude_instances`, tipare glob); o instanță cu nume (`(_Total)`) dă o singură serie. Fără `metric`, numele provine din contor: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Contoarele „/sec” sunt deja rate.

Măsuri de protecție: peste `max_series`, seriile în plus sunt eliminate; o citire care depășește `timeout` este abandonată, iar alta nu pornește până nu se întoarce aceasta. Verificarea `perf_counters.can_collect` trece pe avertisment când un contor nu există pe gazdă sau când seriile sunt eliminate, și pe critic când nu se poate citi nimic. Metricile de citire: `perf_counters.series`, `.series.dropped`, `.duration`.

## Interogări WMI

Pentru ceea ce contoarele nu spun (stări, dimensiuni, clase specifice software-ului), `integrations.wmi` rulează interogări WQL doar în citire:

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

Fiecare proprietate numerică a fiecărui rând devine o serie `<namespace>.<metric>` (implicit numele proprietății, `FreePhysicalMemory` → `free_physical_memory`), etichetată prin `tag_by` (`FriendlyName` → `friendly_name`). Întregii pe 64 de biți, returnați ca text de WMI, sunt convertiți; o proprietate nenumerică este semnalată (pune-o în `tag_by`). Interval de la 15 s la 1 h (implicit 1 min), aceleași măsuri `timeout` și `max_series` ca la contoare. Verificarea `wmi.can_query` trece pe avertisment când interogarea nu returnează niciun rând și pe critic când eșuează. Metrici: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Pentru o rată, preferă contorul de performanță: o clasă `Win32_PerfFormattedData_*` citită din când în când dă medii nesigure.

Listele `perf_counters` și `wmi` din mai multe fișiere `conf.d` se adună. Șabloane de monitor (familia **Collecte générique**): contoare de performanță ilizibile, interogare WMI eșuată. Panou de control gata făcut: „Compteurs de performance et WMI”.

## Active Directory

Pe un controler de domeniu (serviciul NTDS prezent), agentul se pornește singur: `integrations.active_directory: {enabled: auto}` (`false` pentru a-l opri).

- **La fiecare 30 s**, contoare: sesiuni LDAP, căutări, scrieri și bind-uri și durata lor (`active_directory.ldap.*`), citiri, scrieri și căutări în director (`.ds.*`), replicare de intrare și de ieșire și operații în așteptare (`.dra.*`), coada ATQ, autentificări Kerberos și NTLM (`.kerberos.*`, `.ntlm.authentications`), semafoare Netlogon, blocajul autentificării NTLM (`.netlogon.*`).
- **La fiecare 30 s**, verificarea `active_directory.service` pentru serviciile prezente ale rolului: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (un serviciu dezactivat este ignorat); `active_directory.can_connect` critică atunci când NTDS este oprit sau contoarele sale nu pot fi citite.
- **La fiecare 5 min**, prin PowerShell (modulul ActiveDirectory, servit de ADWS): parteneri de replicare de intrare, verificarea `active_directory.replication` per partener și partiție (avertisment la eșec, critic fără niciun succes în 24 h sau niciodată), vechimea ultimului succes (`.replication.age`), rolurile FSMO deținute (`.fsmo_roles`, și în mesajul `can_connect`), verificarea `active_directory.sysvol` (partajările SYSVOL și NETLOGON).
- Jurnalele **Directory Service** și **DFS Replication** sunt adăugate la colectare (`logs: false` pentru a le lăsa deoparte; o intrare pentru același canal în `logs.windows_eventlog` are prioritate, cu filtrele ei).

Șabloane de monitor (familia **Active Directory**): controler de domeniu oprit, serviciu al rolului oprit, replicare eșuată, SYSVOL sau NETLOGON nepartajat, bind-uri LDAP lente, blocaj Netlogon (NTLM). Panou de control gata făcut: „Active Directory”. Pentru eșecurile de autentificare și conturile blocate, adaugă canalul Security (vezi mai sus).

## Microsoft DNS

Pe un server Windows DNS (serviciul DNS prezent), același principiu: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **La fiecare 30 s**: interogări primite (UDP, TCP, abandonate), răspunsuri, interogări recursive și eșecurile și expirările lor de timp, actualizări dinamice (`windows_dns.*`); actualizări respinse, actualizări securizate eșuate, transferuri de zonă reușite și eșuate, numărate între două citiri; memoria cache și a bazei de date.
- **La fiecare 30 s**, agentul pune serverului o întrebare SOA reală: `windows_dns.can_connect` critică atunci când serviciul este oprit, nu răspunde, răspunde cu o eroare (REFUSED, SERVFAIL…) sau fără autoritate; timpul de răspuns `windows_dns.response_time`.
- **La fiecare 5 min**, prin PowerShell (modulul DnsServer): verificarea `windows_dns.zone` per zonă (avertisment când este în pauză sau când ultimul transfer al unei zone secundare a eșuat, critic când este oprită sau expirată), numărul de serie al zonelor primare (`windows_dns.zone.serial`), vechimea ultimului transfer reușit al zonelor secundare.
- Jurnalul **DNS Server** este adăugat la colectare. Modificările de înregistrări sunt în canalul `Microsoft-Windows-DNSServer/Audit`; adaugă-l în `logs.windows_eventlog` dacă vrei să le păstrezi (voluminos cu multe actualizări dinamice).

Șabloane de monitor (familia **DNS Microsoft**): server DNS mut, zonă eșuată, eșecuri de recursivitate. Panou de control gata făcut: „DNS Microsoft”.

## WSUS

Sonda este **oprită implicit**: pornește doar printr-o decizie explicită, pe serverul WSUS însuși (`integrations.wsus.enabled: true`). Citește API-ul de administrare WSUS (PowerShell, assembly-ul `Microsoft.UpdateServices.Administration`, instalat odată cu consola rolului), doar în citire: nimic nu este aprobat, refuzat, sincronizat sau curățat.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **La fiecare 60 s**: serviciile rolului (`WsusService`, IIS `W3SVC`, baza de date internă `MSSQL$MICROSOFT##WID`), verificarea `wsus.service` per serviciu.
- **La fiecare 5 min**, la fiecare minut cât timp se vede o defecțiune: computere (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), actualizări (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sincronizare (`wsus.sync.age` de la ultima reușită, `wsus.sync.duration`, `wsus.sync.failed`), dimensiunea SUSDB (baza de date internă) și spațiul liber al folderului de conținut (`wsus.database.size`, `wsus.content.free`).
- Verificări: `wsus.can_connect` (serviciu oprit sau API care eșuează: CRIT), `wsus.sync` (ultima sincronizare a eșuat: CRIT, cu mesajul WSUS; niciuna reușită, mai veche decât `sync_max_age` sau anulată: WARN; în curs: OK), `wsus.app_pool` (pool-ul IIS `WsusPool` oprit: CRIT).

Șabloane de monitor: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Panou de control gata făcut: **WSUS**.

Testat pe un server WSUS de test (Windows Server 2025 în franceză, baza de date internă WID), văzut în HYPHA: niciodată sincronizat (WARN), prima sincronizare cu Microsoft Update în curs (OK), WsusService și pool-ul WsusPool oprite (CRIT, apoi OK la revenire), eșec de sincronizare cauzat de un proxy inexistent (CRIT, cu mesajul WSUS). Încă nevăzute pe un server real: o sincronizare reușită (prima sincronizare a categoriilor a durat mai mult de o oră pe mașina de test) și computerele client care raportează.

## Compatibilitate

Windows Server 2016 și ulterioare, plus Windows 10 și 11 pentru jurnale, contoare și WMI. Dovedit pe Windows Server 2025 în franceză, unicul controler de domeniu al unui domeniu cu DNS integrat în director: replicarea între mai multe controlere și zonele secundare sunt citite, dar nu au fost încă dovedite pe un server real.
