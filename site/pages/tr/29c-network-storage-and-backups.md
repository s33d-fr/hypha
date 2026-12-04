---
id: network-storage-backups
path: /tr/docs/network-storage-backups/
title: "Kendi sunucunuzda ağ, depolama ve yedeklemeler: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Ağ, depolama ve yedeklemeler
section: Entegrasyonlar
order: 29
updated: 2026-11-21
description: "Kendi sunucunuzda barındırılan ağ ve veri hizmetlerini HYPHA ile izleyin - Pi-hole ve AdGuard Home (DNS filtreleme), Unbound, Caddy, MinIO, Mosquitto MQTT aracısı, Proxmox Backup Server, Borg ve restic (son yedeğin yaşı)."
lead: "DNS sorguları ve engelleme, upstream sunucular, nesne depolama kapasitesi, MQTT istemcileri ve her şeyden önce her grubun veya deponun son yedeğinin yaşı ve durumu, salt okunur."
---
## Bir bakışta

| Yazılım | Toplama | Etkinleştirme | Ad alanı | Denendiği sürüm |
|---|---|---|---|---|
| Pi-hole | Pi-hole 6 REST API'si (`/api`) | `/etc/pihole` varsa veya `password` verilmişse otomatik | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | `/control` API'si (web arayüzü hesabı) | `username` ve `password` verilir verilmez | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | `/etc/unbound/unbound.conf` varsa otomatik | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | yönetici API'si (`:2019`) + OpenMetrics profili `caddy` | prob `127.0.0.1:2019` üzerinde otomatik; profilin bildirilmesi gerekir | `caddy.*` | Caddy 2.11.9 |
| MinIO | OpenMetrics profilleri `minio` ve `minio_bucket` | bildirilmesi gerekir | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | MQTT 3.1.1 üzerinden `$SYS` konuları | `/etc/mosquitto` varsa veya `username` verilmişse otomatik | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), Audit rolüne sahip belirteç | belirteç verilir verilmez | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (ve `borg info`) | bir depo bildirilir bildirilmez | `borg.*` | Borg 1.4.4 (sunucu 1.4.0) |
| restic | `restic snapshots --json` (ve `restic stats`) | bir depo bildirilir bildirilmez | `restic.*` | restic 0.18.1, rest-server |

Her yazılım, S33D test ortamında bir kapsayıcıda, gerçek verilerle çalıştırıldı: gerçek DNS sorguları, gerçek yedeklemeler, ardından oluşturulan arızalar (yarıda kesilen yedekleme, bozulmuş chunk, durdurulmuş upstream). Problar **örnekleri** (`instances:`, ek sunucu başına adlandırılmış bir giriş) ve tüm metriklerine ve kontrollerine eklenen **sabit etiketleri** (`tags:`) kabul eder. Bu yazılımlara hiçbir zaman bir şey yazılmaz.

## Pi-hole

Pi-hole 6, web sunucusunda bir REST API sunar (varsayılan olarak 80 ve 443 numaralı bağlantı noktaları). Bir **uygulama parolası** oluşturun (Settings › Web interface / API › Configure app password): iki adımlı doğrulamayı atlar ve arayüz parolasına dokunmadan kaldırılabilir.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

Ajan ilk toplamada bir oturum açar, Pi-hole kabul ettiği sürece onu korur ve durduğunda kapatır: Pi-hole açık oturum sayısını sınırlar. Parolasız bir Pi-hole `password` olmadan okunur.

