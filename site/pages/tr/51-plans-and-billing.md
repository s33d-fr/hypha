---
id: billing
path: /tr/docs/plans-and-billing/
title: Planlar, sınırlar ve faturalandırma
nav: Planlar ve faturalandırma
section: Yönetim
order: 51
updated: 2026-11-19
description: Bir HYPHA planı seçin ve değiştirin; Découverte sınırlarını, Pro'nun kullanıma dayalı faturalandırmasını, yıllık taahhüdü, KDV'yi, faturaları ve Découverte'ye dönüşü anlayın.
lead: Ayarlar › Plan ve faturalandırma sayfası planınızı, sınırlarınızı, kullanımınızı ve dönem tahminini gösterir. Fiyatlar Fiyatlandırma sayfasındadır.
---
{{video:7-formule-et-consommation}}

## Planlara kısa bakış

| Plan | Kimin için | KDV hariç fiyat |
|---|---|---|
| Libre | kendi sunucunuzda barındırma, sınırsız | 0 € |
| Découverte | barındırılan hizmet, denemek veya küçük bir filo için | 0 €, kredi kartı yok |
| Pro | barındırılan hizmet, kullanıma dayalı | ana makine başına ayda 2 €, yıllık planda 1,50 € |
| Entreprise | Garantili destek ve bir GDPR sözleşmesiyle Pro | Pro + ayda 250 € |

Her plan [Fiyatlandırma](/tr/pricing/) sayfasında, sözleşme kuralları ise [satış koşullarında](/tr/terms/) ayrıntılı olarak anlatılır.

## Plan ve faturalandırma sayfası

**Ayarlar › Plan ve faturalandırma** şunları gösterir:

- planınız, abonelik durumu, geçerli dönem, uygulanan KDV, seçilen saklama süresi;
- **Sınırlar ve kullanım**: son saatte etkin olan ana makineler ve cihazlar, bugün alınan günlükler ve izler, S33D'den çalıştırılan testler, durum sayfaları, bu ayki açıklamalar;
- son 24 saatte bir sınır nedeniyle **reddedilen ana makineler**;
- faturayla aynı şekilde hesaplanan **geçerli dönem tahmini** ve Découverte'de, kullanımınızla Pro'nun bu ay ne kadara mal olacağı.

Planı yalnızca çalışma alanının **sahibi** seçer ve faturalandırmayı yönetir.

## Bir Découverte sınırına ulaşıldığında

HYPHA hiçbir zaman sessizce ücret almaz: ulaşılan bir sınır, onu aşan şeyi reddeder, bunu bildirir ve hiçbir şey faturalandırmaz.

| Sınır | Ne olur |
|---|---|
| 5 etkin ana makine | zaten var olan ana makineler yerini korur; bir ana makine daha reddedilir ve verileri saklanmaz. Bir saat sessiz kalan ana makine yerini boşaltır. |
| 10 cihaz veya bulut kaynağı | aynı kural |
| Günde 500 MB günlük ve iz | gönderimler UTC gece yarısına kadar reddedilir; reddedilen satırlar sayılır |
| S33D'den çalıştırılan 10 test, en fazla 5 dakikada bir | bir test daha oluşturmak reddedilir; ajanlarınızın çalıştırdığı bir test sınırlı değildir |
| Ayda 30 yapay zekâ açıklaması | ayın 1'inde yeniden kullanılabilir |
| 1 durum sayfası | bir sayfa daha oluşturmak reddedilir |

Arayüzdeki bir uyarı şeridi ve ajana döndürülen ileti hangi sınıra ulaşıldığını söyler. Ajan bunun üzerine reddedilen gönderimi saklamadan bırakır, böylece arabelleğini doldurmaz.

Découverte'de saklama: günlükler ve izler 3 gün görünür, metrikler tam çözünürlükte 1 gün ve 5 dakikalık çözünürlükte 30 gün.

## Hizmet koruma üst sınırları

Plan sınırlarına ek olarak, Découverte planındaki bir çalışma alanının, paylaşılan hizmeti koruyan günlük üst sınırları (UTC günü) vardır: bunlar ölçülen en büyük çalışma alanının en az on katı üzerinde belirlenmiştir ve normal kullanım bunlara yaklaşmaz. Ana makine başına ödenen Pro ve Entreprise planlarında bunlar yoktur; S33D'nin iç planında ve kendi sunucunuzda barındırmada da yoktur.

