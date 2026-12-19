---
id: alerts
path: /tr/docs/alerts-and-channels/
title: Alarmlar, Sorunlar görünümü ve bildirim kanalları
nav: Alarmlar ve kanallar
section: Uyarı ve müdahale
order: 41
updated: 2026-12-19
description: "HYPHA Sorunlar görünümü, onaylama, öncelikler, yükseltmeler, bildirim kanalları (e-posta, anlık bildirimler, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) ve kayıt yönetimi araçları: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | kayıt yönetimi araçları, Ayarlar › Talep yönetimi içinde bağlanır (aşağıya bakın) |

Her gönderimin başarılı olması için 10 saniyesi ve iki yeniden denemesi vardır. Bir kanalın gizli bilgileri (belirteçler, anahtarlar, başlıklar) bir daha asla gösterilmez.

Pro ve Entreprise planları için öngörülen SMS bildirimleri (tanesi 0,10 € KDV hariç) henüz açık değildir.

### Kayıt yönetimi araçları

Ayarlar › **Talep yönetimi**, GLPI, ServiceNow, Jira (Cloud veya Data Center, Jira Service Management dahil), iTop, Znuny (veya OTRS Community) ve Redmine araçlarını bağlar. HYPHA bu araçlarda üç tür kayıt açar:

- **Sorunlar**: araç, kayıt açması gereken izleyicilere kanal olarak eklenir. Çözülmediği sürece her izleyici ve grup için bir kayıt. Varsayılan olarak yalnızca bir alarm kayıt açar; “Uyarı ve alarm” ayarı uyarıları ve veri yokluğunu da ekler.
- **Bildirilen olaylar**: bir aracın **Olaylar** kutusu, bildirilen her olay için o araçta bir kayıt açar (bkz. [Olaylar](/tr/docs/incidents/)), olayın önem derecesi ne olursa olsun. Her durum değişikliği bir not yazar; olayın çözülmesi kaydı çözer. Bir olayın kayıtları, olayın sayfasında görünür.
- **Bakımlar**: bakım kutusuyla, planlanan her bakım kendi zaman aralığıyla bir **değişiklik** olur (bkz. [Kesinti süreleri](/tr/docs/downtimes/)). Bir düzenleme bir not yazar; aralığın bitmesi veya bakımın silinmesi değişikliği kapatır (ServiceNow ve iTop: yalnızca bir not, bir değişikliğin kapatılması kendi değişiklik süreçlerine kalır). Oluşturulduğunda zaten bitmiş bir bakım hiçbir şey açmaz; yinelenen bir bakım tek bir değişiklik açar.

Başlık kararlı bir referans taşır (`[HYPHA-1a2b3c4d5e]`); bu referans ServiceNow ilişkilendirme alanına ve Jira etiketi olarak da yazılır. Sonraki bildirimler (hatırlatma, yükseltme, kararsızlık, tekrar) açık kayda bir not yazar. Düzelmede HYPHA kaydı çözer, ardından yeniden okur: aracın uygulamadığı bir çözüm hata olarak gösterilir.

**Güncel durum**: HYPHA her iki dakikada bir her açık kaydı yeniden okur. Numara, durum ve atanan kişi sorunun üzerinde, olayın üzerinde ve Ayarlar › Talep yönetimi içinde gösterilir. Araçta elle kapatılan bir kayıt alarmı asla kapatmaz; iletilemeyen bir düzelme bu yeniden okumada telafi edilir.

Araca erişilemediğinde hiçbir şey kaybolmaz: istek HYPHA kuyruğunda bekler ve 24 saat boyunca 1, 2, 5, 15, 30, ardından 60 dakika sonra (veya aracın istediği gecikmeden sonra) yeniden denenir. Her oluşturmadan önce HYPHA referansı araçta arar: oluşturmadan sonra kesilen bir gönderim, ikinci bir kayıt açmak yerine mevcut kaydı devralır. **Deneme gönder** bir kayıt açar, içine bir not yazar ve hemen çözer.

