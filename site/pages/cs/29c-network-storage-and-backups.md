---
id: network-storage-backups
path: /cs/docs/network-storage-backups/
title: "Síť, úložiště a zálohy s vlastním hostováním: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Síť, úložiště a zálohy
section: Integrace
order: 29
updated: 2026-11-21
description: "Sledujte síťové a datové služby s vlastním hostováním pomocí HYPHA - Pi-hole a AdGuard Home (filtrování DNS), Unbound, Caddy, MinIO, broker MQTT Mosquitto, Proxmox Backup Server, Borg a restic (stáří poslední zálohy)."
lead: Dotazy DNS a blokování, upstream servery, kapacita objektového úložiště, klienti MQTT a především stáří a stav poslední zálohy každé skupiny nebo repozitáře, pouze pro čtení.
---
## Přehled

| Software | Sběr | Aktivace | Jmenný prostor | Vyzkoušeno na |
|---|---|---|---|---|
| Pi-hole | REST API Pi-hole 6 (`/api`) | automaticky, pokud existuje `/etc/pihole`, nebo po nastavení `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (účet webového rozhraní) | jakmile jsou nastaveny `username` a `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | automaticky, pokud existuje `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin API (`:2019`) + profil OpenMetrics `caddy` | sonda automaticky na `127.0.0.1:2019`; profil deklarujte | `caddy.*` | Caddy 2.11.9 |
| MinIO | profily OpenMetrics `minio` a `minio_bucket` | deklarujte je | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | témata `$SYS` přes MQTT 3.1.1 | automaticky, pokud existuje `/etc/mosquitto`, nebo po nastavení `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token s rolí Audit | jakmile je token nastaven | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (a `borg info`) | jakmile je deklarován repozitář | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (a `restic stats`) | jakmile je deklarován repozitář | `restic.*` | restic 0.18.1, rest-server |

Každý software běžel v testovacím prostředí S33D, v kontejneru, se skutečnými daty: skutečné dotazy DNS, skutečné zálohy a poté vyvolané poruchy (přerušená záloha, poškozený chunk, zastavený upstream). Sondy přijímají **instance** (`instances:`, jeden pojmenovaný záznam na každý další server) a **pevné štítky** (`tags:`) přidávané ke všem jejich metrikám a kontrolám. Do těchto programů se nikdy nic nezapisuje.

## Pi-hole

Pi-hole 6 poskytuje REST API na svém webovém serveru (ve výchozím stavu porty 80 a 443). Vytvořte **heslo aplikace** (Settings › Web interface / API › Configure app password): obchází dvoufázové ověření a lze ho odebrat, aniž by se sáhlo na heslo rozhraní.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent otevře relaci při prvním sběru, drží ji, dokud ji Pi-hole přijímá, a při ukončení ji zavře: Pi-hole omezuje počet otevřených relací. Pi-hole bez hesla se čte bez `password`.

