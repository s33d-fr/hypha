---
id: security
path: /tr/docs/security/
title: Güvenlik
nav: Güvenlik
section: Yönetim
order: 54
updated: 2026-12-02
description: "HYPHA güvenlik önlemleri: açık bağlantı noktası olmayan ajan, imzalı güncellemeler, salt okunur bağlayıcılar, izin listesine alınmış onarımlar, özetlenmiş anahtarlar, maskeleme, denetim, Fransa'da barındırma."
lead: HYPHA'nın bir ajanın, bir anahtarın veya bir hesabın yapabileceklerini sınırlamak için neler yaptığı ve verilerinizin nereye gittiği.
---
## Ajan

- Ana makinede varsayılan olarak **açık bağlantı noktası yoktur**: ajan verilerini HTTPS üzerinden gönderir ve talimatlar için sunucuyu kendisi yoklar. StatsD ve OTLP aktarıcısı yalnızca loopback üzerinde dinler; başka herhangi bir adres bir uyarı tetikler.
- **Ağ alıcıları, varsayılan olarak kapalı**: etkinleştirdiğinizde iki alıcı, ana makinenin her adresinde bir bağlantı noktası açar. SNMP trap'leri (`snmp.traps`) UDP 162 numaralı bağlantı noktasında dinler. Syslog alımı (`syslog`) UDP ve TCP üzerinden 514 numaralı bağlantı noktasında dinler. Bunları daraltmak için belirli bir dinleme adresi tanımlayın (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), izin verilen syslog göndericilerini `syslog.allowed_sources` içinde listeleyin ve bu bağlantı noktalarını güvenlik duvarında filtreleyin.
- **Modemler ve savunma**: ajan modemi salt okunur okur ve üzerinde hiçbir şeyi değiştirmez; bağlı cihazlardan yalnızca sayıları ağdan çıkar ve modemin her açılışı, bağlantı noktası ve hedeflediği yerel adresle birlikte gönderilir. Web erişim günlükleri yerinde okunur ve asla gönderilmez. Ajanın savunma için varsayılan olarak okuduğu Windows oturum açma kayıtları (4624, 4625), Security kanalını listeye eklemediğiniz sürece ana makinede kalır. Daha önce görülmüş cihazları tanımak için ajan, ana makinede MAC adreslerinin tuzlanmış hash'ini saklar; bu hash anonim değildir ve ana makineden asla çıkmaz. Savunma algılar ama hiçbir şeyi engellemez. Bkz. [Modemler ve savunma](/tr/docs/boxes-and-defense/).
- **Sunucu sertifikası denetlenir**; denetimi kapatmak (`tls_skip_verify`) bir uyarı tetikler.
- **Ayrıcalıklar**: Linux'ta ajan, tüm günlükleri ve `/proc` dizinini okumak için root olarak çalışır. systemd birimi onu sıkılaştırır: onun için `/usr`, `/boot` ve `/etc` salt okunur, `/home` salt okunur, özel `/tmp`, ayrıcalık yükseltme yok, yazma yalnızca `/var/lib/hypha` altında, CPU ve bellek üst sınırları. Windows'ta LocalSystem hizmeti olarak çalışır.
- **Yapılandırma**: 600 kipinde `hypha.yaml`. Gizli bilgiler (SNMP, veritabanları, bulutlar) ajanın yapılandırmasında kalır ve asla sunucuya gitmez; `check-config` bunları maskelenmiş gösterir.

## İmzalı güncellemeler

Yayımlanan her ikili, **ed25519** ile imzalanmış `SHA256SUMS` içinde listelenir. Ajan imzayı kendisine gömülü genel anahtarla, ardından ikilinin toplamını denetler; sonra yüklemeden önce sürümünü ve yapılandırmayı kontrol etmek için onu çalıştırır. Eksik veya yanlış bir imza güncellemeyi durdurur. Bkz. [Filo ve güncellemeler](/tr/docs/fleet/).

