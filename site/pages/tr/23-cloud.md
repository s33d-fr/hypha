---
id: cloud
path: /tr/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud ve Scaleway
nav: Bulutlar
section: Entegrasyonlar
order: 23
updated: 2026-11-19
description: HYPHA salt okunur bulut bağlayıcıları: AWS EC2 örnekleri, EBS birimleri ve CloudWatch alarmları, Azure VM'leri ve Resource Health, Compute Engine, OVHcloud sunucuları, Scaleway Instances ve Elastic Metal.
lead: Bir ajan, sağlayıcının API'sini salt okunur bir hesapla okur. Örnekler HYPHA'da ana makinelerinizin yanında kaynak olur.
---
## Nasıl çalışır

- Bağlayıcı, seçtiğiniz bir ajanda çalışır: yalnızca sağlayıcının API'sine giden erişime ihtiyaç duyar.
- Kimlik bilgileri ayarlanır ayarlanmaz açılır. Bunları root'a ayrılmış (600) bir `conf.d` dosyasında tutun.
- Her örnek veya sunucu bir **bulut kaynağı** olur: ajanı olmayan, onu sorgulayan ajana bağlı, sağlayıcıdaki durumu ve kontrolleriyle bir ana makine.
- Örneğin içinde bir HYPHA ajanı da çalışıyorsa HYPHA ikisini eşleştirir (aynı seri numarası veya aynı genel adres) ve tek bir satır gösterir. Ana makine sayfası bu durumda “Bağlayıcılar tarafından görüldü” bilgisini gösterir.
- Birden çok hesap veya proje: bir `instances` listesi (bkz. [Yapılandırma](/tr/docs/configuration/#several-instances)).
- Her bağlayıcı `<name>.can_connect` yayımlar. İzleyici kataloğunda her sağlayıcı için bir “bağlayıcı başarısız” şablonu bulunur.

## AWS

EC2, EBS, CloudWatch alarmlarını ve hesap kimliğini salt okunur bir IAM ilkesiyle okur:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["ec2:DescribeInstances", "ec2:DescribeInstanceStatus", "ec2:DescribeVolumes",
               "cloudwatch:DescribeAlarms", "sts:GetCallerIdentity"],
    "Resource": "*"
  }]
}
```

```yaml
integrations:
  aws:
    access_key_id: AKIA…
    secret_access_key: "…"
    regions: [eu-west-3, eu-central-1]
    interval: 5m
    metrics: false
```

- Örnekler: durum, tür, adresler, EC2 durum kontrolleri ve planlı olaylar (`aws.ec2.status`).
- Hatalı EBS birimleri (`aws.ebs.volume`), alarm durumundaki CloudWatch alarmları (`aws.cloudwatch.alarm`).
- `metrics: true`, `cloudwatch:GetMetricData` ile örneklerin CPU değerini ekler (ilkeye ekleyin). AWS bu çağrıyı hesabınıza faturalandırır: varsayılan olarak kapalıdır.

## Azure

İzlenen her aboneliğe **Reader** rolüyle atanmış bir hizmet sorumlusu (service principal):

```bash
az ad sp create-for-rbac --name hypha-lecture --role Reader --scopes /subscriptions/<subscription-id>
```

```yaml
integrations:
  azure:
    tenant_id: "…"
    client_id: "…"
    client_secret: "…"
    subscriptions: ["<subscription-id>"]
```

- VM'ler: boyut, sistem, güç durumu, adresler (arayüzler ve genel IP'ler).
- Azure'un gördüğü sağlık durumu (Resource Health): `azure.vm.health` kontrolü. Sahibi tarafından serbest bırakılmış (deallocated) bir VM kesinti değildir.
- Tetiklenen Azure Monitor alarmları: abonelik başına bir kontrol, hiçbiri etkin olmadığında yeşile döner.

## Google Cloud

**Compute Viewer** rolüne (`roles/compute.viewer`) sahip bir hizmet hesabı ve ayrı bir dosyadaki JSON anahtarı:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Projenin her bölgesindeki örnekler: durum, tür, adresler (`gcp.instance.status`). Google tarafından onarılan bir örnek (`REPAIRING`) kritik olur.

## OVHcloud

Bir OVHcloud API uygulaması ve yalnızca okumayla sınırlı bir “consumer” anahtarı: `/dedicated/server*`, `/ip*` ve `/domain*` üzerinde `GET` hakları.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Bir makinenin ajanının göremedikleri:

- OVHcloud'un gördüğü şekilde her ayrılmış sunucunun durumu (`ovh.dedicated_server.state`);
- spam (`ovh.ip.spam`) veya korsanlık (`ovh.ip.antihack`) nedeniyle engellenen IP adresleri;
- süren DDoS karşıtı hafifletme (`ovh.ip.mitigation`);
- hizmetlerin ve alan adlarının sona ermesi (`ovh.service.renewal`, `ovh.service.days_left`), her 6 saatte okunur;
- sunucularınızdaki OVHcloud müdahaleleri ve görevleri, olay olarak.

Yalnızca `GET` istekleri çıkar, 200 ms arayla; iki geçiş arasında en az 5 dakika.

## Scaleway

`InstancesReadOnly` ve `ElasticMetalReadOnly` izinlerine sahip bir IAM üyesinin API anahtarı:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Bölge başına: örnekler (durum, kilit, planlı bakım) ve Elastic Metal sunucuları (durum, Scaleway'in ping'ine yanıt).

## Maliyeti

- Sağlayıcıda: EC2, STS, Azure Resource Manager ve Compute Engine okumaları faturalandırılmaz; AWS'de `DescribeAlarms`, CloudWatch'un aylık ücretsiz istek hacmi içinde kalır ve `metrics: true` faturalandırılır. Sağlayıcınızın koşullarını kontrol edin.
- HYPHA'da: bir bağlayıcının okuduğu her kaynak bir cihaz sayılır. Bkz. [fiyatlar](/tr/pricing/).
