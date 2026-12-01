---
id: network-storage-backups
path: /it/docs/network-storage-backups/
title: "Rete, storage e backup self-hosted: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Rete, storage e backup
section: Integrazioni
order: 29
updated: 2026-11-21
description: "Monitora con HYPHA i servizi self-hosted di rete e dati: Pi-hole e AdGuard Home (filtraggio DNS), Unbound, Caddy, MinIO, il broker MQTT Mosquitto, Proxmox Backup Server, Borg e restic (età dell’ultimo backup)."
lead: "Query DNS e blocchi, server upstream, capacità dello storage a oggetti, client MQTT e soprattutto età e stato dell’ultimo backup di ogni gruppo o repository, in sola lettura."
---
## In sintesi

| Software | Raccolta | Attivazione | Namespace | Testato su |
|---|---|---|---|---|
| Pi-hole | API REST di Pi-hole 6 (`/api`) | auto se `/etc/pihole` esiste, o `password` impostata | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (account dell’interfaccia web) | non appena `username` e `password` sono impostati | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto se `/etc/unbound/unbound.conf` esiste | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API di amministrazione (`:2019`) + profilo OpenMetrics `caddy` | sonda auto su `127.0.0.1:2019`; profilo da dichiarare | `caddy.*` | Caddy 2.11.9 |
| MinIO | profili OpenMetrics `minio` e `minio_bucket` | da dichiarare | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | topic `$SYS` su MQTT 3.1.1 | auto se `/etc/mosquitto` esiste, o `username` impostato | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token con ruolo Audit | non appena il token è impostato | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (e `borg info`) | non appena è dichiarato un repository | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (e `restic stats`) | non appena è dichiarato un repository | `restic.*` | restic 0.18.1, rest-server |

Ogni software è stato eseguito in un ambiente di test di S33D, in un container, con dati reali: vere query DNS, veri backup, poi guasti provocati (backup interrotto, chunk corrotto, upstream fermo). Le sonde accettano **istanze** (`instances:`, una voce con nome per ogni server aggiuntivo) e **tag fissi** (`tags:`) aggiunti a tutte le loro metriche e ai loro controlli. Non viene mai scritto nulla su questo software.

## Pi-hole

Pi-hole 6 serve un’API REST sul suo web server (porte 80 e 443 per impostazione predefinita). Crea una **password per app** (Settings › Web interface / API › Configure app password): salta l’autenticazione a due fattori e può essere rimossa senza toccare la password dell’interfaccia.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

L’agente apre una sessione alla prima raccolta, la mantiene finché Pi-hole la accetta e la chiude quando si ferma: Pi-hole limita il numero di sessioni aperte. Un Pi-hole senza password si legge senza `password`.

