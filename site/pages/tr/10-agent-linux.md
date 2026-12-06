---
id: agent-linux
path: /tr/docs/agent-linux/
title: Ajanı Linux'a kurun
nav: Linux
section: Ajanı kurun
order: 10
updated: 2026-11-19
description: hypha-agent'ı Linux'a tek komutla veya .deb ve .rpm paketlerinden kurun; denetleyin, güncelleyin ve kaldırın.
lead: Bağımlılığı olmayan tek bir ikili dosya, amd64 ve arm64 için. systemd hizmeti olarak çalışır ve bir çekirdeğin yüzde birinden azını kullanır.
---
## Gereksinimler

- amd64 veya arm64 üzerinde systemd'li bir dağıtım (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64 bit Raspberry Pi OS…).
- `hypha.s33d.fr` adresine, doğrudan veya bir proxy üzerinden giden HTTPS erişimi. Ajan ana makinede hiçbir bağlantı noktası açmaz.
- Bir alım anahtarı: **Ayarlar › API anahtarları** veya **Ajanı kurun** sayfasındaki **Anahtar oluştur ve ekle** düğmesi.

## Tek komutla kurulum

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Betik, mimarinize uygun ikili dosyayı indirir, SHA-256 toplamını denetler, `/etc/hypha/hypha.yaml` dosyasını (kip 600) yazar, `hypha-agent.service` birimini kurar ve başlatır. Hiçbir soru sormaz ve yeniden çalıştırılabilir: aynı sürüm hizmeti yeniden başlatmaz.

Kabul edilen değişkenler:

| Değişken | Amaç |
|---|---|
| `HYPHA_API_KEY` | alım anahtarı, ilk kurulumda zorunlu |
| `HYPHA_URL` | hedef sunucu, varsayılan `https://hypha.s33d.fr`; kendi sunucunuzda barındırıyorsanız kendi adresiniz |
| `HYPHA_TAGS` | ajanın gönderdiği her şeye eklenen etiketler: `env:prod,role:web` veya `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | HYPHA'daki ana makine adı (varsayılan olarak sistemin adı) |
| `HYPHA_LANG` | Ajanın yerel günlüğü ve komut satırı dili (`en`, `de`, `ja`…), dosya oluşturulurken belirlenir; **Ayarlar › Ajanı yükle** bölümünde gösterilen komut arayüzün dilini kullanır; varsayılan `fr` |
| `HYPHA_FORCE_CONF` | `1`, mevcut bir yapılandırmadaki `api_key` ve `url` değerlerini yeniden yazar |
| `HYPHA_TLS_PIN` | kendinden imzalı veya dahili otoriteli sertifikası olan, kendi sunucunuzda barındırılan sunucu: açık anahtarının `sha256//…` parmak izi, **Ayarlar › Ajanı kurun** sayfasında gösterilir; indirmeler bunu denetler ve yapılandırma bunu saklar (`tls_pin`) |

`HYPHA_TAGS` ve `HYPHA_HOSTNAME` yalnızca dosya oluşturulurken uygulanır: mevcut bir yapılandırma hiçbir zaman yeniden yazılmaz; yalnızca `HYPHA_FORCE_CONF=1` ile `api_key` ve `url` değişir.

## Paketten kurulum

`.deb` ve `.rpm` paketleri ikili dosyanın yanında, [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS) altında yayımlanır:

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Paket örnek yapılandırmayı kurar. `/etc/hypha/hypha.yaml` dosyasında `api_key` değerini ayarlayın, ardından:

```bash
sudo systemctl start hypha-agent
```

Paketten kurulan ajan paket yöneticisi tarafından güncellenir; bu durumda kurulum betiği onu değiştirmeyi reddeder.

## Denetleme

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Ana makine bir dakika içinde **Altyapı** bölümünde görünür. **Ayarlar › Ajanlar** sayfası sürümünü, her toplayıcının durumunu ve son hatayı gösterir.

## Ajanın varsayılan olarak topladıkları

- Her 15 saniyede sistem metrikleri: CPU, bellek, takas, diskler, G/Ç, ağ, yük, süreçler.
- systemd günlüğü (`journalctl`), son başarılı gönderimden devam ettirilir.
- Her dakika süreçlerin ve ağ bağlantılarının anlık görüntüsü.
- `/var/run/docker.sock` varsa Docker kapsayıcıları.
- Başlangıçta, ardından her 6 saatte bir donanım ve yazılım envanteri.
- Araçlar mevcutsa başarısız systemd birimleri ve geciken zamanlayıcılar, bekleyen güncellemeler, saat, sertifikalar, sensörler ve SMART diskleri.
- Algılanan yazılımlar: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix ve diğer [entegrasyonlar](/tr/docs/integrations/).

Her şey `/etc/hypha/hypha.yaml` ve `/etc/hypha/conf.d/*.yaml` dosyalarında ayarlanır: bkz. [yapılandırma başvurusu](/tr/docs/configuration/).

## Ayrıcalıklar ve kaynak kullanımı

- Ajan, tüm günlükleri ve her sürecin `/proc` bilgisini okumak için `root` olarak çalışır.
- systemd birimi onu sertleştirir: `/usr`, `/boot` ve `/etc` onun için salt okunur, `/home` salt okunur, özel `/tmp`, ayrıcalık yükseltme yok; yalnızca `/var/lib/hypha` altına yazar.
- Düşük öncelik (`Nice=10`, boşta G/Ç sınıfı) ve kontrolden çıkma durumuna karşı üst sınırlar: bir çekirdeğin %25'i, 256 MB bellek.
- Sunucuya ulaşılamazsa gönderimler bir disk arabelleğinde (varsayılan 256 MB) bekler, sonra yeniden gönderilir.

## Güncelleme

- Betik: kurulum komutunu yeniden çalıştırın; hizmeti yalnızca yeni bir sürüm yeniden başlatır.
- Otomatik: `auto_update: true` ile ajan, **Ayarlar › Ajanlar** sayfasında belirlenen hedef sürümü izler ve her ikili dosyanın imzasını denetler. Bkz. [Filo ve güncellemeler](/tr/docs/fleet/).
- Paket: yeni paketi indirdikten sonra `apt upgrade` veya `dnf upgrade`.

## Kaldırma

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Yapılandırma (`/etc/hypha`) ve durum (`/var/lib/hypha`) saklanır. Her şeyi silmek için: `sudo rm -rf /etc/hypha /var/lib/hypha`. Paketten kurulan ajan `apt remove hypha-agent` veya `dnf remove hypha-agent` ile kaldırılır.
