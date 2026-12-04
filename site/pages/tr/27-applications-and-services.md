---
id: applications
path: /tr/docs/applications-and-services/
title: "Uygulamalar ve hizmetler: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Uygulamalar ve hizmetler
section: Entegrasyonlar
order: 27
updated: 2026-11-20
description: "PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (yetkili sunucu ve Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper ve Ceph için HYPHA ajanının özel probları: ayarlar, izinler, metrikler ve kontroller."
lead: Her yazılım kendi yerel arayüzü (durum sayfası, yönetim soketi, istatistik komutu, REST API) üzerinden, salt okunur olarak okunur.
---
## İlke

Bu problar diğer entegrasyonların kurallarını izler ([Sistem, web ve e-posta](/tr/docs/integrations/)): `auto` modunda, yazılımı olağan adresinde yanıt veren bir prob kendiliğinden açılır; hesap, anahtar veya varsayılanı olmayan bir adres gerektirenler ise ancak bunlar verildiğinde başlar. Yazılım bir kez görüldükten sonra, yanıt vermeyi bırakırsa `<name>.can_connect` kontrolü kritik olur. Birikimli sayaçlar aralık başına farklara dönüştürülür. Bir probun birden fazla hedefi `instances` ile tanımlanır ([Yapılandırma](/tr/docs/configuration/)).

Her probun kendi [izleyici şablonları](/tr/docs/monitors/) ve hazır panosu vardır (**Panolar › Katalog**).

## PHP-FPM

Ajan havuzun soketiyle doğrudan FastCGI konuşur ve durum sayfasını okur: web sunucusunda açılacak bir sayfa yoktur. Ayar yapılmazsa her `/run/php/php*-fpm.sock` veya `/run/php-fpm/*.sock` soketi okunur; her soket için bir havuz. Her havuzun yapılandırmasında:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Metrikler (`pool` etiketi): etkin, boşta ve toplam süreçler, meşgul oran (`php_fpm.processes.usage`), dinleme kuyruğu (`php_fpm.listen_queue.size`), kabul edilen ve yavaş istekler, ulaşılan `pm.max_children` sınırı (`php_fpm.processes.max_reached`). `php_fpm.can_connect` ve `php_fpm.can_ping` kontrolleri. Durum sayfası olmayan bir havuz, alarm vermeden “etkin değil” olarak kalır (`hypha-agent status` bunu belirtir).

## Gunicorn

Ajan, `/proc` içindeki Gunicorn ana süreçlerini tanır (setproctitle kuruluysa `gunicorn: master [name]` başlığı, değilse `--name` veya komut satırındaki WSGI modülü) ve çalışanlarını, meşgul veya boşta olarak sayar (`gunicorn.worker_processes`, `app` ve `state` etiketleri). `gunicorn.is_running` kontrolü: daha önce görülmüş (veya `apps` içinde listelenmiş) bir uygulamanın ana süreci ya da hiç çalışanı kalmadıysa kritik.

İstekler, ajanın aldığı Gunicorn'un yerel StatsD'sinden gelir:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Gunicorn'un StatsD metrikleri: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (Varnish 6.5 ve sonrasının biçimleri ile daha eskileri) ve `varnishadm backend.list -j` üzerinden arka uç sağlığı. Bir kapsayıcıdaki Varnish veya adlandırılmış bir örnek için:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Metrikler: istemci istekleri, önbellek isabetleri, pass'ler ve ıskalamalar, isabet oranı (`varnish.cache_hit_rate`), nesneler, süre aşımları ve çıkarmalar (`varnish.n_lru_nuked`), bırakılan oturumlar, çalışan iş parçacıkları, bağlantılar, arka uç başına istekler ve hatalar, kullanılan ve boş depolama. Arka uç başına bir `varnish.backend_healthy` kontrolü (problarında başarısız olduğunda kritik). `varnishadm` sırrına erişim yoksa arka uç sağlığı okunmaz, geri kalanı sürer.

## Squid

Squid'in kendi portunda sunduğu önbellek yöneticisi sayfaları (`http://127.0.0.1:3128/squid-internal-mgr/counters` ve `info`); makinenin kendisinden erişim için varsayılan yapılandırma (`http_access allow localhost manager`) yeterlidir. Bir `cachemgr_passwd` varsa `password` olarak verilir.

Metrikler: istemci istekleri, isabetler, hatalar, istemcilerle ve sunucularla değiş tokuş edilen KiB, isabet oranı (`squid.cachemgr.client_http.hit_rate`), iptal edilen istekler, istemciler, kullanılan ve azami dosya tanıtıcıları, depolama.

## Lighttpd

`mod_status` sayfası (`status.status-url = "/server-status"`), `?auto` olarak okunur. Ana makinenin 80 numaralı portu genellikle Apache veya nginx'e ait olduğundan adres verilir:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Metrikler: istekler ve baytlar (toplam, saniye başına), etkin ve boştaki bağlantılar, çalışma süresi.

## Supervisor

Supervisor'ın XML-RPC API'si; `[unix_http_server]` Unix soketi (`/run/supervisor.sock`, `/var/run/supervisor.sock`… konumlarında kendiliğinden bulunur) veya `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`) üzerinden. `/tmp` altındaki bir soket ajan için görünmezdir (systemd biriminin `PrivateTmp` ayarı): onu `/run` altına koyun.

