---
id: network-storage-backups
path: /ro/docs/network-storage-backups/
title: "Rețea, stocare și copii de rezervă autogăzduite: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Rețea, stocare și copii de rezervă
section: Integrări
order: 29
updated: 2026-11-21
description: "Monitorizează servicii autogăzduite de rețea și de date cu HYPHA: Pi-hole și AdGuard Home (filtrare DNS), Unbound, Caddy, MinIO, brokerul MQTT Mosquitto, Proxmox Backup Server, Borg și restic (vechimea ultimei copii de rezervă)."
lead: Interogări DNS și blocare, servere upstream, capacitatea stocării de obiecte, clienți MQTT și, mai presus de toate, vechimea și starea ultimei copii de rezervă a fiecărui grup sau depozit, doar în citire.
---
## Pe scurt

| Software | Colectare | Activare | Spațiu de nume | Testat pe |
|---|---|---|---|---|
| Pi-hole | API REST Pi-hole 6 (`/api`) | auto dacă `/etc/pihole` există sau `password` este setat | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (contul interfeței web) | de îndată ce `username` și `password` sunt setate | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto dacă `/etc/unbound/unbound.conf` există | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API de administrare (`:2019`) + profilul OpenMetrics `caddy` | sondă auto pe `127.0.0.1:2019`; profilul se declară | `caddy.*` | Caddy 2.11.9 |
| MinIO | profilurile OpenMetrics `minio` și `minio_bucket` | se declară | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | topicuri `$SYS` prin MQTT 3.1.1 | auto dacă `/etc/mosquitto` există sau `username` este setat | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token cu rolul Audit | de îndată ce tokenul este setat | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (și `borg info`) | de îndată ce un depozit este declarat | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (și `restic stats`) | de îndată ce un depozit este declarat | `restic.*` | restic 0.18.1, rest-server |

Fiecare software a fost rulat într-un mediu de test S33D, într-un container, cu date reale: interogări DNS reale, copii de rezervă reale, apoi defecțiuni provocate (copie întreruptă, chunk corupt, upstream oprit). Sondele acceptă **instanțe** (`instances:`, câte o intrare cu nume pentru fiecare server suplimentar) și **etichete fixe** (`tags:`) adăugate tuturor metricilor și verificărilor lor. Nu se scrie niciodată nimic în aceste programe.

## Pi-hole

Pi-hole 6 expune un API REST pe serverul său web (porturile 80 și 443 implicit). Creează o **parolă de aplicație** (Settings › Web interface / API › Configure app password): ocolește autentificarea în doi pași și poate fi eliminată fără a atinge parola interfeței.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agentul deschide o sesiune la prima colectare, o păstrează cât timp Pi-hole o acceptă și o închide când se oprește: Pi-hole limitează numărul de sesiuni deschise. Un Pi-hole fără parolă este citit fără `password`.

| Metrică | Semnificație |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | pe ultimele 24 de ore (fereastră glisantă FTL) |
| `pihole.queries.percent_blocked` | ponderea interogărilor blocate (%) |
| `pihole.queries.frequency` | interogări pe secundă (medie FTL recentă) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | interogări după tratare (gravity, cache, redirecționate…) și după răspuns |
| `pihole.clients.active`, `pihole.clients.total` | clienți |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domenii listate, secunde de la ultima actualizare a listelor |
| `pihole.blocking.enabled` | 1 când blocarea este activă |
| `pihole.messages`, `pihole.messages.by_type` | avertismente FTL (Tools › Diagnosis) |
| `pihole.updates_available` | componentele (core, web, FTL) pentru care Pi-hole raportează o versiune mai nouă |

Verificări: `pihole.can_connect` și `pihole.blocking` (avertisment: blocare dezactivată, cu timpul rămas; critic: blocare eșuată).

## AdGuard Home

