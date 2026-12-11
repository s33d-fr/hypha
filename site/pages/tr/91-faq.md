---
id: faq
kind: page
path: /tr/faq/
title: HYPHA hakkında sık sorulan sorular
updated: 2026-11-19
description: "HYPHA hakkında sık sorulan sorulara yanıtlar: fiyat, planlar, veri barındırma, ajan, güvenlik, yapay zekâ, kendi sunucunuzda barındırma, iptal."
lead: En sık sorulan sorulara kısa yanıtlar. Ayrıntılar belgelerde.
---
## Ürün

### HYPHA nedir?

HYPHA, S33D'nin izleme platformudur: sunucu metrikleri, günlükler, izler, ağ, bulutlar, alarmlar ve durum sayfaları tek bir yerde. Bir kesintinin olası nedenini kanıtlarıyla, sizin dilinizde söyler, ardından tek tıkla onayladığınız onarımı önerir.

### Neleri izleyebilir?

Linux ve Windows sunucuları, Docker kapsayıcıları, Kubernetes kümeleri, veritabanları (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), web ve posta sunucuları, SNMP üzerinden anahtarlar, NAS'lar, yazıcılar ve UPS'ler, AWS, Azure, Google Cloud, OVHcloud ve Scaleway hesapları, vSphere, Proxmox, Hyper-V ve KVM hipervizörleri, sentetik testlerle siteler ve API'ler ve OpenTelemetry ile uygulamalarınız.

### HYPHA mevcut araçlarımızın yerini alır mı?

HYPHA altyapı izlemeyi, günlükleri, izleri, sentetik testleri, alarmları, olayları (incident) ve durum sayfalarını kapsar. Metrik adları Datadog kurallarını izler ve OpenTelemetry ile StatsD alır: panolarınız ve enstrümante edilmiş uygulamalarınız kendilerine çabuk yer bulur.

### Hangi dillerde?

Arayüz, belgeler ve kesinti açıklamaları 22 dilde bulunur.

## Fiyatlar ve planlar

### HYPHA ücretsiz mi?

Evet, iki şekilde: **Libre** planı (sunucunuzdaki yazılım, sınırsız) ve **Découverte** planı (S33D tarafından barındırılır, 5 ana makine, kredi kartı yok). **Pro** planı ana makine başına ayda KDV hariç 2 €, yıllık planda 1,50 € tutar. Bkz. [fiyatlar](/tr/pricing/).

### Ana makineler nasıl sayılır?

Gerçek kullanıma göre, saat başına, ay boyunca; tepe değere göre değil. Otuz günün on gününde çalışan bir sunucu, bir ana makine-ayın üçte biri sayılır. Bir bağlayıcının okuduğu bir SNMP cihazı veya bir bulut kaynağı, Pro'da ayda KDV hariç 0,50 € tutar.

### Bir Découverte sınırına ulaştığımda ne olur?

Sınırı aşan şey reddedilir ve arayüz size bildirir: altıncı ana makine saklanmaz, 500 MB'ın ötesindeki günlükler UTC gece yarısına kadar reddedilir, açıklamalar ayın 1'inde geri gelir. Ücretli bir plana geçmeden hiçbir zaman hiçbir şey faturalandırılmaz.

### Taahhüt var mı?

Aylık planda yok: istediğiniz zaman durdurursunuz, abonelik geçerli ayın sonuna kadar sürer. Yıllık plan, %25 indirim karşılığında bir yıl için bir ana makine sayısını taahhüt eder, peşin ödenir.

### Fiyatlar KDV'li mi, KDV'siz mi?

KDV'siz. %20 Fransız KDV'si eklenir; geçerli bir KDV numarasına sahip başka bir Avrupa Birliği ülkesindeki işletme için ters tahsil uygulanır.

### İndirim var mı?

Evet: kar amacı gütmeyen kuruluşlar, eğitim ve araştırma için belgeyle birlikte Pro'da %50 indirim. Yerel yönetimler Pro fiyatını öder ve Fransız kamu idari havalesiyle ödeyebilir.

### Nasıl ödeme yapılır?

Kartla, Stripe'ın güvenli sayfasında. S33D banka bilgilerinizi hiçbir zaman görmez. Entreprise planı satın alma siparişlerini ve Fransız kamu idari havalelerini kabul eder.

