---
id: synthetics
path: /tr/docs/synthetics/
title: Sentetik testler
nav: Sentetik testler
section: Gözlemleyin
order: 33
updated: 2026-11-19
description: "HYPHA sentetik testleri: HTTP, TCP, TLS, DNS, ICMP, çok adımlı akışlar, SMTP, IMAP, e-posta gidiş dönüşü ve e-posta DNS'i; S33D'den veya ajanlarınızdan."
lead: HYPHA sitelerinizi, API'lerinizi ve e-postanızı düzenli aralıklarla dener; S33D'den veya ağınızın içinden.
---
## Test türleri

| Tür | Neyi denetler |
|---|---|
| `http` | beklenen durum, beklenen metin, süre, yönlendirmeler, sertifika bitişi |
| `multistep` | birkaç isteklik bir akış; doğrulamalarla ve bir adımdan sonrakine çıkarılan değişkenlerle |
| `tcp` | bir bağlantı noktası açık |
| `ssl` | sunulan sertifika (zincir, ad, bitiş); STARTTLS arkasında da (SMTP, IMAP, POP3) |
| `dns` | bir kaydın yanıtı (tür, sorgulanan sunucu, beklenen değer) |
| `icmp` | ping yanıtı |
| `smtp`, `imap` | afiş, yetenekler, bağlantı noktasına göre STARTTLS veya TLS, sertifika |
| `mail_roundtrip` | kimlik doğrulamalı gönderim, ardından iletinin IMAP ile alınması; veya SPF ve DKIM raporu okunan harici bir yankı üzerinden |
| `mail_dns` | MX, SPF (tek, son niteleyici, en fazla 10 sorgu), DMARC, verilen seçiciler için DKIM, kara listeler |

Aralık: 30 saniye ile 24 saat; `mail_roundtrip` ve `mail_dns` için en az 5 dakika.

## Doğrulamalar

`http`, `ssl` testleri ve bir `multistep` testinin her adımı doğrulama kabul eder:

| Doğrulama | Örnek |
|---|---|
| `status` | 200'e eşittir |
| `header` | `content-type`, `json` içerir |
| `body_contains` | gövde `Order confirmed` içerir |
| `json_path` | `$.stock` 0'dan büyük |
| `latency_ms` | 800'den az |

Operatörler: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Çok adımlı akışlar

Her adım bir değer çıkarabilir (`json_path`, başlık veya düzenli ifade) ve bunu daha sonra adreste, başlıklarda veya gövdede `{{name}}` olarak yeniden kullanabilir. Örnek: bir belirteç alın, ardından API'yi onunla çağırın. Sonuç, her adımın süresini, durumunu ve doğrulamalarını ayrıntılı gösterir.

## Konumlar

- **S33D**: test S33D'nin sunucularından, yalnızca herkese açık adreslere doğru çalışır.
- **Ajanlarınız** (özel konum): test bir ana makinenin ağından, iç adresler dahil çalışır. Ajanda `synthetics.enabled: true` ayarını açın; ajan testlerini denetim kanalı üzerinden alır ve sonuçları geri gönderir. `max_concurrent` eşzamanlı testleri sınırlar (varsayılan 4). Bulut meta veri adresleri (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) yönlendirmeler dahil reddedilir; böylece bir test ana makinenin kimlik bilgilerini okuyamaz; ajanın yapılandırmasındaki `synthetics.allow_link_local: true` bunlara izin verir.

Bir test birkaç konumdan çalışabilir; test sayfası sonuçları konuma göre gösterir ve izleyici, yalnızca belirli sayıda konum başarısız olduğunda alarm verebilir. `mail_roundtrip` ve `mail_dns` testleri yalnızca S33D'den çalışır.

## E-posta

Uçtan uca izlenen e-posta için:

1. her MX üzerinde (25 numaralı bağlantı noktası) ve gönderim üzerinde (587) `smtp`;
2. 993 üzerinde `imap`;
3. sertifika bitişi için STARTTLS ile `ssl`;
4. `mail_roundtrip`: ayrılmış bir posta kutusu kendine bir ileti gönderir ve onu alır; her çalıştırma yalnızca kendi iletisini siler;
5. alan adlarınızın her biri için `mail_dns`: SPF, DMARC, DKIM ve kara listeler.

Bir test posta kutusunun parolası API tarafından maskelenmiş döndürülür ve asla gösterilmez.

## Alarm verme

**Sentetik test başarısız** şablonu, art arda N başarısızlıktan sonra alarm verir (varsayılan 2). Testlerin topladığı sertifikalar **Sertifikalar** sayfasında da görünür.

## Planların saydıkları

S33D'den çalıştırılan testler plana göre sayılır; ajanlarınızdan çalıştırılan testler asla sınırlanmaz. Bkz. [fiyatlandırma](/tr/pricing/).
