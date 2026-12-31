---
id: mobile
path: /tr/docs/mobile-app/
title: "Telefonunuzda HYPHA: yüklenebilir uygulama ve anlık bildirimler"
nav: Mobil uygulama
section: Uyarı ve müdahale
order: 47
updated: 2026-12-30
description: HYPHA'yı Android'de, iPhone'da (iOS 16.4 veya üzeri) ya da bir bilgisayarda uygulama olarak kurun, anlık bildirimleri etkinleştirin, bir alarm alın, nedeni okuyun ve bildirimden üstlenin.
lead: Mağazalardan ya da doğrudan tarayıcıdan bir nöbet uygulaması. HYPHA tarayıcıdan kurulur, telefonunuzda çalar, sorunu nedeninin açıklamasıyla birlikte açar ve tek dokunuşla üstlenilir.
---
## App Store veya Google Play'den

HYPHA uygulaması [App Store](https://apps.apple.com/app/id6844237104) (iPhone) ve [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android) üzerindedir. Sorunları, nedenlerini ve ana bilgisayarları gösterir, bir uyarıyı onaylar ve yalnızca telefonunuz için şifrelenmiş bildirimler alır. 1.1 sürümünden itibaren **Keşfet** sekmesi HYPHA'nızın diğer sayfalarını açar: metrikler, günlükler, izleyiciler, olaylar, panolar ve ayarlar.

İlk açılışta hypha.s33d.fr adresini bırakın veya kendi sunucunuzun adresini girmek için **Diğer sunucu** öğesine dokunun, ardından oturum açın. Bu sayfanın geri kalanı tarayıcıdan kurulumu anlatır.

## HYPHA'yı kurun

HYPHA arayüzü bir uygulama olarak kurulur: ana ekranda bir simge, kendi penceresi, doğrudan **Sorunlar** ekranında açılış, Sorunlar ve Olaylar için kısayollar (Android'de ve bilgisayarlarda simgeye uzun basın).

### Android

1. Chrome'da (veya Edge, Samsung Internet'te) https://hypha.s33d.fr adresini açın ve oturum açın.
2. **⋮** menüsü › **Uygulamayı yükle** (sürüme göre: **Ana ekrana ekle**). Tarayıcı önerdiğinde **Ayarlar › Profil** bölümündeki **HYPHA'yı kur** düğmesi aynı işi yapar.
3. HYPHA'yı simgesinden açın.

### iPhone ve iPad (iOS 16.4 veya üzeri)

iPhone ve iPad'de bildirimler yalnızca ana ekrana eklenmiş uygulamada çalışır, bir Safari sekmesinde çalışmaz.

1. https://hypha.s33d.fr adresini **Safari**'de açın.
2. **Paylaş** düğmesi › **Ana Ekrana Ekle** › **Ekle**.
3. HYPHA'yı yeni simgeden açın, oturum açın, ardından bildirimleri etkinleştirin (aşağıda).

### Bilgisayar

Chrome veya Edge'de kurulum simgesi adres çubuğunun sonunda görünür (veya menü › **HYPHA'yı yükle**). Masaüstündeki Firefox ve Safari da kurulum yapmadan bir sekmede anlık bildirim alır.

## Bir cihazda bildirimleri etkinleştirin

**Ayarlar › Profil** bölümünde, **Bu cihazdaki anlık bildirimler** bloğunda:

1. **Bu cihazda bildirimleri etkinleştir**: tarayıcı izin ister; kabul edin.
2. **Test gönder**: birkaç saniye içinde bir “HYPHA · test bildirimi” gelir.

**Cihazlarım** hesabınıza abone olan cihazları listeler (son başarılı gönderim, son hata); **Kaldır** bir cihazın aboneliğini sonlandırır. Kişi başına en fazla on cihaz. Bir cihaz bir kişiye aittir, bir çalışma alanına değil: o kişiyi adıyla anan her çalışma alanının kanallarını alır. HYPHA'dan **oturumu kapatmak** cihazın aboneliğini sonlandırır; böylece paylaşılan bir cihaz artık alarmlarınızı almaz.