Agentul citește `/control/status`, `/control/stats` și `/control/filtering/status` cu contul interfeței web, prin autentificare de bază. Nu apelează niciodată `/control/version.json` (care interoghează serverele AdGuard) și nici vreo rută de scriere.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrică | Semnificație |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | pe fereastra de statistici AdGuard Home (24 h implicit) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | răspunsuri înlocuite de navigarea sigură, căutarea sigură, controlul parental |
| `adguard.processing_time` | timp mediu de procesare (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | răspunsurile și timpul mediu (ms) ale fiecărui server upstream |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regulile și vechimea (s) fiecărei liste activate |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | liste activate, total reguli, liste goale sau niciodată descărcate, cea mai veche actualizare |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Verificări: `adguard.can_connect` și `adguard.protection` (avertisment: protecție dezactivată; critic: server DNS oprit).

## Unbound

Activează canalul de control (pachetul Debian o face deja, pe un socket Unix) și, de preferință, statisticile extinse:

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

Agentul rulează `unbound-control stats_noreset` la fiecare 30 de secunde, fără shell: contoarele nu sunt resetate. Contoarele dau o diferență pe interval; dacă un alt instrument citește `stats` (care resetează), se pierde un singur interval.

- Contoare: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauge-uri: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Verificarea `unbound.can_connect`: critică când `unbound-control` eșuează (Unbound oprit, canal de control dezactivat, chei ilizibile).

## Caddy

Caddy își expune metricile Prometheus pe API-ul său de administrare (`/metrics`, portul 2019). Metricile serverului HTTP cer opțiunea globală `metrics`:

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

Profilul `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (după `server` și `handler`), `caddy.http.request.duration` (histogramă: `.count` după `code` = răspunsuri pe cod, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 pe `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` citește doar (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) și `/reverse_proxy/upstreams` (`caddy.upstream.requests`: cereri în curs, `caddy.upstream.fails`: eșecuri numărate de verificările pasive de sănătate, `caddy.upstreams`, `caddy.upstreams.failing`). Verificarea `caddy.can_connect`. API-ul de administrare nu trebuie niciodată deschis către rețea.

## MinIO

MinIO își expune metricile pe `/minio/v2/metrics/cluster` (cluster) și `/minio/v2/metrics/bucket` (pe bucket). Creează tokenul Prometheus al MinIO, apoi stochează valoarea `bearer_token` într-un fișier pe care îl poate citi doar agentul:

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

Fără token, MinIO răspunde 403, cu excepția cazului `MINIO_PROMETHEUS_AUTH_TYPE=public`. Într-un cluster, un singur agent este suficient (endpointul de cluster agregă fiecare nod; eticheta `server`).

- Sănătate: `minio.cluster.health.status` (1 = sănătos), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Capacitate: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (octeți).
- Utilizare (după prima trecere a scanner-ului MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; pe bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Noduri: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO nu mai publică imagini sau binare ale ediției sale gratuite: versiunea testată a fost construită din sursele sale oficiale.

## Mosquitto

Agentul se conectează la broker prin MQTT 3.1.1, se abonează la `$SYS/broker/#` cu QoS 0, citește valorile păstrate (retained), apoi se deconectează: nu publică niciodată. Dă-i un cont care citește doar `$SYS`:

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

- Gauge-uri: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Contoare (diferență pe interval): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Verificarea `mosquitto.can_connect`: cont refuzat (CONNACK 4 sau 5), abonare refuzată de ACL sau niciun topic `$SYS` primit (`sys_interval 0`).

## Proxmox Backup Server

Creează un utilizator și un token API cu rolul **Audit**, pe calea `/`, pentru utilizator ȘI pentru token (drepturile unui token sunt intersecția celor două):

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

Abonamentul nu este citit niciodată. La fiecare colectare:

- Datastore-uri: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (estimare PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Grupuri de copii de rezervă (VM, container, gazdă; toate spațiile de nume): `proxmox_backup.group.last_backup.age` (secunde de la ultima copie) și `proxmox_backup.group.snapshots`, etichete `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verificări (la fiecare 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Sarcini eșuate de la colectarea anterioară: `proxmox_backup.tasks.failed` (`pbs_task`) și un eveniment pe sarcină.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Verificări: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (critic: datastore în eroare), `proxmox_backup.job` (ultima rulare a fiecărei sarcini verify, prune, sync și garbage collection; critic la eșec), `proxmox_backup.backup` (ultima sarcină de copie a fiecărui grup pe 7 zile, recitită la fiecare 5 min: critic la eșec, dispare de îndată ce următoarea reușește).

## Borg și restic

Agentul rulează instrumentul instalat pe mașină, fără shell și **fără blocare**: `borg --bypass-lock`, `restic --no-lock`. O copie, o curățare (prune) sau o verificare în curs nu este niciodată stânjenită sau întârziată de monitorizare. Fiecare depozit este recitit la fiecare 15 minute.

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

- Fraza secretă nu ajunge niciodată pe linia de comandă și nici într-o variabilă de mediu vizibilă: Borg o primește pe intrarea standard (`BORG_PASSPHRASE_FD=0`), restic își citește singur `--password-file`. Un fișier de frază secretă, de parolă sau de adresă deschis grupului sau tuturor, ori care nu aparține lui root, este refuzat.
- `env:` transmite variabile fără secrete (de exemplu `AWS_SHARED_CREDENTIALS_FILE` care indică un fișier doar pentru root); o parolă în adresa unui depozit este refuzată (folosește `repository_file`).
- Sub systemd, instrumentul rulează în propria unitate delimitată (512 MiB, jumătate de nucleu, prioritate I/O joasă, limitat de `timeout`): un depozit mare nu apasă asupra agentului. Borg își păstrează directorul de lucru în `/var/lib/hypha/borg`.
- restic reîncearcă mai multe minute împotriva unui server inaccesibil: colectarea se oprește la `timeout`, iar verificarea devine critică.

| Metrică | Semnificație |
|---|---|
| `borg.last_archive.age` | secunde de la începutul ultimei arhive complete |
| `borg.archives`, `borg.checkpoints` | arhive complete, puncte de control (`.checkpoint`) |
| `borg.repository.last_modified.age` | secunde de la ultima scriere în depozit |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | cu `stats: true`: dimensiune stocată (deduplicată și comprimată), deduplicată, totală |
| `restic.last_snapshot.age` | secunde de la ultimul snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshot-uri, vechimea ultimului pe mașină |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | ultimul snapshot (restic 0.17 sau mai nou) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | cu `stats: true` |

Eticheta `repository` (`name`-ul depozitului). Verificări: `borg.can_connect` și `restic.can_connect` (depozit lizibil, altfel critic: server inaccesibil, frază secretă refuzată, fișier slab protejat), `borg.backup` (avertisment: ultima copie s-a oprit la jumătate, un punct de control mai nou decât ultima arhivă completă; critic: nicio arhivă) și `restic.backup` (critic: niciun snapshot).

## Șabloane de monitoare

- **DNS**: Pi-hole inaccesibil, blocare Pi-hole dezactivată, liste de blocare Pi-hole vechi, avertismente Pi-hole, AdGuard Home inaccesibil, protecție AdGuard Home dezactivată, liste de filtre vechi sau goale, Unbound inaccesibil, răspunsuri SERVFAIL Unbound, interogări abandonate de Unbound, răspunsuri DNSSEC invalide.
- **Web**: API de administrare Caddy inaccesibil, upstream Caddy căzut, reîncărcarea configurației Caddy a eșuat, răspunsuri 5xx Caddy.
- **Stocare**: cluster MinIO nesănătos, unități sau noduri MinIO offline, unități în vindecare, spațiu liber MinIO redus, erori 5xx ale API-ului S3.
- **Cozi de mesaje**: Mosquitto inaccesibil, mesaje MQTT abandonate, clienți MQTT lipsă.
- **Copii de rezervă**: Proxmox Backup Server inaccesibil, datastore indisponibil sau aproape plin, copie PBS eșuată, sarcină PBS eșuată, snapshot-uri care eșuează la verificare, depozit Borg sau restic ilizibil, ultima copie Borg întreruptă, depozit restic fără snapshot-uri și **ultima copie prea veche** pentru PBS (pe grup), Borg și restic (pe depozit), praguri în ore (48 h critic, 26 h avertisment implicit).

## Panouri de control gata făcute

**Panouri de control › Catalog**: Pi-hole, AdGuard Home și Unbound (familia **DNS**), Caddy (**Web**), MinIO (**Stocare**), Mosquitto (**Cozi de mesaje**), Proxmox Backup Server, Borg și restic (**Copii de rezervă**).

## Netestat

- Cluster MinIO cu mai multe noduri (testat pe un nod și o unitate) și vindecarea unităților.
- Proxmox Backup Server: sincronizare între două servere, benzi, datastore-uri amovibile și spații de nume (citite prin API, fără un test real).
- Pi-hole 6 peste HTTPS și autentificare în doi pași; AdGuard Home în spatele unui reverse proxy.
- Mosquitto peste TLS (`mqtts://`); alte brokere MQTT (EMQX, HiveMQ: topicurile lor `$SYS` diferă).
- Borg 2 (format și comenzi noi); depozite restic pe S3 sau SFTP.
