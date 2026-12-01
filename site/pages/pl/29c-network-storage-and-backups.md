---
id: network-storage-backups
path: /pl/docs/network-storage-backups/
title: "Sieć, magazyny i kopie zapasowe na własnym hostingu: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Sieć, magazyny i kopie zapasowe
section: Integracje
order: 29
updated: 2026-11-21
description: "Monitoruj z HYPHA usługi sieciowe i danych na własnym hostingu - Pi-hole i AdGuard Home (filtrowanie DNS), Unbound, Caddy, MinIO, broker MQTT Mosquitto, Proxmox Backup Server, Borg i restic (wiek ostatniej kopii zapasowej)."
lead: Zapytania DNS i blokowanie, serwery upstream, pojemność magazynu obiektowego, klienci MQTT, a przede wszystkim wiek i stan ostatniej kopii zapasowej każdej grupy lub repozytorium, tylko do odczytu.
---
## W skrócie

| Oprogramowanie | Zbieranie | Aktywacja | Przestrzeń nazw | Przetestowano na |
|---|---|---|---|---|
| Pi-hole | REST API Pi-hole 6 (`/api`) | auto, jeśli istnieje `/etc/pihole`, lub ustawione `password` | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (konto interfejsu WWW) | gdy tylko ustawiono `username` i `password` | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto, jeśli istnieje `/etc/unbound/unbound.conf` | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API administracyjne (`:2019`) + profil OpenMetrics `caddy` | sonda auto na `127.0.0.1:2019`; profil do zadeklarowania | `caddy.*` | Caddy 2.11.9 |
| MinIO | profile OpenMetrics `minio` i `minio_bucket` | do zadeklarowania | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | tematy `$SYS` przez MQTT 3.1.1 | auto, jeśli istnieje `/etc/mosquitto`, lub ustawione `username` | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token z rolą Audit | gdy tylko ustawiono token | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (i `borg info`) | gdy tylko zadeklarowano repozytorium | `borg.*` | Borg 1.4.4 (serwer 1.4.0) |
| restic | `restic snapshots --json` (i `restic stats`) | gdy tylko zadeklarowano repozytorium | `restic.*` | restic 0.18.1, rest-server |

Każde oprogramowanie uruchomiono w środowisku testowym S33D, w kontenerze, z prawdziwymi danymi: prawdziwe zapytania DNS, prawdziwe kopie zapasowe, a następnie wywołane awarie (przerwana kopia, uszkodzony chunk, zatrzymany upstream). Sondy akceptują **instancje** (`instances:`, jeden nazwany wpis na dodatkowy serwer) i **stałe tagi** (`tags:`) dodawane do wszystkich ich metryk i kontroli. Nigdy nic nie jest zapisywane w tym oprogramowaniu.

## Pi-hole

Pi-hole 6 serwuje REST API na swoim serwerze WWW (domyślnie porty 80 i 443). Utwórz **hasło aplikacji** (Settings › Web interface / API › Configure app password): omija uwierzytelnianie dwuskładnikowe i można je usunąć bez ruszania hasła interfejsu.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Agent otwiera sesję przy pierwszym zbieraniu, utrzymuje ją, dopóki Pi-hole ją akceptuje, i zamyka, gdy się zatrzymuje: Pi-hole ogranicza liczbę otwartych sesji. Pi-hole bez hasła jest czytany bez `password`.

