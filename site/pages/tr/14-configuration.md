---
id: configuration
path: /tr/docs/configuration/
title: Ajan yapılandırma başvurusu
nav: Ajan yapılandırması
section: Ajanı kurun
order: 14
updated: 2026-12-04
description: hypha.yaml ve conf.d içindeki her anahtar: anahtar, sunucu, etiketler, günlükler, süreçler, ağ, kontroller, entegrasyonlar, SNMP, eylemler, güncellemeler.
lead: Bir ana dosya, conf.d içinde eklemeler ve yeniden başlatmadan önce her şeyi denetleyen bir komut.
---
## Yapılandırmanın bulunduğu yer

| Sistem | Ana dosya | Eklemeler |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | kapsayıcıdaki `/etc/hypha/hypha.yaml` | bağlanmış `/etc/hypha/conf.d/` |

Okuma kuralları:

- `conf.d/*.yaml` dosyaları ana dosyadan sonra, alfabetik sırayla okunur ve anahtar anahtar birleştirilir: bir nesne birleştirilir, bir liste listenin yerini alır, eksik bir anahtar değerini korur.
- `HYPHA_API_KEY` ve `HYPHA_URL` değişkenleri dosyalara göre önceliklidir.
- Okunamayan veya geçersiz bir dosya ajanı durdurur: yarım okunmuş bir yapılandırma asla olmaz. Bilinmeyen bir anahtar yalnızca bir uyarıdır.

Her yeniden başlatmadan önce:

```bash
sudo hypha-agent check-config
```

Komut, sırları maskelenmiş birleştirilmiş yapılandırmayı gösterir ve her hatanın kaynak dosyasını belirtir.

## Genel anahtarlar

| Anahtar | Varsayılan | Amaç |
|---|---|---|
| `api_key` | (zorunlu) | alım anahtarı, `hph_` ve ardından 40 karakter |
| `url` | `https://hypha.s33d.fr` | alım sunucusu; kendi sunucunuzda barındırıyorsanız kendi adresiniz |
| `hostname` | sistem adı | HYPHA'daki ana makine adı |
| `language` | `fr` | Yerel günlüğün, `hypha-agent status` ve diğer komutların dili: 22 arayüz kodundan biri (`en`, `de`, `ja`…); `HYPHA_LANG` bunu geçersiz kılar. HYPHA'ya gönderilen metinler her kullanıcının dilini izler |
| `tags` | `{}` | ajanın gönderdiği her şeye eklenen etiketler; anahtarlar `a-z 0-9 _ . - /` |
| `interval` | `15s` | metrik ve kontrol aralığı (en az 1 sn) |
| `tls_skip_verify` | `false` | sertifika denetimlerini yalnızca dahili sertifikalı, kendi sunucunuzda barındırılan bir sunucu için kapatın |
| `proxy` | (boş) | HTTP proxy; boş = `HTTPS_PROXY` ve `NO_PROXY` değişkenleri |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | başarısız gönderimler için disk arabelleği; sınır aşılınca en eskiler silinir |

## Günlükler

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Bir JSON satırı çözümlenir: `message` veya `msg` ileti olur, `level` veya `severity` durum olur, geri kalanı özniteliklere gider. Bir ileti 32 KiB'ta kesilir. Sunucu tarafında hacmi azaltmak için ayrıca bkz. [dışlama filtreleri](/tr/docs/logs/#exclusion-filters-and-sampling).

## Süreçler, ağ, kapsayıcılar

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Kontroller

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

HTTP ve TCP kontrolleri ana makineden başlar: dahili adresleri görürler. Geçmişi ve doğrulamaları olan zamanlanmış testler için bkz. [sentetik testler](/tr/docs/synthetics/).

## Entegrasyonlar

Her entegrasyon, yazılımı algılandığında kendiliğinden açılır (`enabled: auto`), ya da zorla açılır (`true`) veya kapatılır (`false`). Durumu **Ayarlar › Ajanlar** sayfasında görünür: tamam, yok, devre dışı veya karşılaşılan hata. Her biri [Entegrasyonlar](/tr/docs/integrations/), [Veritabanları](/tr/docs/databases/), [SNMP](/tr/docs/snmp/), [Bulutlar](/tr/docs/cloud/), [Sanallaştırma](/tr/docs/virtualization/), [Kubernetes](/tr/docs/kubernetes/), [Yapay zekâ ve GPU](/tr/docs/ai-and-gpu/) ve [Genel toplama](/tr/docs/generic-collection/) sayfalarında anlatılır (`integrations.openmetrics`, `integrations.plugins`: listeler, `conf.d` dosyaları arasında da birleşir).

### Birden çok örnek

Bir entegrasyonun birden çok hedefini okumak için (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata) bir `instances` listesi verin. Her girdinin bir `name` değeri vardır (küçük harfler, rakamlar, `-` ve `_`), entegrasyonun varsayılan değerlerinden başlar ve `conf.d` dosyaları arasında birleşir. Verileri `instance_name` etiketini taşır.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Uygulama metrikleri ve izler

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Geri döngü (loopback) dışında dinlemek bir uyarı tetikler: bağlantı noktasını ağa açar.

Syslog alımı (`syslog:`, varsayılan olarak kapalı) [Genel toplama](/tr/docs/generic-collection/#syslog-reception) sayfasında anlatılır.

## Denetim kanalı, güncellemeler, eylemler

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

Eylemler varsayılan olarak kapalıdır. Ajanın kendi hizmetine, liste ne olursa olsun asla dokunulmaz. Adlandırılmış bir betiğin yolu mutlak olmalı, root'a ait olmalı ve ne grup ne de diğerleri tarafından yazılabilir olmalıdır; bağımsız değişken olmadan çalışır ve çıktısı 64 KiB ile sınırlıdır. Bkz. [Açıkla ve onar](/tr/docs/explain-and-repair/) ve [Filo ve güncellemeler](/tr/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

Sürümler, profiller ve SNMPv3 ayarları [SNMP](/tr/docs/snmp/) sayfasındadır. SNMP sırları ajanın yapılandırmasında kalır: sunucuya asla gitmez.
