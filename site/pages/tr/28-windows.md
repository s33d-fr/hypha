---
id: windows
path: /tr/docs/windows/
title: "Windows: olay günlükleri, sayaçlar, WMI, Active Directory ve DNS"
nav: Windows
section: Entegrasyonlar
order: 28
updated: 2026-11-21
description: "Windows ve Windows Server'ı HYPHA ile izleyin: kanal, düzey, kaynak ve olay kimliğine göre süzülmüş olay günlükleri, seçtiğiniz performans sayaçları ve WMI sorguları, Active Directory etki alanı denetleyicileri ve Microsoft DNS sunucuları."
lead: "Seçtiğiniz olay günlükleri, yazılımınızın sayaçları ve WMI sınıfları, ayrıca kutudan çıktığı gibi izlenen iki Windows Server rolü: Active Directory ve DNS."
---
Windows ajanı ([kurulum](/tr/docs/agent-windows/)) sistem hesabı altında bir hizmet olarak çalışır: Security dahil tüm günlükleri ve ana makinenin performans sayaçlarını okur. Aşağıdakilerin tümü salt okunurdur.

## Olay günlükleri

Ajan varsayılan olarak **System** ve **Application** günlüklerini gönderir. `logs.windows_eventlog` listesi kanal adlarını veya süzgeçli nesneleri kabul eder:

```yaml
logs:
  windows_eventlog:
    - System
    - channel: Application
      exclude_providers: ["Microsoft-Windows-Security-SPP"]   # sources left out (glob patterns)
    - channel: Security
      event_ids: [4625, 4740, "4720-4726", 4728, 4732, 4756]  # IDs or ranges
      service: windows-security                                # instead of the source name
      tags: {role: dc}
    - channel: Microsoft-Windows-TaskScheduler/Operational
      levels: [critical, error, warning]
```

