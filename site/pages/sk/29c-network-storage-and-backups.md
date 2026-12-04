---
id: network-storage-backups
path: /sk/docs/network-storage-backups/
title: "Sieť, úložisko a zálohy s vlastným hostovaním: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Sieť, úložisko a zálohy
section: Integrácie
order: 29
updated: 2026-11-21
description: "Sledujte sieťové a dátové služby s vlastným hostovaním pomocou HYPHA - Pi-hole a AdGuard Home (filtrovanie DNS), Unbound, Caddy, MinIO, broker MQTT Mosquitto, Proxmox Backup Server, Borg a restic (vek poslednej zálohy)."
lead: Dopyty DNS a blokovanie, upstream servery, kapacita objektového úložiska, klienti MQTT a predovšetkým vek a stav poslednej zálohy každej skupiny alebo repozitára, iba na čítanie.
---
## Prehľad

| Softvér | Zber | Aktivácia | Menný priestor | Vyskúšané na |
|---|---|---|---|---|
| Pi-hole | REST API Pi-hole 6 (`/api`) | automaticky, ak existuje `/etc/pihole`, alebo po nastavení `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (účet webového rozhrania) | hneď ako sú nastavené `username` a `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | automaticky, ak existuje `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin API (`:2019`) + profil OpenMetrics `caddy` | sonda automaticky na `127.0.0.1:2019`; profil deklarujte | `caddy.*` | Caddy 2.11.9 |
| MinIO | profily OpenMetrics `minio` a `minio_bucket` | deklarujte ich | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | témy `$SYS` cez MQTT 3.1.1 | automaticky, ak existuje `/etc/mosquitto`, alebo po nastavení `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token s rolou Audit | hneď ako je token nastavený | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (a `borg info`) | hneď ako je deklarovaný repozitár | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (a `restic stats`) | hneď ako je deklarovaný repozitár | `restic.*` | restic 0.18.1, rest-server |

Každý softvér bežal v testovacom prostredí S33D, v kontajneri, so skutočnými dátami: skutočné dopyty DNS, skutočné zálohy a potom vyvolané poruchy (prerušená záloha, poškodený chunk, zastavený upstream). Sondy prijímajú **inštancie** (`instances:`, jeden pomenovaný záznam na každý ďalší server) a **pevné štítky** (`tags:`) pridávané ku všetkým ich metrikám a kontrolám. Do týchto programov sa nikdy nič nezapisuje.

## Pi-hole

Pi-hole 6 poskytuje REST API na svojom webovom serveri (predvolene porty 80 a 443). Vytvorte **heslo aplikácie** (Settings › Web interface / API › Configure app password): obchádza dvojfázové overenie a možno ho odobrať bez zásahu do hesla rozhrania.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent otvorí reláciu pri prvom zbere, drží ju, kým ju Pi-hole prijíma, a pri ukončení ju zatvorí: Pi-hole obmedzuje počet otvorených relácií. Pi-hole bez hesla sa číta bez `password`.

