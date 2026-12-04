---
id: network-storage-backups
path: /sl/docs/network-storage-backups/
title: "Samostojno gostovano omrežje, shramba in varnostne kopije: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Omrežje, shramba in varnostne kopije
section: Integracije
order: 29
updated: 2026-11-21
description: "Nadzorujte samostojno gostovane omrežne in podatkovne storitve s HYPHA - Pi-hole in AdGuard Home (filtriranje DNS), Unbound, Caddy, MinIO, posrednik MQTT Mosquitto, Proxmox Backup Server, Borg in restic (starost zadnje varnostne kopije)."
lead: Poizvedbe DNS in blokiranje, nadrejeni strežniki, zmogljivost objektne shrambe, odjemalci MQTT in predvsem starost in stanje zadnje varnostne kopije vsake skupine ali repozitorija, samo za branje.
---
## Na kratko

| Programska oprema | Zbiranje | Vklop | Imenski prostor | Preizkušeno na |
|---|---|---|---|---|
| Pi-hole | API REST Pi-hole 6 (`/api`) | samodejno, če obstaja `/etc/pihole`, ali ko je nastavljen `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (račun spletnega vmesnika) | takoj ko sta nastavljena `username` in `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | samodejno, če obstaja `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | skrbniški API (`:2019`) + profil OpenMetrics `caddy` | sonda samodejno na `127.0.0.1:2019`; profil za deklaracijo | `caddy.*` | Caddy 2.11.9 |
| MinIO | profila OpenMetrics `minio` in `minio_bucket` | za deklaracijo | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | teme `$SYS` prek MQTT 3.1.1 | samodejno, če obstaja `/etc/mosquitto`, ali ko je nastavljen `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), žeton z vlogo Audit | takoj ko je žeton nastavljen | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (in `borg info`) | takoj ko je deklariran repozitorij | `borg.*` | Borg 1.4.4 (strežnik 1.4.0) |
| restic | `restic snapshots --json` (in `restic stats`) | takoj ko je deklariran repozitorij | `restic.*` | restic 0.18.1, rest-server |

Vsak del programske opreme je tekel v preizkusnem okolju S33D, v vsebniku, s pravimi podatki: prave poizvedbe DNS, prave varnostne kopije, nato izzvane napake (prekinjena varnostna kopija, pokvarjen kos, ustavljen nadrejeni strežnik). Sonde sprejemajo **instances** (`instances:`, en poimenovan vnos na dodatni strežnik) in **fiksne oznake** (`tags:`), dodane vsem njihovim metrikam in preverjanjem. V to programsko opremo se nikoli nič ne zapiše.

## Pi-hole

Pi-hole 6 streže API REST na svojem spletnem strežniku (privzeto vrata 80 in 443). Ustvarite **geslo aplikacije** (Settings › Web interface / API › Configure app password): preskoči dvostopenjsko overjanje in ga je mogoče odstraniti, ne da bi se dotaknili gesla vmesnika.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent ob prvem zbiranju odpre sejo, jo obdrži, dokler jo Pi-hole sprejema, in jo zapre, ko se ustavi: Pi-hole omejuje število odprtih sej. Pi-hole brez gesla se bere brez `password`.

