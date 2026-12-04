---
id: virtualization
path: /tr/docs/virtualization/
title: "Hipervizörler: vSphere, Proxmox VE, Hyper-V, KVM ve VirtualBox"
nav: Sanallaştırma
section: Entegrasyonlar
order: 24
updated: 2026-11-19
description: ESXi ve vCenter'ı, Proxmox VE'yi, Hyper-V'yi, libvirt'li KVM'yi ve VirtualBox'ı HYPHA ile salt okunur izleyin: ana makineler, VM'ler, veri depoları, yedeklemeler, anlık görüntüler.
lead: Hipervizörlerin ve VM'lerinin durumu, salt okunur olarak; VM'lerin içine kurulu ajanların yanında.
---
## VMware vSphere (ESXi ve vCenter)

Bir ESXi ana makinesine ajan kurulmaz: filonuzdaki bir ajan, **ReadOnly** rolüne sahip bir hesapla vSphere API'sini sorgular.

```yaml
integrations:
  vsphere:
    interval: 60s
    targets:
      - name: vcenter
        url: https://vcenter.example/sdk
        username: hypha@vsphere.local
        password: "…"
        thumbprint: "AA:BB:…"     # SHA-1 fingerprint of a self-signed certificate
        # insecure: true          # avoid: accepts any certificate
        tags: {site: paris}
```

HYPHA'nın topladıkları:

- ESXi ana makineleri: durum, alarmlar, bakım kipi, CPU, bellek, çalışan VM'ler, çalışma süresi (`vsphere.host.*`);
- veri depoları: erişilebilirlik ve kullanım (`vsphere.datastore.*`);
- VM'ler: güç, durum, konuk heartbeat'i, CPU, bellek, en eski anlık görüntünün yaşı (`vsphere.vm.*`);
- vSphere olayları.

ESXi ana makineleri ve VM'ler **Altyapı** bölümünde kaynak olur. Bir HYPHA ajanı da çalıştıran bir VM, ana makinesiyle seri numarası üzerinden (“VMware-…”) eşleştirilir: tek satır olur ve sayfası vSphere'in onun hakkında söylediklerini gösterir.

## Proxmox VE

Kümeyi okumanın iki yolu:

- **Bir Proxmox düğümünde**: ajan, hesapsız, ayrı ve sınırlandırılmış bir systemd biriminde root olarak `pvesh` kullanır. Kümeyi yalnızca çevrimiçi ilk düğüm okur: diğer ajanlar yinelenen veri üretmeden sessiz kalır.
- **Uzaktan**: **PVEAuditor** rolüne sahip bir belirteçle API.

```yaml
integrations:
  proxmox:
    url: https://pve.example:8006
    token_id: "hypha@pve!readonly"
    token_secret: "…"
    ca_file: /etc/hypha/pve-ca.pem
```

Kontroller: küme çoğunluğu (quorum), düğüm çevrimdışı, depolama kullanılamıyor, istenen durumun dışındaki HA konuğu, her düğümün son yedeklemesi (vzdump) başarısız; sonraki başarılı olur olmaz temizlenir. Düğümler, depolamalar ve konuklar (VM'ler ve kapsayıcılar) için metrikler. Başarısız görevler olay olur.

## Hyper-V

Windows'ta ajan, Hyper-V hizmeti mevcutsa `Get-VM` çıktısını okur; ayar gerekmez.

- VM başına `hyperv.vm` kontrolü: kritik durum (depolamaya ulaşılamıyor), duraklatılmış, otomatik başlatması “always” iken durmuş, konuk heartbeat'i kaybolmuş.
- `hyperv.vm.replication` kontrolü: çoğaltma sağlığı.
- Metrikler: CPU, atanan ve talep edilen bellek, vCPU'lar, çalışma süresi, denetim noktası sayısı ve en eskisinin yaşı (unutulmuş bir AVHDX dosyası durmadan büyür).

## KVM ve libvirt

Ana makinede, salt okunur `virsh` (varsayılan `qemu:///system`, `uri` ile ayarlanır).

- Etki alanları: durum ve neden, CPU, vCPU'lar, bellek, diskler, ağ (`libvirt.domain.*`).
- Kontroller: çökmüş etki alanı, G/Ç hatası nedeniyle duraklatılmış (dolu havuz, klasik durum), otomatik başlatma açıkken durmuş; depolama havuzu etkin değil veya erişilemiyor.
- Havuzlar: kullanım ve boş alan (`libvirt.pool.*`).

## VirtualBox

Ana makinenin ajanı, tanımlı ve çalışan VM'leri toplar ve durmuş bir otomatik başlatma VM'sini bildirir (`virtualbox.vm.running`). `user` ayarı yalnızca tek bir hesabı izler.

`vm_metrics: true` ile (Linux) çalışan her VM, içine hiçbir şey kurulmadan dışarıdan ölçülür: CPU (VM sürecinin CPU süresinin vCPU'lara oranı), gelen ve giden ağ, bayt ve işlem olarak disk okuma ve yazmaları (VirtualBox'ın genel sayaçları, salt okunur), durum (`virtualbox.vm.*`, `vm` etiketi). VBoxManage, VM'lerin sahibi olan hesabın altında geçici bir systemd biriminde çalışır.

Barındırma sağlayıcıları: `resources: ["s33d-vm-*"]`, adı eşleşen VM'leri kendi başlarına birer kaynak olarak yayımlar (`vm.cpu.usage`, `vm.net.rx`, `vm.net.tx`, `vm.disk.read`, `vm.disk.write`, `vm.disk.read_ops`, `vm.disk.write_ops`; `vm.state` kontrolü: duraklatılmış, takılmış, ani durma, konuktan kapatma). Her VM, onu kiralayan müşterinin HYPHA alanına, müşterinin verdiği adla ve hipervizöre dair hiçbir şey olmadan düşer: S33D Hosting, VPS'lerini müşterilerine böyle gösterir.

## İzleyici şablonları

Kataloğun **Sanallaştırma** ailesi: vSphere bağlayıcısı başarısız, arızalı ESXi ana makinesi, erişilemeyen veya neredeyse dolu veri deposu, arızalı vSphere VM'i, eski anlık görüntü; Proxmox erişilemiyor, çoğunluk (quorum) kaybı, düğüm çevrimdışı, depolama kullanılamıyor veya neredeyse dolu, durumunun dışındaki HA konuğu, başarısız yedekleme; arızalı Hyper-V VM'i, eski denetim noktası, bozulmuş çoğaltma; arızalı KVM VM'i, etkin olmayan veya neredeyse dolu havuz.
