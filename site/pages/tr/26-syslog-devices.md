---
id: syslog-devices
path: /tr/docs/syslog-devices/
title: Ağ ve güvenlik cihazları (syslog)
nav: Cihazlar (syslog)
section: Entegrasyonlar
order: 26
updated: 2026-11-20
description: Bir güvenlik duvarının veya yönlendiricinin (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) syslog çıktısını bir HYPHA ajanına gönderin; reddedilen trafiği, tehditleri, yönetici girişlerini ve VPN olaylarını okuyun.
lead: Cihaz günlüklerini ağınızdaki bir ajana gönderir; sunucu bunları üreticinin modeliyle ayrıştırır ve tüm cihazlarda ortak öznitelikler türetir.
---
## Nasıl çalışır

1. Cihaz syslog'unu (UDP veya TCP) kendi ağındaki bir HYPHA ajanına gönderir.
2. Ajan onu alır, syslog başlığını çözer ve `parsers` kuralına göre hangi ayrıştırma modelinin uygulanacağını kaydeder (`syslog.parser` özniteliği).
3. Sunucu iletiyi bu modelle ayrıştırır: güvenlik duvarı eylemi, adresler ve bağlantı noktaları, protokol, kural, kullanıcı, arayüz, cihazın kendi önem derecesi, olay türü.

> **Cihazlarda değil, örneklerde test edildi.** Her model, üreticinin herkese açık belgelerinden (üretici hiçbir şey yayımlamıyorsa herkese açık bir entegrasyon kılavuzundan veya belgelenmiş biçimden) alınan satırlara karşı, UDP ve TCP üzerinden bir test ajanına gönderilerek denetlendi. Bu cihazların hiçbiri fiilen bağlanmadı. Modelin tanımadığı bir satır, iletide tüm metnini korur; hiçbir öznitelik eklenmez.

## Bir ajanda alımı açın

Syslog alımı varsayılan olarak kapalıdır. Günlükleri alacak ajana bir `conf.d/40-syslog.yaml` dosyası ekleyin:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- 1024'ün üzerindeki bir bağlantı noktası (burada 5514) ajan için ek hak gerektirmez; 80 numaralı bağlantı noktası reddedilir.
- Ajan hiçbir zaman bir güvenlik duvarına dokunmaz: bağlantı noktasını ana makinede yalnızca gönderen cihazlara açın.
- `match` bir adres, bir CIDR ağı veya syslog başlığındaki ana makine adı (yoksa adres) üzerinde bir kalıptır (`*`, `?`). Eşleşen ilk kural kazanır.
- `rate_limit` (varsayılan 2.000 satır/sn) ve `max_connections` (64) alımı sınırlar; bırakılan satırlar `syslog.dropped` içinde sayılır.
- `sudo hypha-agent check-config` ile denetleyin, ardından ajanı yeniden başlatın.

## Modeller

| Cihaz | `parser` | Alınan biçim | Testlerde kullanılan örnekler |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | üretici: “Sample logs by log type” (FortiOS 7.0) ve Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | üretici (alarm), FortiSIEM (filtre) |
| pfSense | `pfsense` | `filterlog` CSV | üretici (güvenlik duvarı günlüğünü görüntüleme belgesi); Netgate dilbilgisi |
| OPNsense | `opnsense` | `filterlog` CSV (aynı biçim) | Netgate dilbilgisine dayanır |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | PAN-OS 10.2 alan sırasına dayanır |
| Cisco ASA ve FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | üretici (Cisco Security Center); ileti kılavuzu şablonları |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` ardından `Allow` veya `Deny …` | üretici (Fireware 12.12 günlük kataloğu); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | Log Exporter kılavuzunun biçimine dayanır |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | üretici (RouterOS “Log” sayfası) |
| Ubiquiti UniFi ve EdgeOS | `ubiquiti` | çekirdek günlükleri (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (üreticinin sitesi otomatik okumaları reddeder) |

`kv` modeli (1. dalga), `key=value` çiftleri yazan diğer tüm cihazlar için kullanılabilir durumdadır: her anahtar, normalleştirme yapılmadan bir öznitelik olur.

## Üretilen öznitelikler

Cihaz sağladığında her model için aynıdır:

| Öznitelik | Değerler |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | üreticinin olay adı (alt tür, ileti numarası, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (girişler, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | kuralın, ilkenin veya erişim listesinin adı veya numarası |
| `network.source.ip`, `network.source.port` | akış kaynağı |
| `network.destination.ip`, `network.destination.port` | akış hedefi |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokol ve arayüzler |
| `usr.name` | kullanıcı veya yönetici |
| `threat.name`, `threat.type` | imza, virüs, tehdit türü |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tünel, uzak eş, `up` veya `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | cihaz ve bildirdiği önem derecesi |

