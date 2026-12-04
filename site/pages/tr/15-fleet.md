---
id: fleet
path: /tr/docs/fleet/
title: Ajan filosu ve imzalı güncellemeler
nav: Filo ve güncellemeler
section: Ajanı kurun
order: 15
updated: 2026-11-19
description: Her ajanın sürümünü ve durumunu izleyin, tüm filoyu arayüzden imzalı ve doğrulanmış ikili dosyalarla güncelleyin.
lead: Arayüzde bir hedef sürüm seçin; her ajan, ikili dosyanın imzasını denetledikten sonra kendini günceller.
---
## Ajanlar sayfası

**Ayarlar › Ajanlar** her ajanı listeler: ana makine, sürüm (geride kalanlar renklendirilir), sistem, son temas, her toplayıcının ve entegrasyonun durumu, yetenekler (eylemler, özel sentetik testler, otomatik güncelleme, SNMP cihazları) ve son hata.

## Denetim kanalı

Ajan sunucuyu her 30 saniyede bir sorgular (`control.interval`). Hedef sürümünü, onaylanmış eylemleri ve kendisine atanmış sentetik testleri okur. Sunucu ajana asla bağlanmaz: makinelerinizde hiçbir bağlantı noktası açılmaz.

## Bir filoyu güncelleme

1. İlgili ajanların yapılandırmasında `auto_update: true` ayarlayın.
2. **Ayarlar › Ajanlar** sayfasında bir ajanı, birkaçını veya bir sistemin tüm filosunu seçin, ardından hedef sürümü seçin.
3. Durumu canlı izleyin: indirme, doğrulama, kurulum, ardından sonraki temasta yeni sürüm.

Her güncellemede ajan şunları yapar:

1. `SHA256SUMS` dosyasını ve imzası `SHA256SUMS.sig` dosyasını `<url>/install/` adresinden indirir;
2. **ed25519** imzasını, ajana gömülü açık anahtarla denetler;
3. platformuna uygun ikili dosyayı indirir ve SHA-256 toplamını denetler;
4. sürümünü ve geçerli yapılandırmayı denetlemek için yeni ikili dosyayı çalıştırır;
5. kurar, ardından yeniden başlar: Linux'ta systemd üzerinden, Windows'ta ayrık bir süreçle.

Eksik veya hatalı bir imza her şeyi durdurur: ajan ikili dosyasını korur ve başarısızlığı bildirir. İmzalı `SHA256SUMS` içinde `version.txt` bulunmalıdır: bu satırı içermeyen bir sürüm reddedilir. Bir başarısızlık bir saat sonra, en fazla üç kez yeniden denenir.

Otomatik güncellemeler asla eski bir sürüme dönmez: çalışan sürümden düşük bir hedef reddedilir (Güncelleme sütununda “downgrade refused”). Geri dönmek için o sürüme yönelik **Ajanı güncelle** eylemini önerin ve onaylayın.

Hedef sürüm belirlemek, arayüzde açılmış bir oturum gerektirir: bir uygulama anahtarı reddedilir (403).

Linux'ta `/usr` ajan için salt okunur kalır: doğrulanmış ikili dosyayı `/var/lib/hypha` altında hazırlar, birimin bir sonraki başlatılışında imza yeniden denetlenir ve ikili dosya kurulur.

Bir kapsayıcıda ajan kendini asla güncellemez: imaj sürümünü değiştirin.

## Antivirüs ve otomatik güncellemeler

Yeni bir sürümü kurmadan önce ajan, indirilen ikili dosyayı bir kez çalıştırır (`version`, ardından `check-config`). Bazı antivirüs ürünleri, bilinmeyen bir yürütülebilir dosyanın bu ilk çalıştırılmasını bekletir (Norton 360'ta yaklaşık bir dakika), reddeder (“Access denied”) veya dosyayı karantinaya alır.

Ajan en çok 3 dakika bekler. Bundan sonra ya da çalıştırma reddedilirse ikili dosyasını korur ve tam iletiyle birlikte **antivirüs tarafından engellendi** durumunu (kod `blocked_by_security_software`) bildirir. Ajanlar sayfası bunu, etkilenen ajanların listesiyle birlikte en üstte gösterir.

Çözüm, şunlardan biri:

1. antivirüste `C:\ProgramData\Hypha\update\` klasörüne izin verin (Linux'ta `/var/lib/hypha/update/`: `noexec` bağlama, SELinux veya fapolicyd);
2. ya da antivirüs onu tanısın diye yeni ikili dosyayı bir kez yönetici olarak çalıştırın.

Ardından **HyphaAgent** hizmetini yeniden başlatın: yeni bir deneme, saati beklemeden sonraki temasta başlar. Aksi halde ajan bir saat sonra, en fazla üç kez yeniden dener.

## Her ajanın kendi kimliği

İlk temasında her ajan, sunucudan yalnızca kendisine ait bir sır alır. Bunu durum klasöründe saklar (`/var/lib/hypha/agent_secret`, yalnızca root okuyabilir; Windows'ta `C:\ProgramData\Hypha\agent_secret`, yalnızca SYSTEM ve Administrators) ve her istekte sunar. Sunucu yalnızca parmak izini saklar. Ajan sırrı bir kez sunduktan sonra sunucu, tanımlayıcısını taşıyan ancak bu sır olmayan her isteği reddeder: alım anahtarına sahip başka bir makine artık onun kimliğine bürünemez veya eylemlerini alamaz. Bir ajan artık sırrını sunmadan kuruluş değiştirmez.

Durum klasörünü kaybetmiş, yeniden kurulmuş bir ajan reddedilir (son hatasında “agent identity refused”). Onu Ajanlar sayfasında seçin, ardından **Kimliği sıfırla** (yönetici, açık oturum): sonraki temasta yeni bir sır alır.

0.15 ve daha eski ajanların kendi sırrı yoktur ve eskisi gibi çalışmaya devam eder.

## Kendi sunucunuzda barındırma

Kendi sunucunuzda barındırma paketi, imzalı ikili dosyaları ve imzalarını sunucunuzda `/install/` altında sunar: ajanlarınız S33D'ye ulaşmadan, kendi tesislerinizden güncellenir.