Betikle kurulum, indirilen ikilinin SHA-256 toplamını denetler.

## Salt okunur bağlayıcılar

Her bağlayıcı, sağlayıcının sunduğu en küçük okuma iznini ister:

| Bağlayıcı | İstenen izin |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | abonelik üzerinde Reader rolü |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | `GET` ile sınırlı “consumer” anahtarı |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | ReadOnly rolü |
| Proxmox VE | PVEAuditor rollü belirteç |
| Kubernetes | düğümler, pod'lar, olaylar, iş yükleri üzerinde `get`, `list`, `watch`; secret, günlük veya `exec` yok |
| Veritabanları | `pg_monitor`, `PROCESS` ve `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ `monitoring` etiketi; salt okunur oturumlar |
| SNMP | salt okunur v3 hesabı, `authPriv` önerilir |

## İzin listesine alınmış onarımlar

Uzaktan işlemler varsayılan olarak kapalıdır. Açıkken yalnızca adlandırılmış işlemleri geçirirler; ana makinenin yapılandırmasının izin verdiği hizmetlerde ve bir yasak listesiyle (SSH, ajanın kendisi, systemd). Serbest komut yok; bir betik adıyla belirtilir, yolu ana makineden gelir. Bir işlem bir yönetici tarafından onaylanmalıdır ve kimse almazsa süresi dolar. Bkz. [Açıklama ve onarım](/tr/docs/explain-and-repair/).

## Hesaplar, anahtarlar ve kayıtlar

- Dört rol (okuyucu, üye, yönetici, sahip).
- 40 rastgele karakterlik anahtarlar; HYPHA yalnızca SHA-256 parmak izlerini saklar ve bunları yalnızca bir kez gösterir. Bir alım anahtarı arayüzün API'sini açmaz.
- Bildirim kanallarının gizli bilgileri bir daha asla gösterilmez.
- Arayüzün yaptığı bir yazma işlemi (oturum çerezi) yalnızca HYPHA'nın adresinden geliyorsa kabul edilir (`Sec-Fetch-Site`, `Origin` veya `Referer`): başka hiçbir site, komşu bir alt alan adı bile, sizin adınıza işlem yapamaz. HTTPS üzerinden oturum çerezinin öneki `__Host-` olur: başka hiçbir site onu ayarlayamaz.
- [Denetim kaydı](/tr/docs/accounts-and-roles/#audit-log) her yazma işlemini, yazarını ve IP adresini 13 ay saklar.

## Veriler

- Barındırılan hizmet: S33D'nin kendi altyapısında, Fransa'da. Aktarım sırasında şifreleme (HTTPS).
- Açıklamalar ve olay sonrası incelemeler (post-mortem), S33D'nin modeli tarafından, kendi sunucularında yazılır: hiçbir şey bir yapay zekâ sağlayıcısına gitmez.
- [Maskeleme](/tr/docs/logs/#masking-sensitive-data), gizli bilgileri yazılmadan önce kaldırır; varsayılan olarak `secrets` kuralı için: günlükler, süreçlerin komut satırları, izler, veritabanı sorguları, RUM, olaylar, işlem çıktıları ve modele gönderilen bağlam. Özel ifadeler doğrusal zamanlı bir motorda (RE2) çalışır.
- S33D'den çalıştırılan sentetik testler ve webhook'lar yalnızca genel adresleri hedefler: S33D'nin iç ağı onlara kapalıdır.
- Herkese açık durum sayfaları ve paylaşılan panolar yalnızca sizin seçtiklerinizi gösterir.
- Kendi sunucunuzda barındırma: hiçbir şey sunucunuzdan çıkmaz.

Kişisel verilerin işlenmesi [gizlilik politikasında](/tr/privacy/) açıklanmıştır.

## Bir güvenlik açığını bildirin

Yeniden üretme adımlarıyla birlikte [contact@s33d.fr](mailto:contact@s33d.fr) adresine yazın. Herhangi bir ifşadan önce düzeltmemiz için bize zaman tanıyın.