| Metryka | Znaczenie |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | z ostatnich 24 godzin (okno przesuwne FTL) |
| `pihole.queries.percent_blocked` | udział zapytań zablokowanych (%) |
| `pihole.queries.frequency` | zapytania na sekundę (niedawna średnia FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | zapytania według obsługi (gravity, cache, przekazane…) i według odpowiedzi |
| `pihole.clients.active`, `pihole.clients.total` | klienci |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domeny na listach, sekundy od ostatniej aktualizacji list |
| `pihole.blocking.enabled` | 1, gdy blokowanie jest włączone |
| `pihole.messages`, `pihole.messages.by_type` | ostrzeżenia FTL (Tools › Diagnosis) |
| `pihole.updates_available` | komponenty (core, web, FTL), dla których Pi-hole zgłasza nowszą wersję |

Kontrole: `pihole.can_connect` i `pihole.blocking` (ostrzeżenie: blokowanie wyłączone, z pozostałym czasem; stan krytyczny: blokowanie w błędzie).

## AdGuard Home

Agent czyta `/control/status`, `/control/stats` i `/control/filtering/status` kontem interfejsu WWW, przez uwierzytelnianie podstawowe. Nigdy nie wywołuje `/control/version.json` (które odpytuje serwery AdGuard) ani żadnej trasy zapisu.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metryka | Znaczenie |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | w oknie statystyk AdGuard Home (domyślnie 24 h) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | odpowiedzi zastąpione przez bezpieczne przeglądanie, bezpieczne wyszukiwanie, kontrolę rodzicielską |
| `adguard.processing_time` | średni czas przetwarzania (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | odpowiedzi i średni czas (ms) każdego serwera upstream |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | reguły i wiek (s) każdej włączonej listy |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | listy włączone, reguły łącznie, listy puste lub nigdy niepobrane, najstarsza aktualizacja |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontrole: `adguard.can_connect` i `adguard.protection` (ostrzeżenie: ochrona wyłączona; stan krytyczny: serwer DNS zatrzymany).

## Unbound

Włącz kanał sterowania (pakiet Debiana już to robi, na gnieździe Unix), a najlepiej także statystyki rozszerzone:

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

Agent uruchamia `unbound-control stats_noreset` co 30 sekund, bez powłoki: liczniki nie są zerowane. Liczniki dają różnicę w danym odstępie; jeśli inne narzędzie czyta `stats` (które zeruje), tracony jest jeden odstęp.

- Liczniki: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Wskaźniki: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Kontrola `unbound.can_connect`: krytyczna, gdy `unbound-control` zawodzi (Unbound zatrzymany, kanał sterowania wyłączony, klucze nieczytelne).

## Caddy

Caddy serwuje swoje metryki Prometheus w swoim API administracyjnym (`/metrics`, port 2019). Metryki serwera HTTP wymagają globalnej opcji `metrics`:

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

Profil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (według `server` i `handler`), `caddy.http.request.duration` (histogram: `.count` według `code` = odpowiedzi na kod, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 na `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

Sonda `caddy` tylko czyta (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) i `/reverse_proxy/upstreams` (`caddy.upstream.requests`: żądania w toku, `caddy.upstream.fails`: błędy liczone przez pasywne kontrole kondycji, `caddy.upstreams`, `caddy.upstreams.failing`). Kontrola `caddy.can_connect`. API administracyjne nie może być nigdy otwarte na sieć.

## MinIO

MinIO serwuje swoje metryki pod `/minio/v2/metrics/cluster` (klaster) i `/minio/v2/metrics/bucket` (na bucket). Utwórz token Prometheus MinIO, a następnie zapisz wartość `bearer_token` w pliku czytelnym tylko dla agenta:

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

Bez tokenu MinIO odpowiada 403, chyba że `MINIO_PROMETHEUS_AUTH_TYPE=public`. W klastrze wystarczy jeden agent (endpoint klastra agreguje wszystkie węzły; tag `server`).

- Kondycja: `minio.cluster.health.status` (1 = zdrowy), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Pojemność: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bajty).
- Zajętość (po pierwszym przebiegu skanera MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; na bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Węzły: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO nie publikuje już obrazów ani plików binarnych swojej wolnej edycji: testowaną wersję zbudowano z jego oficjalnych źródeł.

## Mosquitto

Agent łączy się z brokerem przez MQTT 3.1.1, subskrybuje `$SYS/broker/#` z QoS 0, czyta wartości retained, a następnie się rozłącza: nigdy nie publikuje. Daj mu konto, które czyta wyłącznie `$SYS`:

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

- Wskaźniki: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Liczniki (różnica w danym odstępie): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Kontrola `mosquitto.can_connect`: konto odrzucone (CONNACK 4 lub 5), subskrypcja odrzucona przez ACL albo nie odebrano żadnego tematu `$SYS` (`sys_interval 0`).

## Proxmox Backup Server

Utwórz użytkownika i token API z rolą **Audit**, na ścieżce `/`, dla użytkownika I dla tokenu (uprawnienia tokenu to część wspólna obu):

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

Subskrypcja nigdy nie jest czytana. Przy każdym zbieraniu:

- Datastore'y: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (szacunek PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Grupy kopii zapasowych (VM, kontener, host; wszystkie przestrzenie nazw): `proxmox_backup.group.last_backup.age` (sekundy od ostatniej kopii) i `proxmox_backup.group.snapshots`, tagi `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Weryfikacje (co 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Zadania nieudane od poprzedniego zbierania: `proxmox_backup.tasks.failed` (`pbs_task`) i jedno zdarzenie na zadanie.
- Serwer: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontrole: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (krytyczna: datastore w błędzie), `proxmox_backup.job` (ostatnie uruchomienie każdego zadania verify, prune, sync i garbage collection; krytyczna przy niepowodzeniu), `proxmox_backup.backup` (ostatnie zadanie kopii każdej grupy z 7 dni, odczytywane ponownie co 5 min: krytyczna przy niepowodzeniu, zdejmowana, gdy tylko następne się powiedzie).

## Borg i restic

Agent uruchamia narzędzie zainstalowane na maszynie, bez powłoki i **bez blokady**: `borg --bypass-lock`, `restic --no-lock`. Trwająca kopia zapasowa, prune lub check nigdy nie jest utrudniana ani opóźniana przez monitorowanie. Każde repozytorium jest odczytywane ponownie co 15 minut.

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

- Hasło nigdy nie trafia do wiersza poleceń ani do widocznej zmiennej środowiskowej: Borg dostaje je na standardowe wejście (`BORG_PASSPHRASE_FD=0`), restic sam czyta swój `--password-file`. Plik hasła, frazy lub adresu otwarty dla grupy lub wszystkich albo niebędący własnością roota jest odrzucany.
- `env:` przekazuje zmienne bez sekretów (na przykład `AWS_SHARED_CREDENTIALS_FILE` wskazujące plik tylko dla roota); hasło wewnątrz adresu repozytorium jest odrzucane (użyj `repository_file`).
- Pod systemd narzędzie działa we własnej, ograniczonej jednostce (512 MiB, pół rdzenia, niski priorytet I/O, ograniczone do `timeout`): duże repozytorium nie obciąża agenta. Borg trzyma swój katalog roboczy w `/var/lib/hypha/borg`.
- restic ponawia próby przez kilka minut wobec nieosiągalnego serwera: zbieranie zatrzymuje się po `timeout`, a kontrola przechodzi w stan krytyczny.

| Metryka | Znaczenie |
|---|---|
| `borg.last_archive.age` | sekundy od początku ostatniego kompletnego archiwum |
| `borg.archives`, `borg.checkpoints` | archiwa kompletne, checkpointy (`.checkpoint`) |
| `borg.repository.last_modified.age` | sekundy od ostatniego zapisu do repozytorium |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | z `stats: true`: rozmiar zapisany (zdeduplikowany i skompresowany), zdeduplikowany, łączny |
| `restic.last_snapshot.age` | sekundy od ostatniej migawki |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | migawki, wiek ostatniej na maszynę |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | ostatnia migawka (restic 0.17 lub nowszy) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | z `stats: true` |

Tag `repository` (`name` repozytorium). Kontrole: `borg.can_connect` i `restic.can_connect` (repozytorium czytelne, w przeciwnym razie krytyczna: serwer nieosiągalny, fraza odrzucona, źle zabezpieczony plik), `borg.backup` (ostrzeżenie: ostatnia kopia zatrzymała się w połowie, checkpoint nowszy niż ostatnie kompletne archiwum; krytyczna: brak archiwum) oraz `restic.backup` (krytyczna: brak migawki).

## Szablony monitorów

- **DNS**: Pi-hole nieosiągalny, blokowanie Pi-hole wyłączone, stare listy blokad Pi-hole, ostrzeżenia Pi-hole, AdGuard Home nieosiągalny, ochrona AdGuard Home wyłączona, stare lub puste listy filtrów, Unbound nieosiągalny, odpowiedzi SERVFAIL Unbound, zapytania odrzucone przez Unbound, nieprawidłowe odpowiedzi DNSSEC.
- **WWW**: API administracyjne Caddy nieosiągalne, upstream Caddy niedostępny, przeładowanie konfiguracji Caddy nieudane, odpowiedzi 5xx Caddy.
- **Magazyn**: niezdrowy klaster MinIO, dyski lub węzły MinIO offline, dyski w trakcie naprawy (healing), mało wolnego miejsca MinIO, błędy 5xx API S3.
- **Kolejki wiadomości**: Mosquitto nieosiągalny, odrzucone wiadomości MQTT, brakujący klienci MQTT.
- **Kopie zapasowe**: Proxmox Backup Server nieosiągalny, datastore niedostępny lub prawie pełny, nieudana kopia PBS, nieudane zadanie PBS, migawki niezdające weryfikacji, nieczytelne repozytorium Borg lub restic, przerwana ostatnia kopia Borg, repozytorium restic bez migawek oraz **ostatnia kopia zbyt stara** dla PBS (na grupę), Borg i restic (na repozytorium), progi w godzinach (domyślnie 48 h stan krytyczny, 26 h ostrzeżenie).

## Gotowe pulpity

**Pulpity › Katalog**: Pi-hole, AdGuard Home i Unbound (rodzina **DNS**), Caddy (**WWW**), MinIO (**Magazyn**), Mosquitto (**Kolejki wiadomości**), Proxmox Backup Server, Borg i restic (**Kopie zapasowe**).

## Nieprzetestowane

- Wielowęzłowy klaster MinIO (testowano na jednym węźle i jednym dysku) oraz naprawa dysków (healing).
- Proxmox Backup Server: synchronizacja między dwoma serwerami, taśmy, datastore'y wymienne i przestrzenie nazw (czytane przez API, bez prawdziwego testu).
- Pi-hole 6 przez HTTPS i uwierzytelnianie dwuskładnikowe; AdGuard Home za reverse proxy.
- Mosquitto przez TLS (`mqtts://`); inne brokery MQTT (EMQX, HiveMQ: ich tematy `$SYS` się różnią).
- Borg 2 (nowy format i polecenia); repozytoria restic na S3 lub SFTP.