| Metrika | Pomen |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | v zadnjih 24 urah (drseče okno FTL) |
| `pihole.queries.percent_blocked` | delež blokiranih poizvedb (%) |
| `pihole.queries.frequency` | poizvedbe na sekundo (nedavno povprečje FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | poizvedbe po obdelavi (gravity, predpomnilnik, posredovano…) in po odgovoru |
| `pihole.clients.active`, `pihole.clients.total` | odjemalci |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domene na seznamih, sekunde od zadnje posodobitve seznamov |
| `pihole.blocking.enabled` | 1, ko je blokiranje vklopljeno |
| `pihole.messages`, `pihole.messages.by_type` | opozorila FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponente (core, web, FTL), za katere Pi-hole poroča o novejši različici |

Preverjanja: `pihole.can_connect` in `pihole.blocking` (opozorilo: blokiranje izklopljeno, s preostalim časom; kritično: blokiranje odpovedalo).

## AdGuard Home

Agent prebere `/control/status`, `/control/stats` in `/control/filtering/status` z računom spletnega vmesnika, prek osnovnega overjanja. Nikoli ne pokliče `/control/version.json` (ki povprašuje strežnike AdGuard) niti nobene poti za pisanje.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrika | Pomen |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | v oknu statistike AdGuard Home (privzeto 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | odgovori, ki jih je zamenjalo varno brskanje, varno iskanje, starševski nadzor |
| `adguard.processing_time` | povprečni čas obdelave (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | odgovori in povprečni čas (ms) vsakega nadrejenega strežnika |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | pravila in starost (s) vsakega vklopljenega seznama |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | vklopljeni seznami, skupno število pravil, prazni ali nikoli preneseni seznami, najstarejša posodobitev |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Preverjanja: `adguard.can_connect` in `adguard.protection` (opozorilo: zaščita izklopljena; kritično: strežnik DNS ustavljen).

## Unbound

Vklopite nadzorni kanal (paket Debian ga že, na vtiču Unix) in po možnosti razširjeno statistiko:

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

Agent vsakih 30 sekund zažene `unbound-control stats_noreset`, brez lupine: števci se ne ponastavijo. Števci dajejo razliko na interval; če `stats` (ki ponastavi) bere drugo orodje, se izgubi en sam interval.

- Števci: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Merilniki: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Preverjanje `unbound.can_connect`: kritično, ko `unbound-control` odpove (Unbound ustavljen, nadzorni kanal izklopljen, ključi neberljivi).

## Caddy

Caddy streže svoje metrike Prometheus na svojem skrbniškem API (`/metrics`, vrata 2019). Metrike strežnika HTTP potrebujejo globalno možnost `metrics`:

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

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (po `server` in `handler`), `caddy.http.request.duration` (histogram: `.count` po `code` = odgovori po kodi, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 na `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` samo bere (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) in `/reverse_proxy/upstreams` (`caddy.upstream.requests`: zahteve v teku, `caddy.upstream.fails`: napake, ki jih štejejo pasivna preverjanja zdravja, `caddy.upstreams`, `caddy.upstreams.failing`). Preverjanje `caddy.can_connect`. Skrbniški API ne sme biti nikoli odprt v omrežje.

## MinIO

MinIO streže svoje metrike na `/minio/v2/metrics/cluster` (gruča) in `/minio/v2/metrics/bucket` (po vedru). Ustvarite žeton Prometheus aplikacije MinIO, nato vrednost `bearer_token` shranite v datoteko, ki jo lahko bere samo agent:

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

Brez žetona MinIO odgovori 403, razen če je `MINIO_PROMETHEUS_AUTH_TYPE=public`. V gruči zadošča en agent (končna točka gruče združuje vsa vozlišča; oznaka `server`).

- Zdravje: `minio.cluster.health.status` (1 = zdrava), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Zmogljivost: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bajti).
- Uporaba (po prvem prehodu pregledovalnika MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; po vedru: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Vozlišča: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO ne objavlja več slik ali izvršljivih datotek svoje brezplačne izdaje: preizkušena različica je bila zgrajena iz njegovih uradnih izvornih kod.

## Mosquitto

Agent se poveže s posrednikom prek MQTT 3.1.1, se naroči na `$SYS/broker/#` pri QoS 0, prebere ohranjene vrednosti, nato prekine povezavo: nikoli ne objavlja. Dajte mu račun, ki bere samo `$SYS`:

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

- Merilniki: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Števci (razlika na interval): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Preverjanje `mosquitto.can_connect`: račun zavrnjen (CONNACK 4 ali 5), naročnino je zavrnil ACL ali ni prejeta nobena tema `$SYS` (`sys_interval 0`).

## Proxmox Backup Server

Ustvarite uporabnika in žeton API z vlogo **Audit**, na poti `/`, za uporabnika IN za žeton (pravice žetona so presek obeh):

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

Naročnina se nikoli ne bere. Ob vsakem zbiranju:

- Podatkovne shrambe (datastore): `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (ocena PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Skupine varnostnih kopij (VM, vsebnik, gostitelj; vsi imenski prostori): `proxmox_backup.group.last_backup.age` (sekunde od zadnje varnostne kopije) in `proxmox_backup.group.snapshots`, oznake `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Preverjanja (vsakih 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Opravila, spodletela od prejšnjega zbiranja: `proxmox_backup.tasks.failed` (`pbs_task`) in en dogodek na opravilo.
- Strežnik: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Preverjanja: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritično: podatkovna shramba v napaki), `proxmox_backup.job` (zadnji zagon vsakega opravila preverjanja, čiščenja, sinhronizacije in zbiranja smeti; kritično ob napaki), `proxmox_backup.backup` (zadnje opravilo varnostnega kopiranja vsake skupine v 7 dneh, ponovno prebrano vsakih 5 min: kritično ob napaki, preneha, takoj ko naslednje uspe).

## Borg in restic

Agent zažene orodje, nameščeno na računalniku, brez lupine in **brez zaklepa**: `borg --bypass-lock`, `restic --no-lock`. Varnostnega kopiranja, čiščenja ali preverjanja v teku nadzor nikoli ne ovira ali zakasni. Vsak repozitorij se ponovno prebere vsakih 15 minut.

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

- Geslo (passphrase) nikoli ne gre v ukazno vrstico niti v vidno spremenljivko okolja: Borg ga dobi na standardnem vhodu (`BORG_PASSPHRASE_FD=0`), restic pa svojo datoteko `--password-file` prebere sam. Datoteka z geslom ali naslovom, odprta skupini ali vsem ali ki ni v lasti uporabnika root, se zavrne.
- `env:` posreduje spremenljivke brez skrivnosti (na primer `AWS_SHARED_CREDENTIALS_FILE`, ki kaže na datoteko samo za root); geslo znotraj naslova repozitorija se zavrne (uporabite `repository_file`).
- Pod systemd orodje teče v svoji omejeni enoti (512 MiB, pol jedra, nizka prioriteta V/I, omejeno na `timeout`): velik repozitorij agenta ne obremenjuje. Borg svojo delovno mapo hrani v `/var/lib/hypha/borg`.
- restic več minut ponavlja poskuse proti nedosegljivemu strežniku: zbiranje se ustavi pri `timeout` in preverjanje postane kritično.

| Metrika | Pomen |
|---|---|
| `borg.last_archive.age` | sekunde od začetka zadnjega popolnega arhiva |
| `borg.archives`, `borg.checkpoints` | popolni arhivi, kontrolne točke (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekunde od zadnjega zapisa v repozitorij |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | s `stats: true`: shranjena velikost (deduplicirana in stisnjena), deduplicirana, skupna |
| `restic.last_snapshot.age` | sekunde od zadnjega posnetka |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | posnetki, starost zadnjega na računalnik |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | zadnji posnetek (restic 0.17 ali novejši) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | s `stats: true` |

Oznaka `repository` (`name` repozitorija). Preverjanja: `borg.can_connect` in `restic.can_connect` (repozitorij berljiv, sicer kritično: strežnik nedosegljiv, geslo zavrnjeno, slabo zaščitena datoteka), `borg.backup` (opozorilo: zadnja varnostna kopija se je ustavila na pol poti, kontrolna točka, novejša od zadnjega popolnega arhiva; kritično: ni arhiva) in `restic.backup` (kritično: ni posnetka).

## Predloge monitorjev

- **DNS**: Pi-hole nedosegljiv, blokiranje Pi-hole izklopljeno, stari blokirni seznami Pi-hole, opozorila Pi-hole, AdGuard Home nedosegljiv, zaščita AdGuard Home izklopljena, stari ali prazni seznami filtrov, Unbound nedosegljiv, odgovori SERVFAIL Unbound, poizvedbe, ki jih je Unbound zavrgel, neveljavni odgovori DNSSEC.
- **Splet**: skrbniški API Caddy nedosegljiv, nadrejeni strežnik Caddy izpadel, ponovno nalaganje nastavitve Caddy spodletelo, odgovori 5xx Caddy.
- **Shramba**: nezdrava gruča MinIO, diski ali vozlišča MinIO brez povezave, diski v popravljanju, malo prostega prostora MinIO, napake 5xx API S3.
- **Čakalne vrste sporočil**: Mosquitto nedosegljiv, zavržena sporočila MQTT, manjkajoči odjemalci MQTT.
- **Varnostne kopije**: Proxmox Backup Server nedosegljiv, podatkovna shramba nedosegljiva ali skoraj polna, spodletela varnostna kopija PBS, spodletelo opravilo PBS, posnetki, ki ne prestanejo preverjanja, neberljiv repozitorij Borg ali restic, prekinjena zadnja varnostna kopija Borg, repozitorij restic brez posnetkov in **zadnja varnostna kopija prestara** za PBS (po skupini), Borg in restic (po repozitoriju), pragovi v urah (privzeto 48 h kritično, 26 h opozorilo).

## Že pripravljene nadzorne plošče

**Nadzorne plošče › Katalog**: Pi-hole, AdGuard Home in Unbound (družina **DNS**), Caddy (**Splet**), MinIO (**Shramba**), Mosquitto (**Čakalne vrste sporočil**), Proxmox Backup Server, Borg in restic (**Varnostne kopije**).

## Ni preizkušeno

- Večvozliščna gruča MinIO (preizkušeno na enem vozlišču in enem disku) in popravljanje diskov.
- Proxmox Backup Server: sinhronizacija med dvema strežnikoma, trakovi, odstranljive podatkovne shrambe in imenski prostori (prebrani prek API, brez pravega preizkusa).
- Pi-hole 6 prek HTTPS in dvostopenjsko overjanje; AdGuard Home za povratnim posrednikom.
- Mosquitto prek TLS (`mqtts://`); drugi posredniki MQTT (EMQX, HiveMQ: njihove teme `$SYS` se razlikujejo).
- Borg 2 (nova oblika in ukazi); repozitoriji restic na S3 ali SFTP.
