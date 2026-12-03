---
id: windows
path: /it/docs/windows/
title: "Windows: registri eventi, contatori, WMI, Active Directory e DNS"
nav: Windows
section: Integrazioni
order: 28
updated: 2026-11-21
description: "Monitora Windows e Windows Server con HYPHA: registri eventi filtrati per canale, livello, sorgente e ID evento, contatori delle prestazioni e query WMI a tua scelta, controller di dominio Active Directory e server DNS Microsoft."
lead: "I registri eventi che scegli, i contatori e le classi WMI del tuo software, e due ruoli di Windows Server sorvegliati subito: Active Directory e DNS."
---
L’agente Windows ([installazione](/it/docs/agent-windows/)) gira come servizio con l’account di sistema: legge tutti i registri, Security compreso, e i contatori delle prestazioni dell’host. Tutto quanto segue è in sola lettura.

## Registri eventi

Per impostazione predefinita l’agente invia i registri **System** e **Application**. L’elenco `logs.windows_eventlog` accetta nomi di canale, oppure oggetti con filtri:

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

| Impostazione | Effetto |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; vuoto = tutti |
| `event_ids`, `exclude_event_ids` | ID (`4625`) o intervalli (`4624-4634`) mantenuti o esclusi |
| `local_event_ids` | ID che l'agente legge per i propri controlli (difesa dell'host), mai inviati; mettili anche in `event_ids` quando quella lista è impostata |
| `providers`, `exclude_providers` | sorgenti (provider) mantenute o escluse, senza distinzione tra maiuscole e minuscole, pattern `*` e `?` ammessi |
| `service` | servizio HYPHA delle righe del canale (predefinito: il nome della sorgente) |
| `tags` | tag aggiunti alle righe del canale |

Senza una voce `Security` nella lista, l'agente legge per impostazione predefinita gli eventi 4624 e 4625 di quel canale per la [difesa dell'host](/it/docs/boxes-and-defense/), solo sull'host: nessuna di queste righe viene inviata. Una voce `Security` della tua lista ha la precedenza, con i suoi filtri.

I livelli e gli ID mantenuti entrano nella query XPath inviata a Windows: il registro Security di un controller di dominio non viene letto per intero. Un evento filtrato non viene inviato, ma la posizione di lettura avanza: dopo un riavvio non viene riletto nulla. Gli eventi Security sono a livello 0; filtrali con `audit_success` e `audit_failure`, non con `information`. Un canale con nome (`…/Operational`, `…/Admin`) si legge come tutti gli altri; `wevtutil el` li elenca.

Ogni riga ha la sorgente `eventlog` e gli attributi `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (da 0 a 5), `.level_name` (i nomi di `levels` indicati sopra), `.audit` (`success` o `failure`), `.task`, `.opcode`, `.keywords`, le etichette rese da Windows nella propria lingua (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` e i dati dell’evento (`@eventlog.data.TargetUserName`…). Esempio di ricerca: `source:eventlog @eventlog.event_id:4625`.

La metrica `windows.eventlog.events` conta gli eventi raccolti per canale (`channel`) e stato (`status`). Modelli di monitor (famiglia **Windows** del catalogo): evento Windows critico, arresto imprevisto (6008), accessi falliti (4625, aggiungi il canale Security), account bloccato (4740), errori per registro. Dashboard pronta: «Journaux d'événements Windows».

## Contatori delle prestazioni

I contatori del tuo software, a tua scelta, in `integrations.perf_counters`: un insieme per software, letti insieme.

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

