---
id: network-storage-backups
path: /nb/docs/network-storage-backups/
title: "Egendriftet nettverk, lagring og sikkerhetskopier: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Nettverk, lagring og sikkerhetskopier
section: Integrasjoner
order: 29
updated: 2026-11-21
description: Overvåk egendriftede nettverks- og datatjenester med HYPHA - Pi-hole og AdGuard Home (DNS-filtrering), Unbound, Caddy, MinIO, MQTT-megleren Mosquitto, Proxmox Backup Server, Borg og restic (alderen på siste sikkerhetskopi).
lead: DNS-spørringer og blokkering, upstream-servere, kapasitet i objektlagring, MQTT-klienter, og framfor alt alderen og tilstanden til siste sikkerhetskopi av hver gruppe eller hvert depot, skrivebeskyttet.
---
## Oversikt

| Programvare | Innsamling | Aktivering | Navnerom | Testet på |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST-API (`/api`) | automatisk hvis `/etc/pihole` finnes, eller `password` er satt | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API-et `/control` (konto i webgrensesnittet) | så snart `username` og `password` er satt | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | automatisk hvis `/etc/unbound/unbound.conf` finnes | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin-API (`:2019`) + OpenMetrics-profilen `caddy` | probe automatisk på `127.0.0.1:2019`; profil må deklareres | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics-profilene `minio` og `minio_bucket` | må deklareres | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS`-topics over MQTT 3.1.1 | automatisk hvis `/etc/mosquitto` finnes, eller `username` er satt | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token med rollen Audit | så snart tokenen er satt | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (og `borg info`) | så snart et depot er deklarert | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (og `restic stats`) | så snart et depot er deklarert | `restic.*` | restic 0.18.1, rest-server |

Hver programvare ble kjørt i et S33D-testmiljø, i en container, med ekte data: ekte DNS-spørringer, ekte sikkerhetskopier, deretter fremprovoserte feil (avbrutt sikkerhetskopi, ødelagt chunk, stoppet upstream). Probene godtar **instanser** (`instances:`, én navngitt oppføring per ekstra server) og **faste tagger** (`tags:`) som legges til alle metrikkene og kontrollene deres. Det skrives aldri noe til disse programmene.

## Pi-hole

Pi-hole 6 serverer et REST-API på webserveren sin (portene 80 og 443 som standard). Opprett et **appassord** (Settings › Web interface / API › Configure app password): det hopper over tofaktorautentisering og kan fjernes uten å røre passordet til grensesnittet.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agenten åpner en økt ved første innsamling, beholder den så lenge Pi-hole godtar den og lukker den når den stopper: Pi-hole begrenser antall åpne økter. En Pi-hole uten passord leses uten `password`.

| Metrikk | Betydning |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | de siste 24 timene (glidende vindu i FTL) |
| `pihole.queries.percent_blocked` | andel blokkerte spørringer (%) |
| `pihole.queries.frequency` | spørringer per sekund (nylig gjennomsnitt i FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | spørringer etter behandling (gravity, hurtigbuffer, videresendt…) og etter svar |
| `pihole.clients.active`, `pihole.clients.total` | klienter |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domener på listene, sekunder siden siste oppdatering av listene |
| `pihole.blocking.enabled` | 1 når blokkering er på |
| `pihole.messages`, `pihole.messages.by_type` | advarsler fra FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponenter (core, web, FTL) som Pi-hole melder en nyere versjon for |

Kontroller: `pihole.can_connect` og `pihole.blocking` (advarsel: blokkering deaktivert, med gjenstående tid; kritisk: blokkering feilet).

## AdGuard Home

Agenten leser `/control/status`, `/control/stats` og `/control/filtering/status` med kontoen til webgrensesnittet, over basic-autentisering. Den kaller aldri `/control/version.json` (som spør AdGuards servere) og heller ingen skriverute.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrikk | Betydning |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | over statistikkvinduet til AdGuard Home (24 t som standard) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | svar erstattet av sikker surfing, trygt søk, foreldrekontroll |
| `adguard.processing_time` | gjennomsnittlig behandlingstid (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | svar og gjennomsnittlig tid (ms) for hver upstream-server |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regler og alder (s) for hver aktiverte liste |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | aktiverte lister, regler totalt, tomme eller aldri nedlastede lister, eldste oppdatering |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontroller: `adguard.can_connect` og `adguard.protection` (advarsel: beskyttelse deaktivert; kritisk: DNS-serveren stoppet).

## Unbound

Slå på kontrollkanalen (Debian-pakken gjør det allerede, på en Unix-socket), og helst utvidet statistikk:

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

Agenten kjører `unbound-control stats_noreset` hvert 30. sekund, uten shell: tellerne nullstilles ikke. Tellerne gir en differanse per intervall; hvis et annet verktøy leser `stats` (som nullstiller), går ett intervall tapt.

- Tellere: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Kontrollen `unbound.can_connect`: kritisk når `unbound-control` feiler (Unbound stoppet, kontrollkanal deaktivert, nøkler som ikke kan leses).

## Caddy

Caddy serverer Prometheus-metrikkene sine på admin-API-et (`/metrics`, port 2019). Metrikkene for HTTP-serveren krever det globale alternativet `metrics`:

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

Profilen `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (etter `server` og `handler`), `caddy.http.request.duration` (histogram: `.count` etter `code` = svar per kode, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 per `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Proben `caddy` leser bare (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) og `/reverse_proxy/upstreams` (`caddy.upstream.requests`: forespørsler under behandling, `caddy.upstream.fails`: feil talt av passive helsekontroller, `caddy.upstreams`, `caddy.upstreams.failing`). Kontrollen `caddy.can_connect`. Admin-API-et må aldri være åpent mot nettverket.

## MinIO

MinIO serverer metrikkene sine på `/minio/v2/metrics/cluster` (klynge) og `/minio/v2/metrics/bucket` (per bucket). Opprett Prometheus-tokenen til MinIO, og legg deretter verdien `bearer_token` i en fil som bare agenten kan lese:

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

Uten token svarer MinIO 403, med mindre `MINIO_PROMETHEUS_AUTH_TYPE=public`. I en klynge er én agent nok (klyngeendepunktet samler alle nodene; taggen `server`).

- Helse: `minio.cluster.health.status` (1 = frisk), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapasitet: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (byte).
- Bruk (etter MinIOs første gjennomgang med scanneren): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; per bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3-API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Noder: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO publiserer ikke lenger images eller binærfiler av den gratis utgaven sin: den testede versjonen ble bygget fra de offisielle kildene.

## Mosquitto

Agenten kobler til megleren over MQTT 3.1.1, abonnerer på `$SYS/broker/#` med QoS 0, leser de beholdte verdiene og kobler så fra: den publiserer aldri. Gi den en konto som bare leser `$SYS`:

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
- Tellere (differanse per intervall): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Kontrollen `mosquitto.can_connect`: konto avvist (CONNACK 4 eller 5), abonnement avvist av ACL-en, eller ingen `$SYS`-topic mottatt (`sys_interval 0`).

## Proxmox Backup Server

Opprett en bruker og en API-token med rollen **Audit**, på stien `/`, for brukeren OG for tokenen (rettighetene til en token er snittet av begge):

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

Abonnementet leses aldri. Ved hver innsamling:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (PBS-estimat), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Sikkerhetskopigrupper (VM, container, vert; alle navnerom): `proxmox_backup.group.last_backup.age` (sekunder siden siste sikkerhetskopi) og `proxmox_backup.group.snapshots`, taggene `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verifiseringer (hvert 15. min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Oppgaver som har feilet siden forrige innsamling: `proxmox_backup.tasks.failed` (`pbs_task`) og én hendelse per oppgave.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontroller: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritisk: datastore i feil), `proxmox_backup.job` (siste kjøring av hver verify-, prune-, sync- og garbage collection-jobb; kritisk ved feil), `proxmox_backup.backup` (siste sikkerhetskopioppgave for hver gruppe over 7 dager, lest på nytt hvert 5. min: kritisk ved feil, fjernet så snart den neste lykkes).

## Borg og restic

Agenten kjører verktøyet som er installert på maskinen, uten shell og **uten lås**: `borg --bypass-lock`, `restic --no-lock`. En sikkerhetskopiering, prune eller kontroll som pågår, hindres eller forsinkes aldri av overvåkingen. Hvert depot leses på nytt hvert 15. minutt.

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

- Passfrasen havner aldri på kommandolinjen eller i en synlig miljøvariabel: Borg får den på standard inn (`BORG_PASSPHRASE_FD=0`), restic leser sin `--password-file` selv. En passfrase-, passord- eller adressefil som er åpen for gruppen eller alle, eller som ikke eies av root, avvises.
- `env:` sender variabler uten hemmeligheter (for eksempel `AWS_SHARED_CREDENTIALS_FILE` som peker på en fil bare root kan lese); et passord inne i en depotadresse avvises (bruk `repository_file`).
- Under systemd kjører verktøyet i sin egen begrensede enhet (512 MiB, en halv kjerne, lav I/O-prioritet, begrenset til `timeout`): et stort depot belaster ikke agenten. Borg beholder arbeidsmappen sin i `/var/lib/hypha/borg`.
- restic prøver på nytt i flere minutter mot en server som ikke kan nås: innsamlingen stopper ved `timeout` og kontrollen blir kritisk.

| Metrikk | Betydning |
|---|---|
| `borg.last_archive.age` | sekunder siden starten på det siste komplette arkivet |
| `borg.archives`, `borg.checkpoints` | komplette arkiver, sjekkpunkter (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekunder siden siste skriving til depotet |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | med `stats: true`: lagret størrelse (deduplisert og komprimert), deduplisert, totalt |
| `restic.last_snapshot.age` | sekunder siden siste snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshots, alderen på det siste per maskin |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | siste snapshot (restic 0.17 eller nyere) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | med `stats: true` |

Taggen `repository` (`name` til depotet). Kontroller: `borg.can_connect` og `restic.can_connect` (depotet kan leses, ellers kritisk: server som ikke kan nås, passfrase avvist, dårlig beskyttet fil), `borg.backup` (advarsel: siste sikkerhetskopi stoppet halvveis, et sjekkpunkt nyere enn siste komplette arkiv; kritisk: ingen arkiv) og `restic.backup` (kritisk: ingen snapshot).

## Overvåkingsmaler

- **DNS**: Pi-hole utilgjengelig, Pi-hole-blokkering deaktivert, gamle blokkeringslister i Pi-hole, advarsler fra Pi-hole, AdGuard Home utilgjengelig, AdGuard Home-beskyttelse deaktivert, gamle eller tomme filterlister, Unbound utilgjengelig, SERVFAIL-svar fra Unbound, spørringer forkastet av Unbound, ugyldige DNSSEC-svar.
- **Web**: Caddys admin-API utilgjengelig, Caddy-upstream nede, omlasting av Caddy-konfigurasjonen feilet, 5xx-svar fra Caddy.
- **Lagring**: MinIO-klynge i dårlig tilstand, MinIO-disker eller -noder frakoblet, disker under reparasjon, lite ledig plass i MinIO, 5xx-feil i S3-API-et.
- **Meldingskøer**: Mosquitto utilgjengelig, forkastede MQTT-meldinger, manglende MQTT-klienter.
- **Sikkerhetskopier**: Proxmox Backup Server utilgjengelig, datastore utilgjengelig eller nesten full, mislykket PBS-sikkerhetskopi, mislykket PBS-jobb, snapshots som feiler verifisering, Borg- eller restic-depot som ikke kan leses, avbrutt siste Borg-sikkerhetskopi, restic-depot uten snapshots, og **siste sikkerhetskopi for gammel** for PBS (per gruppe), Borg og restic (per depot), terskler i timer (48 t kritisk, 26 t advarsel som standard).

## Ferdige dashbord

**Dashbord › Katalog**: Pi-hole, AdGuard Home og Unbound (familien **DNS**), Caddy (**Web**), MinIO (**Lagring**), Mosquitto (**Meldingskøer**), Proxmox Backup Server, Borg og restic (**Sikkerhetskopier**).

## Ikke testet

- MinIO-klynge med flere noder (testet på én node og én disk) og reparasjon av disker.
- Proxmox Backup Server: synkronisering mellom to servere, tapes, flyttbare datastores og navnerom (lest gjennom API-et, uten ekte test).
- Pi-hole 6 over HTTPS og tofaktorautentisering; AdGuard Home bak en reverse proxy.
- Mosquitto over TLS (`mqtts://`); andre MQTT-meglere (EMQX, HiveMQ: `$SYS`-topicene deres er annerledes).
- Borg 2 (nytt format og nye kommandoer); restic-depoter på S3 eller SFTP.