| Araç | Erişim | HYPHA ne yapar |
|---|---|---|
| GLPI | REST API adresi (`apirest.php`), uygulama belirteci, bir kullanıcının API belirteci (Preferences › Remote access keys), tercihen Technician profiline sahip bir hizmet hesabı | kayıt (olay veya istek), takipler, çözüm (“Çözüldü” durumu); bakım değişiklik olarak, sonunda çözülür. Aciliyet izleyicinin önceliğine göre. İsteğe bağlı: varlık, ITIL kategorisi, istek kaynağı |
| ServiceNow | örnek adresi, hesap ve parola veya OAuth istemcisi; itil rolü | olay, çalışma notları, ayarlanabilir çözüm durumu ve kodu (boş kod: örneğin etkin bir kodu); bakım değişiklik isteği olarak (`change_request`, ayarlanabilir tür), sonunda bir not |
| Jira | site adresi, API belirteci (Cloud) veya kişisel erişim belirteci (Data Center), proje anahtarı | seçilen türde kayıt (olaylar ve bakımlar için isteğe bağlı türler), yorumlar, tamamlanmış bir duruma geçiş |
| iTop | adres, “REST Services User” profiline sahip hesap, kuruluş, ekip ve temsilci | kullanıcı isteği (veya olay, ayarlanabilir sınıf), özel günlük; düzelmede ekibe ve temsilciye atama (iTop yeni bir isteği çözmez), ardından çözüm; bakım normal değişiklik olarak, sonunda bir not, kapatma değişiklik sürecine bırakılır |
| Znuny | `/otrs` ile biten adres, temsilci ve parola, mevcut bir müşteri kullanıcısı, GenericTicketConnectorREST şablonundan içe aktarılan web hizmeti | seçilen kuyrukta dahili bir makaleyle kayıt, ardından dahili makaleler, ayarlanabilir kapanış durumu (“closed successful”); bakım seçilen türde bir kayıt olarak. Yeniden okumalar bir Znuny oturumu üzerinden yapılır: parola hiçbir zaman bir adreste görünmez |
| Redmine | adres, API anahtarı (REST web hizmeti etkin), proje | seçilen tracker içinde bir iş, notlar, kapalı durum; bakım, zaman aralığının tarihlerini taşıyan bir iş olarak |

GLPI, iTop, Znuny ve Redmine, ağınızdaki bir araç için http adresi kabul eder; ServiceNow ve Jira https gerektirir. Özel bir ağdaki bir araca yalnızca çalışma alanı özel hedeflere izin verdiğinde erişilir (kendi sunucunuzda barındırma).

Aralık 2026’da Jira Cloud, bir ServiceNow geliştirici örneği (yalnızca itil rolüne sahip hesap), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 ve Redmine 6.1.7 ile denendi: her biri için kanal denemesi, bildirilen olay açıldı ve ardından çözüldü, bakım değişiklik olarak açıldı ve ardından kapatıldı, araçta yapılıp ardından yeniden okunan atama. Jira: gerçek bir alarm 30 saniyede bir kayıt açtı ve elle kapatılan bir kayıt alarm kapanmadan yeniden okundu. ServiceNow: “Solution provided” bu örnekte artık yok; boş bırakılırsa çözüm kodu örneğin kabul ettiği kodlar arasından alınır.

## Yükseltmeler

Bir izleyicinin seçeneklerinde: bir grup bir gecikmeden sonra (örneğin 15 dakika) OK değilse ve onaylanmamışsa, HYPHA kendi iletileriyle diğer kanallara bildirim gönderir. Birkaç adım art arda gelebilir.

## Zamanlanmış raporlar

**Ayarlar › Raporlar**, seçilen zamanlamaya göre e-postayla şunları gönderir:

- bir **özet**: ana makinelerin erişilebilirliği, önceliğe göre alarmlar, en gürültülü izleyiciler, sorun süresi, SLO'lar, olaylar (incident), ortaya çıkan veya kaybolan ana makineler, bekleyen güvenlik güncellemeleri, 30 gün içinde yenilenecek sertifikalar;
- **SLO durumu**;
- değerler ve küçük grafikler olarak oluşturulmuş bir **pano**.

Her raporun bir önizlemesi ve şimdi gönder düğmesi vardır.
