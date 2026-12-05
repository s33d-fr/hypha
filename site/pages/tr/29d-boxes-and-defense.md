---
id: boxes-defense
path: /tr/docs/boxes-and-defense/
title: "İnternet modemleri ve ana makine savunması: Freebox, Livebox, açık bağlantı noktaları, kimlik doğrulama başarısızlıkları, web taraması"
nav: Modemler ve savunma
section: Entegrasyonlar
order: 29
updated: 2026-12-04
description: "HYPHA, Freebox veya Livebox'ı salt okunur olarak okur (hat, verim, cihazlar, modemin İnternet'e açtığı her şey) ve ana makineyi izler - dinleyen bağlantı noktaları, kimlik doğrulama başarısızlığı patlamaları, web taraması, Suricata alarmları."
lead: "Modeminizin İnternet'e neyi açtığını ve sunucularınızın neyi dinlediğini bilin, bu değiştiğinde uyarı alın, başarısız oturum açma ve web taraması patlamalarını görün. Yalnızca tespit; hiçbir şey engellenmez."
---
## Bir bakışta

| Parça | Ajanın okuduğu | HYPHA'ya gönderilen |
|---|---|---|
| Modem | Modemin yerel arayüzü, HTTPS üzerinden | Hat, verim, sıcaklıklar, cihaz sayısı, modemin açtıklarının listesi |
| Dinleyen bağlantı noktaları | Ana makinenin soketleri | Bir ağ adresinde dinleyen bağlantı noktaları, süreçleriyle birlikte |
| Kimlik doğrulama | Zaten toplanmış günlükler | Başarısızlık sayıları, eşiği aşan adresler, bir patlamanın hemen ardından başarılı olan bir oturum açmanın hesabı |
| Web taraması | Erişim günlükleri, yerinde okunur | Tarama sayıları, eşiği aşan adresler, üç örnek istek |

Savunma, 0.17.0 sürümünden itibaren her ajanda varsayılan olarak açıktır. Bir modem yapılandırmada bildirilir.

## İnternet modemleri

HYPHA, **Freebox**'ı (Freebox OS: Delta, Ultra, Pop, Revolution ve yerel arayüzü açıksa Pro) ve **Livebox**'ı (bir Livebox 7 üzerinde denendi) okur. Bouygues Telecom ve SFR modemleri henüz desteklenmiyor. Ajan, modemin ağındaki bir makinede çalışır: modeme kurulmaz.

Okumalar HTTPS üzerinden yapılır. Modemin sertifikasını hiçbir genel otorite imzalamaz: ilk temasta ajan, onu imzalayan otoritenin (veya sertifikanın kendisinin) anahtarını ve adını sabitler, ardından başka her sertifikayı reddeder. Modem sertifikasının sabitlendiğini bildiren bir olay bunu belirtir.

Ağınızdan çıkanlar: hat durumu, verim, sıcaklıklar, bağlı ve etkin cihazların **sayısı** ve modemin İnternet'e açtıklarının listesi; her açıklık için bağlantı noktası, hedeflediği yerel adres ve kuralın açıklaması. Modemin genel adresi asla, bağlı cihazların listesi de asla: adları, adresleri ve MAC adresleri sizde kalır. Daha önce gördüğü bir cihazı tanımak için ajan, ana makinede her MAC adresinin tuzlanmış bir hash'ini saklar (durum dizinindeki `appareils-<box>.json` dosyası; cihaz 180 gün görülmezse unutulur): bir MAC adresinin hash'i anonim değildir ve ana makineden asla çıkmaz. Yalnızca daha önce hiç görülmemiş cihazların sayısı gönderilir (`box.devices.new`).

**Freebox.** Bir okuma belirteci isteyin, ardından modem üzerinde onaylayın (ekranın sağ oku veya Freebox ekranı):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Freebox OS'ta (Settings › Access management › Applications) “Modify Freebox settings” hakkını kapalı bırakın: okumak yeterlidir.

**Livebox.** Arayüzün `admin` hesabı, parolası 600 kipinde bir dosyada. Reddedilen bir paroladan sonra ajan yeniden denemeden önce 15 dakika bekler: Livebox birkaç başarısızlıktan sonra arayüzünü kilitler.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Ajanın İnternet'e açık saydıkları: etkin her bağlantı noktası yönlendirmesi, her UPnP eşlemesi, UPnP'nin kendisi (ağdaki herhangi bir cihaz bu durumda bir bağlantı noktası açabilir), açığa çıkarılan ana makine (DMZ), modem arayüzüne uzaktan erişim, modemin İnternet'ten erişilebilen hizmetleri (Freebox: uzaktan erişim, FTP, VPN, BitTorrent), Livebox IPv6 pinhole'ları ve devre dışı bir IPv6 güvenlik duvarı.

