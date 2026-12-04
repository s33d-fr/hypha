---
id: integrations
path: /tr/docs/integrations/
title: Sistem, web ve e-posta entegrasyonları
nav: Sistem, web ve e-posta
section: Entegrasyonlar
order: 20
updated: 2026-12-02
description: HYPHA ajanı entegrasyonları: nginx, Apache, HAProxy, IIS, BIND, Postfix, Dovecot, rspamd, Exchange, OpenVPN, fail2ban, SSH, Wazuh, Suricata, sertifikalar, SMART, sensörler, saat, güncellemeler, systemd zamanlayıcıları, VirtualBox, Btrfs, NFS.
lead: Ajan kurulu yazılımları tanır ve metriklerini Datadog ile uyumlu adlarla toplar. Entegrasyonların çoğu kendiliğinden açılır.
---
## Nasıl çalışır

- `enabled: auto`: entegrasyon, başarılı ilk okumadan sonra açılır. Yazılım yoksa: “absent” durumu, kontrol yok, her 10 dakikada yeni deneme.
- `enabled: true` entegrasyonu zorla açar, `enabled: false` kapatır.
- Her entegrasyon bir `<name>.can_connect` kontrolü yayımlar ve araç yoksa ajanı asla bozmaz.
- Her birinin durumu **Ayarlar › Ajanlar** sayfasında gösterilir.

Ayarlar, [yapılandırmada](/tr/docs/configuration/) `integrations.<name>` altında yer alır. Veritabanlarının kendi sayfası vardır: [Veritabanları](/tr/docs/databases/).

## Web sunucuları ve yük dengeleyiciler

| Entegrasyon | Kaynak | Ana metrikler | Etkinleştirme |
|---|---|---|---|
| `nginx` | `stub_status` sayfası | `nginx.requests`, `nginx.connections.active`, `.reading`, `.writing`, `.waiting` | `enabled: true` ve `url` |
| `apache` | `mod_status` (`?auto`) | `apache.net.hits`, `.request_per_s`, `.bytes_per_s`, `apache.performance.busy_workers`, `.idle_workers`, `apache.conns_total` | auto |
| `haproxy` | yönetim soketi (`show stat`) veya CSV sayfası | `haproxy.frontend.*`, `haproxy.backend.*`, `haproxy.server.*`, `haproxy.backend_up`, `haproxy.server.up` | auto |
| `iis` (Windows) | performans sayaçları | `iis.requests_per_s`, `iis.current_connections` | auto |

nginx için durum sayfasını yalnızca geri döngüye (loopback) açın:

```nginx
location /nginx_status { stub_status; allow 127.0.0.1; deny all; }
```

```yaml
integrations:
  nginx: {enabled: true, url: http://127.0.0.1/nginx_status}
  apache: {enabled: auto, url: "http://127.0.0.1/server-status?auto"}
  haproxy: {enabled: auto, socket: /run/haproxy/admin.sock}   # or url: http://127.0.0.1:8404/stats;csv
```

