---
id: network-storage-backups
path: /sv/docs/network-storage-backups/
title: "Egendriftat nätverk, lagring och säkerhetskopior: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Nätverk, lagring och säkerhetskopior
section: Integrationer
order: 29
updated: 2026-11-21
description: Övervaka egendriftade nätverks- och datatjänster med HYPHA - Pi-hole och AdGuard Home (DNS-filtrering), Unbound, Caddy, MinIO, MQTT-mäklaren Mosquitto, Proxmox Backup Server, Borg och restic (den senaste säkerhetskopians ålder).
lead: "DNS-frågor och blockering, uppströmsservrar, objektlagringens kapacitet, MQTT-klienter och framför allt åldern på och tillståndet för den senaste säkerhetskopian i varje grupp eller förråd, skrivskyddat."
---
## Överblick

| Programvara | Insamling | Aktivering | Namnrymd | Testad på |
|---|---|---|---|---|
| Pi-hole | REST-API i Pi-hole 6 (`/api`) | auto om `/etc/pihole` finns, eller `password` angivet | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (webbgränssnittets konto) | så snart `username` och `password` är angivna | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto om `/etc/unbound/unbound.conf` finns | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin-API (`:2019`) + OpenMetrics-profilen `caddy` | sond auto på `127.0.0.1:2019`; profilen ska deklareras | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics-profilerna `minio` och `minio_bucket` | ska deklareras | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS`-ämnen över MQTT 3.1.1 | auto om `/etc/mosquitto` finns, eller `username` angivet | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token med rollen Audit | så snart token är angiven | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (och `borg info`) | så snart ett förråd är deklarerat | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (och `restic stats`) | så snart ett förråd är deklarerat | `restic.*` | restic 0.18.1, rest-server |

Varje programvara kördes i en testmiljö hos S33D, i en container, med riktiga data: riktiga DNS-frågor, riktiga säkerhetskopior och därefter framkallade fel (avbruten säkerhetskopia, skadad chunk, stoppad uppströmsserver). Sonderna accepterar **instances** (`instances:`, en namngiven post per extra server) och **fasta taggar** (`tags:`) som läggs till på alla deras mätvärden och kontroller. Ingenting skrivs någonsin till den här programvaran.

## Pi-hole

Pi-hole 6 erbjuder ett REST-API på sin webbserver (portarna 80 och 443 som standard). Skapa ett **applösenord** (Settings › Web interface / API › Configure app password): det kringgår tvåfaktorsautentisering och kan tas bort utan att röra gränssnittets lösenord.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agenten öppnar en session vid första insamlingen, behåller den så länge Pi-hole godtar den och stänger den när agenten stoppar: Pi-hole begränsar antalet öppna sessioner. En Pi-hole utan lösenord läses utan `password`.

| Mätvärde | Betydelse |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | under de senaste 24 timmarna (FTL:s glidande fönster) |
| `pihole.queries.percent_blocked` | andel blockerade frågor (%) |
| `pihole.queries.frequency` | frågor per sekund (senaste medelvärde från FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | frågor per hantering (gravity, cache, vidarebefordrad…) och per svar |
| `pihole.clients.active`, `pihole.clients.total` | klienter |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | listade domäner, sekunder sedan listorna senast uppdaterades |
| `pihole.blocking.enabled` | 1 när blockering är på |
| `pihole.messages`, `pihole.messages.by_type` | varningar från FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponenter (core, web, FTL) som Pi-hole rapporterar en nyare version för |

Kontroller: `pihole.can_connect` och `pihole.blocking` (varning: blockering avstängd, med återstående tid; kritisk: blockering misslyckades).

## AdGuard Home

Agenten läser `/control/status`, `/control/stats` och `/control/filtering/status` med webbgränssnittets konto, via grundläggande autentisering. Den anropar aldrig `/control/version.json` (som frågar AdGuards servrar) och inte heller någon skrivväg.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Mätvärde | Betydelse |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | under AdGuard Homes statistikfönster (24 timmar som standard) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | svar som ersatts av säker surfning, säker sökning, föräldrakontroll |
| `adguard.processing_time` | genomsnittlig handläggningstid (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | svar och genomsnittlig tid (ms) för varje uppströmsserver |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regler och ålder (s) för varje aktiverad lista |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | aktiverade listor, totalt antal regler, tomma eller aldrig hämtade listor, äldsta uppdatering |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontroller: `adguard.can_connect` och `adguard.protection` (varning: skydd avstängt; kritisk: DNS-servern stoppad).

## Unbound

Aktivera kontrollkanalen (Debian-paketet gör det redan, på en Unix-socket) och helst även de utökade statistikuppgifterna:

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

Agenten kör `unbound-control stats_noreset` var 30:e sekund, utan shell: räknare nollställs inte. Räknare ger en delta per intervall; om ett annat verktyg läser `stats` (vilket nollställer) går ett enda intervall förlorat.

- Räknare: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Kontrollen `unbound.can_connect`: kritisk när `unbound-control` misslyckas (Unbound stoppad, kontrollkanalen avstängd, oläsliga nycklar).

## Caddy

Caddy serverar sina Prometheus-mätvärden på sitt admin-API (`/metrics`, port 2019). Mätvärdena för HTTP-servern kräver den globala inställningen `metrics`:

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

Profilen `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (per `server` och `handler`), `caddy.http.request.duration` (histogram: `.count` per `code` = svar per kod, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 per `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonden `caddy` läser bara (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) och `/reverse_proxy/upstreams` (`caddy.upstream.requests`: pågående förfrågningar, `caddy.upstream.fails`: fel som räknats av passiva hälsokontroller, `caddy.upstreams`, `caddy.upstreams.failing`). Kontrollen `caddy.can_connect`. Admin-API:et får aldrig vara öppet mot nätverket.

## MinIO

MinIO serverar sina mätvärden på `/minio/v2/metrics/cluster` (kluster) och `/minio/v2/metrics/bucket` (per bucket). Skapa MinIO:s Prometheus-token och lägg sedan värdet för `bearer_token` i en fil som bara agenten kan läsa:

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

Utan token svarar MinIO med 403, om inte `MINIO_PROMETHEUS_AUTH_TYPE=public`. I ett kluster räcker en agent (klusterändpunkten aggregerar varje nod; taggen `server`).

- Hälsa: `minio.cluster.health.status` (1 = frisk), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapacitet: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (byte).
- Användning (efter MinIO:s första skannervarv): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; per bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3-API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Noder: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO publicerar inte längre avbildningar eller binärer av sin kostnadsfria utgåva: den testade versionen byggdes från de officiella källorna.

## Mosquitto

Agenten ansluter till mäklaren över MQTT 3.1.1, prenumererar på `$SYS/broker/#` med QoS 0, läser de sparade (retained) värdena och kopplar sedan från: den publicerar aldrig. Ge den ett konto som bara läser `$SYS`:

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

- Gauges: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Räknare (delta per intervall): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Kontrollen `mosquitto.can_connect`: kontot nekat (CONNACK 4 eller 5), prenumerationen nekad av ACL:en, eller inget `$SYS`-ämne mottaget (`sys_interval 0`).

## Proxmox Backup Server

Skapa en användare och en API-token med rollen **Audit**, på sökvägen `/`, för användaren OCH för token (en tokens rättigheter är snittet av båda):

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

Prenumerationen läses aldrig. Vid varje insamling:

- Datalager (datastores): `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (PBS:s uppskattning), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Säkerhetskopieringsgrupper (VM, container, värd; alla namnrymder): `proxmox_backup.group.last_backup.age` (sekunder sedan den senaste säkerhetskopian) och `proxmox_backup.group.snapshots`, taggarna `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verifieringar (var 15:e minut): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Uppgifter som misslyckats sedan förra insamlingen: `proxmox_backup.tasks.failed` (`pbs_task`) och en händelse per uppgift.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontroller: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritisk: datalager i fel), `proxmox_backup.job` (senaste körningen av varje verify-, prune-, sync- och garbage collection-jobb; kritisk vid misslyckande), `proxmox_backup.backup` (senaste säkerhetskopieringsuppgiften i varje grupp under 7 dagar, läses om var 5:e minut: kritisk vid misslyckande, hävs så snart nästa lyckas).

