---
id: network-storage-backups
path: /hu/docs/network-storage-backups/
title: "Saját üzemeltetésű hálózat, tárolás és mentések: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Hálózat, tárolás és mentések
section: Integrációk
order: 29
updated: 2026-11-21
description: "Figyelj saját üzemeltetésű hálózati és adatszolgáltatásokat a HYPHA-val: Pi-hole és AdGuard Home (DNS-szűrés), Unbound, Caddy, MinIO, a Mosquitto MQTT-bróker, Proxmox Backup Server, Borg és restic (az utolsó mentés kora)."
lead: DNS-lekérdezések és blokkolás, upstream szerverek, objektumtár-kapacitás, MQTT-kliensek, és mindenekelőtt minden csoport vagy tárhely utolsó mentésének kora és állapota, csak olvasásra.
---
## Áttekintés

| Szoftver | Gyűjtés | Bekapcsolás | Névtér | Tesztelve ezen |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST API (`/api`) | auto, ha a `/etc/pihole` létezik, vagy a `password` meg van adva | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | `/control` API (a webes felület fiókja) | amint a `username` és a `password` meg van adva | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto, ha a `/etc/unbound/unbound.conf` létezik | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin API (`:2019`) + `caddy` OpenMetrics-profil | próba auto a `127.0.0.1:2019` címen; a profilt deklarálni kell | `caddy.*` | Caddy 2.11.9 |
| MinIO | `minio` és `minio_bucket` OpenMetrics-profilok | deklarálni kell | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS` témák MQTT 3.1.1-en | auto, ha a `/etc/mosquitto` létezik, vagy a `username` meg van adva | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), Audit szerepű token | amint a token meg van adva | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (és `borg info`) | amint egy tárhely deklarálva van | `borg.*` | Borg 1.4.4 (szerver 1.4.0) |
| restic | `restic snapshots --json` (és `restic stats`) | amint egy tárhely deklarálva van | `restic.*` | restic 0.18.1, rest-server |

Minden szoftvert egy S33D tesztkörnyezetben, konténerben futtattunk, valódi adatokkal: valódi DNS-lekérdezésekkel, valódi mentésekkel, majd előidézett hibákkal (megszakított mentés, sérült chunk, leállított upstream). A szondák fogadnak **példányokat** (`instances:`, extra szerverenként egy elnevezett bejegyzés) és **fix címkéket** (`tags:`), amelyek az összes metrikájukhoz és ellenőrzésükhöz hozzáadódnak. Ezekbe a szoftverekbe soha nem írunk.

## Pi-hole

A Pi-hole 6 REST API-t szolgáltat a webszerverén (alapértelmezés szerint a 80-as és a 443-as porton). Hozz létre egy **alkalmazásjelszót** (Settings › Web interface / API › Configure app password): kihagyja a kétfaktoros hitelesítést, és a felület jelszavának érintése nélkül eltávolítható.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Az ügynök az első gyűjtéskor nyit egy munkamenetet, addig tartja, amíg a Pi-hole elfogadja, és leálláskor lezárja: a Pi-hole korlátozza a nyitott munkamenetek számát. A jelszó nélküli Pi-hole-t `password` nélkül olvassa.

| Metrika | Jelentés |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | az utolsó 24 órában (FTL csúszóablak) |
| `pihole.queries.percent_blocked` | a blokkolt lekérdezések hányada (%) |
| `pihole.queries.frequency` | lekérdezés másodpercenként (friss FTL-átlag) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | lekérdezések kezelés (gravity, gyorsítótár, továbbított…) és válasz szerint |
| `pihole.clients.active`, `pihole.clients.total` | kliensek |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | listázott domainek, az utolsó listafrissítés óta eltelt másodpercek |
| `pihole.blocking.enabled` | 1, ha a blokkolás be van kapcsolva |
| `pihole.messages`, `pihole.messages.by_type` | FTL-figyelmeztetések (Tools › Diagnosis) |
| `pihole.updates_available` | azok az összetevők (core, web, FTL), amelyekhez a Pi-hole újabb verziót jelez |

Ellenőrzések: `pihole.can_connect` és `pihole.blocking` (figyelmeztetés: a blokkolás ki van kapcsolva, a hátralévő idővel; kritikus: a blokkolás meghiúsult).

## AdGuard Home

Az ügynök a `/control/status`, `/control/stats` és `/control/filtering/status` útvonalakat a webes felület fiókjával, alap hitelesítéssel olvassa. Soha nem hívja a `/control/version.json` útvonalat (amely az AdGuard szervereit kérdezi le), sem semmilyen író útvonalat.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrika | Jelentés |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | az AdGuard Home statisztikai ablakán (alapértelmezés szerint 24 óra) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | a biztonságos böngészés, a biztonságos keresés, a szülői felügyelet által lecserélt válaszok |
| `adguard.processing_time` | átlagos feldolgozási idő (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | az egyes upstream szerverek válaszai és átlagos ideje (ms) |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | az egyes engedélyezett listák szabályai és kora (s) |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | engedélyezett listák, összes szabály, üres vagy soha nem letöltött listák, a legrégebbi frissítés |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Ellenőrzések: `adguard.can_connect` és `adguard.protection` (figyelmeztetés: a védelem ki van kapcsolva; kritikus: a DNS-szerver leállt).

## Unbound

Kapcsold be a vezérlőcsatornát (a Debian-csomag már bekapcsolja, Unix-socketen), lehetőleg a kiterjesztett statisztikákkal együtt:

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

Az ügynök 30 másodpercenként futtatja az `unbound-control stats_noreset` parancsot, shell nélkül: a számlálók nem nullázódnak. A számlálók intervallumonkénti különbözetet adnak; ha egy másik eszköz a `stats` parancsot olvassa (amely nulláz), egyetlen intervallum elvész.

- Számlálók: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Mérők (gauge): `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

