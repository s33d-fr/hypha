---
id: windows
path: /hr/docs/windows/
title: "Windows: dnevnici događaja, brojači, WMI, Active Directory i DNS"
nav: Windows
section: Integracije
order: 28
updated: 2026-11-21
description: "Nadzirite Windows i Windows Server pomoću HYPHA-e: dnevnici događaja filtrirani po kanalu, razini, izvoru i ID-u događaja, brojači performansi i WMI upiti po vašem izboru, Active Directory domenski kontroleri i Microsoft DNS poslužitelji."
lead: Dnevnici događaja koje odaberete, brojači i WMI klase vašeg softvera te dvije uloge Windows Servera koje se prate odmah po instalaciji: Active Directory i DNS.
---
Windows agent ([instalacija](/hr/docs/agent-windows/)) radi kao servis pod sistemskim računom: čita sve dnevnike, uključujući Security, i brojače performansi hosta. Sve niže je samo za čitanje.

## Dnevnici događaja

Prema zadanim postavkama agent šalje dnevnike **System** i **Application**. Popis `logs.windows_eventlog` prima nazive kanala ili objekte s filtrima:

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

| Postavka | Učinak |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; prazno = sve |
| `event_ids`, `exclude_event_ids` | ID-ovi (`4625`) ili rasponi (`4624-4634`) koji se zadržavaju ili izostavljaju |
| `local_event_ids` | ID-ovi koje agent čita za vlastite provjere (obrana hosta) i nikad se ne šalju; upišite ih i u `event_ids` kad je taj popis zadan |
| `providers`, `exclude_providers` | izvori (provideri) koji se zadržavaju ili izostavljaju, bez razlikovanja velikih i malih slova, dopušteni su obrasci `*` i `?` |
| `service` | HYPHA servis za retke kanala (zadano: naziv izvora) |
| `tags` | oznake dodane recima kanala |

Bez unosa `Security` na popisu agent prema zadanim postavkama čita događaje 4624 i 4625 tog kanala za [obranu hosta](/hr/docs/boxes-and-defense/), samo na hostu: nijedan od tih redaka se ne šalje. Unos `Security` na vašem popisu ima prednost, sa svojim filtrima.

Zadržane razine i ID-ovi idu u XPath upit koji se šalje sustavu Windows: Security dnevnik domenskog kontrolera ne čita se u cijelosti. Filtrirani događaj se ne šalje, ali se položaj čitanja pomiče dalje: nakon ponovnog pokretanja ništa se ne čita ponovno. Security događaji su na razini 0; filtrirajte ih s `audit_success` i `audit_failure`, a ne s `information`. Imenovani kanal (`…/Operational`, `…/Admin`) čita se kao svaki drugi; `wevtutil el` ih navodi.

Svaki redak ima izvor `eventlog` i atribute `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 do 5), `.level_name` (nazivi iz `levels` gore), `.audit` (`success` ili `failure`), `.task`, `.opcode`, `.keywords`, oznake koje Windows ispisuje na svom jeziku (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` i podatke događaja (`@eventlog.data.TargetUserName`…). Primjer pretraživanja: `source:eventlog @eventlog.event_id:4625`.

Metrika `windows.eventlog.events` broji prikupljene događaje po kanalu (`channel`) i statusu (`status`). Predlošci monitora (obitelj **Windows** kataloga): kritičan Windows događaj, neočekivano gašenje (6008), neuspjele prijave (4625, dodajte kanal Security), zaključan račun (4740), pogreške po dnevniku. Gotova nadzorna ploča: „Journaux d'événements Windows”.

## Brojači performansi

Brojači vašeg softvera, po vašem izboru, u `integrations.perf_counters`: jedan skup po softveru, čitaju se zajedno.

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

