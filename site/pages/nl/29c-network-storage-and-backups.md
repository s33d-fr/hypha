---
id: network-storage-backups
path: /nl/docs/network-storage-backups/
title: "Zelf gehost netwerk, opslag en back-ups: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Netwerk, opslag en back-ups
section: Integraties
order: 29
updated: 2026-11-21
description: Monitor zelf gehoste netwerk- en datadiensten met HYPHA - Pi-hole en AdGuard Home (DNS-filtering), Unbound, Caddy, MinIO, de MQTT-broker Mosquitto, Proxmox Backup Server, Borg en restic (leeftijd van de laatste back-up).
lead: "DNS-query’s en blokkering, upstreamservers, capaciteit van objectopslag, MQTT-clients en vooral de leeftijd en status van de laatste back-up van elke groep of elke repository, alleen-lezen."
---
## In één oogopslag

| Software | Verzameling | Activering | Naamruimte | Getest op |
|---|---|---|---|---|
| Pi-hole | REST-API van Pi-hole 6 (`/api`) | auto als `/etc/pihole` bestaat, of `password` ingesteld | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (account van de webinterface) | zodra `username` en `password` zijn ingesteld | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto als `/etc/unbound/unbound.conf` bestaat | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | admin-API (`:2019`) + OpenMetrics-profiel `caddy` | probe auto op `127.0.0.1:2019`; profiel te declareren | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics-profielen `minio` en `minio_bucket` | te declareren | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | `$SYS`-topics via MQTT 3.1.1 | auto als `/etc/mosquitto` bestaat, of `username` ingesteld | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token met de rol Audit | zodra het token is ingesteld | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (en `borg info`) | zodra een repository is gedeclareerd | `borg.*` | Borg 1.4.4 (server 1.4.0) |
| restic | `restic snapshots --json` (en `restic stats`) | zodra een repository is gedeclareerd | `restic.*` | restic 0.18.1, rest-server |

Elke software is gedraaid in een S33D-testomgeving, in een container, met echte gegevens: echte DNS-query’s, echte back-ups, daarna uitgelokte storingen (onderbroken back-up, beschadigde chunk, gestopte upstream). De probes accepteren **instances** (`instances:`, één benoemde vermelding per extra server) en **vaste tags** (`tags:`) die aan al hun metrieken en controles worden toegevoegd. Er wordt nooit iets naar deze software geschreven.

## Pi-hole

Pi-hole 6 biedt een REST-API op zijn webserver (standaard poort 80 en 443). Maak een **app-wachtwoord** (Settings › Web interface / API › Configure app password): het omzeilt tweefactorauthenticatie en kan worden verwijderd zonder het wachtwoord van de interface aan te raken.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

De agent opent een sessie bij de eerste verzameling, houdt die aan zolang Pi-hole haar accepteert en sluit haar wanneer hij stopt: Pi-hole beperkt het aantal open sessies. Een Pi-hole zonder wachtwoord wordt gelezen zonder `password`.

