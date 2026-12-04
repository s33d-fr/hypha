---
id: pricing
kind: page
path: /tr/pricing/
title: HYPHA fiyatlandırması
updated: 2026-11-19
description: "HYPHA fiyatlandırması: Libre ve Découverte ücretsiz, Pro ana makine başına ayda KDV hariç 2 € (yıllık planda 1,50 €), Entreprise. Taahhüt yok, Fransa'da barındırılır."
lead: Yazılım özgür ve açıktır. Kendi sunucunuzda barındırıldığında hiçbir maliyeti ve sınırı yoktur. S33D tarafından Fransa'da barındırıldığında başlamak ücretsizdir, sonrasında gerçek kullanıma göre faturalandırılır.
---
<div class="plans">
<div class="plan"><h3>Libre</h3><p class="price">0 €</p><p class="unit">kendi sunucunuzda</p><ul><li>Sınırsız ana makine, cihaz ve hacim</li><li>Saklama süresini siz belirlersiniz</li><li>Kendi yapay zekâ modelinizle açıklamalar</li><li>Ajan Apache 2.0, sunucu AGPL v3</li></ul><a class="btn ghost" href="/tr/docs/self-hosting/">Kurun</a></div>
<div class="plan"><h3>Découverte</h3><p class="price">0 €</p><p class="unit">kredi kartı yok</p><ul><li>5 ana makine, 10 ağ cihazı veya bulut kaynağı</li><li>Günlükler ve izler: günde 500 MB, 3 gün saklanır</li><li>Metrikler: tam çözünürlükte 1 gün, 5 dakikalık çözünürlükte 30 gün</li><li>10 herkese açık sentetik test, en fazla 5 dakikada bir</li><li>Ayda 30 yapay zekâ açıklaması, 1 durum sayfası</li></ul><a class="btn ghost" href="/">Hesap oluşturun</a></div>
<div class="plan star"><h3>Pro</h3><p class="price">2 € KDV hariç</p><p class="unit">ana makine başına ayda, taahhüt yok · yıllık planda 1,50 €</p><ul><li>Gerçek kullanıma göre ana makineler, saat başına sayılır</li><li>Ana makine başına ayda 10 GB günlük ve 5 GB iz dahildir, 15 gün saklanır</li><li>Metrikler: tam çözünürlükte 15 gün, 5 dakikada 92 gün, bir saatte 15 ay</li><li>50 herkese açık sentetik test, her dakika</li><li>Sınırsız yapay zekâ açıklaması ve durum sayfası</li></ul><a class="btn" href="/">Başlayın</a></div>
<div class="plan"><h3>Entreprise</h3><p class="price">Pro + 250 € KDV hariç</p><p class="unit">ayda</p><ul><li>Pro'daki her şey</li><li>Garantili yanıt süreli Fransızca destek</li><li>GDPR veri işleme sözleşmesi (DPA)</li><li>1 yıl saklanan denetim kaydı, özel veritabanı mümkün</li><li>Satın alma siparişi veya Fransız kamu idari havalesi</li><li>SAML SSO (hazırlanıyor)</li></ul><a class="btn ghost" href="mailto:contact@s33d.fr?subject=HYPHA%20Entreprise">Bize yazın</a></div>
</div>

Fiyatlara KDV dahil değildir. %20 Fransız KDV'si eklenir (2 € KDV hariç = 2,40 € KDV dahil); geçerli bir KDV numarasına sahip başka bir Avrupa Birliği ülkesindeki işletme için ters tahsil uygulanır.

> Pro'ya **Ayarlar › Plan ve faturalandırma** bölümünden, Stripe'ın sayfasında kartla çevrimiçi abone olun. Entreprise için bize yazın.

## Her plan şunları içerir

