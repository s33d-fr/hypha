---
id: explain
path: /tr/docs/explain-and-repair/
title: Kesinti açıklaması ve tek tıkla onarım
nav: Açıklama ve onarım
section: Uyarı ve müdahale
order: 46
updated: 2026-11-19
description: HYPHA'nın bir kesintiyi kanıtlarıyla, sizin dilinizde, S33D'nin yapay zekâ modeliyle nasıl açıkladığı; ardından tek tıkla onayladığınız ve ajanın çalıştırdığı adlandırılmış bir işlemi nasıl önerdiği.
lead: "HYPHA size neler olduğunu, olası nedeni ve kanıtlarını, çözümü söyler. Çözüm bilinen bir işlemse onu önerir: bir insan onaylar, ajan çalıştırır."
---
{{video:4-alerte-expliquee}}

## Açıkla

**Açıkla** düğmesi bir alarmda (Sorunlar görünümü, genel bakış, izleyiciler), bir ana makine sayfasında, bir günlük satırının ayrıntılarında, bir izde ve bir uygulama hatasında bulunur.

HYPHA bunun üzerine, çalışma alanı içinde ve ilgili nesne için şunları toplar:

- ana makine: sistem, çekirdekler, bellek, etiketler, son temas;
- izleyici: sorgu, eşikler, durum, değer ve son on değişikliği;
- ana makinenin OK olmayan kontrolleri;
- son 30 dakikanın günlükleri, önce hatalar, tekrarlanan iletiler gruplanmış;
- son 24 saatin olayları;
- son 30 dakikanın metrikleri, özetlenmiş (CPU, bellek, yük, diskler, takas, ağ);
- en çok kaynak kullanan süreçleri;
- bir iz için, hatalı span'ler ve kritik yol.

Model dört bölümde yanıt verir: **Neler oluyor**, **Olası neden** (kanıtlarıyla: bir günlük satırı, ölçülmüş bir değer), **Çözüm** (ana makinenin sistemi için komutlar), **Tekrarını önleme**. Hiçbir şey uydurmamalıdır; kanıt yetmiyorsa bunu söyler ve nelere bakılması gerektiğini belirtir. Panel ayrıca kullanılan modeli, süreyi ve okunan bağlamı gösterir.

### Modelin çalıştığı yer

- **Barındırılan hizmet**: S33D'nin Fransa'daki GPU sunucularında. Modele gönderilen veriler hiçbir üçüncü tarafa gitmez.
- **Kendi sunucunuzda barındırma**: kendi Ollama tarzı model sunucunuzda (`HYPHA_LLM_URL`). Model sunucusu yoksa düğme görünmez.

Sınır: çalışma alanı başına saatte 60 açıklama; aylık sayı plana bağlıdır (bkz. [fiyatlar](/tr/pricing/)).

## Tek tıkla onarım

HYPHA **Çözüm** bölümünü yeniden okur. Tanıdığı bir işlem bulursa (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`) onu düğme olarak önerir, örneğin “web-01 üzerinde shop-worker.service'i yeniden başlat”; iki koşulla: ana makinenin ajanı bu işlemi kabul eder ve birim ya da hizmet ana makinede mevcuttur.

1. Bir tıklama bir onay penceresi açar: işlem, ana makine, gerekçe.
2. Yöneticiyseniz işlem aynı adımda oluşturulur ve onaylanır. Aksi halde **Ayarlar › İşlemler** bölümünde bir yöneticinin onayını bekler. Kuruluşunuz onayın yazardan başka biri tarafından verilmesini zorunlu kılıyorsa işlem her zaman ikinci bir yöneticiyi bekler.
3. Ajan işlemi kontrol kanalı üzerinden alır, izin verilip verilmediğini denetler, çalıştırır, ardından çıkış kodunu ve çıktıyı geri gönderir.
4. İzleme canlıdır: bekliyor, gönderildi, çalışıyor, başarılı veya başarısız. Ajan birimin durumunu hemen gönderir.

Onaylanmamış bir işlemin süresi bir saat sonra dolar; ajanın almadığı onaylı bir işlemin süresi 10 dakika sonra dolar. Her şey [denetim kaydına](/tr/docs/accounts-and-roles/#audit-log) gider.

## Onay ve imza

- **Bir anahtar değil, bir kişi.** Bir işlemi onaylamak ya da reddetmek, arayüzde açılmış bir oturum gerektirir: bir yönetici tarafından oluşturulmuş olsa bile bir uygulama anahtarı reddedilir.
- **Dört göz.** **Ayarlar › İşlemler › Onayın yazardan başka biri tarafından verilmesini zorunlu kıl**: varsayılan olarak kapalı (tek başına bir yönetici tek tıkla onarır); açıkken bir işlemin yazarı onu onaylayamaz.
- **İmza.** Onaylanan her işlem, kuruluşunuzun onay anahtarıyla imzalanır. Ajan imzayı sabitlediği anahtarla doğrular, ardından yalnızca imzalı olanı çalıştırır: imzasız bir işlem, yanlış bir imza veya başka bir ajana yönelik bir işlem, nedeni belirtilerek reddedilir.

Anahtarı her ajanın yapılandırmasında sabitleyin (önerilir): `actions` bloğunda `signing_key: "<public key in base64>"`. Anahtar **Ayarlar › İşlemler** bölümünde, kopyalamaya hazır biçimde gösterilir.

`signing_key` yoksa ajan, sunucunun duyurduğu ilk anahtarı sabitler ve durum klasöründe (`actions_signing_key.json`) saklar. Anahtarı sabitlenmiş bir ajan, o anahtarın imzalamadığı her işlemi reddeder. Kendi sunucunuzda barındırırken imzalama `HYPHA_SECRET` gerektirir: o yoksa işlemler eskisi gibi imzasız gider.

## Ajanın kabul ettikleri

İşlemler **varsayılan olarak kapalıdır**. Her ana makinede siz karar verirsiniz:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Serbest komut yok: yalnızca adlandırılmış işlemler (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Listenin dışında bir işlem, yasaklı bir hizmet veya süresi dolmuş bir işlem, ajan tarafından nedeni belirtilerek reddedilir.
- Ajanın kendi hizmetine hiçbir zaman dokunulmaz.
- Bir betik adıyla belirtilir; yolu ajanın yapılandırmasından gelir, sunucudan asla. Bağımsız değişken olmadan çalışır, çıktısı 64 KiB ile sınırlıdır.
- Bir betik yalnızca yönetici dışında kimse onu değiştiremiyorsa çalışır: Linux'ta root'a ait olmalı ve ne dosya ne de `/` köküne kadar herhangi bir klasör grup veya herkes tarafından yazılabilir olmalı; Windows'ta dosya ve klasörleri yalnızca SYSTEM, Administrators veya TrustedInstaller tarafından yazılabilir olmalı.
- Windows'ta `deny_services` varsayılan olarak ayrıca `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` ve `WinRM` hizmetlerini yasaklar; kurallar, hizmet görünen adıyla istendiğinde bile hizmetin gerçek adına uygulanır.
- Bir kapsayıcıda, ana makinenin hizmetleri üzerindeki işlemler kullanılamaz.

Bir işlem elle de önerilebilir: öneri formu (işlem, birim veya betik, gerekçe) ya da [API](/tr/docs/api/) üzerinden. Geçmiş ve bekleyen işlemler **Ayarlar › İşlemler** bölümündedir.
