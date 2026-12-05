---
id: monitors
path: /tr/docs/monitors/
title: İzleyiciler ve şablonlar
nav: İzleyiciler
section: Uyarı ve müdahale
order: 40
updated: 2026-12-04
description: HYPHA izleyici türleri (metrik, ana makine, kontrol, günlükler, APM, sentetik, anomali, tahmin, aykırı değer, bileşik, değişim, olay, süreç, hatalar, SLO), eşikleri, seçenekleri ve şablon kataloğu.
lead: Bir izleyici verileri her dakika değerlendirir ve durum değiştirir. Katalogdaki bir şablondan başlayın, 90'dan fazlası var, ya da canlı önizlemeyle kendiniz yazın.
---
{{video:5-moniteurs}}

## Durumlar

| Durum | Anlamı |
|---|---|
| OK | eşiklerin altında |
| Uyarı | `warning` eşiği aşıldı |
| Alarm | `critical` eşiği aşıldı |
| Veri yok | pencere boyunca veri yok (`no_data_s`) |

Gruplanmış bir izleyicinin (`by {host}`) grup başına bir durumu vardır. Her durum değişikliği kaydedilir, izleyicinin kanallarına bildirilir ve bir olay oluşturur.

## Türler

| Tür | Neyi değerlendirir |
|---|---|
| `metric` | bir pencere üzerinde bir metrik sorgusu (ortalama, maks, min, toplam, son değer) |
| `host` | ajanı belirlenen süredir hiçbir şey göndermeyen bir ana makine |
| `service_check` | bir kontrolün en kötü yakın durumu (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | bir pencere üzerinde bir aramanın satır sayısı, alana veya özniteliğe göre gruplanmış |
| `apm` | bir hizmetin hata oranı, p95 gecikmesi veya verimi |
| `synthetic` | bir sentetik testin art arda N başarısızlığı |
| `anomaly` | olağan sınırların dışındaki noktaların payı (kayan ortalama, son 7 günün aynı dilimleri veya mevsimsel ayrıştırma) |
| `forecast` | bir eğrinin bir eşiği aşmasına kalan süre, dayanıklı regresyonla (örneğin disk 48 sa içinde dolacak) |
| `outlier` | diğerlerinden sapan grup (medyan mutlak sapma) |
| `composite` | diğer izleyiciler üzerinde mantıksal bir ifade: `12 && (13 \|\| !14)` |
| `change` | bir sorgunun daha önceki aynı pencereyle karşılaştırılmış değişimi |
| `event` | bir aramanın olay sayısı (örneğin SNMP tuzakları) |
| `process` | her ana makinede belirli bir ada sahip süreçlerin sayısı |
| `error_tracking` | Hatalar sayfasının yeni veya gerilemiş sorunları |
| `slo` | bir SLO'nun kalan hata bütçesi veya tüketim hızı |

Form canlı bir önizleme gösterir: gruplar, durumları, grafik ve türe göre anomali sınırları veya tahmin.

## Eşikler ve seçenekler

- `critical` ve `warning`; bir değerin çevresinde dalgalanmayı önlemek için isteğe bağlı bir düzelme eşiğiyle (`critical_recovery`, `warning_recovery`).
- P1'den (kritik) P5'e (bilgi) **öncelik**.
- Alarm vermeden önce ve OK'a dönmeden önce **art arda değerlendirmeler**.
- Geç gelen veriler için **değerlendirme gecikmesi**.
- **Ana makine bağımlılığı** (varsayılan olarak açık): bir ana makine yanıt vermeyi bıraktığında, o ana makinenin diğer alarmları bekletilir ve bildirim göndermez. Bir izleyici diğer izleyicilere de bağlı olabilir.
- **Flapping**: 30 dakikada 5 değişikliği aşınca tek bir “kararsız” bildirimi, ardından durum sakinleşene kadar sessizlik.
- Alarm sürdüğü sürece **yeniden bildirim** ve onaylanmadan geçen bir gecikmeden sonra diğer kanallara **yükseltmeler**.
- Bir tarihe kadar veya süresiz **sessize alma**.

## İleti

Bildirim iletisi değişkenleri ve koşullu blokları kabul eder:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Değişkenler: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` ve bir tahmin için `{{eta}}`. Bloklar: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. `@canal-<id>` anması, o ileti için bir kanal ekler.

## Şablon kataloğu

**İzleyiciler › Yeni izleyici › Şablondan**: aileye göre 180'den fazla şablon; her biri kendi değişkenleriyle (hedeflenen etiketler, eşikler, hizmet). Şablon adları ve açıklamaları ile oluşturdukları izleyiciler şimdilik Fransızca yazılmıştır; her izleyici yeniden adlandırılabilir.

| Aile | Örnekler |
|---|---|
| Sistem | CPU veya bellek doygun, disk G/Ç beklemesi, disk neredeyse dolu, disk 48 sa içinde dolacak, inode'lar, swap, anormal yük, rapor vermeyen ana makine, yeniden başlatma gerekli |
| Hizmetler | systemd birimi başarısız, Windows hizmeti durdu, launchd arka plan programı durdu, Supervisor programı başarısız |
| Güvenlik | süresi dolmak üzere sertifika, bekleyen güvenlik güncellemeleri, SSH kaba kuvvet saldırısı, SSH erişilemiyor, Wazuh arka plan hizmeti durdu, Wazuh ajanlarının bağlantısı kesildi, Suricata sessiz, Suricata'nın düşürdüğü paketler, önem derecesi 1 olan Suricata alarmları |
| Uygulamalar | HTTP 5xx hataları, p95 gecikmesi, yeni uygulama hatası |
| Veritabanları, Mesaj kuyrukları, Arama | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (dinleme kuyruğu, süreç sınırına ulaşıldı), Varnish (hasta backend, düşen oturumlar), Squid, Lighttpd, Gunicorn |
| Depolama | ZooKeeper, Ceph küme sağlığı, Ceph havuzu neredeyse dolu, Btrfs bozulmuş veya ayrılmamış alanı bitmiş, takılı kalmış NFS bağlaması, NFS sunucusu durdu, NFS yeniden iletimleri |
| Dizin ve kimlik, DNS | OpenLDAP, Keycloak, PowerDNS ve Recursor'ı (savunmasız sürüm, SERVFAIL) |
| Depolar ve kayıt defterleri, Günlükler | Nexus (salt okunur, sağlık), Harbor (bileşen kapalı, disk), Fluentd (arabellek dolu, çıkış takılı) |
| Ağ | arayüz kapalı, cihaza erişilemiyor |
| E-posta | Postfix kuyruğu |
| Sentetik testler | sentetik test başarısız |
| Kubernetes, Bulut, Sanallaştırma | kümeler, düğümler, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Genel toplama | OpenMetrics hedefine erişilemiyor, seri sınırına ulaşıldı, alarm veren eklenti, syslog alımı başarısız, sessiz syslog cihazı, düşürülen syslog satırları, syslog ile alınan ciddi hatalar |
| Yapay zekâ ve GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: erişilemiyor, kuyruk, gecikme; NVIDIA GPU çok sıcak, doygun, bellek dolu, arızalı |

Yeni bir çalışma alanı, hesabın adresine bir e-posta kanalına bağlı altı katalog izleyicisi alır: rapor vermeyen ana makine, disk neredeyse dolu, bellek doygun, systemd birimi başarısız, Windows hizmeti durdu, süresi dolmak üzere sertifika.
