---
id: generic-collection
path: /tr/docs/generic-collection/
title: "Genel toplama: OpenMetrics, eklentiler ve syslog"
nav: OpenMetrics, eklentiler, syslog
section: Entegrasyonlar
order: 25
updated: 2026-11-23
description: HYPHA ajanının OpenMetrics okuyucusu ve profilleri, ajan tarafından çalıştırılan eklentiler (kontrol betikleri ve programları), ağ cihazlarından syslog alımı.
lead: Özel entegrasyonu olmayan her şeyi izlemek için üç motor: metriklerini OpenMetrics biçiminde yayımlayan her yazılım, kontrol betikleriniz ve programlarınız, bir de syslog üzerinden gönderilen günlükler.
---
## OpenMetrics okuyucusu

Ajan, Prometheus sunum biçimindeki (metin 0.0.4) veya OpenMetrics 1.0 (metin) biçimindeki `/metrics` sayfalarını okur. Hedef başına bir girdi, `integrations.openmetrics` altında:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

Birden çok `conf.d` dosyasındaki listeler birleşir: uygulama başına bir dosya. Diğer başlıklar `headers` içine yazılır; `username` ve `password` temel kimlik doğrulama (basic) sağlar. Başlık değerleri ve parolalar `hypha-agent check-config` tarafından asla gösterilmez.

### Metriklerin çevrilme biçimi

| Prometheus türü | HYPHA'nın aldığı |
|---|---|
| gauge, unknown | değer olduğu gibi |
| counter | saniyedeki oran (`_bytes` için `byte_per_second`), ilk okumada veya sıfırlamadan sonra hiçbir şey |
| histogram | `<name>.count` ve `<name>.sum` (oranlar), `<name>.avg`, `histogram_quantile` gibi tahmin edilen `<name>.p50`, `.p95`, `.p99` yüzdelikleri; `histogram_buckets: true` ile kovalar |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` ve yayımlanan her nicelik (`0.5` → `p50`, `0.999` → `p99_9`) |

HYPHA adı: `<namespace>.<name>` (bir counter `_total` sonekini kaybeder) veya `<namespace>.<rename>`. `labels` dışındaki Prometheus etiketleri atılır ve yalnızca onlarla ayrılan seriler **toplanır** (örneğin `cpu` etiketi olmayan `node_cpu_seconds_total`, tüm çekirdeklerin süresini verir). Her seri `instance_name` ve `endpoint` taşır.

### Kardinalite koruması

Bir hedef için `max_series` serisini aşınca (varsayılan 2.000) ajan alfabetik sırayla ilkleri tutar, gerisini atar, bunu ajan durumunda ve günlüğünde belirtir ve `openmetrics.series.dropped` yayımlar. “OpenMetrics series cap reached” izleyici şablonu, durum sürerse uyarır.

### Yerleşik profiller

Bir profil bağlantı noktasını, yolu, seçilen metrikleri, adlarını ve yararlı etiketleri getirir. Girdinin eklediği (`metrics`, `rename`, `labels`, `tags`) profili tamamlar.

| Profil | Bağlantı noktası | Metrikler (namespace) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, moda göre `node.cpu.seconds`, `node.memory.*`, bağlama noktasına göre `node.filesystem.*`, aygıta göre `node.network.*` ve `node.disk.*`, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, koda göre `.http.requests`, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Yirmi dokuz profil daha (Consul, Vault, etcd, Traefik, JMX dışa aktarıcısı üzerinden Kafka, GitLab, Argo CD…) [Prometheus sunan yazılımlar](/tr/docs/prometheus-software/) sayfasında anlatılır.

### Ajan kontrolü ve metrikleri

- `openmetrics.can_connect`: hedef yanıt vermediğinde, bir hatayla yanıt verdiğinde veya okunamayan bir sunum döndürdüğünde kritik (protobuf biçimi okunmaz).
- Hedef başına `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration`.

## Eklentiler

Eklenti, bir kontrol programı veya betiğidir: bir çıkış kodu (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), bir metin satırı ve `|` işaretinden sonra performans verileri döndürür. Ajan onu düzenli aralıklarla çalıştırır ve bir kontrole ve metriklere dönüştürür:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Çıkış kodu 0, 1, 2, 3: `plugin.check` kontrolü OK, WARNING, CRITICAL, UNKNOWN; `plugin` (girdinin adı) ile etiketlenir ve eklentinin metnini taşır. Başka herhangi bir kod UNKNOWN, zaman aşımı CRITICAL sayılır.
- Performans verileri (`'label'=value[unit];warn;crit;min;max`): `perf_label` ile etiketlenmiş `plugin.perfdata` metriği; eklenti verirse ayrıca `plugin.perfdata.warn`, `.crit`, `.min`, `.max`. Dönüştürülen birimler: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` bunları kapatır.
- `plugin.duration`: her çalıştırmanın süresi.