Bildirimler bir kez reddedildiyse tarayıcı yeniden sormaz: bunlara site ayarlarından (adres çubuğundaki asma kilit veya telefonun Ayarlar › Bildirimler bölümü) izin verin, sonra profilinize dönün.

## “Anlık bildirimler” kanalı

Bir yönetici kanalı **Ayarlar › Bildirim kanalları** › **Yeni kanal** bölümünde, **Anlık bildirimler** türüyle oluşturur:

- **Çalışma alanının tüm üyeleri** veya **Seçili üyeler**;
- her alıcı, etkinleştirdiği cihazlarda alır; çalışma alanından çıkarılan bir üye artık hiçbir şey almaz;
- kanalı diğer kanallar gibi izleyicilere (veya yükseltmelere) bağlayın; **Test gönder**, testin kaç cihaza gittiğini söyler.

## Bildirim

- **Başlık**: durum, öncelik ve izleyici, örneğin “Alarm · P1 · Disk neredeyse dolu”; bir hatırlatma, bir yükseltme veya dalgalanan bir izleyici bunu önce belirtir.
- **Metin**: ana makine ve izleyicinin iletisi (en fazla 400 karakter).
- **Bildirime dokunmak** HYPHA'yı **Sorunlar** ekranında, sorunun çalışma alanında, S33D'nin yapay zekâsının yaptığı **neden açıklamasıyla** birlikte açar (çalışma alanı için etkinse).
- **Üstlen** (Android ve bilgisayarlar), uygulamayı açmadan sorunu tarayıcınızın oturumuyla üstlenir: bildirime hiçbir belirteç konmaz. Çalışma alanında en az **üye** rolüne ihtiyacınız vardır. Oturumunuzun süresi dolduysa bildirim bunu söyler: HYPHA'yı açın, yeniden oturum açın, ardından üstlenin. iPhone ve iPad bu bildirimlerde düğme göstermez: bildirime dokunun, ardından **Sorunlar** ekranında üstlenin.
- OK durumuna dönüş alarm bildiriminin yerini alır; bir hatırlatma cihazı yeniden çaldırır.

## Gizlilik ve sınırlar

- İleti, cihazdan ayrılmadan önce cihaz için şifrelenir (RFC 8291): tarayıcının anlık bildirim hizmeti (Chrome ve Android için Google, Apple, Mozilla, Microsoft) onu okuyamadan taşır.
- Anlık bildirim hizmeti, cihaz çevrimdışıyken bir iletiyi 24 saat saklar. Bu sürede bir alarm ve düzelmesi gerçekleşirse yalnızca son durum teslim edilir.
- Android'de güvenilir nöbet için pil tasarrufunun tarayıcıyı kısıtlamaması gerekir (Ayarlar › Uygulamalar › Chrome › Pil › Kısıtlanmamış).
- Ağ yoksa uygulama bir “HYPHA çevrimdışı” sayfası gösterir; cihazda hiçbir veri tutmaz, yalnızca her HYPHA güncellemesinde yenilenen arayüz dosyalarını saklar.

## Kendi sunucunuzda barındırma

Anlık bildirimler, sunucunuza özgü bir VAPID anahtarı gerektirir:

```bash
docker compose exec api python -m hypha vapid-key
```

Yazdırılan satırı (`HYPHA_VAPID_PRIVATE_KEY=…`) `.env` dosyasına ekleyin, ardından `docker compose up -d` çalıştırın. Bu anahtarı değiştirmek, her kullanıcıyı cihazlarında bildirimleri yeniden etkinleştirmeye zorlar. `HYPHA_VAPID_SUBJECT` (isteğe bağlı), işletmecinin iletişim bilgisini anlık bildirim hizmetlerine verir (`mailto:` veya `https:`); varsayılan olarak HYPHA'nın herkese açık adresi.

Arayüz, cihazların güvendiği bir sertifikayla HTTPS üzerinden sunulmalıdır (kendinden imzalı bir sertifika service worker'ı engeller) ve sunucu tarayıcıların anlık bildirim hizmetlerine HTTPS üzerinden ulaşabilmelidir (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