A `unbound.can_connect` ellenőrzés: kritikus, ha az `unbound-control` hibázik (az Unbound leállt, a vezérlőcsatorna ki van kapcsolva, olvashatatlan kulcsok).

## Caddy

A Caddy a Prometheus-metrikáit az admin API-ján szolgáltatja (`/metrics`, 2019-es port). A HTTP-szerver metrikáihoz a globális `metrics` beállítás kell:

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

A `caddy` profil: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (`server` és `handler` szerint), `caddy.http.request.duration` (hisztogram: `.count` a `code` szerint = válaszok kódonként, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0, `upstream` szerint), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

A `caddy` szonda csak olvassa (GET) a `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) és a `/reverse_proxy/upstreams` útvonalat (`caddy.upstream.requests`: folyamatban lévő kérések, `caddy.upstream.fails`: a passzív állapotellenőrzések által számolt hibák, `caddy.upstreams`, `caddy.upstreams.failing`). A `caddy.can_connect` ellenőrzés. Az admin API-t soha nem szabad a hálózat felé megnyitni.

## MinIO

A MinIO a metrikáit a `/minio/v2/metrics/cluster` (fürt) és a `/minio/v2/metrics/bucket` (bucketenként) útvonalon szolgáltatja. Hozd létre a MinIO Prometheus-tokenjét, majd tárold a `bearer_token` értékét egy olyan fájlban, amelyet csak az ügynök olvashat:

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

Token nélkül a MinIO 403-mal válaszol, kivéve ha `MINIO_PROMETHEUS_AUTH_TYPE=public`. Fürtben egy ügynök elég (a fürt végpontja minden csomópontot összesít; `server` címke).

- Állapot: `minio.cluster.health.status` (1 = egészséges), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapacitás: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bájt).
- Használat (a MinIO scannerének első menete után): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; bucketenként: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3 API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Csomópontok: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

A MinIO már nem tesz közzé image-eket vagy binárisokat az ingyenes kiadásához: a tesztelt verziót a hivatalos forrásaiból építettük.

## Mosquitto

Az ügynök MQTT 3.1.1-en csatlakozik a brókerhez, QoS 0-val feliratkozik a `$SYS/broker/#` témára, beolvassa a megőrzött (retained) értékeket, majd bontja a kapcsolatot: soha nem publikál. Adj neki olyan fiókot, amely csak a `$SYS` témát olvassa:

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

