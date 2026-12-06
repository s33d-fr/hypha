---
id: agent-windows
path: /tr/docs/agent-windows/
title: Ajanı Windows'a kurun
nav: Windows
section: Ajanı kurun
order: 11
updated: 2026-11-19
description: hypha-agent'ı Windows ve Windows Server'a tek PowerShell komutuyla kurun; hizmet, olay günlükleri, güncelleme ve kaldırma.
lead: Performans sayaçlarını, olay günlüklerini ve hizmetleri okuyan bir Windows hizmeti, “Hypha Agent”.
---
## Gereksinimler

- Windows Server 2016 veya üstü ya da Windows 10 ve 11, 64 bit (amd64).
- **Yönetici olarak** çalıştırılan PowerShell.
- `hypha.s33d.fr` adresine giden HTTPS erişimi. Ajan hiçbir bağlantı noktası açmaz.
- Bir alım anahtarı (**Ayarlar › API anahtarları**).

## Tek komutla kurulum

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Satırın başı, PowerShell 5.1'in Windows Server 2016 ve 2019'da varsayılan olarak desteklemediği TLS 1.2'yi etkinleştirir. **Ayarlar › Ajanı kurun** sayfası bu komutu yapıştırmaya hazır olarak verir.

Betik `hypha-agent.exe` dosyasını `C:\Program Files\Hypha` klasörüne indirir, SHA-256 toplamını denetler, `C:\ProgramData\Hypha\hypha.yaml` dosyasını yazar, ardından **Hypha Agent** hizmetini (kısa adı `HyphaAgent`) kurar ve başlatır: otomatik başlatma, LocalSystem hesabı, arıza durumunda yeniden başlatma.

`HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` ve `HYPHA_TLS_PIN` değişkenleri (`curl.exe` üzerinden, Windows Server 2019 ve üstü) [Linux](/tr/docs/agent-linux/#install-in-one-command)'taki gibi çalışır.

## Denetleme

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Ajanın varsayılan olarak topladıkları

- CPU, bellek (ayrılmış bellek dahil), sayfa dosyası, diskler, G/Ç, ağ, süreçler.
- **System** ve **Application** olay günlükleri (liste `logs.windows_eventlog` ile belirlenir ve süzülür, bkz. [Windows](/tr/docs/windows/)).
- Seçtiğiniz performans sayaçları ve WMI sorguları, Active Directory etki alanı denetleyicileri ve DNS sunucuları: bkz. [Windows](/tr/docs/windows/).
- Hizmetler: Windows Server'da durmuş bir otomatik hizmet bildirilir. Kendiliğinden durduğu bilinen güncelleme hizmetleri dışarıda bırakılır; kendi hizmetlerinizi `checks.windows_services_exclude` içine ekleyin.
- Bekleyen Windows güncellemeleri, saat (`w32tm`), bilgisayar deposundaki sertifikalar.
- Mevcutsa IIS, SQL Server, Exchange ve Hyper-V. Bkz. [Entegrasyonlar](/tr/docs/integrations/) ve [Sanallaştırma](/tr/docs/virtualization/).

Masaüstü sürümünde durmuş hizmetler varsayılan olarak bildirilmez: onları izlemek için `checks.windows_auto_services: always` ayarlayın.

## Antivirüs yazılımı

Bazı antivirüs ürünleri, tanımadıkları bir yürütülebilir dosyanın ilk çalıştırılmasını bekletir veya reddeder. Bir kurulum “Access denied” hatasıyla başarısız olursa `C:\Program Files\Hypha\hypha-agent.exe` dosyasına izin verin.

Otomatik güncelleme sırasında ajan, `C:\ProgramData\Hypha\update\` klasörüne indirilen ikili dosyayı bir kez çalıştırır ve yanıt vermesi için en çok 3 dakika bekler. Reddedilirse, daha uzun bekletilirse veya karantinaya alınırsa ajan eski ikili dosyayı tutar ve Ajanlar sayfası **antivirüs tarafından engellendi** bilgisini gösterir. Bu klasöre antivirüste izin verin veya yeni ikili dosyayı bir kez yönetici olarak çalıştırın, ardından **HyphaAgent** hizmetini yeniden başlatın: yeni bir deneme hemen başlar. Aksi halde ajan bir saat sonra, en fazla üç kez yeniden dener. Ayrıntılar: [Antivirüs ve otomatik güncellemeler](/tr/docs/fleet/#antivirus-and-automatic-updates).

## Güncelleme

Kurulum komutunu yeniden çalıştırın veya filonun `auto_update: true` ile kendini güncellemesine izin verin: bkz. [Filo ve güncellemeler](/tr/docs/fleet/).

## Kaldırma

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Hizmet ve ikili dosya kaldırılır. `C:\ProgramData\Hypha` (yapılandırma ve durum) yerinde kalır.
