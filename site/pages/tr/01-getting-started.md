---
id: getting-started
path: /tr/docs/getting-started/
title: HYPHA ile başlarken
nav: Başlarken
section: Başlarken
order: 2
updated: 2026-11-19
description: Bir HYPHA hesabı oluşturun, ilk ajanı kurun ve ilk alarmı alın; hepsi on dakikada.
lead: Bir hesap, bir ajan ve ilk verileriniz bir dakika içinde gelir. On dakika ayırın.
---
## 1. Hesap oluşturun

1. [hypha.s33d.fr](https://hypha.s33d.fr) adresini açın ve **Giriş yap** seçeneğini seçin.
2. S33D hesabınızla giriş yapın veya bir hesap oluşturun: e-posta adresi ya da bir Google, Microsoft, Apple, Facebook veya GitHub hesabı.
3. İlk girişte HYPHA, **çalışma alanınızı** Découverte planında, ücretsiz ve kredi kartı olmadan oluşturur.

Yeni bir çalışma alanı şunlarla birlikte gelir:

- hesabınızın adresine giden bir e-posta bildirim kanalı;
- bu kanala bağlı altı izleyici: ana makine rapor vermiyor, disk neredeyse dolu, bellek doygun, systemd birimi başarısız, Windows hizmeti durdu, sertifikanın süresi dolmak üzere (adları şimdilik Fransızcadır; istediğiniz gibi yeniden adlandırın).

Hiçbir şey ayarlamadan yaygın bir kesintiden haberdar edilirsiniz.

> Verileriniz kendi tesislerinizde mi kalmalı? Aynı yazılımı kendi sunucunuza kurun: bkz. [Kendi sunucunuzda barındırma](/tr/docs/self-hosting/).

## 2. Ajanı kurun

**Ayarlar › Ajanı kurun** sayfasını açın. Sayfa sisteminiz için komutu verir ve sizin yerinize alım anahtarını oluşturabilir (**Anahtar oluştur ve ekle** düğmesi).

Linux'ta:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Windows'ta, yönetici olarak çalıştırılan PowerShell'de:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Sisteme göre ayrıntılar: [Linux](/tr/docs/agent-linux/), [Windows](/tr/docs/agent-windows/), [macOS](/tr/docs/agent-macos/), [Docker](/tr/docs/agent-docker/), [Kubernetes](/tr/docs/kubernetes/).

## 3. Verilerinizi görün

Bir dakika içinde ana makine **Altyapı** bölümünde görünür. Genel bakış metriklerini, ana makine sayfası ise süreçlerini, günlüklerini, kontrollerini ve envanterini gösterir.

Hiçbir ajan bağlı olmadığı sürece genel bakış, size yol gösteren üç adım sunar.

## 4. Alarm alın

Altı varsayılan izleyici ana makineyi zaten izliyor. Daha ileri gitmek için:

- **İzleyiciler › Yeni izleyici › Şablondan** 90'dan fazla şablon sunar: CPU, bellek, 48 saat içinde dolacak disk, sertifikalar, veritabanları, bulutlar, Kubernetes;
- **Ayarlar › Bildirim kanalları** Slack, Teams, Telegram, Discord, PagerDuty, bir webhook ve diğer kanalları ekler;
- her kanalın **Test gönder** düğmesi, bildirimin hedefine ulaştığını denetler.

## 5. Ekibinizi davet edin

**Ayarlar › Üyeler**, bir kişiyi e-posta adresiyle ve bir rolle davet eder: salt okunur, üye, yönetici veya sahip. Davet, kişinin ilk girişinde etkinleşir. Bkz. [Hesaplar ve roller](/tr/docs/accounts-and-roles/).

## Sonraki adımlar

- Ana makinedeki yazılımları bağlayın: [Entegrasyonlar](/tr/docs/integrations/) ve [Veritabanları](/tr/docs/databases/).
- Ağ cihazlarını izleyin: [SNMP](/tr/docs/snmp/).
- Bir AWS, Azure, Google Cloud, OVHcloud veya Scaleway hesabını okuyun: [Bulutlar](/tr/docs/cloud/).
- Bir kesintiyi anlayın ve onarın: [Açıkla ve onar](/tr/docs/explain-and-repair/).