Üreticinin ham alanları kendi önekleri altında kalır (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip`, gönderen cihazın adresi olarak kalır.

Satırın durumu yükseltilir, asla düşürülmez: tehdit → `warning` (cihaz onu yüksek veya kritik olarak derecelendirirse `error`); başarısız yönetici girişi, VPN hatası, tünel kapalı → `warning`.

Arama örnekleri: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Cihazda göndermeyi yapılandırın

`192.0.2.50` yerine ajanın adresini, `5514` yerine bağlantı noktasını yazın. Menüler sürümler arasında değişir: sürümünüzün belgelerine bakın.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (TCP için `reliable`), `set format default`; ardından istediğiniz ilkelerde günlüğü etkinleştirin.
- **Stormshield**: *Logs - Syslog - IPFIX* modülü, *Syslog* sekmesi: ajana yönelik bir profil (UDP veya TCP, bağlantı noktası, RFC 5424 biçimi), işaretlenmiş günlük aileleri (filtreleme, alarmlar, VPN, yönetim).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, sunucu `192.0.2.50:5514`, içerik *Firewall Events* ve *System Events*. pfSense yalnızca UDP üzerinden gönderir.
- **OPNsense**: *System > Settings > Logging*, uzak hedefler sekmesi: UDP veya TCP aktarımı, `filter` (filterlog) ve `audit` uygulamaları, bağlantı noktası.
- **Palo Alto**: *Device > Server Profiles > Syslog* (sunucu, UDP veya TCP, bağlantı noktası, BSD veya IETF biçimi), ardından kurallarda bir *Log Forwarding* profili (trafik, tehditler) ve *Device > Log Settings* (sistem, yapılandırma, GlobalProtect). Modelin beklediği, varsayılan CSV biçimidir.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (veya `tcp/5514`; TCP ile `logging permit-hostdown` ekleyin, yoksa syslog sunucusu yanıt vermeyi bıraktığında ASA trafiği engeller).
- **SonicWall**: *Device > Log > Syslog*, sunucuyu ekleyin (adres, bağlantı noktası), *Default* biçimi.
- **WatchGuard**: *System > Logging*, *Syslog Server* sekmesi: adres, bağlantı noktası, *Syslog* biçimi.
- **Check Point**: günlük sunucusunda `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, ardından `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, ardından `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS bir günlük kuralının ne yaptığını söylemez: `fw.action` değerinin `deny` olması için drop kurallarında `log=yes log-prefix="drop"` ayarlayın.
- **Ubiquiti**: UniFi Network 9 ve sonrası, *Settings > Control Plane > Integrations > Activity Logging*, SIEM sunucusu (CEF); istediğiniz güvenlik duvarı kurallarında günlük tutma etkin. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` ve kurallarda `log enable`.

## Hazır izleyiciler ve panolar

[İzleyici kataloğunun](/tr/docs/monitors/) *Ağ ve güvenlik cihazları* ailesi; her biri gönderen cihaza göre gruplanır ve isteğe bağlı olarak tek bir modelle sınırlandırılabilir (`parser` değişkeni):

- **Güvenlik duvarı ret artışı** (`fw.action:deny`, 5 dakika);
- **Bir cihazın algıladığı tehditler** (`evt.category:threat`);
- **Bir cihazda başarısız yönetici girişleri** (10 dakika);
- **VPN tüneli kapalı** (`vpn.status:down`) ve **Tekrarlanan VPN hataları** (15 dakika).

Alımın kendi izleyicileri de vardır: *Syslog alımı başarısız*, *Sessiz syslog cihazı*, *Bırakılan syslog satırları*.

Pano kataloğu her model için bir pano sunar (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): cihaz başına alınan satırlar, bırakılan satırlar, ardından reddedilen trafik, tehditler, yönetim, VPN ve hatalar; ajana ve cihaza göre süzülebilir.

## Neler test edildi

Bir test makinesinde bir ajan, ayrıcalıksız bir bağlantı noktasında, önce UDP sonra TCP üzerinden, on bir modelin her örnek satırını aldı; her model kendi adresinden gönderildi; ayrıştırılan öznitelikler HYPHA'da geri okundu. Örnek satırlar ve kaynakları `server/tests/test_equipements.py` içindedir. Test edilmeyenler: gerçek cihazların davranışı (sürüme özgü biçimler, eksik alanlar, hacimler) ve üreticilerin örnek olarak yayımlamadığı yönetici ve VPN iletileri (Stormshield, SonicWall, Check Point, UniFi). Cihazınızdan bir günlük tanınmazsa satır tüm metnini korur: bize anonimleştirilmiş bir örnek gönderin.
