---
id: network-storage-backups
path: /hr/docs/network-storage-backups/
title: "Samostalno hostirana mreža, pohrana i sigurnosne kopije: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Mreža, pohrana i sigurnosne kopije
section: Integracije
order: 29
updated: 2026-11-21
description: "Nadzirite samostalno hostirane mrežne i podatkovne servise pomoću HYPHA-e - Pi-hole i AdGuard Home (DNS filtriranje), Unbound, Caddy, MinIO, MQTT broker Mosquitto, Proxmox Backup Server, Borg i restic (starost zadnje sigurnosne kopije)."
lead: DNS upiti i blokiranje, upstream poslužitelji, kapacitet objektne pohrane, MQTT klijenti i prije svega starost i stanje zadnje sigurnosne kopije svake grupe ili repozitorija, samo za čitanje.
---
## Ukratko

| Softver | Prikupljanje | Uključivanje | Imenski prostor | Testirano na |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST API (`/api`) | automatski ako postoji `/etc/pihole`, ili kad je postavljen `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (račun web sučelja) | čim se postave `username` i `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | automatski ako postoji `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin API (`:2019`) + OpenMetrics profil `caddy` | sonda automatski na `127.0.0.1:2019`; profil za deklariranje | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics profili `minio` i `minio_bucket` | za deklariranje | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS` teme preko MQTT 3.1.1 | automatski ako postoji `/etc/mosquitto`, ili kad je postavljen `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token s ulogom Audit | čim se postavi token | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (i `borg info`) | čim se deklarira repozitorij | `borg.*` | Borg 1.4.4 (poslužitelj 1.4.0) |
| restic | `restic snapshots --json` (i `restic stats`) | čim se deklarira repozitorij | `restic.*` | restic 0.18.1, rest-server |

Svaki je softver radio u testnom okruženju S33D, u spremniku, sa stvarnim podacima: stvarni DNS upiti, stvarne sigurnosne kopije, zatim izazvani kvarovi (prekinuta sigurnosna kopija, oštećen chunk, zaustavljen upstream). Sonde prihvaćaju **instances** (`instances:`, jedan imenovani unos po dodatnom poslužitelju) i **fiksne oznake** (`tags:`) dodane svim njihovim metrikama i provjerama. U taj se softver nikad ništa ne upisuje.

## Pi-hole

Pi-hole 6 poslužuje REST API na svom web poslužitelju (prema zadanim postavkama portovi 80 i 443). Stvorite **lozinku aplikacije** (Settings › Web interface / API › Configure app password): preskače dvofaktorsku autentifikaciju i može se ukloniti bez diranja lozinke sučelja.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent pri prvom prikupljanju otvara sesiju, drži je dok je Pi-hole prihvaća i zatvara je kad stane: Pi-hole ograničava broj otvorenih sesija. Pi-hole bez lozinke čita se bez `password`.

| Metrika | Značenje |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | u zadnja 24 sata (klizni prozor FTL-a) |
| `pihole.queries.percent_blocked` | udio blokiranih upita (%) |
| `pihole.queries.frequency` | upiti u sekundi (nedavni prosjek FTL-a) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | upiti po obradi (gravity, cache, proslijeđeno…) i po odgovoru |
| `pihole.clients.active`, `pihole.clients.total` | klijenti |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domene na popisima, sekunde od zadnjeg ažuriranja popisa |
| `pihole.blocking.enabled` | 1 kad je blokiranje uključeno |
| `pihole.messages`, `pihole.messages.by_type` | FTL upozorenja (Tools › Diagnosis) |
| `pihole.updates_available` | komponente (core, web, FTL) za koje Pi-hole javlja noviju verziju |

Provjere: `pihole.can_connect` i `pihole.blocking` (upozorenje: blokiranje onemogućeno, s preostalim vremenom; kritično: blokiranje nije uspjelo).

## AdGuard Home

Agent čita `/control/status`, `/control/stats` i `/control/filtering/status` računom web sučelja, preko osnovne autentifikacije. Nikad ne poziva `/control/version.json` (koji upituje AdGuardove poslužitelje) niti ijednu rutu za pisanje.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrika | Značenje |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | u prozoru statistike AdGuard Home (prema zadanim postavkama 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | odgovori zamijenjeni sigurnim pregledavanjem, sigurnim pretraživanjem, roditeljskom kontrolom |
| `adguard.processing_time` | prosječno vrijeme obrade (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | odgovori i prosječno vrijeme (ms) svakog upstream poslužitelja |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | pravila i starost (s) svakog uključenog popisa |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | uključeni popisi, ukupno pravila, prazni ili nikad preuzeti popisi, najstarije ažuriranje |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Provjere: `adguard.can_connect` i `adguard.protection` (upozorenje: zaštita onemogućena; kritično: DNS poslužitelj zaustavljen).

## Unbound

Uključite kontrolni kanal (Debian paket to već čini, na Unix socketu) i po mogućnosti proširenu statistiku:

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

Agent svakih 30 sekundi pokreće `unbound-control stats_noreset`, bez ljuske: brojila se ne poništavaju. Brojila daju razliku po intervalu; ako `stats` (koji poništava) čita drugi alat, gubi se samo jedan interval.

- Brojila: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Mjerila: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Provjera `unbound.can_connect`: kritično kad `unbound-control` ne uspije (Unbound zaustavljen, kontrolni kanal isključen, ključevi nečitljivi).

## Caddy

Caddy poslužuje svoje Prometheus metrike na svom admin API-ju (`/metrics`, port 2019). Metrike HTTP poslužitelja trebaju globalnu opciju `metrics`:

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

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (po `server` i `handler`), `caddy.http.request.duration` (histogram: `.count` po `code` = odgovori po kodu, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 po `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` samo čita (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) i `/reverse_proxy/upstreams` (`caddy.upstream.requests`: zahtjevi u tijeku, `caddy.upstream.fails`: neuspjesi koje broje pasivne provjere zdravlja, `caddy.upstreams`, `caddy.upstreams.failing`). Provjera `caddy.can_connect`. Admin API nikad ne smije biti otvoren prema mreži.

## MinIO

MinIO poslužuje svoje metrike na `/minio/v2/metrics/cluster` (klaster) i `/minio/v2/metrics/bucket` (po bucketu). Stvorite MinIOv Prometheus token, a zatim vrijednost `bearer_token` spremite u datoteku koju može čitati samo agent:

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

Bez tokena MinIO odgovara 403, osim ako je `MINIO_PROMETHEUS_AUTH_TYPE=public`. U klasteru je dovoljan jedan agent (klaster endpoint objedinjuje sve čvorove; oznaka `server`).

- Zdravlje: `minio.cluster.health.status` (1 = zdrav), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapacitet: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bajtovi).
- Iskorištenost (nakon prvog prolaza MinIO skenera): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; po bucketu: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3 API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Čvorovi: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO više ne objavljuje slike ni binarne datoteke svoje besplatne edicije: testirana verzija izgrađena je iz njegovih službenih izvora.

## Mosquitto

Agent se spaja na broker preko MQTT 3.1.1, pretplaćuje se na `$SYS/broker/#` uz QoS 0, čita zadržane vrijednosti, a zatim prekida vezu: nikad ne objavljuje. Dajte mu račun koji čita samo `$SYS`:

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