I percorsi usano i **nomi inglesi** di oggetti e contatori, qualunque sia la lingua di Windows (PowerShell li mostra tradotti). L’elenco inglese: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` legge ogni istanza (una serie ciascuna, filtrata da `instances` e `exclude_instances`, pattern glob); un’istanza con nome (`(_Total)`) dà una sola serie. Senza `metric`, il nome deriva dal contatore: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. I contatori «/sec» sono già tassi.

Salvaguardie: oltre `max_series`, le serie ulteriori vengono scartate; una lettura che supera `timeout` viene abbandonata e nessun’altra parte finché non è terminata. Il controllo `perf_counters.can_collect` passa ad avvertimento quando un contatore non esiste sull’host o vengono scartate delle serie, a critico quando non si può leggere nulla. Metriche di lettura: `perf_counters.series`, `.series.dropped`, `.duration`.

## Query WMI

Per ciò che i contatori non dicono (stati, dimensioni, classi specifiche del software), `integrations.wmi` esegue query WQL in sola lettura:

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

Ogni proprietà numerica di ogni riga diventa una serie `<namespace>.<metric>` (predefinito: il nome della proprietà, `FreePhysicalMemory` → `free_physical_memory`), con tag da `tag_by` (`FriendlyName` → `friendly_name`). Gli interi a 64 bit, restituiti come testo da WMI, vengono convertiti; una proprietà non numerica viene segnalata (mettila in `tag_by`). Intervallo da 15 s a 1 h (1 min per impostazione predefinita), stesse salvaguardie `timeout` e `max_series` dei contatori. Il controllo `wmi.can_query` passa ad avvertimento quando la query non restituisce righe, a critico quando fallisce. Metriche: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Per un tasso, preferisci il contatore delle prestazioni: una classe `Win32_PerfFormattedData_*` letta di tanto in tanto dà medie inaffidabili.

Gli elenchi `perf_counters` e `wmi` di più file `conf.d` si sommano. Modelli di monitor (famiglia **Collecte générique**): contatori delle prestazioni illeggibili, query WMI in errore. Dashboard pronta: «Compteurs de performance et WMI».

## Active Directory

Su un controller di dominio (servizio NTDS presente) l’agente si attiva da solo: `integrations.active_directory: {enabled: auto}` (`false` per disattivarlo).

- **Ogni 30 s**, contatori: sessioni LDAP, ricerche, scritture e bind e la loro durata (`active_directory.ldap.*`), letture, scritture e ricerche della directory (`.ds.*`), replica in ingresso e in uscita e operazioni in sospeso (`.dra.*`), coda ATQ, autenticazioni Kerberos e NTLM (`.kerberos.*`, `.ntlm.authentications`), semafori Netlogon, il collo di bottiglia dell’autenticazione NTLM (`.netlogon.*`).
- **Ogni 30 s**, controllo `active_directory.service` dei servizi del ruolo presenti: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (un servizio disabilitato viene ignorato); `active_directory.can_connect` critico quando NTDS è fermo o i suoi contatori illeggibili.
- **Ogni 5 min**, tramite PowerShell (modulo ActiveDirectory, servito da ADWS): partner di replica in ingresso, controllo `active_directory.replication` per partner e partizione (avvertimento in caso di errore, critico senza successi da 24 h o mai), età dell’ultimo successo (`.replication.age`), ruoli FSMO detenuti (`.fsmo_roles`, e nel messaggio di `can_connect`), controllo `active_directory.sysvol` (condivisioni SYSVOL e NETLOGON).
- Registri **Directory Service** e **DFS Replication** aggiunti alla raccolta (`logs: false` per escluderli; una voce per lo stesso canale in `logs.windows_eventlog` prevale, con i suoi filtri).

Modelli di monitor (famiglia **Active Directory**): controller di dominio giù, servizio del ruolo fermo, replica in errore, SYSVOL o NETLOGON non condivisi, bind LDAP lenti, collo di bottiglia Netlogon (NTLM). Dashboard pronta: «Active Directory». Per gli accessi falliti e gli account bloccati, aggiungi il canale Security (vedi sopra).

## DNS Microsoft

Su un server DNS Windows (servizio DNS presente), stesso principio: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Ogni 30 s**: query ricevute (UDP, TCP, scartate), risposte, query ricorsive e i loro fallimenti e timeout, aggiornamenti dinamici (`windows_dns.*`); aggiornamenti rifiutati, aggiornamenti sicuri falliti, trasferimenti di zona riusciti e falliti, contati tra due letture; memoria della cache e del database.
- **Ogni 30 s**, l’agente pone al server una vera domanda SOA: `windows_dns.can_connect` critico quando il servizio è fermo, non risponde, risponde con un errore (REFUSED, SERVFAIL…) o senza autorità; tempo di risposta `windows_dns.response_time`.
- **Ogni 5 min**, tramite PowerShell (modulo DnsServer): controllo `windows_dns.zone` per zona (avvertimento quando è in pausa o quando l’ultimo trasferimento di una zona secondaria è fallito, critico quando è spenta o scaduta), numero di serie delle zone primarie (`windows_dns.zone.serial`), età dell’ultimo trasferimento riuscito delle zone secondarie.
- Registro **DNS Server** aggiunto alla raccolta. Le modifiche ai record sono nel canale `Microsoft-Windows-DNSServer/Audit`; aggiungilo a `logs.windows_eventlog` se vuoi conservarle (voluminoso con molti aggiornamenti dinamici).

Modelli di monitor (famiglia **DNS Microsoft**): server DNS silenzioso, zona in errore, errori di ricorsione. Dashboard pronta: «DNS Microsoft».

## WSUS

La sonda è **disattivata per impostazione predefinita**: si avvia solo con una decisione esplicita, sul server WSUS stesso (`integrations.wsus.enabled: true`). Legge l’API di amministrazione di WSUS (PowerShell, assembly `Microsoft.UpdateServices.Administration`, installato con la console del ruolo), in sola lettura: nulla viene approvato, rifiutato, sincronizzato o ripulito.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Ogni 60 s**: servizi del ruolo (`WsusService`, IIS `W3SVC`, database interno `MSSQL$MICROSOFT##WID`), controllo `wsus.service` per servizio.
- **Ogni 5 min**, ogni minuto finché si osserva un guasto: computer (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), aggiornamenti (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), sincronizzazione (`wsus.sync.age` dall’ultima riuscita, `wsus.sync.duration`, `wsus.sync.failed`), dimensione di SUSDB (database interno) e spazio libero della cartella dei contenuti (`wsus.database.size`, `wsus.content.free`).
- Controlli: `wsus.can_connect` (servizio fermo o API in errore: CRIT), `wsus.sync` (ultima sincronizzazione fallita: CRIT, con il messaggio di WSUS; nessuna riuscita, più vecchia di `sync_max_age`, o annullata: WARN; in corso: OK), `wsus.app_pool` (pool IIS `WsusPool` fermo: CRIT).

Modelli di monitor: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Dashboard pronta: **WSUS**.

Testato su un server WSUS di prova (Windows Server 2025 in francese, database interno WID), osservato in HYPHA: mai sincronizzato (WARN), prima sincronizzazione con Microsoft Update in corso (OK), WsusService e pool WsusPool fermi (CRIT, poi OK al ripristino), errore di sincronizzazione causato da un proxy inesistente (CRIT, con il messaggio di WSUS). Non ancora visti su un server reale: una sincronizzazione riuscita (la prima sincronizzazione delle categorie ha richiesto più di un’ora sulla macchina di prova) e i computer client che inviano il loro rapporto.

## Compatibilità

Windows Server 2016 e successivi, più Windows 10 e 11 per registri, contatori e WMI. Collaudato su Windows Server 2025 in francese, unico controller di dominio di un dominio con DNS integrato nella directory: la replica tra più controller e le zone secondarie vengono lette ma non sono ancora state collaudate su un server reale.