| Metrica | Significato |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | nelle ultime 24 ore (finestra mobile di FTL) |
| `pihole.queries.percent_blocked` | quota di query bloccate (%) |
| `pihole.queries.frequency` | query al secondo (media recente di FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | query per gestione (gravity, cache, forwarded…) e per risposta |
| `pihole.clients.active`, `pihole.clients.total` | client |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domini in elenco, secondi dall’ultimo aggiornamento delle liste |
| `pihole.blocking.enabled` | 1 quando il blocco è attivo |
| `pihole.messages`, `pihole.messages.by_type` | avvertimenti di FTL (Tools › Diagnosis) |
| `pihole.updates_available` | componenti (core, web, FTL) per cui Pi-hole segnala una versione più recente |

Controlli: `pihole.can_connect` e `pihole.blocking` (avvertimento: blocco disattivato, con il tempo rimanente; critico: blocco in errore).

## AdGuard Home

L’agente legge `/control/status`, `/control/stats` e `/control/filtering/status` con l’account dell’interfaccia web, in autenticazione basic. Non chiama mai `/control/version.json` (che interroga i server di AdGuard) né alcuna route di scrittura.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrica | Significato |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | sulla finestra di statistiche di AdGuard Home (24 h per impostazione predefinita) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | risposte sostituite da navigazione sicura, ricerca sicura, controllo parentale |
| `adguard.processing_time` | tempo medio di elaborazione (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | risposte e tempo medio (ms) di ogni server upstream |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regole ed età (s) di ogni lista attiva |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | liste attive, regole totali, liste vuote o mai scaricate, aggiornamento più vecchio |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Controlli: `adguard.can_connect` e `adguard.protection` (avvertimento: protezione disattivata; critico: server DNS fermo).

## Unbound

Abilita il canale di controllo (il pacchetto Debian lo fa già, su un socket Unix) e, preferibilmente, le statistiche estese:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

L’agente esegue `unbound-control stats_noreset` ogni 30 secondi, senza shell: i contatori non vengono azzerati. I contatori danno un delta per intervallo; se un altro strumento legge `stats` (che azzera), si perde un solo intervallo.

- Contatori: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauge: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Controllo `unbound.can_connect`: critico quando `unbound-control` fallisce (Unbound fermo, canale di controllo disabilitato, chiavi illeggibili).

## Caddy

Caddy serve le sue metriche Prometheus sulla sua API di amministrazione (`/metrics`, porta 2019). Le metriche del server HTTP richiedono l’opzione globale `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

Profilo `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (per `server` e `handler`), `caddy.http.request.duration` (histogram: `.count` per `code` = risposte per codice, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 per `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

La sonda `caddy` legge soltanto (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) e `/reverse_proxy/upstreams` (`caddy.upstream.requests`: richieste in corso, `caddy.upstream.fails`: errori contati dagli health check passivi, `caddy.upstreams`, `caddy.upstreams.failing`). Controllo `caddy.can_connect`. L’API di amministrazione non deve mai essere aperta alla rete.

## MinIO

MinIO serve le sue metriche su `/minio/v2/metrics/cluster` (cluster) e `/minio/v2/metrics/bucket` (per bucket). Crea il token Prometheus di MinIO, poi conserva il valore `bearer_token` in un file leggibile solo dall’agente:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

Senza token MinIO risponde 403, a meno che `MINIO_PROMETHEUS_AUTH_TYPE=public`. In un cluster basta un agente (l’endpoint cluster aggrega tutti i nodi; tag `server`).

- Salute: `minio.cluster.health.status` (1 = in salute), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Capacità: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (byte).
- Utilizzo (dopo il primo passaggio dello scanner di MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; per bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Nodi: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO non pubblica più immagini né binari della sua edizione gratuita: la versione testata è stata compilata dai suoi sorgenti ufficiali.

## Mosquitto

L’agente si connette al broker via MQTT 3.1.1, si sottoscrive a `$SYS/broker/#` con QoS 0, legge i valori retained, poi si disconnette: non pubblica mai. Dagli un account che legga solo `$SYS`:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- Gauge: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Contatori (delta per intervallo): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Controllo `mosquitto.can_connect`: account rifiutato (CONNACK 4 o 5), sottoscrizione rifiutata dall’ACL, oppure nessun topic `$SYS` ricevuto (`sys_interval 0`).

## Proxmox Backup Server

Crea un utente e un token API con il ruolo **Audit**, sul percorso `/`, per l’utente E per il token (i diritti di un token sono l’intersezione di entrambi):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

La sottoscrizione non viene mai letta. A ogni raccolta:

- Datastore: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (stima di PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Gruppi di backup (VM, container, host; tutti i namespace): `proxmox_backup.group.last_backup.age` (secondi dall’ultimo backup) e `proxmox_backup.group.snapshots`, tag `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verifiche (ogni 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Task falliti dalla raccolta precedente: `proxmox_backup.tasks.failed` (`pbs_task`) e un evento per task.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Controlli: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (critico: datastore in errore), `proxmox_backup.job` (ultima esecuzione di ogni job di verify, prune, sync e garbage collection; critico in caso di errore), `proxmox_backup.backup` (ultimo task di backup di ogni gruppo su 7 giorni, riletto ogni 5 min: critico in caso di errore, risolto non appena il successivo riesce).

## Borg e restic

L’agente esegue lo strumento installato sulla macchina, senza shell e **senza lock**: `borg --bypass-lock`, `restic --no-lock`. Un backup, un prune o un check in corso non viene mai ostacolato né ritardato dal monitoraggio. Ogni repository viene riletto ogni 15 minuti.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- La passphrase non finisce mai sulla riga di comando né in una variabile d’ambiente visibile: Borg la riceve sul suo standard input (`BORG_PASSPHRASE_FD=0`), restic legge da sé il proprio `--password-file`. Un file di passphrase, password o indirizzo aperto al gruppo o a tutti, o non appartenente a root, viene rifiutato.
- `env:` passa variabili senza segreti (per esempio `AWS_SHARED_CREDENTIALS_FILE` che punta a un file riservato a root); una password dentro l’indirizzo di un repository viene rifiutata (usa `repository_file`).
- Sotto systemd, lo strumento gira in una propria unit limitata (512 MiB, mezzo core, bassa priorità di I/O, limitata a `timeout`): un repository di grandi dimensioni non pesa sull’agente. Borg conserva la sua directory di lavoro in `/var/lib/hypha/borg`.
- restic ritenta per diversi minuti verso un server irraggiungibile: la raccolta si ferma a `timeout` e il controllo diventa critico.

| Metrica | Significato |
|---|---|
| `borg.last_archive.age` | secondi dall’inizio dell’ultimo archivio completo |
| `borg.archives`, `borg.checkpoints` | archivi completi, checkpoint (`.checkpoint`) |
| `borg.repository.last_modified.age` | secondi dall’ultima scrittura nel repository |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | con `stats: true`: dimensione memorizzata (deduplicata e compressa), deduplicata, totale |
| `restic.last_snapshot.age` | secondi dall’ultimo snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshot, età dell’ultimo per macchina |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | ultimo snapshot (restic 0.17 o successivo) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | con `stats: true` |

Tag `repository` (il `name` del repository). Controlli: `borg.can_connect` e `restic.can_connect` (repository leggibile, altrimenti critico: server irraggiungibile, passphrase rifiutata, file mal protetto), `borg.backup` (avvertimento: l’ultimo backup si è fermato a metà, un checkpoint più recente dell’ultimo archivio completo; critico: nessun archivio) e `restic.backup` (critico: nessuno snapshot).

## Modelli di monitor

- **DNS**: Pi-hole irraggiungibile, blocco di Pi-hole disattivato, liste di blocco di Pi-hole vecchie, avvertimenti di Pi-hole, AdGuard Home irraggiungibile, protezione di AdGuard Home disattivata, liste di filtri vecchie o vuote, Unbound irraggiungibile, risposte SERVFAIL di Unbound, query scartate da Unbound, risposte DNSSEC non valide.
- **Web**: API di amministrazione di Caddy irraggiungibile, upstream di Caddy giù, ricaricamento della configurazione di Caddy fallito, risposte 5xx di Caddy.
- **Storage**: cluster MinIO non in salute, drive o nodi MinIO offline, drive in healing, poco spazio libero su MinIO, errori 5xx dell’API S3.
- **Code di messaggi**: Mosquitto irraggiungibile, messaggi MQTT scartati, client MQTT mancanti.
- **Backup**: Proxmox Backup Server irraggiungibile, datastore non disponibile o quasi pieno, backup PBS fallito, job PBS fallito, snapshot che falliscono la verifica, repository Borg o restic illeggibile, ultimo backup Borg interrotto, repository restic senza snapshot, e **ultimo backup troppo vecchio** per PBS (per gruppo), Borg e restic (per repository), soglie in ore (per impostazione predefinita 48 h critico, 26 h avvertimento).

## Dashboard pronte all’uso

**Dashboard › Catalogo**: Pi-hole, AdGuard Home e Unbound (famiglia **DNS**), Caddy (**Web**), MinIO (**Storage**), Mosquitto (**Code di messaggi**), Proxmox Backup Server, Borg e restic (**Backup**).

## Non testato

- Cluster MinIO multinodo (testato su un nodo e un drive) e healing dei drive.
- Proxmox Backup Server: sync tra due server, nastri, datastore rimovibili e namespace (letti tramite l’API, senza un test reale).
- Pi-hole 6 su HTTPS e autenticazione a due fattori; AdGuard Home dietro un reverse proxy.
- Mosquitto su TLS (`mqtts://`); altri broker MQTT (EMQX, HiveMQ: i loro topic `$SYS` differiscono).
- Borg 2 (nuovo formato e nuovi comandi); repository restic su S3 o SFTP.