- Mjerila: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Brojila (razlika po intervalu): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Provjera `mosquitto.can_connect`: račun odbijen (CONNACK 4 ili 5), pretplatu je odbio ACL ili nije primljena nijedna `$SYS` tema (`sys_interval 0`).

## Proxmox Backup Server

Stvorite korisnika i API token s ulogom **Audit**, na putu `/`, za korisnika I za token (prava tokena presjek su oba):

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

Pretplata se nikad ne čita. Pri svakom prikupljanju:

- Datastoreovi: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (procjena PBS-a), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Grupe sigurnosnih kopija (VM, spremnik, host; svi imenski prostori): `proxmox_backup.group.last_backup.age` (sekunde od zadnje sigurnosne kopije) i `proxmox_backup.group.snapshots`, oznake `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Provjere (svakih 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Zadaci neuspjeli od prethodnog prikupljanja: `proxmox_backup.tasks.failed` (`pbs_task`) i jedan događaj po zadatku.
- Poslužitelj: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Provjere: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritično: datastore u pogrešci), `proxmox_backup.job` (zadnje izvođenje svakog posla provjere, čišćenja, sinkronizacije i garbage collectiona; kritično pri neuspjehu), `proxmox_backup.backup` (zadnji zadatak sigurnosne kopije svake grupe u 7 dana, ponovno čitan svakih 5 min: kritično pri neuspjehu, nestaje čim sljedeći uspije).

## Borg i restic

Agent pokreće alat instaliran na računalu, bez ljuske i **bez zaključavanja**: `borg --bypass-lock`, `restic --no-lock`. Sigurnosnu kopiju, čišćenje ili provjeru u tijeku nadzor nikad ne ometa niti odgađa. Svaki se repozitorij ponovno čita svakih 15 minuta.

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

- Zaporka (passphrase) nikad ne ide u naredbeni redak ni u vidljivu varijablu okruženja: Borg je dobiva na standardnom ulazu (`BORG_PASSPHRASE_FD=0`), a restic svoju datoteku `--password-file` čita sam. Datoteka sa zaporkom, lozinkom ili adresom otvorena grupi ili svima, ili čiji vlasnik nije root, odbija se.
- `env:` prosljeđuje varijable bez tajni (na primjer `AWS_SHARED_CREDENTIALS_FILE` koja pokazuje na datoteku samo za root); lozinka unutar adrese repozitorija odbija se (koristite `repository_file`).
- Pod systemdom alat radi u vlastitoj ograničenoj jedinici (512 MiB, pola jezgre, nizak I/O prioritet, ograničeno na `timeout`): veliki repozitorij ne opterećuje agenta. Borg svoj radni direktorij drži u `/var/lib/hypha/borg`.
- restic nekoliko minuta ponavlja pokušaje prema nedostupnom poslužitelju: prikupljanje staje na `timeout` i provjera postaje kritična.

| Metrika | Značenje |
|---|---|
| `borg.last_archive.age` | sekunde od početka zadnje potpune arhive |
| `borg.archives`, `borg.checkpoints` | potpune arhive, kontrolne točke (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekunde od zadnjeg upisa u repozitorij |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | uz `stats: true`: pohranjena veličina (deduplicirana i komprimirana), deduplicirana, ukupna |
| `restic.last_snapshot.age` | sekunde od zadnjeg snapshota |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshotovi, starost zadnjeg po računalu |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | zadnji snapshot (restic 0.17 ili noviji) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | uz `stats: true` |

Oznaka `repository` (`name` repozitorija). Provjere: `borg.can_connect` i `restic.can_connect` (repozitorij čitljiv, inače kritično: poslužitelj nedostupan, zaporka odbijena, loše zaštićena datoteka), `borg.backup` (upozorenje: zadnja sigurnosna kopija stala je na pola puta, kontrolna točka novija od zadnje potpune arhive; kritično: nema arhive) i `restic.backup` (kritično: nema snapshota).

## Predlošci monitora

- **DNS**: Pi-hole nedostupan, blokiranje Pi-holea onemogućeno, stari Pi-hole popisi blokiranja, Pi-hole upozorenja, AdGuard Home nedostupan, zaštita AdGuard Home onemogućena, stari ili prazni popisi filtara, Unbound nedostupan, Unbound SERVFAIL odgovori, upiti koje je Unbound odbacio, nevažeći DNSSEC odgovori.
- **Web**: Caddy admin API nedostupan, Caddy upstream pao, ponovno učitavanje Caddy konfiguracije nije uspjelo, Caddy 5xx odgovori.
- **Pohrana**: nezdrav MinIO klaster, MinIO diskovi ili čvorovi offline, diskovi u popravku, malo slobodnog prostora MinIO, S3 API 5xx pogreške.
- **Redovi poruka**: Mosquitto nedostupan, odbačene MQTT poruke, nedostajući MQTT klijenti.
- **Sigurnosne kopije**: Proxmox Backup Server nedostupan, datastore nedostupan ili gotovo pun, neuspjela PBS sigurnosna kopija, neuspjeli PBS posao, snapshotovi koji ne prolaze provjeru, nečitljiv Borg ili restic repozitorij, prekinuta zadnja Borg sigurnosna kopija, restic repozitorij bez snapshotova i **zadnja sigurnosna kopija prestara** za PBS (po grupi), Borg i restic (po repozitoriju), pragovi u satima (prema zadanim postavkama 48 h kritično, 26 h upozorenje).

## Gotove nadzorne ploče

**Nadzorne ploče › Katalog**: Pi-hole, AdGuard Home i Unbound (obitelj **DNS**), Caddy (**Web**), MinIO (**Pohrana**), Mosquitto (**Redovi poruka**), Proxmox Backup Server, Borg i restic (**Sigurnosne kopije**).

## Nije testirano

- MinIO klaster s više čvorova (testirano na jednom čvoru i jednom disku) i popravak diskova.
- Proxmox Backup Server: sinkronizacija između dva poslužitelja, trake, uklonjivi datastoreovi i imenski prostori (čitani preko API-ja, bez stvarnog testa).
- Pi-hole 6 preko HTTPS-a i dvofaktorska autentifikacija; AdGuard Home iza obrnutog proxyja.
- Mosquitto preko TLS-a (`mqtts://`); drugi MQTT brokeri (EMQX, HiveMQ: njihove `$SYS` teme razlikuju se).
- Borg 2 (novi format i naredbe); restic repozitoriji na S3 ili SFTP.