| Metrik veya kontrol | Anlamı |
|---|---|
| `box.can_connect` | Modem okundu (kritik: modeme erişilemiyor, parola veya belirteç reddedildi, sertifika değişti) |
| `box.wan`, `box.wan.up` | İnternet hattı açık |
| `box.wan.rate_in`, `box.wan.rate_out` | Saniye başına bayt cinsinden verim (Freebox) |
| `box.temperature`, `box.fan.speed` | Modem sensörleri (Freebox) |
| `box.devices.total`, `box.devices.active` | Cihaz sayısı, her 5 dakikada bir okunur |
| `box.devices.new` | Ajanın daha önce hiç görmediği cihazlar, ilk göründükleri andan itibaren bir saat boyunca sayılır; ilk okuma hiçbir şey saymadan listeyi kaydeder ve modemin unutup yeniden öğrendiği bir cihaz sayılmaz (ajan 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Modemin açtıkları ve kabul edilen referansın dışında kalanlar |

## Ana makine savunması

Yalnızca tespit: ajan hiçbir şeyi engellemez ve hiçbir güvenlik duvarını değiştirmez.

**Dinleyen bağlantı noktaları.** Ana makinenin bir ağ adresinde dinleyen TCP bağlantı noktaları ve açık UDP bağlantı noktaları, süreçleriyle birlikte. Loopback (127.0.0.1, ::1) sayılmaz. Geçici aralıktaki bir UDP bağlantı noktası bir istemcidir (DNS çözümleme, NTP): yok sayılır. Geçici aralıktaki bir TCP bağlantı noktası her başlatmada değişir (RPC, NFS, Windows hizmetleri): süreç adıyla izlenir. “Ağda dinliyor” demek “İnternet'ten erişilebilir” demek değildir: ana makinenin güvenlik duvarı veya modem onu kapatabilir. DHCP (68) ve DHCPv6 (546) istemci bağlantı noktaları da yok sayılır. Geçici aralık sistemin aralığıdır: Linux'ta `ip_local_port_range`, Windows'ta ise aralığı 49152'nin çok altında başlatabilen TCP ve UDP ayarları; böyle bir ana makinede zaten dinleyen bir sürecin yeni bağlantı noktası sayılmaz, yalnızca dinleyen yeni bir süreç sayılır. Windows'ta NFS istemcisinin System olarak açtığı iki ayrılmış UDP bağlantı noktası (512 ile 1023 arası) her başlatmada değişir: System'in değişken bağlantı noktası olarak izlenir. 0.17.0 ile 0.17.2 arası ajanların belirlediği bir referans, 0.17.3 ajanının ilk okumasında hiçbir şey bildirmeden bu kurallara geçer.

**Kimlik doğrulama başarısızlıkları.** Ajanın zaten topladığı günlüklerden okunur: SSH, Postfix kimlik doğrulamalı SMTP, Dovecot IMAP ve POP, Windows'ta ise Security kanalındaki oturum açmalar (4625 başarısız, 4624 başarılı). Ajan bu iki olayı varsayılan olarak ana makinede okur: bu satırların hiçbiri gönderilmez. Bunları HYPHA'da da bulmak için kanalı kendiniz listeleyin (aşağıdaki örnek). Exchange'in kaynak adresi olmadan kaydettiği başarısızlıklar (kimlik doğrulamalı SMTP, IMAP ve POP) genel eşiğe sayılır. Bir adres pencere içinde eşiği aştığında veya hepsi birlikte genel eşiği aştığında (dağıtık saldırı) uyarı. Az önce başarısız olmuş bir adresten oturum açma başarılı olduğunda kritik. macOS'ta ajan kimlik doğrulama başarısızlıklarını saymaz: birleşik günlüğü okumaz.

**Web taraması.** Ajan nginx ve Apache erişim günlüklerini yerinde okur (common, combined ve vhost_combined biçimleri): hiçbir satır gönderilmez. Bir istek, OWASP Core Rule Set'in herkese açık listelerine göre hassas bir dosyayı (`.env`, `.git`, yapılandırma yedekleri) veya bir sistem dosyasını (`etc/passwd`) hedefliyorsa ya da dizin ağacında yukarı çıkıyorsa (`../`, kodlanmış veya kodlanmamış) tarama sayılır. Başlangıçta okuma her günlüğün sonundan başlar. `max_read_mb`, tek bir geçişte okunan miktarı sınırlar.

**Suricata.** Suricata ana makinede çalışıyorsa her yüksek önem derecesindeki alarm bir HYPHA olayına dönüşür; imzaya, akışı başlatan ana makineye ve hedefe göre gruplanır, saatte en fazla bir kez. Tutulan ana makine akışı başlatandır, alarm verilen paketin göndereni değil: isteklerinize yanıt veren bir sunucu asla köken olarak adlandırılmaz.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Açıklık referansı

İlk okumada ajan bir referans belirler: açık olan her şey kabul edilir ve bir olay tam listeyi verir; böylece zaten açık olan hiçbir şey gözden kaçmaz. Bundan sonra referansın dışındaki her açık öğe kontrolü (`box.exposure` veya `defense.listeners`) uyarıya alır. Öğe kapanır kapanmaz veya siz onu ajanın ana makinesinde kabul ettiğinizde alarm temizlenir:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Hazır izleyiciler ve panolar

İzleyici şablonları: “Modeme erişilemiyor veya okuma reddedildi”, “Modemin İnternet hattı kapalı”, “Modem İnternet'e yeni bir şey açıyor”, “Modem çok sıcak”, “Modemde yeni cihaz”, “Ağda yeni bir bağlantı noktası dinliyor”, “Kimlik doğrulama başarısızlığı patlaması”, “Web taraması patlaması”. Hazır panolar: “İnternet modemi” ve “Ana makine savunması”. Ayrıca bkz. [Güvenlik](/tr/docs/security/).

## Sınırlar

Gerçek modemlerde okundu: Freebox Delta (Freebox OS 4.13) ve Livebox 7. Gerçek bir modemde henüz denenmeyenler: bir UPnP eşlemesi (modemlerimizde UPnP kapalı), Freebox Pop, Ultra ve Pro ve modem üzerinde bir basış gerektiren `freebox-autoriser` komutu (simüle edilmiş bir modeme karşı denendi). Savunma raporlar; hiçbir saldırının geçmeyeceğini garanti etmez.
