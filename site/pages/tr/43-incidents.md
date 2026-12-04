---
id: incidents
path: /tr/docs/incidents/
title: Olaylar (incident) ve olay sonrası incelemeler (post-mortem)
nav: Olaylar
section: Uyarı ve müdahale
order: 43
updated: 2026-11-19
description: HYPHA'da bir olay (incident) bildirin ve izleyin, zaman çizelgesini tutun, kamuyu bilgilendirin, ardından S33D'nin yapay zekâsına olay sonrası incelemenin taslağını yazdırın.
lead: Bildirin, izleyin, çözün, öğrenin. Zaman çizelgesi kendiliğinden dolar ve yapay zekâ olay sonrası incelemenin ilk taslağını yazar.
---
## Bir olay bildirin

- Sorunlar görünümünden: bir alarmda **Olay (incident) aç**. Başlık, önem derecesi (önceliğinden alınır) ve izleyiciye bağlantı doldurulur; zaman çizelgesi grubun geçmişiyle başlar.
- **Olaylar** sayfasından: başlık, 1'den 5'e önem derecesi, sorumlu, müşteri etkisi.

Her olaya çalışma alanı içinde bir numara verilir.

## İzleyin

- **Durum** ve **önem derecesi** değiştirilebilir; her değişiklik zaman çizelgesine girer.
- **Zaman çizelgesi**: ekip notları, herkese açık güncellemeler ve olay açıkken bağlı izleyicilerin her durum değişikliği.
- İzleyicilere, ana makinelere, hizmetlere **bağlantılar**.
- Olayın süresi boyunca bağlı izleyicilerin **grafikleri**.
- **Bildirimler**: oluşturma ve durum değişiklikleri çalışma alanının olay kanallarına gider.

## Kamuyu bilgilendirin

Olayı bir veya daha fazla [durum sayfasına](/tr/docs/status-pages/) bağlayın: başlığı, durumu ve herkese açık güncellemeleri hiçbir iç veri olmadan orada görünür.

## Olay sonrası inceleme

**Olay sonrası inceleme** sekmesi, **Yapay zekâ ile taslak hazırla** düğmesi. HYPHA zaman çizelgesini, bağlı alarmları ve olay sırasında ilgili ana makinelerin hata günlüklerini toplar; ardından S33D'nin modeli Markdown olarak şunları yazar:

- özet, etki, zaman çizelgesi;
- kök neden;
- neyin işe yaradığı, neyin yaramadığı;
- eylemler, bir tablo olarak: eylem, sorumlu, son tarih.

Metin düzenlenebilir kalır. Taslak hazırlama zaman çizelgesine kaydedilir. Yapay zekâ taslaklarının sayısı plana bağlıdır: bkz. [fiyatlandırma](/tr/pricing/).
