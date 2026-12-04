---
id: agent-docker
path: /tr/docs/agent-docker/
title: Ajanı bir Docker kapsayıcısında çalıştırın
nav: Docker
section: Ajanı kurun
order: 12
updated: 2026-11-19
description: hypha-agent'ı, ana makineyi ve kapsayıcılarını izleyen bir Docker kapsayıcısında çalıştırın; birimler, ayrıcalıklar ve günlük dosyaları.
lead: Ajan imajı, üzerinde çalıştığı ana makineyi, onun süreçlerini, ağını ve kapsayıcılarını izler.
---
## Çalıştırma

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

**Ayarlar › Ajanı kurun** sayfasındaki **Docker** sekmesi, komutu yayımlanmış güncel sürümle verir.

| Seçenek | Neden |
|---|---|
| `--network host`, `--pid host` | kapsayıcının değil, ana makinenin ağını ve süreçlerini görmek |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | her bağlantıyı kendi sürecine bağlamak |
| `/proc`, `/sys`, `/` salt okunur | ana makinenin sistem ve disk metrikleri |
| `docker.sock` salt okunur | kapsayıcı listesi ve metrikleri |
| `hypha-agent` birimi | ajan kimliği ve gönderim arabelleği, yeniden başlatmalarda korunur |

## Günlük dosyalarını izleyin

İmaj, ana makinenin systemd günlüğünü okumaz: bunun için ajanı ana makineye kurun ([Linux](/tr/docs/agent-linux/)). Dosyaları izlemek için onları bağlayın, ardından onları tanımlayan bir yapılandırma bağlayın:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

`-e` ile geçirilen `HYPHA_API_KEY` ve `HYPHA_URL` değerleri dosyaya göre önceliklidir.

## Bir kapsayıcıda neler değişir

- Güncellemeler imajla birlikte gelir (yeni bir sürümün `docker pull` komutuyla çekilmesi); ajanın kendisinden asla gelmez.
- Ana makinenin hizmetleri üzerinde uzaktan eylemler kullanılamaz: imajda `systemctl` yoktur.
- Özel sentetik testler, SNMP, envanter ve entegrasyonlar bir ana makinedeki gibi çalışır; ayarları `/etc/hypha/conf.d/` içine bağlanır.

## OpenTelemetry ve StatsD aktarıcısı

`--network host` ile ana makinenin uygulamaları, ajanın OTLP aktarıcısına `127.0.0.1:4318` üzerinden, StatsD'ye `127.0.0.1:8125/udp` üzerinden ulaşır. Bağlanan yapılandırmada `otlp.enabled: true` değerini etkinleştirin. Bkz. [İzler](/tr/docs/traces/).