| Metrik | Anlamı |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | son 24 saat (FTL kayan penceresi) |
| `pihole.queries.percent_blocked` | engellenen sorguların payı (%) |
| `pihole.queries.frequency` | saniye başına sorgu (FTL'nin yakın dönem ortalaması) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | işleme biçimine (gravity, önbellek, iletilen…) ve yanıta göre sorgular |
| `pihole.clients.active`, `pihole.clients.total` | istemciler |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | listelerdeki alan adları, listelerin son güncellemesinden bu yana geçen saniye |
| `pihole.blocking.enabled` | engelleme açıkken 1 |
| `pihole.messages`, `pihole.messages.by_type` | FTL uyarıları (Tools › Diagnosis) |
| `pihole.updates_available` | Pi-hole'un daha yeni sürüm bildirdiği bileşenler (core, web, FTL) |

Kontroller: `pihole.can_connect` ve `pihole.blocking` (uyarı: engelleme devre dışı, kalan süreyle birlikte; kritik: engelleme başarısız).

## AdGuard Home

Ajan, `/control/status`, `/control/stats` ve `/control/filtering/status` uçlarını web arayüzü hesabıyla, basic kimlik doğrulaması üzerinden okur. AdGuard'ın sunucularını sorgulayan `/control/version.json` ucunu da, herhangi bir yazma yolunu da asla çağırmaz.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Metrik | Anlamı |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | AdGuard Home istatistik penceresi boyunca (varsayılan 24 sa) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | güvenli tarama, güvenli arama, ebeveyn denetimi tarafından değiştirilen yanıtlar |
| `adguard.processing_time` | ortalama işleme süresi (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | her upstream sunucunun yanıtları ve ortalama süresi (ms) |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | etkin her listenin kuralları ve yaşı (sn) |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | etkin listeler, toplam kural, boş veya hiç indirilmemiş listeler, en eski güncelleme |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Kontroller: `adguard.can_connect` ve `adguard.protection` (uyarı: koruma devre dışı; kritik: DNS sunucusu durdu).

## Unbound

Denetim kanalını etkinleştirin (Debian paketi bunu zaten bir Unix soketi üzerinde yapar) ve tercihen genişletilmiş istatistikleri:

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

Ajan, `unbound-control stats_noreset` komutunu kabuk kullanmadan her 30 saniyede bir çalıştırır: sayaçlar sıfırlanmaz. Sayaçlar aralık başına bir fark verir; başka bir araç `stats` okursa (bu sıfırlar), tek bir aralık kaybolur.

- Sayaçlar: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Gauge'lar: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (sn), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

`unbound.can_connect` kontrolü: `unbound-control` başarısız olduğunda kritik (Unbound durdu, denetim kanalı devre dışı, okunamayan anahtarlar).

## Caddy

Caddy, Prometheus metriklerini yönetici API'sinde sunar (`/metrics`, 2019 numaralı bağlantı noktası). HTTP sunucusu metrikleri genel `metrics` seçeneğini gerektirir:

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

`caddy` profili: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (`server` ve `handler` bazında), `caddy.http.request.duration` (histogram: `code` bazında `.count` = koda göre yanıtlar, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (`upstream` başına 1/0), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

`caddy` probu yalnızca okur (GET): `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) ve `/reverse_proxy/upstreams` (`caddy.upstream.requests`: sürmekte olan istekler, `caddy.upstream.fails`: pasif sağlık kontrollerinin saydığı hatalar, `caddy.upstreams`, `caddy.upstreams.failing`). `caddy.can_connect` kontrolü. Yönetici API'si ağa asla açık olmamalıdır.

## MinIO

MinIO metriklerini `/minio/v2/metrics/cluster` (küme) ve `/minio/v2/metrics/bucket` (bucket başına) uçlarında sunar. MinIO'nun Prometheus belirtecini oluşturun, ardından `bearer_token` değerini yalnızca ajanın okuyabileceği bir dosyaya koyun:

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

Belirteç olmadan MinIO 403 yanıtı verir; `MINIO_PROMETHEUS_AUTH_TYPE=public` ayarlıysa verilmez. Bir kümede tek ajan yeterlidir (küme ucu her düğümü toplar; `server` etiketi).

- Sağlık: `minio.cluster.health.status` (1 = sağlıklı), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Kapasite: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bayt).
- Kullanım (MinIO tarayıcısının ilk geçişinden sonra): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; bucket başına: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- S3 API'si: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Düğümler: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

MinIO artık ücretsiz sürümünün imajlarını veya ikili dosyalarını yayımlamıyor: denenen sürüm resmî kaynaklarından derlendi.

## Mosquitto

Ajan aracıya MQTT 3.1.1 üzerinden bağlanır, QoS 0 ile `$SYS/broker/#` konusuna abone olur, saklanan değerleri okur, ardından bağlantıyı keser: asla yayımlamaz. Ona yalnızca `$SYS` okuyan bir hesap verin:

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

- Gauge'lar: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Sayaçlar (aralık başına fark): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

`mosquitto.can_connect` kontrolü: hesap reddedildi (CONNACK 4 veya 5), abonelik ACL tarafından reddedildi veya hiç `$SYS` konusu alınmadı (`sys_interval 0`).

## Proxmox Backup Server

`/` yolunda, kullanıcı İÇİN VE belirteç için **Audit** rolüne sahip bir kullanıcı ve bir API belirteci oluşturun (bir belirtecin hakları ikisinin kesişimidir):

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

Abonelik asla okunmaz. Her toplamada:

- Datastore'lar: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (PBS tahmini), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Yedekleme grupları (VM, kapsayıcı, ana makine; tüm ad alanları): `proxmox_backup.group.last_backup.age` (son yedeklemeden bu yana geçen saniye) ve `proxmox_backup.group.snapshots`, `datastore`, `backup_type`, `backup_id`, `pbs_namespace` etiketleri.
- Doğrulamalar (her 15 dk): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Önceki toplamadan bu yana başarısız olan görevler: `proxmox_backup.tasks.failed` (`pbs_task`) ve görev başına bir olay.
- Sunucu: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Kontroller: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (kritik: datastore hatada), `proxmox_backup.job` (her verify, prune, sync ve garbage collection işinin son çalıştırması; başarısızlıkta kritik), `proxmox_backup.backup` (7 günü aşan her grubun son yedekleme görevi, her 5 dk'da yeniden okunur: başarısızlıkta kritik, bir sonraki başarılı olur olmaz temizlenir).

## Borg ve restic

Ajan, makinede kurulu aracı kabuk kullanmadan ve **kilitsiz** çalıştırır: `borg --bypass-lock`, `restic --no-lock`. Süren bir yedekleme, prune veya kontrol, izleme tarafından asla engellenmez veya geciktirilmez. Her depo her 15 dakikada bir yeniden okunur.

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

- Parola ifadesi asla komut satırına veya görünür bir ortam değişkenine girmez: Borg onu standart girdisinden alır (`BORG_PASSPHRASE_FD=0`), restic kendi `--password-file` dosyasını kendisi okur. Gruba veya herkese açık olan ya da root'a ait olmayan bir parola ifadesi, parola veya adres dosyası reddedilir.
- `env:` gizli bilgi içermeyen değişkenleri iletir (örneğin yalnızca root'un okuyabileceği bir dosyayı gösteren `AWS_SHARED_CREDENTIALS_FILE`); bir depo adresinin içindeki parola reddedilir (`repository_file` kullanın).
- systemd altında araç, kendi sınırlı biriminde çalışır (512 MiB, yarım çekirdek, düşük G/Ç önceliği, `timeout` ile sınırlı): büyük bir depo ajana yük bindirmez. Borg çalışma dizinini `/var/lib/hypha/borg` içinde tutar.
- restic, erişilemeyen bir sunucuya karşı birkaç dakika yeniden dener: toplama `timeout` değerinde durur ve kontrol kritik olur.

| Metrik | Anlamı |
|---|---|
| `borg.last_archive.age` | son tamamlanmış arşivin başlangıcından bu yana geçen saniye |
| `borg.archives`, `borg.checkpoints` | tamamlanmış arşivler, kontrol noktaları (`.checkpoint`) |
| `borg.repository.last_modified.age` | depoya yapılan son yazmadan bu yana geçen saniye |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | `stats: true` ile: depolanan boyut (tekilleştirilmiş ve sıkıştırılmış), tekilleştirilmiş, toplam |
| `restic.last_snapshot.age` | son snapshot'tan bu yana geçen saniye |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshot'lar, makine başına sonuncusunun yaşı |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | son snapshot (restic 0.17 veya üzeri) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | `stats: true` ile |

`repository` etiketi (deponun `name` değeri). Kontroller: `borg.can_connect` ve `restic.can_connect` (depo okunabilir, aksi halde kritik: sunucuya erişilemiyor, parola ifadesi reddedildi, kötü korunmuş dosya), `borg.backup` (uyarı: son yedekleme yarıda kaldı, son tamamlanmış arşivden daha yeni bir kontrol noktası; kritik: arşiv yok) ve `restic.backup` (kritik: snapshot yok).

## İzleyici şablonları

- **DNS**: Pi-hole erişilemiyor, Pi-hole engellemesi devre dışı, eski Pi-hole engelleme listeleri, Pi-hole uyarıları, AdGuard Home erişilemiyor, AdGuard Home koruması devre dışı, eski veya boş filtre listeleri, Unbound erişilemiyor, Unbound SERVFAIL yanıtları, Unbound'un düşürdüğü sorgular, geçersiz DNSSEC yanıtları.
- **Web**: Caddy yönetici API'sine erişilemiyor, Caddy upstream kapalı, Caddy yapılandırmasının yeniden yüklenmesi başarısız, Caddy 5xx yanıtları.
- **Depolama**: sağlıksız MinIO kümesi, çevrimdışı MinIO diskleri veya düğümleri, onarılan diskler, MinIO'da az boş alan, S3 API'si 5xx hataları.
- **Mesaj kuyrukları**: Mosquitto erişilemiyor, düşürülen MQTT iletileri, eksik MQTT istemcileri.
- **Yedeklemeler**: Proxmox Backup Server erişilemiyor, datastore kullanılamıyor veya neredeyse dolu, başarısız PBS yedeklemesi, başarısız PBS işi, doğrulamada başarısız olan snapshot'lar, okunamayan Borg veya restic deposu, yarıda kesilen son Borg yedeklemesi, snapshot'ı olmayan restic deposu ve PBS (grup başına), Borg ve restic (depo başına) için **son yedekleme çok eski**; eşikler saat cinsindendir (varsayılan olarak 48 sa kritik, 26 sa uyarı).

## Hazır panolar

**Panolar › Katalog**: Pi-hole, AdGuard Home ve Unbound (**DNS** ailesi), Caddy (**Web**), MinIO (**Depolama**), Mosquitto (**Mesaj kuyrukları**), Proxmox Backup Server, Borg ve restic (**Yedeklemeler**).

## Denenmeyenler

- Çok düğümlü MinIO kümesi (tek düğüm ve tek disk üzerinde denendi) ve disk onarımı.
- Proxmox Backup Server: iki sunucu arasında eşitleme, teypler, çıkarılabilir datastore'lar ve ad alanları (API üzerinden okunur, gerçek bir deneme yapılmadı).
- HTTPS üzerinden Pi-hole 6 ve iki adımlı doğrulama; ters vekil sunucunun arkasındaki AdGuard Home.
- TLS üzerinden Mosquitto (`mqtts://`); diğer MQTT aracıları (EMQX, HiveMQ: `$SYS` konuları farklıdır).
- Borg 2 (yeni biçim ve komutlar); S3 veya SFTP üzerindeki restic depoları.