| Metriek | Betekenis |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | over de laatste 24 uur (glijdend venster van FTL) |
| `pihole.queries.percent_blocked` | aandeel geblokkeerde query’s (%) |
| `pihole.queries.frequency` | query’s per seconde (recent gemiddelde van FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | query’s per afhandeling (gravity, cache, doorgestuurd…) en per antwoord |
| `pihole.clients.active`, `pihole.clients.total` | clients |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | opgenomen domeinen, seconden sinds de laatste update van de lijsten |
| `pihole.blocking.enabled` | 1 wanneer blokkering aan staat |
| `pihole.messages`, `pihole.messages.by_type` | waarschuwingen van FTL (Tools › Diagnosis) |
| `pihole.updates_available` | componenten (core, web, FTL) waarvoor Pi-hole een nieuwere versie meldt |

Controles: `pihole.can_connect` en `pihole.blocking` (waarschuwing: blokkering uitgeschakeld, met de resterende tijd; kritiek: blokkering mislukt).

## AdGuard Home

De agent leest `/control/status`, `/control/stats` en `/control/filtering/status` met het account van de webinterface, via basisauthenticatie. Hij roept nooit `/control/version.json` aan (die de servers van AdGuard bevraagt) en ook geen enkele schrijfroute.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metriek | Betekenis |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | over het statistiekenvenster van AdGuard Home (standaard 24 uur) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | antwoorden vervangen door veilig browsen, veilig zoeken, ouderlijk toezicht |
| `adguard.processing_time` | gemiddelde verwerkingstijd (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | antwoorden en gemiddelde tijd (ms) van elke upstreamserver |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regels en leeftijd (s) van elke ingeschakelde lijst |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | ingeschakelde lijsten, totaal aantal regels, lege of nooit gedownloade lijsten, oudste update |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Controles: `adguard.can_connect` en `adguard.protection` (waarschuwing: bescherming uitgeschakeld; kritiek: DNS-server gestopt).

## Unbound

Schakel het controlekanaal in (het Debian-pakket doet dat al, op een Unix-socket), en bij voorkeur ook de uitgebreide statistieken:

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

De agent voert elke 30 seconden `unbound-control stats_noreset` uit, zonder shell: tellers worden niet gereset. Tellers geven een delta per interval; als een ander hulpmiddel `stats` leest (wat wel reset), gaat één enkel interval verloren.

- Tellers: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauges: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Controle `unbound.can_connect`: kritiek wanneer `unbound-control` faalt (Unbound gestopt, controlekanaal uitgeschakeld, onleesbare sleutels).

## Caddy

Caddy biedt zijn Prometheus-metrieken aan op zijn admin-API (`/metrics`, poort 2019). Voor de metrieken van de HTTP-server is de globale optie `metrics` nodig:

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

Profiel `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (per `server` en `handler`), `caddy.http.request.duration` (histogram: `.count` per `code` = antwoorden per code, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 per `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

De probe `caddy` leest alleen (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) en `/reverse_proxy/upstreams` (`caddy.upstream.requests`: lopende verzoeken, `caddy.upstream.fails`: mislukkingen geteld door passieve gezondheidscontroles, `caddy.upstreams`, `caddy.upstreams.failing`). Controle `caddy.can_connect`. De admin-API mag nooit open staan voor het netwerk.

## MinIO

MinIO biedt zijn metrieken aan op `/minio/v2/metrics/cluster` (cluster) en `/minio/v2/metrics/bucket` (per bucket). Maak het Prometheus-token van MinIO aan en bewaar de waarde van `bearer_token` in een bestand dat alleen de agent kan lezen:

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

Zonder token antwoordt MinIO met 403, tenzij `MINIO_PROMETHEUS_AUTH_TYPE=public`. In een cluster volstaat één agent (het clustereindpunt aggregeert elk knooppunt; tag `server`).

- Gezondheid: `minio.cluster.health.status` (1 = gezond), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Capaciteit: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bytes).
- Gebruik (na de eerste scannerronde van MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; per bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3-API: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Knooppunten: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO publiceert geen images of binaries van zijn gratis editie meer: de geteste versie is gebouwd uit zijn officiële bronnen.

## Mosquitto

De agent verbindt met de broker via MQTT 3.1.1, abonneert zich op `$SYS/broker/#` met QoS 0, leest de bewaarde (retained) waarden en verbreekt dan de verbinding: hij publiceert nooit. Geef hem een account dat alleen `$SYS` leest:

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
- Tellers (delta per interval): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Controle `mosquitto.can_connect`: account geweigerd (CONNACK 4 of 5), abonnement geweigerd door de ACL, of geen `$SYS`-topic ontvangen (`sys_interval 0`).

## Proxmox Backup Server

Maak een gebruiker en een API-token met de rol **Audit**, op pad `/`, voor de gebruiker EN voor het token (de rechten van een token zijn de doorsnede van beide):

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

Het abonnement wordt nooit gelezen. Bij elke verzameling:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (schatting van PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Back-upgroepen (VM, container, host; alle namespaces): `proxmox_backup.group.last_backup.age` (seconden sinds de laatste back-up) en `proxmox_backup.group.snapshots`, tags `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verificaties (elke 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Taken mislukt sinds de vorige verzameling: `proxmox_backup.tasks.failed` (`pbs_task`) en één gebeurtenis per taak.
- Server: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Controles: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritiek: datastore in fout), `proxmox_backup.job` (laatste run van elke verify-, prune-, sync- en garbage-collection-job; kritiek bij falen), `proxmox_backup.backup` (laatste back-uptaak van elke groep over 7 dagen, elke 5 min opnieuw gelezen: kritiek bij falen, opgeheven zodra de volgende slaagt).

## Borg en restic

De agent voert het op de machine geïnstalleerde hulpmiddel uit, zonder shell en **zonder lock**: `borg --bypass-lock`, `restic --no-lock`. Een back-up, prune of check die bezig is, wordt door de monitoring nooit gehinderd of vertraagd. Elke repository wordt elke 15 minuten opnieuw gelezen.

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

- De passphrase komt nooit op de opdrachtregel en ook niet in een zichtbare omgevingsvariabele: Borg krijgt haar op zijn standaardinvoer (`BORG_PASSPHRASE_FD=0`), restic leest zijn `--password-file` zelf. Een bestand met passphrase, wachtwoord of adres dat open staat voor de groep of voor iedereen, of dat niet van root is, wordt geweigerd.
- `env:` geeft variabelen zonder geheimen door (bijvoorbeeld `AWS_SHARED_CREDENTIALS_FILE` die naar een bestand wijst dat alleen root kan lezen); een wachtwoord in een repositoryadres wordt geweigerd (gebruik `repository_file`).
- Onder systemd draait het hulpmiddel in een eigen begrensde unit (512 MiB, een halve core, lage I/O-prioriteit, beperkt tot `timeout`): een grote repository belast de agent niet. Borg houdt zijn werkmap in `/var/lib/hypha/borg`.
- restic probeert enkele minuten opnieuw tegen een onbereikbare server: de verzameling stopt bij `timeout` en de controle wordt kritiek.

| Metriek | Betekenis |
|---|---|
| `borg.last_archive.age` | seconden sinds het begin van het laatste complete archief |
| `borg.archives`, `borg.checkpoints` | complete archieven, checkpoints (`.checkpoint`) |
| `borg.repository.last_modified.age` | seconden sinds de laatste schrijfactie naar de repository |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | met `stats: true`: opgeslagen grootte (gededupliceerd en gecomprimeerd), gededupliceerd, totaal |
| `restic.last_snapshot.age` | seconden sinds de laatste snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshots, leeftijd van de laatste per machine |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | laatste snapshot (restic 0.17 of nieuwer) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | met `stats: true` |

Tag `repository` (de `name` van de repository). Controles: `borg.can_connect` en `restic.can_connect` (repository leesbaar, anders kritiek: server onbereikbaar, passphrase geweigerd, slecht beveiligd bestand), `borg.backup` (waarschuwing: de laatste back-up stopte halverwege, een checkpoint nieuwer dan het laatste complete archief; kritiek: geen archief) en `restic.backup` (kritiek: geen snapshot).

## Monitorsjablonen

- **DNS**: Pi-hole onbereikbaar, blokkering van Pi-hole uitgeschakeld, oude blokkeerlijsten van Pi-hole, waarschuwingen van Pi-hole, AdGuard Home onbereikbaar, bescherming van AdGuard Home uitgeschakeld, oude of lege filterlijsten, Unbound onbereikbaar, SERVFAIL-antwoorden van Unbound, door Unbound weggegooide query’s, ongeldige DNSSEC-antwoorden.
- **Web**: admin-API van Caddy onbereikbaar, Caddy-upstream uitgevallen, herladen van de Caddy-configuratie mislukt, 5xx-antwoorden van Caddy.
- **Opslag**: ongezond MinIO-cluster, MinIO-schijven of -knooppunten offline, schijven die herstellen, weinig vrije ruimte in MinIO, 5xx-fouten van de S3-API.
- **Berichtenwachtrijen**: Mosquitto onbereikbaar, weggegooide MQTT-berichten, ontbrekende MQTT-clients.
- **Back-ups**: Proxmox Backup Server onbereikbaar, datastore niet beschikbaar of bijna vol, mislukte PBS-back-up, mislukte PBS-job, snapshots die de verificatie niet doorstaan, onleesbare Borg- of restic-repository, onderbroken laatste Borg-back-up, restic-repository zonder snapshots en **laatste back-up te oud** voor PBS (per groep), Borg en restic (per repository), drempels in uren (standaard 48 u kritiek, 26 u waarschuwing).

## Kant-en-klare dashboards

**Dashboards › Catalogus**: Pi-hole, AdGuard Home en Unbound (familie **DNS**), Caddy (**Web**), MinIO (**Opslag**), Mosquitto (**Berichtenwachtrijen**), Proxmox Backup Server, Borg en restic (**Back-ups**).

## Niet getest

- MinIO-cluster met meerdere knooppunten (getest op één knooppunt en één schijf) en het herstel van schijven.
- Proxmox Backup Server: synchronisatie tussen twee servers, tapes, verwisselbare datastores en namespaces (gelezen via de API, zonder echte test).
- Pi-hole 6 via HTTPS en tweefactorauthenticatie; AdGuard Home achter een reverse proxy.
- Mosquitto via TLS (`mqtts://`); andere MQTT-brokers (EMQX, HiveMQ: hun `$SYS`-topics verschillen).
- Borg 2 (nieuw formaat en nieuwe opdrachten); restic-repositories op S3 of SFTP.