| Metrika | Význam |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | za posledných 24 hodín (kĺzavé okno FTL) |
| `pihole.queries.percent_blocked` | podiel blokovaných dopytov (%) |
| `pihole.queries.frequency` | dopyty za sekundu (nedávny priemer FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | dopyty podľa spôsobu vybavenia (gravity, vyrovnávacia pamäť, preposlané…) a podľa odpovede |
| `pihole.clients.active`, `pihole.clients.total` | klienti |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | uvedené domény, sekundy od poslednej aktualizácie zoznamov |
| `pihole.blocking.enabled` | 1, keď je blokovanie zapnuté |
| `pihole.messages`, `pihole.messages.by_type` | upozornenia FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponenty (core, web, FTL), pri ktorých Pi-hole hlási novšiu verziu |

Kontroly: `pihole.can_connect` a `pihole.blocking` (upozornenie: blokovanie vypnuté, so zostávajúcim časom; kritická: blokovanie zlyhalo).

## AdGuard Home

Agent číta `/control/status`, `/control/stats` a `/control/filtering/status` s účtom webového rozhrania, cez základné overovanie. Nikdy nevolá `/control/version.json` (ktorý sa dopytuje serverov AdGuardu) ani žiadnu zapisovaciu cestu.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrika | Význam |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | za okno štatistík AdGuard Home (predvolene 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | odpovede nahradené bezpečným prehliadaním, bezpečným vyhľadávaním, rodičovskou kontrolou |
| `adguard.processing_time` | priemerný čas spracovania (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | odpovede a priemerný čas (ms) každého upstream servera |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | pravidlá a vek (s) každého zapnutého zoznamu |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | zapnuté zoznamy, celkový počet pravidiel, prázdne alebo nikdy nestiahnuté zoznamy, najstaršia aktualizácia |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontroly: `adguard.can_connect` a `adguard.protection` (upozornenie: ochrana vypnutá; kritická: server DNS zastavený).

## Unbound

Zapnite kanál na riadenie (balík Debianu to už robí, na sockete Unix) a najlepšie rozšírené štatistiky:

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

Agent spúšťa `unbound-control stats_noreset` každých 30 sekúnd, bez shellu: počítadlá sa nenulujú. Počítadlá dávajú rozdiel za interval; ak iný nástroj číta `stats` (ktoré nuluje), jeden interval sa stratí.

- Počítadlá: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Meradlá: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Kontrola `unbound.can_connect`: kritická, keď `unbound-control` zlyhá (Unbound zastavený, kanál na riadenie vypnutý, nečitateľné kľúče).

## Caddy

Caddy poskytuje svoje metriky Prometheus na svojom admin API (`/metrics`, port 2019). Metriky servera HTTP vyžadujú globálnu voľbu `metrics`:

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

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (podľa `server` a `handler`), `caddy.http.request.duration` (histogram: `.count` podľa `code` = odpovede podľa kódu, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 pre každý `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` iba číta (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) a `/reverse_proxy/upstreams` (`caddy.upstream.requests`: prebiehajúce požiadavky, `caddy.upstream.fails`: zlyhania započítaná pasívnymi kontrolami zdravia, `caddy.upstreams`, `caddy.upstreams.failing`). Kontrola `caddy.can_connect`. Admin API nesmie byť nikdy otvorené do siete.

## MinIO

MinIO poskytuje svoje metriky na `/minio/v2/metrics/cluster` (cluster) a `/minio/v2/metrics/bucket` (podľa bucketu). Vytvorte token Prometheus pre MinIO a potom uložte hodnotu `bearer_token` do súboru čitateľného len pre agenta:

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

Bez tokenu MinIO odpovedá 403, ak nie je nastavené `MINIO_PROMETHEUS_AUTH_TYPE=public`. V clustri stačí jeden agent (koncový bod clustra agreguje všetky uzly; štítok `server`).

- Zdravie: `minio.cluster.health.status` (1 = zdravý), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapacita: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bajty).
- Využitie (po prvom prechode skenera MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; pre každý bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Uzly: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO už nepublikuje obrazy ani binárne súbory svojej bezplatnej edície: testovaná verzia bola zostavená z jeho oficiálnych zdrojových kódov.

## Mosquitto

Agent sa pripojí k brokeru cez MQTT 3.1.1, prihlási sa na odber `$SYS/broker/#` s QoS 0, prečíta uchované hodnoty a potom sa odpojí: nikdy nič nepublikuje. Dajte mu účet, ktorý číta iba `$SYS`:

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

- Meradlá: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Počítadlá (rozdiel za interval): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Kontrola `mosquitto.can_connect`: účet odmietnutý (CONNACK 4 alebo 5), odber odmietnutý zoznamom ACL alebo neprijatá žiadna téma `$SYS` (`sys_interval 0`).

## Proxmox Backup Server

Vytvorte používateľa a token API s rolou **Audit** na ceste `/`, pre používateľa AJ pre token (práva tokenu sú prienikom oboch):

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

Predplatné sa nikdy nečíta. Pri každom zbere:

- Datastory: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (odhad PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Skupiny záloh (VM, kontajner, hostiteľ; všetky menné priestory): `proxmox_backup.group.last_backup.age` (sekundy od poslednej zálohy) a `proxmox_backup.group.snapshots`, štítky `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Overenia (každých 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Úlohy, ktoré zlyhali od predchádzajúceho zberu: `proxmox_backup.tasks.failed` (`pbs_task`) a jedna udalosť na úlohu.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontroly: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritická: datastore v chybe), `proxmox_backup.job` (posledný beh každej úlohy overenia, prune, synchronizácie a garbage collection; kritická pri zlyhaní), `proxmox_backup.backup` (posledná úloha zálohy každej skupiny za 7 dní, znova čítaná každých 5 min: kritická pri zlyhaní, zrušená, hneď ako ďalšia uspeje).

## Borg a restic

Agent spúšťa nástroj nainštalovaný na stroji, bez shellu a **bez zámku**: `borg --bypass-lock`, `restic --no-lock`. Prebiehajúca záloha, prune alebo kontrola nie je monitorovaním nikdy brzdená ani oneskorená. Každý repozitár sa číta znova každých 15 minút.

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

- Heslo (passphrase) sa nikdy nedostane na príkazový riadok ani do viditeľnej premennej prostredia: Borg ho dostáva na štandardný vstup (`BORG_PASSPHRASE_FD=0`), restic si číta svoj `--password-file` sám. Súbor s heslom alebo adresou otvorený pre skupinu či pre všetkých, alebo nevlastnený rootom, je odmietnutý.
- `env:` odovzdáva premenné bez tajných údajov (napríklad `AWS_SHARED_CREDENTIALS_FILE` ukazujúce na súbor dostupný len rootovi); heslo vnútri adresy repozitára je odmietnuté (použite `repository_file`).
- Pod systemd beží nástroj vo svojej vlastnej obmedzenej jednotke (512 MiB, pol jadra, nízka priorita V/V, obmedzené na `timeout`): veľký repozitár agenta nezaťažuje. Borg drží svoj pracovný adresár v `/var/lib/hypha/borg`.
- restic sa niekoľko minút opakovane pokúša o nedostupný server: zber sa zastaví po `timeout` a kontrola sa zmení na kritickú.

| Metrika | Význam |
|---|---|
| `borg.last_archive.age` | sekundy od začiatku posledného úplného archívu |
| `borg.archives`, `borg.checkpoints` | úplné archívy, kontrolné body (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekundy od posledného zápisu do repozitára |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | s `stats: true`: uložená veľkosť (deduplikovaná a komprimovaná), deduplikovaná, celková |
| `restic.last_snapshot.age` | sekundy od posledného snímku |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snímky, vek posledného na stroj |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | posledný snímok (restic 0.17 alebo novší) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | s `stats: true` |

Štítok `repository` (`name` repozitára). Kontroly: `borg.can_connect` a `restic.can_connect` (repozitár čitateľný, inak kritická: server nedostupný, heslo odmietnuté, zle chránený súbor), `borg.backup` (upozornenie: posledná záloha sa zastavila v polovici, kontrolný bod novší ako posledný úplný archív; kritická: žiadny archív) a `restic.backup` (kritická: žiadny snímok).

## Šablóny monitorov

- **DNS**: nedostupný Pi-hole, vypnuté blokovanie Pi-hole, staré zoznamy blokovania Pi-hole, upozornenia Pi-hole, nedostupný AdGuard Home, vypnutá ochrana AdGuard Home, staré alebo prázdne zoznamy filtrov, nedostupný Unbound, odpovede SERVFAIL Unboundu, dopyty zahodené Unboundom, neplatné odpovede DNSSEC.
- **Web**: nedostupné admin API Caddy, upstream Caddy nedostupný, zlyhanie opätovného načítania konfigurácie Caddy, odpovede 5xx Caddy.
- **Úložisko**: nezdravý cluster MinIO, disky alebo uzly MinIO offline, disky v oprave (healing), nízke voľné miesto MinIO, chyby 5xx API S3.
- **Fronty správ**: nedostupný Mosquitto, zahodené správy MQTT, chýbajúci klienti MQTT.
- **Zálohy**: nedostupný Proxmox Backup Server, nedostupný alebo takmer plný datastore, neúspešná záloha PBS, neúspešná úloha PBS, snímky neprechádzajúce overením, nečitateľný repozitár Borg alebo restic, prerušená posledná záloha Borg, repozitár restic bez snímkov a **príliš stará posledná záloha** pre PBS (podľa skupiny), Borg a restic (podľa repozitára), prahové hodnoty v hodinách (predvolene 48 h kritická, 26 h upozornenie).

## Hotové prístrojové panely

**Prístrojové panely › Katalóg**: Pi-hole, AdGuard Home a Unbound (rodina **DNS**), Caddy (**Web**), MinIO (**Úložisko**), Mosquitto (**Fronty správ**), Proxmox Backup Server, Borg a restic (**Zálohy**).

## Netestované

- Viacuzlový cluster MinIO (testované na jednom uzle a jednom disku) a oprava diskov.
- Proxmox Backup Server: synchronizácia medzi dvoma servermi, pásky, vymeniteľné datastory a menné priestory (čítané cez API, bez skutočného testu).
- Pi-hole 6 cez HTTPS a dvojfázové overenie; AdGuard Home za reverznou proxy.
- Mosquitto cez TLS (`mqtts://`); iné brokery MQTT (EMQX, HiveMQ: ich témy `$SYS` sa líšia).
- Borg 2 (nový formát a príkazy); repozitáre restic na S3 alebo SFTP.
