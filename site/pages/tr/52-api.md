---
id: api
path: /tr/docs/api/
title: HYPHA API'si
nav: API
section: Yönetim
order: 52
updated: 2026-11-19
description: "HYPHA REST API'si: anahtarla kimlik doğrulama, veri alımı, OpenTelemetry, dağıtım olayları, izleyiciler, kesinti süreleri, metrikler, günlükler, işlemler."
lead: Arayüzün yaptığı her şey bir JSON API'sinden geçer. Otomatikleştirmek için bir uygulama anahtarı yeterlidir.
---
## Kimlik doğrulama

| Kullanım | Anahtar | Başlık |
|---|---|---|
| Arayüz gibi okumak ve yazmak | uygulama | `X-Hypha-App-Key: hph_…` |
| Veri göndermek | alım | `X-Hypha-Api-Key: hph_…` (OTLP: ayrıca `Authorization: Bearer hph_…`) |

Anahtarlar **Ayarlar › API anahtarları** bölümünde oluşturulur (bkz. [Hesaplar ve roller](/tr/docs/accounts-and-roles/#keys)). Bir uygulama anahtarı, yazarının rolüyle işlem yapar. Temel adres: `https://hypha.s33d.fr/api/v1` (kendi sunucunuzda barındırırken kendi adresiniz).

## Kurallar

- Gövdeler ve yanıtlar JSON; zaman damgaları Unix milisaniyesi cinsindendir (`ts`, `from`, `to`). `from` veya `to` yoksa son bir saat.
- Hata: bir HTTP durumu ve `{"error": "short_code", "detail": "readable sentence"}`.
- Boş bir liste `[]` döndürür; çalışma alanı dışındaki bir nesne 404 `not_found` döndürür.
- Sayfalama: `limit` (varsayılan 100, en fazla 1.000) ve hacim gerektirdiğinde `cursor`.
- Ulaşılan bir plan sınırı, ayrıntısıyla birlikte 402 `plan_limit` döndürür.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Okuma

| Yol | Döndürdüğü |
|---|---|
| `GET /hosts` | ana makineler, durumları ve son 2 dakikadaki değerleri (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | bir ana makine, ajanı, son kontrolleri |
| `GET /problems` | OK olmayan gruplar, önceliğe göre sıralı |
| `GET /monitors`, `GET /monitors/{id}/history` | izleyiciler ve bir izleyicinin geçmişi |
| `POST /metrics/query` | bir veya birkaç sorgunun serileri, formüllerle |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | günlük arama |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | hizmetler, izler, iz ayrıntıları |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | envanter ve tüm filoda paket arama |
| `GET /certificates` | toplanan sertifikalar, son kullanma tarihine göre sıralı |
| `GET /usage` | günlük kullanım |

Metrik sorgusu örneği:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Yazma

| Yol | Etki |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | izleyiciler |
| `POST /monitors/from-template` | şablondan izleyici: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | `until` (ms) değerine kadar veya süresiz (`null`) sessize alır |
| `POST /monitors/{id}/groups/ack` | bir grubu yorumla birlikte onaylar (acknowledge) |
| `POST /downtimes` | kesinti süresi; `{"duration_s": 3600, "scope": {…}}` hemen başlar |
| `POST /incidents`, `POST /incidents/from-alert` | olaylar (incident) |
| `POST /synthetics`, `POST /synthetics/{id}/run` | sentetik testler, anında çalıştırma |
| `POST /dashboards`, `POST /dashboards/import` | panolar |
| `POST /actions` | uzaktan bir işlem önerir; onaylamak veya reddetmek arayüzde açılmış bir oturum gerektirir, asla bir anahtar değil |
| `POST /explain` | yapay zekâ açıklaması: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` ayrıca `host`, `log`, `trace` veya `error` olabilir |

## Olaylar

Bir olay zaman çizelgesinde görünür, grafiklerin üzerine biner ve bir izleyiciyi tetikleyebilir. Örnek, bir dağıtımın sonunda:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

APM grafikleri ve hizmet sayfası, `source:deploy` olaylarını üzerlerine bindirir.

## Veri gönderme

| Yol | İçerik |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | ajan protokolü (JSON gövde, gzip kabul edilir, en fazla 10 MB) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf veya JSON) |
| `POST /api/v1/intake/rum?token=…` | tarayıcı (RUM betiği) |

Kendi uygulamalarınız için ajan üzerinden OpenTelemetry veya StatsD'yi tercih edin: bkz. [İzler](/tr/docs/traces/) ve [Entegrasyonlar](/tr/docs/integrations/#your-own-metrics). Sunucu, 14 gün öncesinden 10 dakika sonrasına kadar olan zaman damgalarını kabul eder.

Alım yanıtları: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 bilinmeyen anahtar; 403 iptal edilmiş veya uygulama anahtarı; 413 gövde çok büyük; 429 hız sınırı; 402 plan sınırı.

## Herkese açık sayfalar

- `GET /api/public/status/{slug}`: yayımlanmış bir durum sayfasının durumu, kimlik doğrulaması olmadan.
- `GET /api/public/dashboards/{token}`: salt okunur paylaşılan bir pano.