| Ayar | Etki |
|---|---|
| `levels` | `critical`, `error`, `warning`, `information`, `verbose`, `audit_success`, `audit_failure`; boş = hepsi |
| `event_ids`, `exclude_event_ids` | Tutulan veya dışarıda bırakılan kimlikler (`4625`) veya aralıklar (`4624-4634`) |
| `local_event_ids` | Ajanın kendi kontrolleri için okuduğu (ana makine savunması), asla gönderilmeyen kimlikler; o liste ayarlıysa bunları `event_ids` içine de ekleyin |
| `providers`, `exclude_providers` | tutulan veya dışarıda bırakılan kaynaklar (provider'lar), büyük/küçük harfe duyarsız, `*` ve `?` desenleri kullanılabilir |
| `service` | Kanalın satırları için HYPHA hizmeti (varsayılan: kaynak adı) |
| `tags` | kanalın satırlarına eklenen etiketler |

Listede bir `Security` girdisi yoksa ajan, [ana makine savunması](/tr/docs/boxes-and-defense/) için varsayılan olarak o kanalın 4624 ve 4625 olaylarını yalnızca ana makinede okur: bu satırların hiçbiri gönderilmez. Listenizdeki bir `Security` girdisi, süzgeçleriyle birlikte önceliklidir.

Tutulan düzeyler ve kimlikler Windows'a gönderilen XPath sorgusuna girer: bir etki alanı denetleyicisinin Security günlüğü tamamen okunmaz. Süzülen bir olay gönderilmez, ancak okuma konumu ilerler: yeniden başlatmadan sonra hiçbir şey yeniden okunmaz. Security olayları 0 düzeyindedir; onları `information` ile değil, `audit_success` ve `audit_failure` ile süzün. Adlandırılmış bir kanal (`…/Operational`, `…/Admin`) diğerleri gibi okunur; `wevtutil el` bunları listeler.

Her satırın `eventlog` kaynağı ve şu öznitelikleri vardır: `@eventlog.channel`, `.event_id`, `.provider`, `.record_id`, `.level` (0 ila 5), `.level_name` (yukarıdaki `levels` adları), `.audit` (`success` veya `failure`), `.task`, `.opcode`, `.keywords`, Windows'un kendi dilinde ürettiği etiketler (`.level_text`, `.task_text`, `.opcode_text`, `.keywords_text`), `.user_sid`, `.pid`, `.computer` ve olay verileri (`@eventlog.data.TargetUserName`…). Arama örneği: `source:eventlog @eventlog.event_id:4625`.

`windows.eventlog.events` metriği, toplanan olayları kanal (`channel`) ve durum (`status`) başına sayar. İzleyici şablonları (kataloğun **Windows** ailesi): kritik Windows olayı, beklenmedik kapanma (6008), oturum açma başarısızlıkları (4625, Security kanalını ekleyin), kilitlenen hesap (4740), günlük başına hatalar. Hazır pano: “Journaux d'événements Windows”.

## Performans sayaçları

Yazılımınızın sayaçları, seçtiğiniz gibi, `integrations.perf_counters` içinde: yazılım başına bir küme, birlikte okunur.

```yaml
integrations:
  perf_counters:
    - name: sql-locks                    # instance_name tag
      namespace: sqlserver               # metric prefix (default: the name)
      interval: 30s                      # 10 s to 1 h
      timeout: 10s
      max_series: 500
      counters:
        - path: '\SQLServer:Locks(_Total)\Lock Waits/sec'
          metric: locks.waits            # → sqlserver.locks.waits
          unit: operation_per_second
        - path: '\PhysicalDisk(*)\Avg. Disk sec/Read'
          instance_tag: disk             # one series per instance, tagged disk
          exclude_instances: [_Total]
```

Yollar, Windows'un dili ne olursa olsun nesnelerin ve sayaçların **İngilizce adlarını** kullanır (PowerShell bunları çevrilmiş gösterir). İngilizce liste: `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Perflib\009').Counter`. `(*)` her örneği okur (her biri için bir seri; `instances` ve `exclude_instances` ile süzülür, glob desenleri); adlandırılmış bir örnek (`(_Total)`) tek bir seri verir. `metric` olmadan ad sayaçtan gelir: `% Processor Time` → `processor_time_pct`, `Lock Waits/sec` → `lock_waits_per_s`. “/sec” sayaçları zaten orandır.

Güvenceler: `max_series` aşıldığında fazla seriler atılır; `timeout` süresini aşan bir okuma bırakılır ve o dönene kadar başka bir okuma başlamaz. `perf_counters.can_collect` kontrolü, bir sayaç ana makinede yoksa veya seriler atılıyorsa uyarıya, hiçbir şey okunamıyorsa kritiğe geçer. Okuma metrikleri: `perf_counters.series`, `.series.dropped`, `.duration`.

## WMI sorguları

Sayaçların söylemediği şeyler (durumlar, boyutlar, yazılıma özgü sınıflar) için `integrations.wmi` salt okunur WQL sorguları çalıştırır:

```yaml
integrations:
  wmi:
    - name: os
      class: Win32_OperatingSystem
      properties: [FreePhysicalMemory, NumberOfProcesses]
    - name: physical-disks
      wmi_namespace: root\Microsoft\Windows\Storage   # root\cimv2 by default
      class: MSFT_PhysicalDisk
      properties: [{property: HealthStatus, metric: health}]
      tag_by: [FriendlyName]             # text properties turned into tags
    - name: stopped-services
      class: Win32_Service
      properties: [ExitCode]
      filter: "StartMode = 'Auto' AND State = 'Stopped'"
      tag_by: [Name]
      interval: 5m