Putanje koriste **engleske nazive** objekata i brojača, bez obzira na jezik sustava Windows (PowerShell ih prikazuje prevedene). Engleski popis: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` čita svaku instancu (jedna serija po instanci, filtrirana s `instances` i `exclude_instances`, glob obrasci); imenovana instanca (`(_Total)`) daje jednu seriju. Bez `metric` naziv se izvodi iz brojača: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. Brojači „/sec” već su stope.

Zaštite: iznad `max_series` daljnje se serije odbacuju; čitanje koje premaši `timeout` napušta se i nijedno drugo ne počinje dok se ne vrati. Provjera `perf_counters.can_collect` prelazi u upozorenje kad brojač na hostu ne postoji ili su serije odbačene, a u kritično kad se ništa ne može pročitati. Metrike čitanja: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI upiti

Za ono što brojači ne govore (stanja, veličine, klase specifične za softver), `integrations.wmi` izvodi WQL upite samo za čitanje:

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

Svako numeričko svojstvo svakog retka postaje serija `<namespace>.<metric>` (zadano: naziv svojstva, `FreePhysicalMemory` → `free_physical_memory`), označena s `tag_by` (`FriendlyName` → `friendly_name`). 64-bitni cijeli brojevi, koje WMI vraća kao tekst, pretvaraju se; nenumeričko svojstvo se prijavljuje (stavite ga u `tag_by`). Interval od 15 s do 1 h (zadano 1 min), iste zaštite `timeout` i `max_series` kao kod brojača. Provjera `wmi.can_query` prelazi u upozorenje kad upit ne vrati nijedan redak, a u kritično kad ne uspije. Metrike: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Za stopu radije koristite brojač performansi: klasa `Win32_PerfFormattedData_*` čitana povremeno daje nepouzdane prosjeke.

Popisi `perf_counters` i `wmi` iz više datoteka `conf.d` zbrajaju se. Predlošci monitora (obitelj **Collecte générique**): nečitljivi brojači performansi, neuspio WMI upit. Gotova nadzorna ploča: „Compteurs de performance et WMI”.

## Active Directory

Na domenskom kontroleru (prisutan servis NTDS) agent se uključuje sam: `integrations.active_directory: {enabled: auto}` (`false` za isključivanje).

- **Svakih 30 s**, brojači: LDAP sesije, pretraživanja, pisanja i bindovi te njihovo trajanje (`active_directory.ldap.*`), čitanja, pisanja i pretraživanja direktorija (`.ds.*`), dolazna i odlazna replikacija te operacije na čekanju (`.dra.*`), ATQ red, Kerberos i NTLM autentifikacije (`.kerberos.*`, `.ntlm.authentications`), Netlogon semafori, usko grlo NTLM autentifikacije (`.netlogon.*`).
- **Svakih 30 s**, provjera `active_directory.service` prisutnih servisa uloge: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (onemogućeni servis se zanemaruje); `active_directory.can_connect` kritično kad je NTDS zaustavljen ili su njegovi brojači nečitljivi.
- **Svakih 5 min**, preko PowerShella (modul ActiveDirectory, koji poslužuje ADWS): dolazni replikacijski partneri, provjera `active_directory.replication` po partneru i particiji (upozorenje pri neuspjehu, kritično bez uspjeha 24 h ili nikad), starost zadnjeg uspjeha (`.replication.age`), nositelji FSMO uloga (`.fsmo_roles` i u poruci `can_connect`), provjera `active_directory.sysvol` (dijeljenja SYSVOL i NETLOGON).
- Dnevnici **Directory Service** i **DFS Replication** dodani prikupljanju (`logs: false` da ih izostavite; unos za isti kanal u `logs.windows_eventlog` pobjeđuje, sa svojim filtrima).

Predlošci monitora (obitelj **Active Directory**): domenski kontroler ne radi, servis uloge zaustavljen, replikacija ne uspijeva, SYSVOL ili NETLOGON nije dijeljen, spori LDAP bindovi, usko grlo Netlogona (NTLM). Gotova nadzorna ploča: „Active Directory”. Za neuspjele prijave i zaključane račune dodajte kanal Security (vidi gore).

## Microsoft DNS

Na Windows DNS poslužitelju (prisutan servis DNS) isto načelo: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Svakih 30 s**: primljeni upiti (UDP, TCP, odbačeni), odgovori, rekurzivni upiti i njihovi neuspjesi te istek vremena, dinamička ažuriranja (`windows_dns.*`); odbijena ažuriranja, neuspjela sigurna ažuriranja, uspjeli i neuspjeli prijenosi zona, brojani između dva čitanja; memorija predmemorije i baze podataka.
- **Svakih 30 s** agent poslužitelju postavlja pravo SOA pitanje: `windows_dns.can_connect` kritično kad je servis zaustavljen, ne odgovara, odgovara pogreškom (REFUSED, SERVFAIL…) ili bez autoriteta; vrijeme odziva `windows_dns.response_time`.
- **Svakih 5 min**, preko PowerShella (modul DnsServer): provjera `windows_dns.zone` po zoni (upozorenje kad je pauzirana ili kad zadnji prijenos sekundarne zone nije uspio, kritično kad je ugašena ili istekla), serijski broj primarnih zona (`windows_dns.zone.serial`), starost zadnjeg uspješnog prijenosa sekundarnih zona.
- Dnevnik **DNS Server** dodan prikupljanju. Promjene zapisa nalaze se u kanalu `Microsoft-Windows-DNSServer/Audit`; dodajte ga u `logs.windows_eventlog` ako ih želite zadržati (velik uz mnogo dinamičkih ažuriranja).

Predlošci monitora (obitelj **DNS Microsoft**): tihi DNS poslužitelj, zona u kvaru, neuspjesi rekurzije. Gotova nadzorna ploča: „DNS Microsoft”.

## WSUS

Sonda je **prema zadanim postavkama isključena**: pokreće se samo izričitom odlukom, na samom WSUS poslužitelju (`integrations.wsus.enabled: true`). Čita administracijski API WSUS-a (PowerShell, sklop `Microsoft.UpdateServices.Administration`, instaliran s konzolom uloge), samo za čitanje: ništa se ne odobrava, odbija, sinkronizira niti čisti.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Svakih 60 s**: servisi uloge (`WsusService`, IIS `W3SVC`, interna baza `MSSQL$MICROSOFT##WID`), provjera `wsus.service` po servisu.
- **Svakih 5 min**, svake minute dok se vidi kvar: računala (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), ažuriranja (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sinkronizacija (`wsus.sync.age` od zadnje uspješne, `wsus.sync.duration`, `wsus.sync.failed`), veličina SUSDB-a (interna baza) i slobodan prostor mape sadržaja (`wsus.database.size`, `wsus.content.free`).
- Provjere: `wsus.can_connect` (servis zaustavljen ili API ne uspijeva: CRIT), `wsus.sync` (zadnja sinkronizacija nije uspjela: CRIT, s WSUS porukom; nijedna uspješna, starija od `sync_max_age` ili otkazana: WARN; u tijeku: OK), `wsus.app_pool` (IIS pool `WsusPool` zaustavljen: CRIT).

Predlošci monitora: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Gotova nadzorna ploča: **WSUS**.

Testirano na probnom WSUS poslužitelju (Windows Server 2025 na francuskom, interna baza WID), viđeno u HYPHA-i: nikad sinkroniziran (WARN), prva sinkronizacija s Microsoft Updateom u tijeku (OK), WsusService i pool WsusPool zaustavljeni (CRIT, zatim OK po povratku), neuspjela sinkronizacija zbog nepostojećeg proxyja (CRIT, s WSUS porukom). Još nije viđeno na pravom poslužitelju: uspješna sinkronizacija (prva sinkronizacija kategorija na probnom stroju trajala je više od sat vremena) i izvješćivanje klijentskih računala.

## Kompatibilnost

Windows Server 2016 i noviji, te Windows 10 i 11 za dnevnike, brojače i WMI. Dokazano na Windows Serveru 2025 na francuskom, jedinom domenskom kontroleru domene s DNS-om integriranim u direktorij: replikacija između više kontrolera i sekundarne zone čitaju se, ali još nisu dokazane na pravom poslužitelju.
