---
id: privacy
kind: page
path: /tr/privacy/
title: HYPHA gizlilik politikası
updated: 2026-12-04
description: "S33D'nin HYPHA hizmetinde kişisel verileri nasıl işlediği: hesap ve faturalandırma verileri, müşterilerin izleme verileri, saklama süreleri, veri işleyenler, Fransa'da barındırma, ilgili kişilerin hakları."
lead: HYPHA, S33D tarafından kendi altyapısında, Fransa'da barındırılır. Bu sayfa hangi verileri, neden, ne kadar süreyle, kimlerle işlediğimizi ve haklarınızı nasıl kullanacağınızı anlatır. 4 Aralık 2026 tarihli sürüm. Bu Türkçe çeviri kolaylık sağlamak amacıyla sunulmuştur; Fransızca sürüm geçerlidir.
---

> Bu çeviri bilgi amaçlıdır. Yalnızca Fransızca sürüm hukuken bağlayıcıdır.

## 1. Verilerinizi kim işliyor

**S33D**, 1.000 € sermayeli bir Fransız SARL, Douai Ticaret ve Şirketler Sicili 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Fransa. Verilerinizle ilgili her soru için iletişim: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D iki sıfatla hareket eder:

| Veriler | S33D'nin rolü |
|---|---|
| Hesaplar, üyeler, faturalandırma, destek, güvenlik ve sitenin ve arayüzün ölçümü | **veri sorumlusu** |
| Müşterilerin gönderdiği izleme verileri (metrikler, günlükler, izler, envanter, olaylar) | veri sorumlusu olan müşteri adına **veri işleyen** |

Kendi sunucunuzda barındırırken (Libre planı) S33D hiçbir veri almaz: her şey müşterinin sunucusunda kalır.

## 2. S33D'nin veri sorumlusu olduğu veriler

| Veriler | Amaç | Hukuki dayanak | Saklama |
|---|---|---|---|
| Hesap: tanımlayıcı, e-posta adresi, ad, son oturum açma tarihi | erişimi oluşturmak ve güvenceye almak, çalışma alanlarına bağlamak | sözleşmenin ifası | hesap var olduğu sürece; talep üzerine silme; ya da S33D hesabınızı silmenizden sonraki 25 saat içinde |
| Çalışma alanları: üyelik, rol, davetler | bir çalışma alanı içindeki hakları yönetmek | sözleşmenin ifası | çalışma alanı var olduğu sürece; üyeliğiniz hesabınızla birlikte sona erer |
| Oturum: `__Host-hypha_session` çerezi, oturumun IP adresi ve tarayıcısı | oturumunuzu açık tutmak | sözleşmenin ifası | 7 gün |
| Denetim kaydı: yazar, işlem, nesne, tarih, IP adresi, tarayıcı | güvenlik, değişikliklerin kanıtı | meşru menfaat | 13 ay; hesabınızı sildiğinizde kayıtlarınızdan adınız, IP adresiniz ve tarayıcınız kaldırılır |
| Faturalandırma: şirket adı, fatura e-postası, ülke, KDV numarası, abonelik, kullanım, faturalar | ücretli planları faturalandırmak | sözleşmenin ifası, hukuki yükümlülük | muhasebe kayıtları için 10 yıl |
| Destekle yazışmalar | talepleri yanıtlamak | sözleşmenin ifası, meşru menfaat | son yazışmadan 3 yıl sonra |
| Sunucu teknik günlükleri: IP adresi, tarih, istenen sayfa, tarayıcı | hizmetin güvenliği ve düzgün işleyişi | meşru menfaat, hukuki yükümlülük | en fazla 1 yıl |
| Arayüz ölçümü: sayfa görüntülemeleri, yüklenme süreleri, JavaScript hataları, adres parametreleri olmadan | arayüzdeki yavaşlıkları ve hataları gidermek | meşru menfaat | 30 gün |

S33D hesabı, birkaç S33D hizmetinde oturum açmak için kullanılır. Google, Microsoft, Apple, Facebook veya GitHub ile oturum açmayı seçerseniz S33D o sağlayıcıdan yalnızca tanımlayıcınızı, doğrulanmış e-posta adresinizi ve adınızı alır; parolanıza hiçbir zaman erişemez.

S33D hiçbir veri satmaz ve bunları reklam amacıyla kullanmaz.