## Veriler ve güvenlik

### Verilerim nerede barındırılıyor?

S33D'nin kendi altyapısında, Fransa'da. Yapay zekâ açıklamaları S33D'nin sunucularında yazılır: hiçbir şey bir yapay zekâ sağlayıcısına gitmez. Kendi sunucunuzda barındırırken hiçbir şey sunucunuzdan çıkmaz.

### Verilerim ne kadar süre saklanıyor?

Plana bağlıdır: Découverte'de günlükler ve izler 3 gün, metrikler 30 gün; Pro'da günlükler ve izler 15 gün (seçenek olarak 30 veya 90 gün), metrikler bir saatlik çözünürlükte 15 aya kadar. Bkz. [gizlilik politikası](/tr/privacy/).

### Ajan güvenli mi?

Hiçbir bağlantı noktası açmaz: verilerini HTTPS üzerinden gönderir ve sunucuyu kendisi yoklar. Güncellemeleri imzalıdır ve doğrulanır. Bağlayıcılar salt okunur hesaplar kullanır. Onarımlar varsayılan olarak kapalıdır; açıkken yalnızca sizin izin verdiğiniz adlandırılmış işlemleri geçirir. Bkz. [Güvenlik](/tr/docs/security/).

### Hassas veri göndermekten kaçınabilir miyiz?

Evet. `secrets` maskeleme kuralı belirteçleri, parolaları ve anahtarları varsayılan olarak, yazılmadan önce günlüklerden kaldırır. Diğer kurallar (kartlar, IBAN'lar, e-posta adresleri, telefon numaraları, IP adresleri, sosyal güvenlik numaraları) tek tıkla açılır. Hariç tutma filtreleri satırların tamamını atar ve ajana bazı satırları asla göndermemesi söylenebilir.

### Bulutlarımıza yönetici erişimi vermemiz gerekir mi?

Hayır. Her bağlayıcı olabilecek en küçük okuma iznini ister: Azure'da Reader rolü, Google'da `compute.viewer`, AWS'de birkaç `Describe` işlemi, OVHcloud'da `GET` istekleri.

## Yapay zekâ ve onarım

### Kesinti açıklaması nasıl çalışır?

Bir alarmda, bir ana makinede, bir günlük satırında veya bir izde HYPHA günlükleri, metrikleri, kontrolleri, olayları ve süreçleri toplar; ardından S33D'nin modeli neler olduğunu, olası nedeni kanıtlarıyla, çözümü ve tekrarının nasıl önleneceğini anlatır. 10 ila 90 saniye bekleyin.

### Yapay zekâ sunucularımda kendi başına işlem yapar mı?

Hayır. Adlandırılmış bir işlem önerir (örneğin bir hizmeti yeniden başlatmak). Bir insan tek tıkla onaylar ve ajan onu yalnızca ana makinenin yapılandırması izin veriyorsa çalıştırır.

## Kurulum

### Ajanı nasıl kurarım?

Linux veya Windows'ta, **Ayarlar › Ajanı kurun** bölümünde verilen tek bir komutla. Ayrıca `.deb` ve `.rpm` paketleri ve bir Docker imajı vardır. Bkz. [Başlarken](/tr/docs/getting-started/).

### Ajan sunucularımı yavaşlatır mı?

Bir çekirdeğin yüzde birinden azını ve 60 MB'tan az belleği hedefler, düşük öncelikte çalışır ve kontrolden çıkması durumunda systemd ona üst sınır koyar.

### HYPHA'yı kendimiz barındırabilir miyiz?

Evet, Docker Compose ile: bu Libre planıdır, ücretsiz ve sınırsız. Bkz. [Kendi sunucunuzda barındırma](/tr/docs/self-hosting/).

## Hesap

### Nasıl durdururum?

**Ayarlar › Plan ve faturalandırma** bölümünden Découverte'ye dönün: abonelik dönemin sonunda biter. Hesabınızı ve verilerinizi silmek için [contact@s33d.fr](mailto:contact@s33d.fr) adresine yazın.

### Kiminle iletişime geçeyim?

S33D, [contact@s33d.fr](mailto:contact@s33d.fr) adresinde.
