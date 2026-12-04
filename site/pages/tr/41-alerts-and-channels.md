---
id: alerts
path: /tr/docs/alerts-and-channels/
title: Alarmlar, Sorunlar görünümü ve bildirim kanalları
nav: Alarmlar ve kanallar
section: Uyarı ve müdahale
order: 41
updated: 2026-11-21
description: "HYPHA Sorunlar görünümü, onaylama, öncelikler, yükseltmeler ve on üç bildirim kanalı: e-posta, anlık bildirimler, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Neyin ters gittiğinin önceliğe göre sıralanmış tek bir listesi ve ekibin çalıştığı yere ulaşan bildirimler.
---
## Sorunlar görünümü

Kenar çubuğunun en üstünde **Sorunlar**, çalışma alanında OK olmayan her izleyici grubunu önceliğe, ardından yaşa göre sıralayarak listeler. Onaylanmamış sorunların sayısı kenar çubuğunda görünür kalır.

Her satır için: öncelik, durum, izleyici, grup, ana makine, değer, süren süre, onay, son bildirim. Eylemler:

- Bir yorumla **Onayla**: yeniden bildirimler ve yükseltmeler durur; OK'a dönüş onayı temizler. Çoklu seçim toplu onaylar.
- **Açıkla**: S33D'nin yapay zekâsı olası nedeni anlatır (bkz. [Açıkla ve onar](/tr/docs/explain-and-repair/)).
- **Kesinti süresine al** (bkz. [Kesinti süreleri](/tr/docs/downtimes/)).
- İzleyici, grup ve geçmişleriyle önceden doldurulmuş **olay (incident) aç** (bkz. [Olaylar](/tr/docs/incidents/)).

Süzgeçler: öncelik, durum, onaylanmış olup olmadığı, bir kesinti süresi veya bir bağımlılık tarafından bekletilip bekletilmediği, serbest metin.

## Öncelikler

| Öncelik | Renk | Önerilen kullanım |
|---|---|---|
| P1 | kırmızı | müşteriler için hizmet kapalı |
| P2 | turuncu | kötüleşen veya bir özelliği etkileyen kesinti |
| P3 | sarı | gün içinde ele alınacak bozulma |
| P4 | mavi | planlanacak |
| P5 | gri | bilgi |

## Bildirim kanalları

**Ayarlar › Bildirim kanalları** (yönetici rolü). Her kanalda bir **Test gönder** düğmesi vardır.

| Kanal | Ayarlar |
|---|---|
| E-posta | bir veya birkaç adres; durumu, değeri, eşiği, izleyiciye ve açıklamaya bağlantıyı ve ana makinenin son günlük satırlarını içeren düz HTML iletisi |
| Anlık bildirimler | çalışma alanının tüm üyeleri veya seçilen üyeler; etkinleştirdikleri telefonlarda ve bilgisayarlarda bildirim; soruna ve açıklamasına bağlantıyla ve bir **Onayla** düğmesiyle (bkz. [Mobil uygulama](/tr/docs/mobile-app/)) |
| Webhook | adres ve başlıklar; JSON gövdesi `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | gelen webhook adresi |
| Telegram | bot belirteci ve sohbet tanımlayıcısı |
| ntfy | sunucu, konu, isteğe bağlı belirteç |
| PagerDuty | yönlendirme anahtarı (Events API v2): tetikle, ardından çöz |
| Opsgenie | API anahtarı ve bölge (EU veya US): oluştur, ardından kapat |
| GLPI | REST API adresi, uygulama belirteci ve bir kullanıcının API belirteci: alarmda bir kayıt açılır, düzelmede çözülür (aşağıya bakın) |

Her gönderimin başarılı olması için 10 saniyesi ve iki yeniden denemesi vardır. Bir kanalın gizli bilgileri (belirteçler, anahtarlar, başlıklar) bir daha asla gösterilmez.

Pro ve Entreprise planları için öngörülen SMS bildirimleri (tanesi 0,10 € KDV hariç) henüz açık değildir.

### GLPI kanalı

Bir alarm, REST API'si (`apirest.php`) üzerinden [GLPI](https://glpi-project.org) içinde bir kayıt açar; düzelme onu çözer.

- **Alarm** (ALERT, WARN, veri yok): bir kayıt açılır; başlığı izleyici ve grup, ardından kararlı bir referanstır (`[HYPHA-1a2b3c4d5e]`); aciliyeti izleyicinin önceliğini izler (P1 çok yüksek, P5 çok düşük). Bu kayıt çözülene kadar hatırlatmalar, yükseltmeler ve kötüleşme, başka bir kayıt açmak yerine ona bir **takip** ekler.
- **Düzelme**: bir “düzeldi” takibi, ardından bir **çözüm**: kayıt “Çözüldü” olur (kapatma, GLPI'de ve onay kuralında kalır).
- **Test gönder**: bir kayıt açılır ve hemen çözülür.

Ayarlar: adres (`https://your-glpi/apirest.php` veya GLPI adresi, otomatik tamamlanır), **uygulama belirteci** (Setup › General › API: REST API'sini etkinleştirin, ardından belirteciyle bir API istemcisi) ve **bir kullanıcının API belirteci** (Preferences › Remote access keys); tercihen Technician profiline sahip bir hizmet hesabı (kayıt açmaya, takip ve çözüm eklemeye yetkili). İsteğe bağlı: tür (olay veya talep), varlık, ITIL kategorisi, talep kaynağı (GLPI sayısal kimlikleri). API'ye yalnızca belirteçlerle erişilir: oturum açma adı veya parola yok. Her gönderim için bir oturum açılır, ardından kapatılır. Özel bir ağdaki GLPI'ye yalnızca çalışma alanı özel hedeflere izin verdiğinde erişilir (kendi sunucunuzda barındırma).

GLPI 12.0.2'ye karşı denendi (resmî imaj, MariaDB 11.4): bir P1 izleyicisi için “çok yüksek” aciliyetle açılan kayıt, hatırlatmayla eklenen takip, düzelmede takip ve çözüm (durum “Çözüldü”), kanal testi, reddedilen belirteç (`ERROR_GLPI_LOGIN_USER_TOKEN` hatası olduğu gibi gösterilir).

## Yükseltmeler

Bir izleyicinin seçeneklerinde: bir grup bir gecikmeden sonra (örneğin 15 dakika) OK değilse ve onaylanmamışsa, HYPHA kendi iletileriyle diğer kanallara bildirim gönderir. Birkaç adım art arda gelebilir.

## Zamanlanmış raporlar

**Ayarlar › Raporlar**, seçilen zamanlamaya göre e-postayla şunları gönderir:

- bir **özet**: ana makinelerin erişilebilirliği, önceliğe göre alarmlar, en gürültülü izleyiciler, sorun süresi, SLO'lar, olaylar (incident), ortaya çıkan veya kaybolan ana makineler, bekleyen güvenlik güncellemeleri, 30 gün içinde yenilenecek sertifikalar;
- **SLO durumu**;
- değerler ve küçük grafikler olarak oluşturulmuş bir **pano**.

Her raporun bir önizlemesi ve şimdi gönder düğmesi vardır.