nginx, Apache ve HAProxy erişim günlükleri geldikleri anda ayrıştırılır: yöntem, yol, HTTP kodu, süre, istemci adresi. Bkz. [Günlükler](/tr/docs/logs/#parsing-on-arrival).

PHP-FPM, Varnish, Squid, Lighttpd, Gunicorn ve Supervisor ile PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, ZooKeeper ve Ceph için özel problar vardır: bkz. [Uygulamalar ve hizmetler](/tr/docs/applications-and-services/).

Jenkins, GitHub (ve GitHub Enterprise Cloud), Zot kayıt defteri ve Odoo: bkz. [CI, kod barındırma platformları ve iş uygulamaları](/tr/docs/ci-forges-and-business-apps/).

## DNS

`bind`, JSON istatistik kanalını (`statistics-channels { inet 127.0.0.1 port 8053; };`), yoksa `rndc status` çıktısını okur. Metrikler: türe göre `bind.queries`, `bind.responses.nxdomain`, `bind.responses.servfail`, bölge başına `bind.zone.serial`, `bind.recursive_clients`.

Pi-hole, AdGuard Home ve Unbound ile Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg ve restic için ayrı bir sayfa vardır: [Ağ, depolama ve yedeklemeler](/tr/docs/network-storage-backups/).

Freebox ve Livebox (modemin salt okunur okunması) ile ana makine savunması (dinlenen bağlantı noktaları, kimlik doğrulama başarısızlıkları, web taraması) için ayrı bir sayfa vardır: [Modemler ve savunma](/tr/docs/boxes-and-defense/).

## E-posta

| Entegrasyon | Kaynak | Metrikler ve kontroller |
|---|---|---|
| `postfix` | `postqueue -j` ve teslimat günlükleri | kuyruk başına `postfix.queue.size` (active, deferred, hold, incoming), `postfix.delivery.sent`, `.deferred`, `.bounced` |
| `dovecot` | `doveadm stats dump`, `doveadm who` | `dovecot.auth.success`, `.failures`, `dovecot.connections` |
| `rspamd` | yerel `/stat` sayfası | `rspamd.messages.scanned`, `.learned`, `.spam`, `.ham`, eylem başına `rspamd.actions`, `rspamd.connections` |
| `exchange` (Windows) | performans sayaçları | taşıma deposu başına `exchange.queue.<state>`, `exchange.database.mounted` (ve kontrol), `exchange.imap.connections`; zehirli ve askıya alınmış iletiler için kontroller |

E-postayı uçtan uca denetlemek için (SMTP başlığı, IMAP, gönder ve al, SPF, DKIM, DMARC, kara listeler) bkz. [e-posta sentetik testleri](/tr/docs/synthetics/#mail).

## Güvenlik ve erişim

- `openvpn`: durum dosyaları (sunucu: bağlı istemciler; istemci: tünel verimi): `openvpn.clients.connected`, `openvpn.client.bytes_in`, `.bytes_out`. 10 dakika boyunca donmuş bir dosya `openvpn.can_connect` kontrolünü kritik yapar.
- `fail2ban`: `fail2ban-client status`, her 5 dakikada okunur: jail başına `fail2ban.banned`, `fail2ban.failed`.
- Kimlik doğrulama günlükleri: `sshd`, `sudo`, `su` ve `fail2ban` satırları geldikleri anda çözümlenir (`evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`). “SSH kaba kuvvet saldırısı” şablonu bunlara dayanır.
- `ssh`: SSH sunucularının erişilebilirliği ve başlığı, kimlik doğrulaması olmadan (ajan başlığı okur, kendi başlığını gönderir ve kapatır; sunucu, kimlik doğrulamadan önce kapatılmış bir bağlantı kaydeder). Hedef başına bir `ssh.can_connect` kontrolü: bağlantı noktası yanıt vermezse veya SSH konuşmazsa kritik, başlık `expect_banner` ile eşleşmezse veya protokol 1'i duyurursa uyarı; `ssh.response_time` metriği. Hedefler verilene kadar etkin değildir:

```yaml
integrations:
  ssh:
    targets:
      - {name: bastion, address: "bastion.example:22", expect_banner: "^SSH-2.0-OpenSSH_9"}
      - {address: 192.0.2.10}          # port 22 by default
```

- `wazuh`: Wazuh yöneticisinin REST API'si (55000 bağlantı noktası), `readonly` rolüne sahip bir API hesabıyla (`url`, `username`, `password`, kendinden imzalı sertifikası için `insecure: true`). Yönetici arka plan programları (`wazuh.manager.daemons`: analysisd, remoted, wazuh-db, modulesd… durmuşsa kritik), bağlantı durumuna göre ajanlar (`wazuh.agents`, `status` etiketi), alınan, işlenen ve bırakılan olaylar, yazılan alarmlar, analysisd ve remoted kuyruk kullanımı, remoted oturumları ve bayt sayıları.
- `suricata`: `eve.json` dosyası (varsayılan `/var/log/suricata/eve.json`), büyüdükçe izlenir: son `stats` kaydı (yakalanan ve bırakılan paketler, bırakma payı `suricata.capture.drop_rate`, kod çözme, akışlar, TCP, tespit, uygulama protokolü başına akışlar, bellek) ve önem derecesine ve eyleme göre sayılan alarmlar (`suricata.alerts`). `suricata.can_read` kontrolü: son `stats` kaydı `stale_after` değerinden (5 dk) eskiyse kritik (Suricata durmuş veya `stats`, `eve-log` türlerinde eksik). İlk geçişte dosyanın yalnızca son 4 MiB'ı okunur.

## Sertifikalar

`x509`, ana makineye kurulu sertifikaları izler: `tls.cert.days_left` ve `tls.cert.expiry` kontrolü (21 günün altında uyarı, 7 günün altında kritik), her saat okunur.

- Varsayılan olarak okunan yollar: `/etc/letsencrypt/live/*/cert.pem`, `/etc/ssl/*/fullchain.pem`.
- Keşif (`discover`, varsayılan olarak açık): Apache, nginx, Postfix, Dovecot ve HAProxy tarafından tanımlanan sertifikalar.
- Windows: bilgisayar deposu (`stores: [My]`); daha yenisiyle değiştirilmiş veya süresi 30 günden uzun süre önce dolmuş sertifikalar hariç.

Arayüzün **Sertifikalar** sayfası, ajanlar ve sentetik testler tarafından toplanan tüm sertifikaları, son kullanma tarihine göre sıralayarak bir araya getirir.

## Donanım ve sistem

| Entegrasyon | Kaynak | Metrikler ve kontroller |
|---|---|---|
| `smart` | `smartctl`, her 30 dakikada, uyuyan bir diski uyandırmadan | `smart.health`, `.temperature`, `.reallocated_sectors`, `.power_on_hours`, `.wear_level` |
| `hwmon` | `/sys/class/hwmon` | `system.temperature`, `system.fan.rpm` |
| `ntp` | `chronyc`, `timedatectl` veya `ntpq`; Windows'ta `w32tm` | `ntp.offset`, `ntp.in_sync` kontrolü |
| `updates` | paket yöneticisi önbelleği (`apt update` yok), her saat okunur | `system.updates.pending`, `.security`, `system.reboot_required`; Windows: `windows.updates.pending` kontrolü |
| `systemd_timers` | `systemctl` | `systemd.timer` kontrolü: son çalıştırma başarısızsa kritik, etkin bir zamanlayıcı iki dönemdir çalışmadıysa uyarı |
| `virtualbox` | hesapların `VirtualBox.xml` dosyası ve süreçler | `virtualbox.vms.running`, `.total`, otomatik başlayan VM'ler için `virtualbox.vm.running` kontrolü |
| `btrfs` | `/sys/fs/btrfs` (hata sayaçları: çekirdek 5.14 ve sonrası, aksi halde `btrfs device stats`) | bağlı dosya sistemi başına: `btrfs.allocated`, `.used`, tür (`usage_type`) ve profil (`replication_type`) başına `.usage`, `btrfs.unallocated` ve `.unallocated.pct`, `btrfs.device.errors`; `btrfs.health` kontrolü: bir aygıt eksikse kritik, hata sayaçları sıfır değilse uyarı |
| `nfs` | istemci: `/proc/1/mountstats`; sunucu: `/proc/net/rpc/nfsd` | istemci, bağlama başına: işlemler, okunan ve yazılan bayt, ortalama gidiş-dönüş ve yürütme süreleri, yeniden iletimler, zaman aşımları, kullanım; `nfs.mount` kontrolü (`statfs`, `timeout` içinde, 5 sn, yanıt vermezse kritik: takılı bağlama). Sunucu: nfsd iş parçacıkları, RPC çağrıları ve hatalı çağrılar, bayt, sürüme göre işlemler, dışa aktarmalar; `nfs.server` kontrolü |

Bir kapsayıcıdaki NFS sunucusu istatistiklerini kendi ağ ad alanında tutar: `integrations.nfs.server_stats: /proc/<container pid>/net/rpc/nfsd`. `nfs.mounts` izlenen bağlamaları sınırlar (kalıplar).

## Süreçler, bağlantı noktaları ve sayfalar

Belirli bir entegrasyon olmadan da ajan şunları denetleyebilir:

- bir sürecin varlığını (`checks.processes`): `process.up` kontrolü ve `process.count` metriği;
- bir HTTP sayfasını (`checks.http`) veya bir TCP bağlantı noktasını (`checks.tcp`), ana makinenin ağından.

## Kendi metrikleriniz

Ajan, `127.0.0.1:8125/udp` üzerinde DogStatsD biçiminde StatsD dinler, 15 saniye boyunca toplar ve her şeyi normal metrikler olarak gönderir:

```bash
echo "shop.orders:1|c|#env:prod" | nc -u -w0 127.0.0.1 8125
```

Zaten OpenMetrics metrikleri yayımlayan bir uygulama, kontrol betikleri veya programları (eklentiler) ya da syslog üzerinden gönderilen günlükler için bkz. [Genel toplama](/tr/docs/generic-collection/).

Sayaçlar (`c`) toplam, göstergeler (`g`) değer, zamanlayıcılar (`ms`, `h`) dağılım olur (`.avg`, `.max`, `.p50`, `.p95`, `.p99`, `.count`). OpenTelemetry metrikleri için bkz. [İzler](/tr/docs/traces/).