22 dilde kesinti açıklamaları, tek tıkla onarım, kullanıcılar, alarmlar (e-posta, webhook'lar, Slack, Teams ve diğer kanallar) ve kendi ajanlarınızın çalıştırdığı sınırsız sayıda sentetik test, SNMP, bulut bağlayıcıları, e-posta izleme, panolar ve durum sayfaları.

## Ayrıntılar

| | Libre | Découverte | Pro | Entreprise |
|---|---|---|---|---|
| Barındırma | kendi tesislerinizde (Docker Compose) | S33D, Fransa'da | S33D, Fransa'da | S33D, Fransa'da |
| KDV hariç fiyat | 0 € | 0 €, kredi kartı yok | ana makine başına ayda 2 €, taahhüt veya asgari tutar yok; yıllık planda ana makine başına ayda 1,50 € (ana makine başına yılda 18 €, −%25) | Pro + ayda 250 € |
| Ana makineler (ajanlar) | sınırsız | 5 | kullanıma dayalı | kullanıma dayalı |
| Bir bağlayıcının okuduğu ağ cihazları (SNMP) ve bulut kaynakları | sınırsız | 10 | her biri için ayda 0,50 € | her biri için ayda 0,50 € |
| Metrikler | siz belirlersiniz | tam çözünürlükte 1 gün, 5 dakikada 30 gün | tam çözünürlükte 15 gün, 5 dakikada 92 gün, bir saatte 15 ay | Pro gibi |
| Günlükler ve izler | siz belirlersiniz | günde 500 MB (günlükler ve izler birlikte), 3 gün saklanır | dahil: ana makine başına ayda 10 GB günlük ve 5 GB iz, çalışma alanında birleştirilir, 15 gün saklanır; bunun ötesinde GB başına 0,10 € | Pro gibi |
| Günlüklerin ve izlerin uzatılmış saklanması | siz belirlersiniz | hayır | 30 gün: GB başına +0,05 €; 90 gün: GB başına +0,15 € | Pro gibi |
| Herkese açık sentetik testler (S33D'den çalıştırılan) | sınırsız | 10 test, en az 5 dk aralık | çalışma alanı başına 50 test, en az 1 dk aralık; bunun ötesinde 10.000 çalıştırma başına 1 € | Pro gibi |
| Özel sentetik testler (ajanlarınızın çalıştırdığı) | sınırsız | sınırsız | sınırsız | sınırsız |
| Yapay zekâ açıklamaları ve olay sonrası incelemeler (S33D modeli) | sizin modeliniz | ayda 30 | sınırsız, makul kullanım | sınırsız |
| SMS bildirimleri | hayır | hayır | tanesi 0,10 € (yakında) | tanesi 0,10 € (yakında) |
| Kullanıcılar, alarmlar, tek tıkla onarım | sınırsız | sınırsız | sınırsız | sınırsız |
| Durum sayfaları | sınırsız | 1 | sınırsız | sınırsız |
| Ekstralar | | | | SAML SSO (hazırlanıyor), garantili yanıt süreli Fransızca destek, GDPR veri işleme sözleşmesi (DPA), 1 yıl saklanan denetim kaydı, özel veritabanı mümkün, satın alma siparişi veya Fransız kamu idari havalesiyle ödeme |

## İndirimler

- **Kar amacı gütmeyen kuruluşlar, eğitim, araştırma**: Pro'da %50 indirim, yani ana makine başına ayda KDV hariç 1 €, yıllık planda 0,75 €. [contact@s33d.fr](mailto:contact@s33d.fr) adresine, belgeyle birlikte başvurulur.
- **Yerel yönetimler**: Pro fiyatı; Fransız kamu idari havalesiyle ödeme mümkündür.

## Fatura nasıl hesaplanır

- **Gerçek kullanım**: bir ana makine ay boyunca saat başına sayılır, tepe değere göre değil. Otuz günün on gününde var olan bir sunucu, bir ana makine-ayın üçte biri sayılır.
- **Aylık, taahhütsüz**: dönem ayın 1'inden son gününe kadar sürer; kullanım ay sonunda faturalandırılır.
- **Yıllık**: taahhüt edilen ana makine sayısı, yıl için peşin ödenir; taahhüdü aşan ana makineler aylık fiyattan faturalandırılır.
- **Hiçbir şey sessizce faturalandırılmaz**: Découverte'de ulaşılan bir sınır, onu aşan şeyi reddeder ve size bildirir. Ücretli bir plana geçmeden hiçbir şey faturalandırılmaz.
- **İptal**: istediğiniz zaman; abonelik geçerli dönemin (veya yıllık taahhüdün) sonunda biter, ardından çalışma alanı Découverte'ye döner.

Örnek: ayın tamamında var olan 20 ana makine, ayda 200 GB'ın altında günlük ve her dakika 10 test, Pro'da: ayda KDV hariç 40 € (KDV dahil 48 €), yıllık planda ayda KDV hariç 30 €.

Tüm kurallar [satış koşullarında](/tr/terms/); faturalandırmanın nasıl işlediği [belgelerde](/tr/docs/plans-and-billing/) anlatılır. Sorularınız için: [SSS](/tr/faq/).