Program başına bir `supervisord.process.status` kontrolü: RUNNING OK, STARTING UNKNOWN, STOPPED uyarı, FATAL, EXITED ve BACKOFF kritik; nedeni Supervisor bildirir. Metrikler: duruma göre programlar, her birinin çalışma süresi.

## Fluentd

Fluentd'in `monitor_agent` eklentisi:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Eklenti başına (`plugin_id`, `type`, `plugin_category` etiketleri): kuyruktaki chunk'lar ve baytlar, boş arabellek alanı (`fluentd.buffer_available_buffer_space_ratios`), yeniden denemeler, yayımlanan ve yazılan kayıtlar, geri almalar, yavaş boşaltmalar. Her eklentiye bir ad verin (`@id`): olmazsa tanımlayıcısı Fluentd'in her yeniden başlatılmasında değişir.

## PowerDNS

Yerleşik web sunucusunun API'si, API anahtarıyla (`webserver=yes`, `api=yes`, `api-key=…`). İki prob: `powerdns` (yetkili sunucu, 8081 portu) ve `powerdns_recursor` (8082 portu).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Yetkili sunucu: UDP ve TCP sorguları, yanıtlar, gecikme, paket ve sorgu önbellekleri (isabet oranı), SERVFAIL, zaman aşımları, bozuk paketler, kuyruk, imzalar. Recursor: sorular, giden sorgular, gecikme aralığına göre yanıtlar, önbellekler ve isabet oranı, SERVFAIL, NXDOMAIN, zaman aşımları, eşzamanlı sorgular, gecikme. `powerdns.authoritative.security_status` ve `powerdns.recursor.security_status` kontrolleri: PowerDNS bir yükseltme önerdiğinde uyarı, sürüm savunmasız olduğunda kritik.

## OpenLDAP

slapd'in `cn=Monitor` veritabanı: bağlantılar, türe göre başlatılan ve tamamlanan işlemler, gönderilen bayt ve girdiler, iş parçacıkları (`openldap.threads`, `status` etiketi), okuma ve yazma bekleyenleri, çalışma süresi. `monitor` veritabanı slapd'de, ajanın hesabına okuma erişimi verilerek tanımlanmalıdır:

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

Yönetim portunda sağlık (`KC_HEALTH_ENABLED=true`, `/health/ready`, veritabanı dahil) ve yönetici API'si üzerinden oturumlar. Oturumlar için, `master` realm'inde “Service accounts roles” etkin bir gizli (confidential) istemci gerekir; hizmet hesabı, okunan her realm'in `<realm>-realm` istemcisinde `view-realm` ve `view-users` rollerine sahip olmalıdır:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Metrikler: `keycloak.health.ready`, realm ve istemci başına etkin ve çevrimdışı oturumlar, realm başına kullanıcılar. `keycloak.can_connect` (DOWN: kritik, başarısız kontrollerle birlikte) ve `keycloak.admin_api` kontrolleri. Keycloak'ın JVM ve HTTP metrikleri yalnızca Prometheus biçiminde (`/metrics`) yayımlanır: bunları [OpenMetrics okuyucusuyla](/tr/docs/generic-collection/) okuyun.

## Sonatype Nexus

REST API: hesap olmadan erişilebilirlik (`/service/rest/v1/status`) ve yazılabilirlik (`nexus.writable`, salt okunur olduğunda kritik); rolünde `nx-metrics-all` ve `nx-blobstores-read` bulunan bir hesapla: sistem sağlık kontrolleri (`nexus.health`, başarısız kontrollerin adlarıyla uyarı), JVM heap'i, iş parçacıkları, sınıf başına HTTP istekleri ve yanıtları, gecikme, blob store'ların boyutu ve boş alanı.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: her bileşenin (`harbor.component`, hesap gerekmez) ve bütünün (`harbor.status`) sağlığı, sürüm ve salt okunur bayrağı; bir yönetici hesabıyla: projeler, depolar, tüketilen depolama, kayıt defteri diski (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

`127.0.0.1:2181` üzerinde dört harfli `mntr` ve `ruok` komutları. ZooKeeper 3.5'ten itibaren bunların `4lw.commands.whitelist=mntr,ruok,srvr` içinde listelenmesi gerekir (resmî Docker imajında `ZOO_4LW_COMMANDS_WHITELIST`). Metrikler: gecikmeler, bekleyen istekler, bağlantılar, znode'lar, watch'lar, ephemeral'lar, veri boyutu, dosya tanıtıcıları, takipçiler ve senkronize takipçiler (lider üzerinde), paketler, rol (`zookeeper.server_state`). `zookeeper.can_connect` ve `zookeeper.ruok` kontrolleri.

## Ceph

JSON olarak `ceph status` ve `ceph df`; `ceph` aracının ve okunabilir bir keyring'in bulunduğu bir küme düğümünde. Auto modunda yalnızca `/etc/ceph/ceph.conf` varsa. Salt okunur bir istemci yeterlidir (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Metrikler (`ceph_fsid` etiketi): izleyiciler (monitor) ve çoğunluk (quorum), çalışan ve kümeye dahil OSD'ler, duruma göre placement group'lar ve active+clean oranı, kapasite ve kullanım, verim ve işlemler, her havuzun kullanımı ve boş alanı. `ceph.overall_status` kontrolü: HEALTH_WARN uyarı, HEALTH_ERR kritik olarak, sessize alınmamış sağlık kontrolleriyle birlikte. Küme başına bir ajan yeterlidir.
