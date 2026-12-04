---
id: cloud
path: /hr/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud i Scaleway
nav: Oblaci
section: Integracije
order: 23
updated: 2026-11-19
description: "HYPHA cloud konektori samo za čitanje: AWS EC2 instance, EBS volumeni i CloudWatch alarmi, Azure VM-ovi i Resource Health, Compute Engine, OVHcloud poslužitelji, Scaleway Instances i Elastic Metal."
lead: Agent čita API pružatelja računom samo za čitanje. Instance postaju resursi u HYPHA, uz vaše hostove.
---
## Kako radi

- Konektor radi u agentu po vašem izboru: treba mu samo odlazni pristup API-ju pružatelja.
- Uključuje se čim se postave njegovi vjerodajnici. Čuvajte ih u datoteci `conf.d` rezerviranoj za root (600).
- Svaka instanca ili poslužitelj postaje **resurs u oblaku**: host bez agenta, vezan uz agenta koji ga ispituje, sa stanjem kod pružatelja i njegovim provjerama.
- Ako unutar instance radi i HYPHA agent, HYPHA ih povezuje (isti serijski broj ili ista javna adresa) i prikazuje jedan redak. Stranica hosta tada prikazuje „Seen by connectors“.
- Više računa ili projekata: popis `instances` (pogledajte [Konfiguracija](/hr/docs/configuration/#several-instances)).
- Svaki konektor objavljuje `<name>.can_connect`. Katalog monitora ima za svakog pružatelja predložak „konektor ne uspijeva“.

## AWS

Čita EC2, EBS, CloudWatch alarme i identitet računa, preko IAM pravila samo za čitanje:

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

- Instance: stanje, tip, adrese, EC2 provjere statusa i zakazani događaji (`aws.ec2.status`).
- EBS volumeni s pogreškom (`aws.ebs.volume`), CloudWatch alarmi u stanju alarma (`aws.cloudwatch.alarm`).
- `metrics: true` dodaje CPU instanci preko `cloudwatch:GetMetricData` (dodajte ga u pravilo). AWS ovaj poziv naplaćuje vašem računu: prema zadanim postavkama je isključen.

## Azure

Service principal s ulogom **Reader** na svakoj nadziranoj pretplati:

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

- VM-ovi: veličina, sustav, stanje napajanja, adrese (sučelja i javni IP-ovi).
- Zdravlje kako ga vidi Azure (Resource Health): provjera `azure.vm.health`. VM koji je vlasnik oslobodio (deallocated) nije ispad.
- Aktivirana upozorenja Azure Monitora: jedna provjera po pretplati, vraća se u zeleno čim nijedno nije aktivno.

## Google Cloud

Servisni račun s ulogom **Compute Viewer** (`roles/compute.viewer`) i njegov JSON ključ, u zasebnoj datoteci:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instance u svakoj zoni projekta: stanje, tip, adrese (`gcp.instance.status`). Instanca koju Google popravlja (`REPAIRING`) postaje kritična.

## OVHcloud

OVHcloud API aplikacija i „consumer“ ključ ograničen na čitanje: `GET` prava na `/dedicated/server*`, `/ip*` i `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Što agent računala ne može vidjeti:

- stanje svakog dediciranog poslužitelja kako ga vidi OVHcloud (`ovh.dedicated_server.state`);
- IP adrese blokirane zbog spama (`ovh.ip.spam`) ili hakiranja (`ovh.ip.antihack`);
- anti-DDoS mitigaciju u tijeku (`ovh.ip.mitigation`);
- istek usluga i domena (`ovh.service.renewal`, `ovh.service.days_left`), čitan svakih 6 sati;
- OVHcloud intervencije i zadatke na vašim poslužiteljima, kao događaje.

Odlaze samo `GET` zahtjevi, u razmaku od 200 ms; najmanje 5 minuta između dva prolaza.

## Scaleway

API ključ IAM člana s `InstancesReadOnly` i `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Po zoni: instance (stanje, zaključavanje, zakazano održavanje) i Elastic Metal poslužitelji (stanje, odgovor na Scalewayjev ping).

## Koliko košta

- Kod pružatelja: čitanja EC2, STS, Azure Resource Managera i Compute Enginea ne naplaćuju se; kod AWS-a `DescribeAlarms` spada u besplatan mjesečni opseg CloudWatch zahtjeva, a `metrics: true` naplaćuje se. Provjerite uvjete svog pružatelja.
- Kod HYPHA: svaki resurs koji konektor pročita računa se kao uređaj. Pogledajte [cjenik](/hr/pricing/).
