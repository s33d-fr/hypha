---
id: slos
path: /tr/docs/slos/
title: Hizmet düzeyi hedefleri (SLO)
nav: SLO'lar
section: Uyarı ve müdahale
order: 44
updated: 2026-11-19
description: HYPHA'da bir izleyiciden veya iki metrik sorgusundan SLO tanımlayın; hata bütçesini ve tüketim hızını izleyin.
lead: Sayısal bir hedef, bir hata bütçesi ve bütçe çok hızlı eridiğinde bir alarm.
---
## Ölçmenin iki yolu

- **Bir izleyiciden**: OK olduğu sürenin payı. Bir uyarı veya veri yokluğu OK sayılır, bir alarm kötü sayılır. İzleyici oluşturulmadan önceki süre sayılmaz.
- **İki sorgudan**: “iyi” ile “toplam” oranı, örneğin hatasız istekler bölü tüm istekler. Pencere boyunca hiç istek yoksa SLI %100'dür.

Ayarlar: hedef (örneğin %99,9), isteğe bağlı uyarı eşiği, 7, 30 veya 90 günlük pencere.

## HYPHA neyi hesaplar

- **SLI**: pencere boyunca ölçülen değer.
- **Kalan hata bütçesi**: (SLI − hedef) ÷ (100 − hedef), yüzde olarak.
- 1 saat ve 6 saat üzerinden **tüketim hızı**: 1, bütçenin pencerenin sonunda tam olarak tükendiği anlamına gelir.
- **Durum**: iyi, uyarı, hedef kaçırıldı.

Bir SLO sayfası kümülatif SLI'yi hedef çizgisiyle birlikte çizer. `slo` pano widget'ı ve “SLO” raporu bu değerleri yeniden kullanır.

## Alarm verme

Bir `slo` izleyicisi, kalan bütçe bir eşiğin altına düştüğünde veya tüketim hızı 1 sa ya da 6 sa üzerinden bir eşiği aştığında alarm verir. Bir SLO ayrıca bir [durum sayfasının](/tr/docs/status-pages/) bileşeni de olabilir: kaçırılan bir hedef orada “kısmi kesinti” olarak görünür.