- Mérők (gauge): `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Számlálók (intervallumonkénti különbözet): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

A `mosquitto.can_connect` ellenőrzés: a fiókot elutasították (CONNACK 4 vagy 5), a feliratkozást az ACL elutasította, vagy nem érkezett `$SYS` téma (`sys_interval 0`).

## Proxmox Backup Server

Hozz létre egy felhasználót és egy API-tokent az **Audit** szereppel, a `/` útvonalon, a felhasználóra ÉS a tokenre is (a token jogai a kettő metszete):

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

Az előfizetést soha nem olvassa. Minden gyűjtéskor:

- Adattárak (datastore): `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (PBS-becslés), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Mentéscsoportok (VM, konténer, gazdagép; minden névtér): `proxmox_backup.group.last_backup.age` (az utolsó mentés óta eltelt másodpercek) és `proxmox_backup.group.snapshots`, címkék: `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Ellenőrzések (verifikációk, 15 percenként): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Az előző gyűjtés óta hibázott feladatok: `proxmox_backup.tasks.failed` (`pbs_task`) és feladatonként egy esemény.
- Szerver: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Ellenőrzések: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritikus: az adattár hibás), `proxmox_backup.job` (minden verify, prune, sync és garbage collection feladat utolsó futása; hiba esetén kritikus), `proxmox_backup.backup` (minden csoport utolsó mentési feladata 7 napon belül, 5 percenként újraolvasva: hiba esetén kritikus, megszűnik, amint a következő sikerül).

## Borg és restic

Az ügynök a gépen telepített eszközt futtatja, shell nélkül és **zár nélkül**: `borg --bypass-lock`, `restic --no-lock`. A folyamatban lévő mentést, prune-t vagy ellenőrzést a megfigyelés soha nem akadályozza és nem késlelteti. Minden tárhelyet 15 percenként olvas újra.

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

- A jelszó soha nem kerül a parancssorba, sem látható környezeti változóba: a Borg a standard bemenetén kapja (`BORG_PASSPHRASE_FD=0`), a restic maga olvassa a `--password-file` fájlt. A csoport vagy mindenki számára nyitott, vagy nem a root tulajdonában lévő jelszó-, jelmondat- vagy címfájlt elutasítja.
- Az `env:` titkok nélküli változókat ad át (például az `AWS_SHARED_CREDENTIALS_FILE` egy csak a root számára olvasható fájlra mutatva); a tárhely címében lévő jelszót elutasítja (használd a `repository_file` beállítást).
- Systemd alatt az eszköz a saját korlátozott egységében fut (512 MiB, fél mag, alacsony I/O-prioritás, a `timeout` korlátozza): egy nagy tárhely nem terheli az ügynököt. A Borg a munkakönyvtárát a `/var/lib/hypha/borg` alatt tartja.
- A restic több percig újrapróbálkozik egy nem elérhető szerverrel szemben: a gyűjtés a `timeout` lejártakor leáll, és az ellenőrzés kritikussá válik.

| Metrika | Jelentés |
|---|---|
| `borg.last_archive.age` | az utolsó teljes archívum kezdete óta eltelt másodpercek |
| `borg.archives`, `borg.checkpoints` | teljes archívumok, ellenőrzőpontok (`.checkpoint`) |
| `borg.repository.last_modified.age` | a tárhelyre történt utolsó írás óta eltelt másodpercek |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | a `stats: true` beállítással: tárolt méret (deduplikált és tömörített), deduplikált, teljes |
| `restic.last_snapshot.age` | az utolsó pillanatkép óta eltelt másodpercek |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | pillanatképek, az utolsó kora gépenként |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | az utolsó pillanatkép (restic 0.17 vagy újabb) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | a `stats: true` beállítással |

A `repository` címke (a tárhely `name` értéke). Ellenőrzések: `borg.can_connect` és `restic.can_connect` (a tárhely olvasható, különben kritikus: a szerver nem elérhető, a jelmondatot elutasították, rosszul védett fájl), `borg.backup` (figyelmeztetés: az utolsó mentés félúton megszakadt, az utolsó teljes archívumnál újabb ellenőrzőpont; kritikus: nincs archívum) és `restic.backup` (kritikus: nincs pillanatkép).

## Monitorsablonok

- **DNS**: a Pi-hole nem elérhető, a Pi-hole blokkolása ki van kapcsolva, régi Pi-hole blokklisták, Pi-hole figyelmeztetések, az AdGuard Home nem elérhető, az AdGuard Home védelme ki van kapcsolva, régi vagy üres szűrőlisták, az Unbound nem elérhető, Unbound SERVFAIL-válaszok, az Unbound által eldobott lekérdezések, érvénytelen DNSSEC-válaszok.
- **Web**: a Caddy admin API nem elérhető, Caddy upstream leállt, a Caddy konfiguráció újratöltése meghiúsult, Caddy 5xx válaszok.
- **Tárolás**: nem egészséges MinIO-fürt, MinIO meghajtók vagy csomópontok offline, gyógyuló meghajtók, kevés MinIO szabad hely, S3 API 5xx hibák.
- **Üzenetsorok**: a Mosquitto nem elérhető, eldobott MQTT-üzenetek, hiányzó MQTT-kliensek.
- **Mentések**: a Proxmox Backup Server nem elérhető, az adattár nem elérhető vagy majdnem megtelt, sikertelen PBS-mentés, sikertelen PBS-feladat, az ellenőrzésen elbukó pillanatképek, olvashatatlan Borg- vagy restic-tárhely, megszakadt utolsó Borg-mentés, pillanatkép nélküli restic-tárhely, és **az utolsó mentés túl régi** a PBS-nél (csoportonként), a Borgnál és a resticnél (tárhelyenként), a küszöbök órában (alapértelmezés szerint 48 óra kritikus, 26 óra figyelmeztetés).

## Kész irányítópultok

**Irányítópultok › Katalógus**: Pi-hole, AdGuard Home és Unbound (**DNS** család), Caddy (**Web**), MinIO (**Tárolás**), Mosquitto (**Üzenetsorok**), Proxmox Backup Server, Borg és restic (**Mentések**).

## Nem tesztelt

- Több csomópontos MinIO-fürt (egy csomóponton és egy meghajtón tesztelve) és meghajtógyógyítás.
- Proxmox Backup Server: két szerver közötti szinkronizálás, szalagok, cserélhető adattárak és névterek (az API-n át olvasva, valódi teszt nélkül).
- Pi-hole 6 HTTPS-en és kétfaktoros hitelesítés; reverse proxy mögötti AdGuard Home.
- Mosquitto TLS-en (`mqtts://`); más MQTT-brókerek (EMQX, HiveMQ: a `$SYS` témáik eltérnek).
- Borg 2 (új formátum és parancsok); S3-on vagy SFTP-n lévő restic-tárhelyek.
