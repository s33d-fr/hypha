---
id: metrics
path: /tr/docs/metrics/
title: Metrikler ve panolar
nav: Metrikler ve panolar
section: Gözlemleyin
order: 30
updated: 2026-11-20
description: HYPHA metrik sorgu dili, formülleri ve işlevleri, gezgin, panolar, widget'ları ve herkese açık salt okunur paylaşım.
lead: Kısa bir sorgu, formüller, işlevler ve tüm ekibin paylaştığı bir widget ızgarası.
---
## Sorgu dili

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- Seriler arası **toplulaştırmalar**: `avg`, `sum`, `min`, `max`, `count`.
- **Süzgeçler**: `key:value`, hariç tutmak için `!key:value`, `key:prefix*`, her şey için `*`.
- **Gruplama**: `by {host}`, `by {host,mount}`.
- **Zaman toplulaştırması** (isteğe bağlı): `.rollup(avg|sum|min|max|last, <seconds>)`.

Örnekler:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA, iki güne kadar ham noktaları, 60 güne kadar 5 dakikalık toplulaştırmaları, ardından saatlik toplulaştırmaları okur.

### Formüller ve işlevler

Her sorgunun bir tanımlayıcısı vardır (`a`, `b`…); bir formül bunları birleştirir: `a / b * 100`. İşlevler, bir sorgu veya formül üzerinde:

| Aile | İşlevler |
|---|---|
| Aritmetik | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Düzleştirme | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Karşılaştırma | `timeshift(x, -86400)` (aynı eğri bir gün öncesinden) |
| Seçim | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Analiz | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## Gezgin

**Metrikler** sayfası bir metriği bulur, etiketlerini önerir, sorguyu ve formülü çizer ve görünümü kaydeder. Her metrik bir birim ve bir açıklama taşıyabilir (`system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*` için katalog sağlanır).

## Panolar

İki pano hazır gelir: **Vue système** (sistem) ve **Vue réseau** (ağ); yeniden adlandırabileceğiniz Fransızca başlıklarla oluşturulur. Sizin panolarınız 12 sütunlu bir ızgaraya yerleştirilir.

Widget'lar: zaman serisi, sorgu değeri, sıralama, günlük akışı, izleyici özeti, not, ana makine haritası, kontrol durumu, ısı haritası, dağılım, tablo, değişim, saçılım grafiği, pasta grafik, olay zaman çizelgesi, eşikleriyle izleyici grafiği, izleyici değeri, hizmet haritası, ağ haritası, sorunlar, SLO listesi, görsel, gömülü çerçeve (aynı kaynak), grup.

Pano özellikleri:

- birden çok değerli şablon değişkenleri (`$host`, `$env`);
- üst üste bindirilen olaylar, örneğin dağıtımlar (`source:deploy`);
- önceki dönemle karşılaştırma, logaritmik eksen, renkli eşikler;
- klonlama, klasörler, otomatik yenileme, tam ekran TV kipi;
- JSON dışa ve içe aktarma.

### Hazır pano kataloğu

**Panolar › Katalog**: aileye göre sıralanmış, tek tıkla çalışma alanına kurulan yaklaşık otuz hazır pano; kurulan pano sıradan bir pano olur (düzenlenebilir, klonlanabilir, dışa aktarılabilir) ve iki kez kurmak iki pano verir. Sorguları ajanın yayımladığı metrikleri hedefler: entegrasyon etkin olana kadar pano boş kalır. Pano başlıkları şimdilik Fransızcadır; her pano yeniden adlandırılabilir.

| Aile | Panolar |
|---|---|
| Sistem | sistem görünümü, ağ görünümü, ayrıntılı sistem, donanım (SMART, sensörler), Windows (IIS, SQL Server) |
| Veritabanları, arama, kuyruklar | PostgreSQL, MySQL ve MariaDB, Redis ve Valkey, Memcached, MongoDB, OpenSearch ve Elasticsearch, RabbitMQ |
| Web, e-posta, ağ, güvenlik | nginx ve Apache, HAProxy, e-posta (Postfix, Dovecot, rspamd, Exchange), BIND DNS, SNMP cihazları, sertifikalar ve erişim |
| Kapsayıcılar, sanallaştırma, bulut | Docker, Kubernetes, KVM ve VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, bulutlar (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Genel toplama | OpenMetrics hedefleri, node_exporter, Prometheus sunucusu, eklentiler, syslog ile alınan günlükler (bkz. [Genel toplama](/tr/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Herkese açık salt okunur paylaşım

Bir yönetici, gizli bir bağlantıyla (`/share/?t=…`) bir pano yayımlayabilir. Bağlantı yalnızca panonun widget'larının sorgularını, salt okunur olarak çalıştırır. İstenildiği zaman geri çekilebilir.

## Metriklerinizi gönderin

- StatsD: bkz. [Entegrasyonlar](/tr/docs/integrations/#your-own-metrics).
- Prometheus veya OpenMetrics biçimindeki `/metrics` sayfaları: bkz. [Genel toplama](/tr/docs/generic-collection/).
- OpenTelemetry: `/v1/metrics` üzerinde OTLP metrikleri, bkz. [İzler](/tr/docs/traces/).
- Dağıtım olayları: bkz. [API](/tr/docs/api/#events).
