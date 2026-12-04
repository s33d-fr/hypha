---
id: status-pages
path: /tr/docs/status-pages/
title: Herkese açık durum sayfaları
nav: Durum sayfaları
section: Uyarı ve müdahale
order: 45
updated: 2026-11-19
description: HYPHA ile bir durum sayfası yayımlayın - izleyicilerden, sentetik testlerden ve SLO'lardan alınan bileşenler, 90 günlük erişilebilirlik, olaylar (incident) ve kesinti süreleri.
lead: Kendi kendini güncel tutan, hiçbir zaman bir makine adı veya iç değer göstermeyen herkese açık bir sayfa.
---
{{video:6-tableaux-et-statut}}

## Bir sayfa oluşturun

**Ayarlar › Durum sayfaları** (yönetici rolü):

1. bir başlık, bir açıklama ve kısa bir adres (`slug`);
2. izleyiciler, sentetik testler, SLO'lar ve ana makineler arasından seçilen, gruplar halinde düzenlenen bileşenler;
3. yayımlama.

Sayfa `https://hypha.s33d.fr/status/?p=<slug>` adresindedir. Ziyaretçinin açık veya koyu temasını izler.

## Ne gösterir

- Genel bir başlık: çalışıyor, performans düşük, kısmi kesinti, büyük kesinti, bakım.
- Her bileşen ve son 90 güne ait çubuğu; bir günün üzerine gelmek o günün erişilebilirliğini verir.
- Süren olaylar (incident), ardından herkese açık güncellemeleriyle 90 günlük geçmiş.
- Etkin kesinti süreleri ve sonraki 7 günün kesinti süreleri. Sayfanın bir bileşenini kapsayan bir kesinti süresi adını korur; kapsamı olmayan bir kesinti süresi (tüm çalışma alanı) yalnızca saatleriyle “Planlı bakım” olarak görünür: adı iç kalır.

## Durum nasıl hesaplanır

| Kaynak | Kural |
|---|---|
| İzleyici | OK: çalışıyor · uyarı: performans düşük · alarm: kısmi kesinti veya P1 önceliğinde büyük kesinti |
| Etkin kesinti süresi | bakım |
| Sentetik test | son sonucu |
| SLO | hedef kaçırıldı: kısmi kesinti |

Günlük erişilebilirlik, bir izleyici SLO'su gibi hesaplanır. Sayfa 30 saniye önbelleğe alınır. Hiçbir ana makine adı, değer veya sorgu göstermez: yalnızca sizin seçtiğiniz bileşen adları.

Sayfa sayısı plana bağlıdır: bkz. [fiyatlandırma](/tr/pricing/).
