---
id: snmp
path: /tr/docs/snmp/
title: SNMP ile ağ cihazları
nav: SNMP
section: Entegrasyonlar
order: 22
updated: 2026-11-19
description: Anahtarları, yönlendiricileri, NAS'ları, yazıcıları ve UPS'leri, cihaza hiçbir şey kurmadan bir HYPHA ajanından SNMP v1, v2c ve v3 ile izleyin.
lead: Bir ajan, ağındaki cihazları sorgular ve onları tam birer ana makine olarak yayımlar. SNMP sırları ajandan asla çıkmaz.
---
## Bir cihaz tanımlama

Cihaza ulaşan bir ajanın yapılandırmasında, tercihen bir `conf.d/20-snmp.yaml` dosyasında (kip 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Cihaz başına diğer ayarlar: `port` (161), `timeout` (5 sn), `retries`, `context`, `interfaces_exclude` (kalıplar), `interface_down`.

Öneriler:

- ajanın adresiyle sınırlı, salt okunur bir hesapla `authPriv` düzeyinde SNMPv3'ü tercih edin;
- SNMP'yi açmadan önce cihazın `public` community değerini devre dışı bırakın;
- `sudo hypha-agent check-config` ile denetleyin, ardından ajanı yeniden başlatın.

## Profiller

`profile: auto`, `sysObjectID` değerini okur ve profili seçer:

| Profil | Eklediği |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: arayüzler, CPU, bellek, depolama |
| `mikrotik` | RouterOS CPU, sıcaklıklar, fanlar, güç kaynakları |
| `synology` | disk, birim ve RAID durumu |
| ASUSTOR (algılanır) | sıcaklıklar, fanlar, disk durumu ve sıcaklığı, birim durumu ve kullanımı; `snmp.disk.health` ve `snmp.volume.health` kontrolleri |
| `printer` | yazıcı durumu ve sarf malzemesi düzeyleri |
| `ups` | UPS-MIB: pil şarjı, çalışma süresi, çıkış yükü |

## Metrikler ve kontroller

| Metrik | Birim |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | saniyedeki bayt |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | arayüz hızının yüzdesi |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | saniyedeki paket |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | durum |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | yüzde |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | derece, RPM, durum |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | yüzde, saniye |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | saniye, milisaniye |

Kontroller:

- `snmp.can_poll`: cihaz yanıt vermeyi bıraktığında kritik;
- `snmp.interface.status`: yönetimsel olarak açık ama kapalı olan bir arayüz için kritik. `interface_down: seen` (varsayılan) ile yalnızca daha önce açık görülmüş bir arayüz sayılır: boş bir anahtar bağlantı noktası OK kalır. `always` kuralı açık olan her arayüze uygular.

## Trap'ler

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Alınan her v1 veya v2c trap bir olaya dönüşür (`source:snmp type:snmp_trap`), dakikada en çok 60. Bir “olay” izleyicisi bunlar için alarm verebilir.

## Arayüzde

- **Altyapı** türe göre süzer (sunucular veya ağ cihazları). Bir cihaz sayfası kimliğini ve arayüzlerini tablo olarak gösterir: ad, takma ad, durum, hız, verim, hatalar ve küçük grafikler.
- **Ayarlar › Cihazlar**, görülen cihazları, onları sorgulayan ajanı ve son temaslarını listeler.
- Ağ haritası cihazları düğüm olarak gösterir.

Katalog şablonları (**Ağ** ailesi): ağ arayüzü kapalı, cihaza ulaşılamıyor.