## 3. İzleme verileri

Müşterinin Hizmete gönderdiği veriler kişisel veri içerebilir: günlüklerdeki kullanıcı adları veya IP adresleri, e-posta adresleri, makine adları, iz öznitelikleri, RUM ile izlenen bir sitenin ziyaretçilerinin görüntülediği sayfaların adresleri. Bu veriler için:

- **müşteri veri sorumlusudur**: ne göndereceğini seçer, ilgili kişileri bilgilendirir ve taleplerini yanıtlar;
- **S33D veri işleyendir**: bu verileri yalnızca Hizmeti sunmak için, müşterinin yapılandırmasına göre, [satış koşullarının](/tr/terms/) 13. maddesi uyarınca işler; Entreprise planı imzalı bir veri işleme sözleşmesi içerir;
- açıklamalar ve olay sonrası incelemeler (post-mortem), S33D'nin yapay zekâ modeli tarafından, Fransa'daki kendi sunucularında yazılır. Modele gönderilen veriler hiçbir yapay zekâ sağlayıcısına gitmez ve bir modeli eğitmek için kullanılmaz;
- müşterinin gönderdiklerini sınırlamak için araçları vardır: gelişte maskeleme (`secrets` kuralı varsayılan olarak açık; kartlar, IBAN'lar, e-posta adresleri, telefon numaraları, genel IP adresleri, sosyal güvenlik numaraları seçime göre), hariç tutma filtreleri, ajanın herhangi bir gönderimden önce attığı satırlar.

### Saklama süreleri

Görüntüleme süresi plana bağlıdır; veriler ardından, son sütunda gösterilen düzenli veritabanı temizliği çalıştığında silinir.

| Veriler | Découverte | Pro ve Entreprise | En geç silinme |
|---|---|---|---|
| Günlükler ve izler | 3 gün | 15 gün; uzatılmış saklama seçeneğiyle 30 veya 90 gün | alımdan 16 gün sonra; seçenekle 31 veya 91 gün |
| Tam çözünürlüklü metrikler | 1 gün | 15 gün | 16 gün |
| 5 dakikalık metrikler | 30 gün | 92 gün | 93 gün |
| Bir saatlik metrikler | gösterilmez | 15 ay | 16 ay |
| Veritabanı sorguları (DBM) | 15 gün | 15 gün | 16 gün |
| İzlenen sitelerin RUM olayları | 30 gün | 30 gün | 31 gün |
| Süreçler, ağ bağlantıları, kapsayıcılar | 3 gün | 3 gün | 4 gün |
| Kontrol sonuçları | 30 gün | 30 gün | 31 gün |
| Sentetik test sonuçları | 92 gün | 92 gün | 93 gün |
| Olaylar ve alarm durum değişiklikleri | 13 ay | 13 ay | 14 ay |
| Donanım ve yazılım envanteri | her ana makinenin son raporu | her ana makinenin son raporu | ana makine veya çalışma alanı silindiğinde |

Çalışma alanı ayarları (izleyiciler, panolar, kanallar, olaylar) çalışma alanı var olduğu sürece saklanır. Sahibinin talebi üzerine çalışma alanı ve verileri, faturalandırma kayıtları saklı kalmak üzere, bu sürelerin dolması beklenmeden silinir.

S33D hesabınızı sildiğinizde HYPHA, normal koşullarda 25 saat içinde hesabınızı ve tek üyesi olduğunuz her çalışma alanını verileriyle birlikte siler. Paylaşılan bir çalışma alanı diğer üyelerinde kalır: tek sahibi sizseniz, en eski yönetici sahip olur; oluşturduğunuz API anahtarları silinir ve adresiniz olaylarda ve denetim kaydında tarafsız bir ifadeyle değiştirilir. Bildirim kanalları, çalışma alanının ayarladığı gibi kalır. Faturalama belgeleri 10 yıl boyunca şirket adı, fatura e-postası ve vergi numarası olmadan saklanır.

## 4. Alıcılar ve veri işleyenler

Veriler yalnızca Hizmet için ihtiyaç duyan S33D personeli tarafından ve çalışma alanı üyeleri tarafından rollerine göre erişilebilir. S33D aşağıdaki veri işleyenleri kullanır:

| Veri işleyen | Rol | Veriler | Yer |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | ücretli planların ödemesi ve faturalandırılması | fatura kimliği, e-posta, ülke, KDV numarası, ödeme yöntemi (Stripe'ta girilir), tutarlar | İrlanda; Avrupa Komisyonu'nun standart sözleşme maddeleriyle kapsanan, Amerika Birleşik Devletleri'ne olası aktarımlar |
| OVH SAS | S33D'nin iki posta aktarım sunucusunun barındırılması | bildirim ve rapor e-postaları (alıcı adresi, alarm içeriği) | Fransa |

Hizmetteki verileri başka hiçbir veri işleyen almaz: ne bir kitle ölçüm aracı, ne bir reklam ağı, ne de bir yapay zekâ sağlayıcısı. Yakında olarak duyurulan SMS bildirimleri, açılmadan önce bu listenin güncellenmesine yol açacaktır.

Müşterinin yapılandırdığı bildirim kanalları (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhook'lar) alarmları müşterinin talimatıyla alır; bunlar müşterinin kendi sağlayıcılarıdır. Aynı şekilde bulut bağlayıcıları, müşterinin belirlediği hesapları müşterinin kendi ajanlarından okur.

S33D, verileri yasal bir çerçevede talep eden makamlara açıklayabilir.

## 5. Barındırma ve aktarımlar

Hizmet ve verileri, S33D'nin kendi altyapısında, Fransa'da barındırılır. Avrupa Birliği dışına olası tek aktarımlar yukarıda açıklanan Stripe'ın aktarımları ve müşterinin Birliğin dışında yer alan bir bildirim kanalını seçerek tetiklediği aktarımlardır.

## 6. Güvenlik

S33D alışverişleri şifreler (HTTPS), API anahtarlarının yalnızca parmak izini saklar, her değişikliği denetim kaydına işler, verileri çalışma alanına göre ayırır ve [Güvenlik](/tr/docs/security/) sayfasında açıklanan önlemleri uygular. Hiçbir önlem tüm riski ortadan kaldırmaz: S33D, müşteriyi ilgilendiren her kişisel veri ihlalini gecikmeksizin müşteriye bildirir.

## 7. Çerezler ve tarayıcı depolaması

| Ad | Tür | Amaç | Süre |
|---|---|---|---|
| `__Host-hypha_session` (HTTPS olmayan, kendi sunucunuzda barındırılan bir sunucuda `hypha_session`) | çerez, zorunlu | arayüze oturum açma | 7 gün |
| `__Host-hypha_oidc` (HTTPS olmadan `hypha_oidc`) | çerez, zorunlu | S33D hesabıyla oturum açmayı korumak | 10 dakika |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | yerel depolama | seçilen dil, tema, menü ve yenileme | siz silene kadar |
| `hypha_rum_sid` | oturum depolaması | arayüz performansının ölçümü | 30 dakika hareketsizlik ve sekmenin kapatılması |

Reklam veya sosyal ağ çerezi yoktur. Stripe'ın ödeme sayfası, Stripe'ın politikasına tabi kendi çerezlerini yerleştirir.

Müşterinin kendi sitelerine yerleştirdiği RUM betiği çerez yerleştirmez; ziyaretçinin sekmesinde bir oturum tanımlayıcısı tutar (`sessionStorage`) ve adres parametrelerini varsayılan olarak kaldırır. Müşteri ziyaretçilerini bu ölçüm hakkında bilgilendirir.

## 8. Haklarınız

Erişim, düzeltme, silme, kısıtlama, taşınabilirlik ve itiraz hakkına ve ölümünüzden sonra verilerinizin akıbetine ilişkin talimat verme hakkına sahipsiniz. [contact@s33d.fr](mailto:contact@s33d.fr) adresine yazın; bir ay içinde yanıt veririz. Kimliğinizle ilgili bir şüphe varsa kimlik belgesi istenebilir.

İzleme verileri için önce HYPHA'yı kullanan müşteriyle iletişime geçin: veri sorumlusu odur. S33D aldığı her talebi müşteriye iletir.

Fransız veri koruma otoritesi CNIL'e (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)) veya ülkenizin otoritesine şikâyette bulunabilirsiniz.

## 9. Değişiklikler

Bu politika, özellikle yeni özelliklerle birlikte değişebilir. Sürüm tarihi sayfanın başındadır; önemli değişiklikler çalışma alanı sahiplerine e-postayla duyurulur.