Diğer izleme araçları için zaten yazılmış eklentiler bu kurala uyar ve değiştirilmeden çalışır. Yaygın paketler: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), açık `centreon-plugins` deposu (Perl, `libjson-xs-perl` ile).

### Güvenlik

- Komutlar **yalnızca** ana makinenin yapılandırma dosyalarından gelir. HYPHA sunucusu bunları ne gönderebilir ne de değiştirebilir.
- Linux'ta, eklenti tanımlayan bir dosya veya yürütülebilir dosyanın kendisi root'a ait değilse ya da grup veya herkes tarafından yazılabilir kalıyorsa ajan hiçbir şey çalıştırmayı reddeder (bir UNKNOWN kontrolü bunu bildirir).
- Doğrudan yürütme, kabuk yok: `$`, `*`, `|` veya `;` sıradan karakterler olarak kalır. Yalın bir eklenti adı önce `/usr/lib/hypha/plugins` içinde, ardından yukarıdaki paketlerin onları kurduğu klasörlerde (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`) aranır, `PATH` içinde asla.
- Azaltılmış ortam (sistem `PATH`, `LANG=C`), ajanın değişkenleri olmadan; çıktı 64 KiB ile sınırlı; zaman aşımında eklenti ve alt süreçleri durdurulur; aynı anda en çok dört eklenti.
- Windows'ta: mutlak yol gerekir; ajanın yapılandırma klasörünü izinleriyle koruyun (yalnızca yöneticiler).

0.14.0 öncesi ajanlar bu girdileri `integrations.nagios` anahtarı altında okurdu; ajan hâlâ bunu okur ve sunucu sonuçlarını yukarıdaki adlar altında saklar.

## Syslog alımı

Ajan, cihazlarınızdan (güvenlik duvarları, anahtarlar, yönlendiriciler, NAS, yazıcılar) ve sunucularınızdan günlük alabilir. **Varsayılan olarak kapalıdır.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Biçimler: RFC 3164 (BSD) ve RFC 5424, rsyslog'un ISO 8601 zaman damgaları; TCP üzerinden uzunluk önekli çerçeveler (octet counting, RFC 6587) veya satır sonuyla biten çerçeveler. Hiçbir biçimle eşleşmeyen bir satır tüm metnini korur.
- Ajan güvenlik duvarı açmaz: bağlantı noktasına kendiniz ve yalnızca cihazlarınızdan izin verin. 80 numaralı bağlantı noktası reddedilir.
- Her satır bir HYPHA günlüğü olur: kaynak `syslog`, hizmet = uygulama adı (yoksa `syslog`), önem derecesinden gelen durum (0 `emergency` … 7 `debug`), `syslog_host` etiketi = başlıktaki ana makine adı, yoksa gönderenin adresi. Öznitelikler: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. Saklanan zaman alım zamanıdır (bir cihazın saati yanlış olabilir).
- Ayrıştırma modelleri: `parsers`, adrese, ağa veya ana makine adına göre, sunucunun varışta uyguladığı modeli belirler (`syslog.parser` özniteliği). Sağlanan: `key=value` çiftlerini ayıran `kv` (`action=deny srcip=203.0.113.9` ifadesi `@action`, `@srcip` olur). Olağan ayrıştırıcılar (sshd, sudo, HTTP erişimi) de uygulanır.
- Metrikler: `syslog_host` başına `syslog.messages` (son 24 saatte görülüp susan bir gönderen için 0), nedene göre `syslog.dropped`, `syslog.connections`; `syslog.can_receive` kontrolü.

Alınan günlükler diğerleri gibi aranır: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Güvenlik duvarları ve yönlendiriciler için modeller (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): bkz. [Ağ ve güvenlik cihazları (syslog)](/tr/docs/syslog-devices/).

## İzleyici şablonları ve panolar

İzleyici kataloğunun **Collecte générique** ailesi: OpenMetrics hedefine ulaşılamıyor, seri sınırına ulaşıldı, uyarı veren eklenti, başarısız syslog alımı, sessiz syslog cihazı, bırakılan syslog satırları, syslog ile alınan ciddi hatalar.

[Pano kataloğu](/tr/docs/metrics/#ready-made-dashboard-catalogue) “Cibles OpenMetrics”, “node_exporter (système Linux)”, “Serveur Prometheus”, “Greffons” ve “Journaux reçus par syslog” panolarını sunar.
