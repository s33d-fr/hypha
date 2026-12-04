---
id: traces
path: /tr/docs/traces/
title: İzler, OpenTelemetry, hatalar ve RUM
nav: İzler ve OpenTelemetry
section: Gözlemleyin
order: 32
updated: 2026-11-19
description: HYPHA'ya OpenTelemetry izleri, metrikleri ve günlükleri gönderin; APM, hizmet haritası, hata izleme ve gerçek kullanıcı izleme (RUM).
lead: HYPHA, OpenTelemetry konuşur. Uygulamalarınız izlerini doğrudan veya ana makinedeki ajan üzerinden gönderir; HYPHA hizmetleri, gecikmeleri, hataları ve bir bağımlılık haritasını türetir.
---
## OpenTelemetry verisi gönderin

HYPHA, OTLP'yi HTTP üzerinden, protobuf veya JSON olarak alır:

| Sinyal | Adres |
|---|---|
| İzler | `https://hypha.s33d.fr/v1/traces` |
| Metrikler | `https://hypha.s33d.fr/v1/metrics` |
| Günlükler | `https://hypha.s33d.fr/v1/logs` |

Alım anahtarı `X-Hypha-Api-Key` başlığına veya `Authorization: Bearer <key>` biçiminde konur.

### Ajan üzerinden (önerilir)

Ajanın aktarıcısını açın: uygulamalar loopback'i hedefler, ajan anahtarı ekler ve sunucuya erişilemezse yeniden dener.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### Doğrudan

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### HYPHA'nın sakladıkları

- `service.name` hizmeti verir; `host.name` izi aynı adlı ana makineye bağlar.
- Bir span'in kaynağı `http.route` değerinden gelir, yoksa `url.path`, o da yoksa `db.statement` (200 karakter).
- OTLP “error” durumundaki bir span bir hatadır.
- OTLP metrikleri: gauge'lar ve toplamlar noktalara dönüşür (kümülatif bir toplam bir orana dönüşür); bir histogram `.count`, `.sum`, `.avg` ve yaklaşık kuantiller `.p50`, `.p95`, `.p99` verir.

## APM

{{video:3-traces}}

- **Hizmetler**: her hizmetin verimi, hata oranı, p50, p95 ve p99 gecikmesi.
- **Hizmet sayfası**: işlemler, kaynaklar, grafikler, üst üste bindirilen dağıtımlar, bağlı günlükler ve izleyiciler.
- **İzler**: hizmete, işleme, duruma ve en kısa süreye göre süzün; bir iz, span'leri, öznitelikleri, olayları ve bağlı günlükleriyle bir şelale olarak gösterilir.
- **Hizmet haritası**: span'lerden çizilen bağımlılıklar (başka bir hizmeti, bir veritabanını, harici bir hizmeti çağıran hizmet), duruma göre renklendirilir.
- **Hizmet kataloğu**: her hizmetin ekibi, katmanı, bağlantıları (runbook, depo, belgeler, sohbet), izleyicileri, SLO'ları ve hataları. Runbook bağlantısı, izleyicilerinin bildirimlerinde görünür.

İzleyici şablonları: bir hizmetin HTTP 5xx hataları, p95 gecikmesi, yeni uygulama hatası.

## Hata izleme

**Hatalar** sayfası benzer hataları sorunlar halinde gruplar:

- bir `exception` olayı taşıyan hata span'leri (`exception.type`, `exception.message`, `exception.stacktrace`);
- yığın izi (Python, Java, Go, Node) veya `error.kind` ile `error.stack` taşıyan hata günlük satırları;
- RUM'un bildirdiği JavaScript hataları.

Bir sorunun parmak izi; kaynağı, hizmeti, türü ve yığının ilk beş çerçevesini, satır numaraları veya değerler olmadan dikkate alır. Her sorun yığınını, histogramını ve eşleşen iz veya satırla birlikte son oluşumlarını gösterir. Çözülmüş bir sorun geri gelirse yeniden açılır ve “gerilemiş” olarak işaretlenir. **Çöz**, **Yoksay** ve **Açıkla** düğmeleri.

## RUM: gerçek kullanıcı izleme

**RUM** sayfasında bir uygulama oluşturun, ardından betiğini sayfalarınıza ekleyin:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

İsteğe bağlı öznitelikler: `data-env`, `data-version`, `data-sample` (izlenen oturumların payı, 0 ile 1 arası), `data-full-url` (sorgu dizesi dahil tam adresi korumak için `true`).

Bağımlılığı olmayan betik; sayfa görüntülemelerini ve yüklenme sürelerini, LCP, CLS ve INP web vitals değerlerini, JavaScript hatalarını ve bir saniyeden yavaş kaynakları toplar. Çerez bırakmaz: oturum sekmede yaşar (`sessionStorage`) ve 30 dakika etkinlik olmazsa sona erer. RUM sayfası görüntülemeleri, oturumları, hataları, web vitals değerlerinin 75. yüzdelik dilimini ve en yavaş sayfaları gösterir.

İstemci belirteci yalnızca RUM olaylarının gönderilmesine izin verir: herkese açık bir sayfada yer alabilir. Başka bir siteden verilerinizi doldurmak için yeterli olmasın diye uygulamanın **izin verilen kaynaklarını** bildirin (Kurulum sekmesi, satır başına bir tane, `https://www.example.com`): başka bir kaynaktan gönderim bu durumda reddedilir. Barındırılan hizmette her uygulama günde en fazla 5 milyon olay alır.