```

Her satırın her sayısal özelliği bir `<namespace>.<metric>` serisi olur (varsayılan: özellik adı, `FreePhysicalMemory` → `free_physical_memory`) ve `tag_by` ile etiketlenir (`FriendlyName` → `friendly_name`). WMI'nin metin olarak döndürdüğü 64 bitlik tamsayılar dönüştürülür; sayısal olmayan bir özellik bildirilir (onu `tag_by` içine koyun). Aralık 15 sn ile 1 sa arasındadır (varsayılan 1 dk); sayaçlardakiyle aynı `timeout` ve `max_series` güvenceleri geçerlidir. `wmi.can_query` kontrolü, sorgu hiç satır döndürmezse uyarıya, başarısız olursa kritiğe geçer. Metrikler: `wmi.rows`, `wmi.series`, `wmi.series.dropped`, `wmi.duration`. Bir oran için performans sayacını tercih edin: arada bir okunan bir `Win32_PerfFormattedData_*` sınıfı güvenilmez ortalamalar verir.

Birkaç `conf.d` dosyasındaki `perf_counters` ve `wmi` listeleri birleştirilir. İzleyici şablonları (**Collecte générique** ailesi): okunamayan performans sayaçları, başarısız WMI sorgusu. Hazır pano: “Compteurs de performance et WMI”.

## Active Directory

Bir etki alanı denetleyicisinde (NTDS hizmeti varsa) ajan kendiliğinden açılır: `integrations.active_directory: {enabled: auto}` (kapatmak için `false`).

- **Her 30 sn**, sayaçlar: LDAP oturumları, aramalar, yazmalar ve bind'ler ile süreleri (`active_directory.ldap.*`), dizin okumaları, yazmaları ve aramaları (`.ds.*`), gelen ve giden çoğaltma ile bekleyen işlemler (`.dra.*`), ATQ kuyruğu, Kerberos ve NTLM kimlik doğrulamaları (`.kerberos.*`, `.ntlm.authentications`), Netlogon semaforları, NTLM kimlik doğrulama darboğazı (`.netlogon.*`).
- **Her 30 sn**, rolün mevcut hizmetlerinin `active_directory.service` kontrolü: NTDS, Netlogon, Kdc, ADWS, DFSR, IsmServ, W32Time, LanmanServer, DNS (devre dışı bir hizmet yok sayılır); NTDS durdurulduğunda veya sayaçları okunamadığında `active_directory.can_connect` kritik olur.
- **Her 5 dk**, PowerShell ile (ADWS'nin sunduğu ActiveDirectory modülü): gelen çoğaltma ortakları, ortak ve bölüm başına `active_directory.replication` kontrolü (hatada uyarı, 24 saattir veya hiç başarı yoksa kritik), son başarının yaşı (`.replication.age`), tutulan FSMO rolleri (`.fsmo_roles` ve `can_connect` iletisinde), `active_directory.sysvol` kontrolü (SYSVOL ve NETLOGON paylaşımları).
- **Directory Service** ve **DFS Replication** günlükleri toplamaya eklenir (dışarıda bırakmak için `logs: false`; `logs.windows_eventlog` içinde aynı kanal için bir girdi varsa süzgeçleriyle o geçerli olur).

İzleyici şablonları (**Active Directory** ailesi): etki alanı denetleyicisi kapalı, rol hizmeti durdu, çoğaltma başarısız, SYSVOL veya NETLOGON paylaşılmıyor, yavaş LDAP bind'leri, Netlogon darboğazı (NTLM). Hazır pano: “Active Directory”. Oturum açma başarısızlıkları ve kilitlenen hesaplar için Security kanalını ekleyin (yukarıya bakın).

## Microsoft DNS

Bir Windows DNS sunucusunda (DNS hizmeti varsa) aynı ilke: `integrations.windows_dns`.

```yaml
integrations:
  windows_dns:
    exclude_zones: ["*.in-addr.arpa"]   # zones neither checked nor measured (glob patterns)
    test_zone: example.com              # zone of the SOA question (default: the first primary zone)
    address: 127.0.0.1:53               # the server's address if it does not listen on loopback
