---
id: accounts
path: /tr/docs/accounts-and-roles/
title: Hesaplar, roller, anahtarlar ve denetim kaydı
nav: Hesaplar ve roller
section: Yönetim
order: 50
updated: 2026-11-19
description: Bir HYPHA çalışma alanının üyelerini, rollerini, alım ve uygulama anahtarlarını ve denetim kaydını yönetin.
lead: Dört rol, iki tür anahtar ve her değişikliğin kaydı.
---
## Çalışma alanları ve oturum açma

- hypha.s33d.fr üzerinde bir S33D hesabıyla oturum açarsınız (tek oturum açma). Bir hesap birkaç çalışma alanına ait olabilir; ekranın üstündeki seçici aralarında geçiş yapar.
- Kendi sunucunuzda barındırırken hesaplar yereldir (kullanıcı adı ve parola) ve bir OpenID Connect oturum açma yöntemi eklenebilir.
- Bir oturum 7 gün sürer.

## Roller

| Rol | Yapabilir |
|---|---|
| Okuyucu (`viewer`) | her şeyi görmek, açıklama istemek |
| Üye (`member`) | ayrıca: izleyiciler, panolar, kesinti süreleri, olaylar (incident), görünümler, sentetik testler, SLO'lar, raporlar, bir işlem önermek |
| Yönetici (`admin`) | ayrıca: kanallar, anahtarlar, üyeler, günlük maskeleme, filo, işlem onayı, durum sayfaları, panoların herkese açık paylaşımı |
| Sahip (`owner`) | her şey; yalnızca bir sahip başka bir sahip atayabilir |

## Davet edin

**Ayarlar › Üyeler**: bir e-posta adresi ve bir rol. Davet, kişi bu adresle oturum açtığında etkinleşir. Bir yönetici bir rolü istediği zaman değiştirebilir ya da bir üyeyi çıkarabilir.

## Anahtarlar

**Ayarlar › API anahtarları**:

| Anahtar | Kullanım amacı | Başlık |
|---|---|---|
| Alım | veri göndermek: ajanlar, OpenTelemetry | `X-Hypha-Api-Key` (OTLP için `Authorization: Bearer`) |
| Uygulama | arayüzün API'sini bir betikten çağırmak | `X-Hypha-App-Key` |

- Bir anahtar `hph_` ile başlar, ardından 40 karakter gelir. Yalnızca oluşturulurken bir kez gösterilir: HYPHA yalnızca parmak izini saklar.
- Bir uygulama anahtarı, onu oluşturan kişinin rolüyle işlem yapar.
- Bir alım anahtarı arayüzün API'sini açmaz.
- Bir anahtar tek tıkla iptal edilir; onu kullanan ajanlar hemen reddedilir. Değiştirmek için yenisini oluşturun, kurun (yeniden kurulumda `HYPHA_FORCE_CONF=1`), ardından eskisini iptal edin.

## Denetim kaydı

**Ayarlar › Denetim** (yönetici): arayüz veya API üzerinden yapılan her yazma işlemi kayda girer: oluşturma, değiştirme, silme, onaylama (acknowledge), kesinti süresi, bir işlemin onaylanması veya reddedilmesi, test gönderimi, anahtar yenileme, oturum açma, oturum kapatma. Her biri için: tarih, yazar, nesne, özet, önceki ve sonraki durum, IP adresi. Dönem, yazar, nesne türü, işlem ve metne göre filtreler.

Kayıtlar 13 ay saklanır.

## Kullanım

**Ayarlar › Kullanım**, gün gün alınan günlük satırlarını ve hacimlerini, metrik noktalarını, span'leri, RUM olaylarını ve kontrolleri, ayrıca ana makine, cihaz ve seri sayısını ve en gürültülü hizmetleri gösterir. Ayrıca bkz. [Planlar ve faturalandırma](/tr/docs/plans-and-billing/).

## Profil

**Ayarlar › Profil**: hesabınız, çalışma alanınız, barındırma biçimi ve tarayıcıda saklanan dil (22 dil arasından) ile tema (koyu veya açık) tercihleriniz.