| Sinyal | Günlük üst sınır |
|---|---|
| Metrik noktaları | 450 milyon |
| Kontrol sonuçları | 30 milyon |
| Olaylar | 1 milyon |
| Süreç satırları | 30 milyon |
| Ağ bağlantısı satırları | 50 milyon |
| Kapsayıcı satırları | 20 milyon |
| Envanter paketleri | 5 milyon |
| Veritabanı sorguları (DBM) | 2 milyon |
| RUM olayları | çalışma alanı başına 20 milyon, uygulama başına 5 milyon |
| Etkin metrik serileri (24 saatte görülen) | 200.000 |

Ulaşılan bir üst sınır, o sinyalin gönderimlerini UTC gece yarısına kadar reddeder (ajanın bıraktığı 402 yanıtı), bunları sayar, çalışma alanına bir olay yazar ve **Ayarlar › Plan ve faturalandırma** bölümünde bir uyarı şeridi gösterir. Seri üst sınırında yalnızca yeni seriler reddedilir: bilinen seriler devam eder. Plan ne olursa olsun, her alım anahtarı ayrıca dakikada ve hizmet süreci başına 6.000 istekle sınırlıdır (ajanın daha sonra yeniden gönderdiği 429 yanıtı). Bir üst sınır normal kullanımınıza engel oluyorsa [contact@s33d.fr](mailto:contact@s33d.fr) adresine yazın.

## Pro'ya geçiş

1. **Ayarlar › Plan ve faturalandırma › Pro'yu seç**.
2. Aylık faturalandırmayı (taahhütsüz) veya yıllık faturalandırmayı (taahhüt edilen ana makine sayısı, peşin ödenir) seçin.
3. Fatura e-postasını, ülkeyi ve bir işletme için şirket adını ve AB KDV numarasını girin.
4. Ödeme Stripe'ın güvenli sayfasında yapılır. Plan, Stripe ödemeyi onaylar onaylamaz etkinleşir.

## Pro nasıl faturalandırılır

- **Gerçek kullanıma göre ana makineler**, tepe değere göre değil saat başına sayılır: ayın yarısı boyunca var olan bir ana makine yarım ana makine-ay sayılır.
- **Ağ cihazları ve bulut kaynakları**: her biri için ayda KDV hariç 0,50 €, bunlar da saat başına sayılır.
- **Günlükler ve izler**: ana makine başına ayda 10 GB günlük ve 5 GB iz dahildir, çalışma alanında birleştirilir; bunun ötesinde alınan GB başına KDV hariç 0,10 €.
- **Uzatılmış saklama** (seçenek): 30 gün (alınan GB başına +0,05 € KDV hariç) veya 90 gün (alınan GB başına +0,15 € KDV hariç), seçimin yapıldığı günden itibaren alınan günlükler ve izler için.
- **S33D'den çalıştırılan testler**: 50 test dahildir; bunun ötesinde 10.000 çalıştırma başına KDV hariç 1 €.
- Aylık dönem ayın 1'inden son gününe kadar sürer. Kullanım her saat Stripe'a gönderilir; ayın faturası toplamı alır.
- **Yıllık**: taahhüt edilen ana makineler peşin ödenir (ana makine başına yılda KDV hariç 18 €); taahhüdü aşan saatler aylık fiyatı izler.

## KDV ve faturalar

- Fiyatlara KDV dahil değildir. Fransız KDV'si %20.
- Başka bir Avrupa Birliği ülkesindeki, geçerli bir KDV numarasına sahip işletme (Stripe tarafından VIES ile kontrol edilir): ters tahsil, faturanın altında belirtilir.
- Faturalar ve ödeme yöntemi: Stripe'ın portalını açan **Ödeme ve faturalar** düğmesi.
- HYPHA banka bilgilerinizi hiçbir zaman görmez.

## İndirimler

- Kar amacı gütmeyen kuruluşlar, eğitim, araştırma: Pro ana makinelerinde %50 indirim; belgeyle birlikte S33D'ye başvurulur, S33D indirimi çalışma alanınıza uygular.
- Yerel yönetimler: Pro fiyatı, Fransız kamu idari havalesiyle ödeme mümkündür.

## Değiştirin veya durdurun

- **Entreprise'a geçiş**: aylık KDV hariç 250 € ücret, geçerli ay için orantılı olarak eklenir. **Pro'ya dönüş** bunu orantılı bir alacakla kaldırır.
- **Découverte'ye dönüş**: abonelik geçerli dönemin (veya yıllık taahhüdün) sonunda biter. Dönemin kullanımı yine faturalandırılır, ardından Découverte sınırları geçerli olur.