```

- **Her 30 sn**: alınan sorgular (UDP, TCP, bırakılanlar), yanıtlar, özyinelemeli sorgular ile hataları ve zaman aşımları, dinamik güncellemeler (`windows_dns.*`); reddedilen güncellemeler, başarısız güvenli güncellemeler, başarılı ve başarısız bölge aktarımları (iki okuma arasında sayılır); önbellek ve veritabanı belleği.
- **Her 30 sn**, ajan sunucuya gerçek bir SOA sorusu sorar: hizmet durmuşsa, yanıt vermiyorsa, bir hatayla (REFUSED, SERVFAIL…) veya yetkisiz yanıt veriyorsa `windows_dns.can_connect` kritik olur; yanıt süresi `windows_dns.response_time`.
- **Her 5 dk**, PowerShell ile (DnsServer modülü): bölge başına `windows_dns.zone` kontrolü (duraklatılmışsa veya ikincil bir bölgenin son aktarımı başarısızsa uyarı, kapatılmışsa veya süresi dolmuşsa kritik), birincil bölgelerin seri numarası (`windows_dns.zone.serial`), ikincil bölgelerin son başarılı aktarımının yaşı.
- **DNS Server** günlüğü toplamaya eklenir. Kayıt değişiklikleri `Microsoft-Windows-DNSServer/Audit` kanalındadır; saklamak istiyorsanız onu `logs.windows_eventlog` içine ekleyin (çok sayıda dinamik güncellemede büyüktür).

İzleyici şablonları (**DNS Microsoft** ailesi): sessiz DNS sunucusu, başarısız bölge, özyineleme hataları. Hazır pano: “DNS Microsoft”.

## WSUS

Prob **varsayılan olarak kapalıdır**: yalnızca açık bir kararla, WSUS sunucusunun kendisinde başlar (`integrations.wsus.enabled: true`). WSUS yönetim API'sini (PowerShell, rol konsoluyla kurulan `Microsoft.UpdateServices.Administration` derlemesi) salt okunur olarak okur: hiçbir şey onaylanmaz, reddedilmez, eşitlenmez veya temizlenmez.

```yaml
integrations:
  wsus:
    enabled: true
    stale_days: 30          # computers with no report for this many days
    sync_max_age: 48h       # last successful synchronisation older than this: warning
```

- **Her 60 sn**: rol hizmetleri (`WsusService`, IIS `W3SVC`, iç veritabanı `MSSQL$MICROSOFT##WID`), hizmet başına `wsus.service` kontrolü.
- **Her 5 dk**, bir arıza görüldüğü sürece her dakika: bilgisayarlar (`wsus.computers`, `.needing_updates`, `.with_errors`, `.stale`), güncellemeler (`wsus.updates.total`, `.approved`, `.declined`, `.expired`, `.not_approved`, `.critical_not_approved`, `.needing_files`, `.with_client_errors`, `.with_server_errors`), eşitleme (son başarılıdan bu yana `wsus.sync.age`, `wsus.sync.duration`, `wsus.sync.failed`), SUSDB boyutu (iç veritabanı) ve içerik klasörünün boş alanı (`wsus.database.size`, `wsus.content.free`).
- Kontroller: `wsus.can_connect` (hizmet durmuş veya API başarısız: CRIT), `wsus.sync` (son eşitleme başarısız: CRIT, WSUS iletisiyle birlikte; hiç başarılı yok, `sync_max_age` değerinden eski veya iptal edilmiş: WARN; sürüyor: OK), `wsus.app_pool` (IIS `WsusPool` havuzu durmuş: CRIT).

İzleyici şablonları: **WSUS injoignable**, **Synchronisation WSUS en échec**, **Service du rôle WSUS arrêté**, **Pool d'applications WsusPool arrêté**, **Ordinateurs en défaut dans WSUS**, **Place libre du contenu WSUS**. Hazır pano: **WSUS**.

Bir test WSUS sunucusunda (Fransızca Windows Server 2025, WID iç veritabanı) test edildi, HYPHA'da görüldü: hiç eşitlenmemiş (WARN), Microsoft Update ile ilk eşitleme sürüyor (OK), WsusService ve WsusPool havuzu durmuş (CRIT, dönüşte OK), var olmayan bir proxy'nin yol açtığı eşitleme hatası (CRIT, WSUS iletisiyle birlikte). Gerçek bir sunucuda henüz görülmedi: başarılı bir eşitleme (ilk kategori eşitlemesi test makinesinde bir saatten uzun sürdü) ve rapor veren istemci bilgisayarlar.

## Uyumluluk

Windows Server 2016 ve sonrası; günlükler, sayaçlar ve WMI için ayrıca Windows 10 ve 11. Fransızca Windows Server 2025 üzerinde, dizin tümleşik DNS'li bir etki alanının tek etki alanı denetleyicisinde kanıtlandı: birkaç denetleyici arasındaki çoğaltma ve ikincil bölgeler okunuyor ancak gerçek bir sunucuda henüz kanıtlanmadı.
