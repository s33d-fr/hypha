---
id: logs
path: /tr/docs/logs/
title: Günlükler
nav: Günlükler
section: Gözlemleyin
order: 31
updated: 2026-11-19
description: "HYPHA'da günlükleri toplayın, arayın ve denetleyin: arama sözdizimi, facet'ler, örüntüler, canlı izleme, hariç tutma filtreleri, gelişte ayrıştırma, maskeleme, günlük tabanlı metrikler."
lead: Filonun tüm günlükleri tek yerde, tek satırla aranır, gelişte ayrıştırılır ve maskelenir; hacimleri üzerinde denetimle.
---
## Günlükler nereden gelir

- **Linux**: systemd journal'ı ve `logs.files` içinde bildirilen dosyalar.
- **Windows**: olay günlükleri (varsayılan olarak System ve Application; diğer kanallar ve süzgeçler: bkz. [Windows](/tr/docs/windows/)).
- **Uygulamalar**: OpenTelemetry (`/v1/logs`), doğrudan veya ajanın aktarıcısı üzerinden.
- Bir JSON satırı ajan tarafından çözülür: `message` veya `msg`, `level` veya `severity`, gerisi öznitelik olarak.

Bkz. [günlük yapılandırması](/tr/docs/configuration/#logs).

{{video:2-journaux}}

## Arama

| Sözdizimi | Etki |
|---|---|
| `timeout connection` | iki sözcüğü de içeren satırlar (örtük VE, büyük/küçük harfe duyarsız) |
| `"exact phrase"` | ifade olduğu gibi |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | alan eşitliği; önek için `service:shop*` |
| `@http.status_code:502` | bir özniteliğin değeri |
| `-service:sshd` | hariç tutma |
| `status:error OR status:critical` | ikisinden biri |

Statüler: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Sayfa, statüye göre histogramı ve facet'leri gösterir: statü, hizmet, ana makine, kaynak ve varsa HTTP kodu ile yöntem. Bir değere tıklamak onu sorguya ekler.

- **Canlı**: yeni satırlar her 2 saniyede bir gelir.
- **Bağlam**: bir satırın çevresindeki, aynı ana makine ve hizmete ait satırlar.
- **Örüntüler**: benzer iletiler şablonlar halinde gruplanır (sayılar, tanımlayıcılar, adresler, yollar değiştirilir), sayılır; payları ve statüleriyle gösterilir. Bir tıklama örüntüye göre süzer.
- **Görünümler**: bir arama kaydedilebilir ve Görünümler menüsünde yeniden bulunabilir.
- **Açıkla**: bir satırın ayrıntılarından S33D'nin yapay zekâsı olup biteni anlatır (bkz. [Açıkla ve onar](/tr/docs/explain-and-repair/)).

## Gelişte ayrıştırma

HYPHA yaygın biçimleri, var olan bir özniteliğin üzerine yazmadan özniteliklere ayrıştırır:

- uvicorn, nginx ve Apache erişim günlükleri (combined biçimi), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

HTTP kodu 500 veya üzeri olan bir info satırı hata, 400 veya üzeri olan uyarı olur. Önceden belirlenmiş daha ciddi bir statü asla düşürülmez.

## Hariç tutma filtreleri ve örnekleme

Erişim günlükleri ve sağlık yoklamaları çoğu zaman hacmin büyük bölümünü oluşturur. **Ayarlar › Günlükler**, hacmi hizmete ve ana makineye göre gösterir ve gelişte, yazmadan önce uygulanan filtreleri belirler:

- **Hariç tut**: sorguyla eşleşen satırlar atılır.
- **Örnekle**: satırların bir payı saklanır (örneğin %10), kararlı bir biçimde seçilir.
- Eşleşen ilk filtre karar verir; sürükleyerek sırayı değiştirin.
- Kaydetmeden önce önizleme, ilgili saat başına satırları, toplamdaki paylarını ve beş örneği verir.
- Hatalar ve daha ciddi satırlar örnekleme ile asla atılmaz, yalnızca statü üzerinde açık bir hariç tutmayla atılır.

Günlükler sayfasından **Bu satırları hariç tut**, geçerli sorguyla bir filtreyi önceden doldurur. Atılan satırlar kullanımınıza sayılmaz.

## Hassas verilerin maskelenmesi

Gelişte, yazmadan önce günlüklerin ileti ve metin özniteliklerine ve bir sır taşıyabilecek diğer verilere uygulanır: süreç komut satırları, span iletisi, kaynağı ve öznitelikleri, veritabanı sorgu metni (DBM), RUM olayının adresi, adı ve öznitelikleri, olay başlığı ve metni, uzak eylem çıktısı. Modele gönderilen bağlam (açıklama, post-mortem) de eski veriler dahil etkin kurallardan geçer. Günlükler dışında bir kural, bir günlük sorgusu olan kapsamı olmadan uygulanır. Maskelenen veri `[masqué:<rule>]` olur.

| Kural | Neyi maskeler | Yeni bir çalışma alanındaki durum |
|---|---|---|
| `secrets` | Bearer belirteçleri, `password=…`, bağımsız değişken olarak verilen parolalar (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) veya bir URL içindeki parolalar (`postgresql://account:…@host`), AWS, GitHub ve Slack anahtarları, HYPHA anahtarları, JWT'ler, PEM özel anahtarları | açık |
| `credit_card` | kart numaraları (Luhn denetimi) | önerilir |
| `iban` | IBAN'lar | önerilir |
| `email` | e-posta adresleri | önerilir |
| `phone_fr` | Fransız telefon numaraları | önerilir |
| `ipv4_public` | genel IPv4 adresleri | önerilir |
| `fr_nir` | Fransız sosyal güvenlik numaraları | önerilir |

Bir yönetici kuralları açar ve **Ayarlar › Günlükler** altında örnek bir metni dener.

Özel bir kural, doğrusal sürede RE2 motoruyla çalıştırılan bir düzenli ifadedir: ne kadar uzun olursa olsun hiçbir satır alımı yavaşlatmaz. RE2'de geri başvuru (`\1`), ileri bakış veya geri bakış (`(?=…)`, `(?<=…)`) yoktur ve `\w`, `\d` ile `\b` yalnızca ASCII'yi eşler. Reddedilen bir ifade kaydedilirken nedeniyle birlikte reddedilir; zaten kaydedilmiş ve artık derlenmeyen bir kural yok sayılır ve bir olayla bildirilir (kaynak `hypha`). Sentetik test doğrulamaları aynı motoru, yani ajanınkini kullanır.

## Günlük tabanlı metrikler

Bir günlük sorgusu bir metriği besleyebilir: satır sayısı veya bir özniteliğin dağılımı (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), grup başına. Bu metrikler diğerleri gibi çizilir ve üzerlerine alarm kurulur; günlüklerin saklama süresi dolduktan sonra da kalır.

## Uygulama hataları

Bir yığın izi taşıyan (Python, Java, Go, Node) veya `error.kind` ve `error.stack` öznitelikleri olan bir hata satırı, izlerden ve tarayıcılardan gelen hatalarla birlikte **Hatalar** sayfasını besler. Bkz. [İzler](/tr/docs/traces/#error-tracking).

## Saklama

Saklama süresi plana bağlıdır: bkz. [fiyatlandırma](/tr/pricing/). Kendi sunucunuzda barındırıyorsanız onu siz belirlersiniz.
