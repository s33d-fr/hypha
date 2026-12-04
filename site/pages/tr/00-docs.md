---
id: docs
path: /tr/docs/
title: HYPHA belgeleri
nav: Genel bakış
section: Başlarken
order: 1
updated: 2026-11-20
description: S33D'nin izleme platformu HYPHA belgeleri: ajanı kurun, entegrasyonları bağlayın, metrikleri, günlükleri ve izleri takip edin, alarm verin ve onarın.
lead: HYPHA sunucuları, uygulamaları, ağları ve bulutları izler. Bir kesintinin nedenini size kendi dilinizde söyler, ardından tek tıkla onaylayacağınız onarımı önerir.
---
## Nereden başlamalı

<div class="cards">
<a class="card" href="/tr/docs/getting-started/"><b>Başlarken</b><span>Bir hesap oluşturun, ilk ajanı kurun, ilk alarmı alın.</span></a>
<a class="card" href="/tr/docs/videos/"><b>Videolar</b><span>Gerçek arayüzde kaydedilmiş yedi kısa tanıtım.</span></a>
<a class="card" href="/tr/docs/agent-linux/"><b>Ajanı kurun</b><span>Linux, Windows, Docker ve Kubernetes.</span></a>
<a class="card" href="/tr/docs/integrations/"><b>Entegrasyonlar</b><span>Veritabanları, e-posta, web sunucuları, SNMP, bulutlar ve hipervizörler.</span></a>
<a class="card" href="/tr/docs/monitors/"><b>İzleyiciler</b><span>Eşikler, anomaliler, tahminler ve 90'dan fazla hazır şablon.</span></a>
<a class="card" href="/tr/docs/explain-and-repair/"><b>Açıkla ve onar</b><span>Bir kesintinin nedeni, kanıtları, ardından tek tıkla onaylanan eylem.</span></a>
<a class="card" href="/tr/docs/api/"><b>API</b><span>Anahtarlar, veri alımı, OpenTelemetry, otomasyon.</span></a>
<a class="card" href="/tr/docs/self-hosting/"><b>Kendi sunucunuzda barındırma</b><span>Aynı yazılım kendi sunucunuzda çalışır, verileriniz sizde kalır.</span></a>
</div>

## HYPHA ne yapar

- **Altyapı**: Linux ve Windows ana makineleri, süreçler, ağ, kapsayıcılar, donanım ve yazılım envanteri, sertifikalar.
- **Günlükler**: toplama, tam metin arama, facet'ler, kalıplar, dışlama filtreleri, hassas verilerin maskelenmesi.
- **İzler**: OpenTelemetry, hizmet haritası, hata takibi, gerçek kullanıcı izleme (RUM).
- **Ağ ve bulutlar**: SNMP cihazları, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarmlar**: izleyiciler, Problems görünümü, telefonunuza gönderilen anlık bildirimler dahil on iki kanal türü, kesinti süreleri, yükseltmeler (eskalasyon), olaylar (incident), SLO'lar, durum sayfaları.
- **Açıkla ve onar**: S33D'nin yapay zekâsı olası nedeni kanıtlarıyla birlikte anlatır; adı belli bir eylem tek tıkla onaylanır ve ajan onu çalıştırır.

## Kullanmanın iki yolu

| | Barındırılan hizmet | Kendi sunucunuzda barındırılan |
|---|---|---|
| Verilerin bulunduğu yer | S33D'nin kendi altyapısında, Fransa'da | sizin sunucunuzda |
| Planlar | Découverte (ücretsiz), Pro, Entreprise | Libre (ücretsiz) |
| Başlangıç | bir S33D hesabı, ardından ajan | `docker compose up -d`, ardından ajan |

Planlar ve fiyatlar [Fiyatlar](/tr/pricing/) sayfasındadır. Sunucu AGPL v3 lisansıyla, ajan Apache 2.0 lisansıyla yayımlanmıştır.

## HYPHA sözlüğü

- **Çalışma alanı**: HYPHA'daki kuruluşunuz. Üyeler, anahtarlar, izleyiciler ve veriler bir çalışma alanına aittir.
- **Ajan**: her makineye kurulan `hypha-agent` programı. Metrikleri, günlükleri ve kontrolleri gönderir; kendisine verdiğiniz cihazları ve API'leri sorgular.
- **Ana makine**: izlenen bir makine. Bir SNMP cihazı veya bir bulut kaynağı da ana makine olarak görünür.
- **İzleyici**: verileri değerlendiren ve durum değiştiren bir kural (OK, uyarı, alarm, veri yok).
- **Grup**: bir izleyicinin tek bir satırı; örneğin ana makineye göre gruplanmış bir izleyici için `host:web-02`.