| Metrika | Význam |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | za posledních 24 hodin (klouzavé okno FTL) |
| `pihole.queries.percent_blocked` | podíl blokovaných dotazů (%) |
| `pihole.queries.frequency` | dotazy za sekundu (nedávný průměr FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | dotazy podle způsobu vyřízení (gravity, mezipaměť, přeposlané…) a podle odpovědi |
| `pihole.clients.active`, `pihole.clients.total` | klienti |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | uvedené domény, sekundy od poslední aktualizace seznamů |
| `pihole.blocking.enabled` | 1, když je blokování zapnuté |
| `pihole.messages`, `pihole.messages.by_type` | upozornění FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponenty (core, web, FTL), u nichž Pi-hole hlásí novější verzi |

Kontroly: `pihole.can_connect` a `pihole.blocking` (upozornění: blokování vypnuté, se zbývajícím časem; kritická: blokování selhalo).

## AdGuard Home

Agent čte `/control/status`, `/control/stats` a `/control/filtering/status` s účtem webového rozhraní, přes základní ověřování. Nikdy nevolá `/control/version.json` (který se dotazuje serverů AdGuardu) ani žádnou zapisovací cestu.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrika | Význam |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | za okno statistik AdGuard Home (ve výchozím stavu 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | odpovědi nahrazené bezpečným prohlížením, bezpečným vyhledáváním, rodičovskou kontrolou |
| `adguard.processing_time` | průměrná doba zpracování (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | odpovědi a průměrná doba (ms) každého upstream serveru |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | pravidla a stáří (s) každého zapnutého seznamu |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | zapnuté seznamy, celkový počet pravidel, prázdné nebo nikdy nestažené seznamy, nejstarší aktualizace |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontroly: `adguard.can_connect` a `adguard.protection` (upozornění: ochrana vypnutá; kritická: server DNS zastavený).

## Unbound

Zapněte kanál pro řízení (balíček Debianu to už dělá, na socketu Unix) a nejlépe rozšířené statistiky:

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

Agent spouští `unbound-control stats_noreset` každých 30 sekund, bez shellu: čítače se nenulují. Čítače dávají rozdíl za interval; pokud jiný nástroj čte `stats` (které nuluje), jeden interval se ztratí.

- Čítače: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Měřidla: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Kontrola `unbound.can_connect`: kritická, když `unbound-control` selže (Unbound zastavený, kanál pro řízení vypnutý, nečitelné klíče).

## Caddy

Caddy poskytuje své metriky Prometheus na svém admin API (`/metrics`, port 2019). Metriky serveru HTTP vyžadují globální volbu `metrics`:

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

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (podle `server` a `handler`), `caddy.http.request.duration` (histogram: `.count` podle `code` = odpovědi podle kódu, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 pro každý `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` pouze čte (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) a `/reverse_proxy/upstreams` (`caddy.upstream.requests`: probíhající požadavky, `caddy.upstream.fails`: selhání započítaná pasivními kontrolami zdraví, `caddy.upstreams`, `caddy.upstreams.failing`). Kontrola `caddy.can_connect`. Admin API nesmí být nikdy otevřené do sítě.

## MinIO

MinIO poskytuje své metriky na `/minio/v2/metrics/cluster` (cluster) a `/minio/v2/metrics/bucket` (podle bucketu). Vytvořte token Prometheus pro MinIO a poté uložte hodnotu `bearer_token` do souboru čitelného jen pro agenta:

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

Bez tokenu MinIO odpovídá 403, pokud není nastaveno `MINIO_PROMETHEUS_AUTH_TYPE=public`. V clusteru stačí jeden agent (koncový bod clusteru agreguje všechny uzly; štítek `server`).

- Zdraví: `minio.cluster.health.status` (1 = zdravý), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapacita: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bajty).
- Využití (po prvním průchodu skeneru MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; pro každý bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Uzly: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO už nepublikuje obrazy ani binární soubory své bezplatné edice: testovaná verze byla sestavena z jeho oficiálních zdrojových kódů.

## Mosquitto

Agent se připojí k brokeru přes MQTT 3.1.1, přihlásí se k odběru `$SYS/broker/#` s QoS 0, přečte uchované hodnoty a poté se odpojí: nikdy nic nepublikuje. Dejte mu účet, který čte pouze `$SYS`:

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

- Měřidla: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Čítače (rozdíl za interval): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Kontrola `mosquitto.can_connect`: účet odmítnut (CONNACK 4 nebo 5), odběr odmítnut seznamem ACL nebo nepřijato žádné téma `$SYS` (`sys_interval 0`).

## Proxmox Backup Server

Vytvořte uživatele a token API s rolí **Audit** na cestě `/`, pro uživatele I pro token (práva tokenu jsou průnikem obou):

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

Předplatné se nikdy nečte. Při každém sběru:

- Datastory: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (odhad PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Skupiny záloh (VM, kontejner, hostitel; všechny jmenné prostory): `proxmox_backup.group.last_backup.age` (sekundy od poslední zálohy) a `proxmox_backup.group.snapshots`, štítky `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Ověření (každých 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Úlohy, které selhaly od předchozího sběru: `proxmox_backup.tasks.failed` (`pbs_task`) a jedna událost na úlohu.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontroly: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritická: datastore v chybě), `proxmox_backup.job` (poslední běh každé úlohy ověření, prune, synchronizace a garbage collection; kritická při selhání), `proxmox_backup.backup` (poslední úloha zálohy každé skupiny za 7 dní, znovu čtená každých 5 min: kritická při selhání, zrušená, jakmile další uspěje).

## Borg a restic

Agent spouští nástroj nainstalovaný na stroji, bez shellu a **bez zámku**: `borg --bypass-lock`, `restic --no-lock`. Probíhající záloha, prune nebo kontrola není monitorováním nikdy brzděna ani zpožděna. Každý repozitář se čte znovu každých 15 minut.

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

- Heslo (passphrase) se nikdy nedostane na příkazový řádek ani do viditelné proměnné prostředí: Borg ho dostává na standardní vstup (`BORG_PASSPHRASE_FD=0`), restic si čte svůj `--password-file` sám. Soubor s heslem nebo adresou otevřený pro skupinu či pro všechny, nebo nevlastněný rootem, je odmítnut.
- `env:` předává proměnné bez tajných údajů (například `AWS_SHARED_CREDENTIALS_FILE` ukazující na soubor dostupný jen rootovi); heslo uvnitř adresy repozitáře je odmítnuto (použijte `repository_file`).
- Pod systemd běží nástroj ve své vlastní omezené jednotce (512 MiB, půl jádra, nízká priorita V/V, omezeno na `timeout`): velký repozitář agenta nezatěžuje. Borg drží svůj pracovní adresář v `/var/lib/hypha/borg`.
- restic se několik minut opakovaně pokouší o nedostupný server: sběr se zastaví po `timeout` a kontrola se změní na kritickou.

| Metrika | Význam |
|---|---|
| `borg.last_archive.age` | sekundy od začátku posledního úplného archivu |
| `borg.archives`, `borg.checkpoints` | úplné archivy, kontrolní body (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekundy od posledního zápisu do repozitáře |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | s `stats: true`: uložená velikost (deduplikovaná a komprimovaná), deduplikovaná, celková |
| `restic.last_snapshot.age` | sekundy od posledního snímku |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snímky, stáří posledního na stroj |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | poslední snímek (restic 0.17 nebo novější) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | s `stats: true` |

Štítek `repository` (`name` repozitáře). Kontroly: `borg.can_connect` a `restic.can_connect` (repozitář čitelný, jinak kritická: server nedostupný, heslo odmítnuto, špatně chráněný soubor), `borg.backup` (upozornění: poslední záloha se zastavila v půli, kontrolní bod novější než poslední úplný archiv; kritická: žádný archiv) a `restic.backup` (kritická: žádný snímek).

## Šablony monitorů

- **DNS**: nedostupný Pi-hole, vypnuté blokování Pi-hole, staré seznamy blokování Pi-hole, upozornění Pi-hole, nedostupný AdGuard Home, vypnutá ochrana AdGuard Home, staré nebo prázdné seznamy filtrů, nedostupný Unbound, odpovědi SERVFAIL Unboundu, dotazy zahozené Unboundem, neplatné odpovědi DNSSEC.
- **Web**: nedostupné admin API Caddy, upstream Caddy nedostupný, selhání opětovného načtení konfigurace Caddy, odpovědi 5xx Caddy.
- **Úložiště**: nezdravý cluster MinIO, disky nebo uzly MinIO offline, disky v opravě (healing), nízké volné místo MinIO, chyby 5xx API S3.
- **Fronty zpráv**: nedostupný Mosquitto, zahozené zprávy MQTT, chybějící klienti MQTT.
- **Zálohy**: nedostupný Proxmox Backup Server, nedostupný nebo téměř plný datastore, neúspěšná záloha PBS, neúspěšná úloha PBS, snímky neprocházející ověřením, nečitelný repozitář Borg nebo restic, přerušená poslední záloha Borg, repozitář restic bez snímků a **příliš stará poslední záloha** pro PBS (podle skupiny), Borg a restic (podle repozitáře), prahové hodnoty v hodinách (ve výchozím stavu 48 h kritická, 26 h upozornění).

## Hotové řídicí panely

**Řídicí panely › Katalog**: Pi-hole, AdGuard Home a Unbound (rodina **DNS**), Caddy (**Web**), MinIO (**Úložiště**), Mosquitto (**Fronty zpráv**), Proxmox Backup Server, Borg a restic (**Zálohy**).

## Netestováno

- Víceuzlový cluster MinIO (testováno na jednom uzlu a jednom disku) a oprava disků.
- Proxmox Backup Server: synchronizace mezi dvěma servery, pásky, odnímatelné datastory a jmenné prostory (čtené přes API, bez skutečného testu).
- Pi-hole 6 přes HTTPS a dvoufázové ověření; AdGuard Home za reverzní proxy.
- Mosquitto přes TLS (`mqtts://`); jiné brokery MQTT (EMQX, HiveMQ: jejich témata `$SYS` se liší).
- Borg 2 (nový formát a příkazy); repozitáře restic na S3 nebo SFTP.
