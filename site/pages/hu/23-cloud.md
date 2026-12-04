---
id: cloud
path: /hu/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud és Scaleway
nav: Felhők
section: Integrációk
order: 23
updated: 2026-11-19
description: A HYPHA csak olvasási jogú felhőkonnektorai: AWS EC2-példányok, EBS-kötetek és CloudWatch-riasztások, Azure-beli virtuális gépek és Resource Health, Compute Engine, OVHcloud-szerverek, Scaleway Instances és Elastic Metal.
lead: Egy ügynök csak olvasási jogú fiókkal olvassa a szolgáltató API-ját. A példányok erőforrásokká válnak a HYPHA-ban, a gazdagépeid mellett.
---
## Hogyan működik

- A konnektor egy általad választott ügynökben fut: csak kimenő hozzáférés kell neki a szolgáltató API-jához.
- Amint a hitelesítő adatai be vannak állítva, bekapcsol. Tartsd őket egy, a root számára fenntartott `conf.d` fájlban (600).
- Minden példány vagy szerver **felhőerőforrássá** válik: ügynök nélküli gazdagéppé, amely a lekérdező ügynökhöz tartozik, a szolgáltatónál érvényes állapotával és az ellenőrzéseivel.
- Ha a példányon belül HYPHA-ügynök is fut, a HYPHA összepárosítja a kettőt (azonos sorozatszám vagy azonos nyilvános cím), és egyetlen sort mutat. A gazdagép oldalán ilyenkor a „Konnektorok által látva” felirat jelenik meg.
- Több fiók vagy projekt: egy `instances` lista (lásd a [Konfiguráció](/hu/docs/configuration/#several-instances) oldalt).
- Minden konnektor közzéteszi a `<name>.can_connect` ellenőrzést. A monitorkatalógusban szolgáltatónként van egy „hibázó konnektor” sablon.

## AWS

Az EC2-t, az EBS-t, a CloudWatch-riasztásokat és a fiók azonosítóját olvassa, csak olvasási jogú IAM-szabályzattal:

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

- Példányok: állapot, típus, címek, EC2-állapotellenőrzések és ütemezett események (`aws.ec2.status`).
- Hibás EBS-kötetek (`aws.ebs.volume`), riasztási állapotú CloudWatch-riasztások (`aws.cloudwatch.alarm`).
- A `metrics: true` a példányok CPU-ját adja hozzá a `cloudwatch:GetMetricData` hívással (add hozzá a szabályzathoz). Az AWS ezt a hívást a te számládra terheli: alapértelmezés szerint ki van kapcsolva.

## Azure

Egy szolgáltatásnév (service principal) **Reader** szereppel minden figyelt előfizetésen:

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

- Virtuális gépek: méret, rendszer, tápellátási állapot, címek (interfészek és nyilvános IP-k).
- Az Azure által látott állapot (Resource Health): `azure.vm.health` ellenőrzés. A tulajdonosa által felszabadított (deallocated) virtuális gép nem üzemkimaradás.
- Kiváltott Azure Monitor-riasztások: előfizetésenként egy ellenőrzés, amely visszaáll zöldre, amint egy sem aktív.

## Google Cloud

Egy szolgáltatásfiók **Compute Viewer** szereppel (`roles/compute.viewer`) és a JSON-kulcsa, külön fájlban:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

A projekt minden zónájának példányai: állapot, típus, címek (`gcp.instance.status`). A Google által javított (`REPAIRING`) példány kritikussá válik.

## OVHcloud

Egy OVHcloud API-alkalmazás és egy olvasásra korlátozott „consumer” kulcs: `GET` jogok a `/dedicated/server*`, `/ip*` és `/domain*` útvonalakon.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Amit egy gép ügynöke nem láthat:

- minden dedikált szerver állapota az OVHcloud szemszögéből (`ovh.dedicated_server.state`);
- spam (`ovh.ip.spam`) vagy hackelés (`ovh.ip.antihack`) miatt blokkolt IP-címek;
- folyamatban lévő DDoS-elhárítás (`ovh.ip.mitigation`);
- a szolgáltatások és a domainek lejárata (`ovh.service.renewal`, `ovh.service.days_left`), 6 óránként olvasva;
- az OVHcloud beavatkozásai és feladatai a szervereiden, eseményként.

Csak `GET` kérések mennek ki, 200 ms különbséggel; két menet között legalább 5 perc.

## Scaleway

Egy `InstancesReadOnly` és `ElasticMetalReadOnly` jogú IAM-tag API-kulcsa:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Zónánként: példányok (állapot, zár, ütemezett karbantartás) és Elastic Metal szerverek (állapot, válasz a Scaleway pingjére).

## Mennyibe kerül

- A szolgáltatónál: az EC2, az STS, az Azure Resource Manager és a Compute Engine olvasásait nem számlázzák; az AWS-nél a `DescribeAlarms` belefér a havi ingyenes CloudWatch-kérésmennyiségbe, a `metrics: true` viszont számlázott. Nézd meg a szolgáltatód feltételeit.
- A HYPHA-nál: a konnektor által olvasott minden erőforrás egy eszköznek számít. Lásd az [árakat](/hu/pricing/).
