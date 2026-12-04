---
id: downtimes
path: /tr/docs/downtimes/
title: Planlı kesinti süreleri
nav: Kesinti süreleri
section: Uyarı ve müdahale
order: 42
updated: 2026-11-19
description: HYPHA'da izleyicileri, ana makineleri veya etiketleri bir kez ya da bir zamanlamaya göre, geçmişi kaybetmeden kesinti süresine alın.
lead: Bir kesinti süresi boyunca HYPHA değerlendirmeyi ve kaydetmeyi sürdürür, ancak kimseye bildirim göndermez.
---
## Bir kesinti süresi ne yapar

- Kapsanan izleyiciler değerlendirilir ve durumları kaydedilir; hiçbir bildirim gitmez.
- İlgili gruplar, Sorunlar görünümünde “kesinti süresi” işaretini taşır.
- Sonunda hâlâ OK olmayan bir grup, her zamanki gibi bir kez bildirim gönderir.
- Bir olay başlangıcı ve bitişi işaretler.
- Bir durum sayfasında, kesinti süresindeki bir bileşen bunu gösterir.

## Kapsam

- **İzleyiciler**: bir liste veya hepsi.
- **Etiketler**: grup veya ana makine verilen tüm etiketleri taşımalıdır (`env:preprod`, `role:db`).
- **Gruplar**: belirli gruplar (`host:web-02`).

## Süre ve yineleme

- Bir kez: şimdi bir süre için (1 sa, 4 sa, 1 gün veya özel) ya da iki tarih arasında.
- Her gün, her hafta (seçilen günler) veya her ay (ayın günü), belirli bir saatte, bir süre için, seçilen saat diliminde, isteğe bağlı bir bitiş tarihine kadar.

## Nereden ayarlanır

- **Kesinti süreleri** sayfası: liste (önce etkin olanlar), etkilenen izleyicilerin önizlemesiyle oluşturma.
- Bir ana makine sayfası: **Kesinti süresine al** (1 sa, 4 sa, 1 gün, özel).
- Bir izleyici sayfası ve Sorunlar görünümünün bir satırı.
- API üzerinden: `POST /api/v1/downtimes` ile `{"duration_s": 3600, …}` hemen başlar (bkz. [API](/tr/docs/api/)).
