---
id: self-hosting
path: /tr/docs/self-hosting/
title: Kendi sunucunuzda barındırma
nav: Kendi sunucunuzda barındırma
section: Yönetim
order: 53
updated: 2026-11-21
description: "HYPHA'yı kendi sunucunuza Docker Compose ile kurun (Libre planı): gereksinimler, kurulum, hesaplar, yerel yapay zekâ, güncelleme, yedekleme. Verileriniz sizde kalır."
lead: hypha.s33d.fr ile aynı yazılım, sizin makinenizde, ücretsiz ve sınırsız. Metrikleriniz, günlükleriniz ve izleriniz kendi PostgreSQL veritabanınızda kalır.
---
## Gereksinimler

- Docker ve Docker Compose kurulu 64 bit bir Linux sunucusu (amd64 veya arm64).
- İzlenen ana makine sayısına ve günlük saklama süresine göre bellek ve disk.
- Bir DNS adı ve TLS sertifikası (`fullchain.pem`, `privkey.pem`) ya da deneme için kendinden imzalı bir sertifika (bkz. [Yerel ağda deneme](#trial-on-a-local-network)). Yalnızca HTTPS bağlantı noktası yayımlanır.

## Kurulum

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

`.env` dosyasını doldurun. Zorunlu dört değer:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Sertifikayı kurun, ardından başlatın:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

İlk başlatmada HYPHA veritabanını, kuruluşu (`HYPHA_ORG_NAME`), yönetim hesabını (`HYPHA_ADMIN_LOGIN`, varsayılan `admin`) ve altı temel izleyiciyi oluşturur. `HYPHA_PUBLIC_URL` adresini açın ve oturum açın. Bu adres, arayüzün yazma isteklerinin beklenen kaynağıdır da (istek sahteciliğine karşı koruma): HYPHA'yı bu adres üzerinden açın.

Ardından ajanları **Ayarlar › Ajanı kurun** bölümünden kurun: komut ajanı sunucunuzdan indirir ve ona bağlar (`HYPHA_URL`).

## Yerel ağda deneme

DNS adı veya sertifika yetkilisi yoksa sunucu adresi için kendinden imzalı bir sertifika yeterlidir (burada `192.0.2.20`, kendi adresinizle değiştirin):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` bu durumda `https://192.0.2.20` olur. Tarayıcınız bu sertifikayı ilk ziyarette uyarıyla işaretler. **Ayarlar › Ajanı kurun** sayfası onu tanır: komutları sunucunuzun genel anahtarını sabitler (`HYPHA_TLS_PIN`); kurulum programı, ardından ajan her bağlantıda bunu denetler. Windows'ta komut, Windows Server 2019 ve Windows 10 1803'ten beri bulunan `curl.exe` ile indirir.

Bu sertifikayı ajanlara dokunmadan yenilemek için aynı anahtarı koruyun: `-newkey rsa:2048 -nodes -keyout certs/privkey.pem` yerine `-key certs/privkey.pem`, ardından `docker compose restart nginx`.

## Paketin içeriği

| Hizmet | Rol |
|---|---|
| `db` | PostgreSQL 18; veriler `hypha-db` biriminde |
| `migrate` | şemayı günceller, ardından durur |
| `api` | HYPHA API'si ve ajan veri alımı |
| `worker` | izleyiciler, sentetik testler, bildirimler, veritabanı bölümleri |
| `nginx` | arayüz, imzalı ajan ikilileri, yayımlanan tek bağlantı noktası (HTTPS) |

Herkese açık imajlar: amd64 ve arm64 için `registre-vm.s33d.fr/hypha/server` ve `registre-vm.s33d.fr/hypha/web`.

## Yararlı ayarlar

| Değişken | Amaç |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | alarmları e-postayla göndermek |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | yerel hesaplara ek olarak OpenID Connect ile oturum açma; yalnızca davet edilen hesaplar girebilir |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | telefonlara ve bilgisayarlara anlık bildirimler: `docker compose exec api python -m hypha vapid-key` ile üretilen anahtar (bkz. [Mobil uygulama](/tr/docs/mobile-app/)); boşsa kanal kapalıdır |
| `HYPHA_PUSH_RELAY` | HYPHA iPhone ve Android uygulamalarının bildirimleri: `https://hypha.s33d.fr`, bunları S33D aktarıcısı üzerinden gönderir; aktarıcı bir cihaz bileti ve okuyamadığı, uçtan uca şifreli bir bildirim alır; boş (varsayılan) olduğunda bu bildirimler kapalıdır, uygulamalardan oturum açma ve görüntüleme yine çalışır |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | `api` kapsayıcısından erişilebilen Ollama tarzı model sunucunuz ve üzerindeki model adı; kesinti açıklamaları ve olay sonrası incelemeler (post-mortem) için; boşsa özellik kapalıdır |
| `HYPHA_LLM_TIMEOUT_S` | bir model yanıtı için saniye cinsinden en uzun bekleme süresi (varsayılan 90); GPU yoksa küçük bir model bir kesintinin bağlamını okumak için birkaç dakika harcar: 600 (paketin nginx'inin arkasında en fazla 900) |
| `HYPHA_INGEST_RATE_PER_MIN` | API süreci başına, alım anahtarı başına dakikadaki istek sayısı; 0 (kendi sunucunuzda barındırmada varsayılan): sınır yok. Aşılırsa 429 yanıtı gelir ve ajan daha sonra yeniden gönderir |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | sentetik testlere ve webhook'lara iç adresler yönünde izin vermek |
| `HYPHA_LOG_LEVEL` | sunucunun günlük düzeyi |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | sunucunun kendi izleri, bir ajanın OTLP aktarıcısı üzerinden |

## Hesaplar

Kendi sunucunuzda barındırırken hesaplar yereldir. Bunları **Ayarlar › Üyeler** bölümünden veya komut satırından ekleyin:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Güncelleme

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

`migrate` hizmeti, API yeniden başlamadan önce geçişleri çalıştırır. Paket, imzalı ajan ikililerini ve imzalarını sunar: ajanlarınız sunucunuzdan güncellenir (bkz. [Filo ve güncellemeler](/tr/docs/fleet/)).

## Yedekleme

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Lisanslar

Sunucu ve arayüz **AGPL v3** lisansıyla, ajan **Apache 2.0** lisansıyla dağıtılır. Libre planında sınır ve faturalandırma yoktur. Garantili yanıt süreli destek, barındırılan hizmetin Entreprise planına dahildir.
