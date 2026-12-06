---
id: agent-macos
path: /tr/docs/agent-macos/
title: Ajanı macOS'a kurun
nav: macOS
section: Ajanı kurun
order: 11
updated: 2026-12-04
description: hypha-agent'ı macOS'a tek komutla launchd daemon'u olarak kurun; neler topladığı, denetleme, güncelleme ve kaldırma.
lead: Aynı ajan, launchd daemon'u olarak, Apple çipli ve Intel işlemcili Mac'ler için.
---
## Gereksinimler

- Apple çipli (arm64) veya Intel işlemcili (amd64) bir Mac. Rosetta altında betik yine de arm64 ikili dosyasını seçer.
- Bir yönetici hesabı (`sudo`).
- `hypha.s33d.fr` adresine giden HTTPS. Ajan hiçbir ağ bağlantı noktası açmaz.
- Bir alım anahtarı: **Ayarlar › API anahtarları** veya **Ajanı kurun** sayfasındaki **Anahtar oluştur ve ekle** düğmesi.

## Tek komutla kurulum

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Betik ikili dosyayı indirir, SHA-256 toplamını denetler, `/etc/hypha/hypha.yaml` dosyasını (kip 600) yazar, `fr.s33d.hypha-agent` daemon'unu `/Library/LaunchDaemons` içine kurar ve ardından başlatır. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` ve `HYPHA_TLS_PIN`, [Linux](/tr/docs/agent-linux/)'ta olduğu gibi çalışır.

| Yol | İçerik |
|---|---|
| `/usr/local/bin/hypha-agent` | ikili dosya |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | yapılandırma |
| `/var/lib/hypha` | durum ve gönderim arabelleği |
| `/var/log/hypha-agent.log` | ajanın günlüğü; ajan onu 10 MB'ta kendisi döndürür |

`curl` ile indirilen ikili dosya karantina özniteliği taşımaz: Gatekeeper onu durdurmaz.

## Denetleme

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Ajanın macOS'ta topladıkları

- Her 15 saniyede sistem metrikleri: CPU, bellek, takas, birimler, G/Ç, ağ, yük, süreçler, açık tanımlayıcılar. Disk kullanımı `/System/Volumes/Data` üzerinden okunur: macOS'un kendisi için bağladığı birimler (mühürlü sistem, VM, Preboot…) hesaba katılmaz.
- Her dakika süreçlerin ve ağ bağlantılarının anlık görüntüsü.
- Başlangıçta, ardından her 6 saatte bir envanter: model, seri numarası, donanım yazılımı, çip, bellek, NVMe ve SATA diskler (`system_profiler`), macOS sürümü, Homebrew formülleri ve cask'leri, `/Applications` içindeki uygulamalar.
- Bekleyen güncellemeler: macOS'un kendi denetiminden sonra tuttuğu liste. Ajan Apple'a asla sorgu göndermez.
- launchd daemon'ları: `/Library/LaunchDaemons` içinde, çalışır durumda kalması gereken (`KeepAlive`) ve art arda iki okumada durmuş bulunan üçüncü taraf bir daemon, `launchd.job` kontrolünü kritik duruma geçirir. `checks.launchd_jobs`, durumu her okumada bildirilen daemon'lar ekler. Apple'ın daemon'ları izlenmez.
- Ağda dinleyen bağlantı noktaları (`defense.listeners` kontrolü) ve algılanan yazılımlar, Linux'ta olduğu gibi.

Ajanın macOS'ta görmedikleri: birleşik günlük (sistem günlükleri toplanmaz, kimlik doğrulama başarısızlıkları sayılmaz), disk beklemesi (`iowait`) ve bir güncellemeden sonra yeniden başlatma gerekip gerekmediği; macOS bunu yayımlamaz. Uzaktan işlemler (bir hizmeti yeniden başlatma) launchd için yoktur.

## Güncelleme

- Betik: kurulum komutunu yeniden çalıştırın; daemon'u yalnızca yeni bir sürüm yeniden başlatır.
- Otomatik: `auto_update: true` ile ajan, **Ayarlar › Ajanlar** sayfasında belirlenen hedef sürümü izler, ikili dosyanın imzasını denetler, onu değiştirir ve kapanır; launchd yenisini başlatır. Bkz. [Filo ve güncellemeler](/tr/docs/fleet/).

## Kaldırma

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemon ve ikili dosya kaldırılır; yapılandırma, durum ve günlük kalır. Her şeyi silmek için: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