## Borg och restic

Agenten kör verktyget som är installerat på maskinen, utan shell och **utan lås**: `borg --bypass-lock`, `restic --no-lock`. En säkerhetskopia, prune eller check som pågår hindras eller fördröjs aldrig av övervakningen. Varje förråd läses om var 15:e minut.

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

- Lösenfrasen hamnar aldrig på kommandoraden eller i en synlig miljövariabel: Borg får den på sin standardinmatning (`BORG_PASSPHRASE_FD=0`), restic läser sin `--password-file` själv. En fil med lösenfras, lösenord eller adress som är öppen för gruppen eller för alla, eller som inte ägs av root, nekas.
- `env:` för vidare variabler utan hemligheter (till exempel `AWS_SHARED_CREDENTIALS_FILE` som pekar på en fil som bara root kan läsa); ett lösenord i en förrådsadress nekas (använd `repository_file`).
- Under systemd körs verktyget i en egen begränsad enhet (512 MiB, en halv kärna, låg I/O-prioritet, begränsad till `timeout`): ett stort förråd belastar inte agenten. Borg har sin arbetsmapp i `/var/lib/hypha/borg`.
- restic försöker igen i flera minuter mot en onåbar server: insamlingen stoppar vid `timeout` och kontrollen blir kritisk.

| Mätvärde | Betydelse |
|---|---|
| `borg.last_archive.age` | sekunder sedan starten av det senaste kompletta arkivet |
| `borg.archives`, `borg.checkpoints` | kompletta arkiv, kontrollpunkter (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekunder sedan den senaste skrivningen till förrådet |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | med `stats: true`: lagrad storlek (deduplicerad och komprimerad), deduplicerad, total |
| `restic.last_snapshot.age` | sekunder sedan den senaste ögonblicksbilden |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | ögonblicksbilder, ålder på den senaste per maskin |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | senaste ögonblicksbilden (restic 0.17 eller senare) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | med `stats: true` |

Taggen `repository` (förrådets `name`). Kontroller: `borg.can_connect` och `restic.can_connect` (förrådet läsbart, annars kritisk: servern onåbar, lösenfrasen nekad, dåligt skyddad fil), `borg.backup` (varning: den senaste säkerhetskopian avbröts halvvägs, en kontrollpunkt nyare än det senaste kompletta arkivet; kritisk: inget arkiv) och `restic.backup` (kritisk: ingen ögonblicksbild).

## Övervakarmallar

- **DNS**: Pi-hole onåbar, Pi-holes blockering avstängd, gamla blockeringslistor i Pi-hole, varningar från Pi-hole, AdGuard Home onåbar, AdGuard Homes skydd avstängt, gamla eller tomma filterlistor, Unbound onåbar, SERVFAIL-svar från Unbound, frågor som Unbound kastat, ogiltiga DNSSEC-svar.
- **Webb**: Caddys admin-API onåbart, Caddy-uppströmsserver nere, omladdning av Caddy-konfigurationen misslyckades, 5xx-svar från Caddy.
- **Lagring**: ohälsosamt MinIO-kluster, MinIO-diskar eller -noder offline, diskar under återställning, lite ledigt utrymme i MinIO, 5xx-fel i S3-API:et.
- **Meddelandeköer**: Mosquitto onåbar, kastade MQTT-meddelanden, saknade MQTT-klienter.
- **Säkerhetskopior**: Proxmox Backup Server onåbar, datalager otillgängligt eller nästan fullt, misslyckad PBS-säkerhetskopia, misslyckat PBS-jobb, ögonblicksbilder som inte klarar verifieringen, oläsligt Borg- eller restic-förråd, avbruten senaste Borg-säkerhetskopia, restic-förråd utan ögonblicksbilder och **senaste säkerhetskopian för gammal** för PBS (per grupp), Borg och restic (per förråd), trösklar i timmar (48 h kritisk, 26 h varning som standard).

## Färdiga instrumentpaneler

**Instrumentpaneler › Katalog**: Pi-hole, AdGuard Home och Unbound (familjen **DNS**), Caddy (**Webb**), MinIO (**Lagring**), Mosquitto (**Meddelandeköer**), Proxmox Backup Server, Borg och restic (**Säkerhetskopior**).

## Inte testat

- MinIO-kluster med flera noder (testat på en nod och en disk) och återställning av diskar.
- Proxmox Backup Server: synkronisering mellan två servrar, band, flyttbara datalager och namnrymder (lästa via API:et, utan riktigt test).
- Pi-hole 6 över HTTPS och tvåfaktorsautentisering; AdGuard Home bakom en omvänd proxy.
- Mosquitto över TLS (`mqtts://`); andra MQTT-mäklare (EMQX, HiveMQ: deras `$SYS`-ämnen skiljer sig).
- Borg 2 (nytt format och nya kommandon); restic-förråd på S3 eller SFTP.
