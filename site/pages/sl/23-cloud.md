---
id: cloud
path: /sl/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud in Scaleway
nav: Oblaki
section: Integracije
order: 23
updated: 2026-11-19
description: "Oblačni konektorji HYPHA samo za branje: primerki AWS EC2, nosilci EBS in alarmi CloudWatch, VM Azure in Resource Health, Compute Engine, strežniki OVHcloud, Instances in Elastic Metal pri Scaleway."
lead: Agent bere API ponudnika z računom samo za branje. Primerki postanejo viri v HYPHA, ob vaših gostiteljih.
---
## Kako deluje

- Konektor teče v agentu po vaši izbiri: potrebuje le odhodni dostop do API ponudnika.
- Vklopi se, takoj ko so nastavljene njegove poverilnice. Hranite jih v datoteki `conf.d`, rezervirani za root (600).
- Vsak primerek ali strežnik postane **oblačni vir**: gostitelj brez agenta, pripet agentu, ki ga poizveduje, s stanjem pri ponudniku in njegovimi preverjanji.
- Če znotraj primerka teče tudi agent HYPHA, ju HYPHA poveže (enaka serijska številka ali enak javni naslov) in prikaže eno vrstico. Stran gostitelja nato prikaže „Seen by connectors“.
- Več računov ali projektov: seznam `instances` (glejte [Konfiguracija](/sl/docs/configuration/#several-instances)).
- Vsak konektor objavi `<name>.can_connect`. Katalog monitorjev ima za vsakega ponudnika predlogo „konektor spodleta“.

## AWS

Bere EC2, EBS, alarme CloudWatch in identiteto računa, prek pravilnika IAM samo za branje:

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

- Primerki: stanje, vrsta, naslovi, preverjanja stanja EC2 in načrtovani dogodki (`aws.ec2.status`).
- Nosilci EBS z napako (`aws.ebs.volume`), alarmi CloudWatch v stanju alarma (`aws.cloudwatch.alarm`).
- `metrics: true` doda CPU primerkov prek `cloudwatch:GetMetricData` (dodajte ga v pravilnik). AWS ta klic zaračuna vašemu računu: privzeto je izklopljen.

## Azure

Glavni subjekt storitve (service principal) z vlogo **Reader** na vsaki nadzorovani naročnini:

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

- VM: velikost, sistem, stanje napajanja, naslovi (vmesniki in javni IP).
- Zdravje, kot ga vidi Azure (Resource Health): preverjanje `azure.vm.health`. VM, ki ga je lastnik sprostil (deallocated), ni izpad.
- Sprožena opozorila Azure Monitor: eno preverjanje na naročnino, ki se vrne v zeleno, takoj ko nobeno ni aktivno.

## Google Cloud

Račun storitve z vlogo **Compute Viewer** (`roles/compute.viewer`) in njegov ključ JSON v ločeni datoteki:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Primerki v vsaki coni projekta: stanje, vrsta, naslovi (`gcp.instance.status`). Primerek, ki ga Google popravlja (`REPAIRING`), postane kritičen.

## OVHcloud

Aplikacija API OVHcloud in ključ „consumer“, omejen na branje: pravice `GET` na `/dedicated/server*`, `/ip*` in `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Kar agent stroja ne more videti:

- stanje vsakega namenskega strežnika, kot ga vidi OVHcloud (`ovh.dedicated_server.state`);
- naslovi IP, blokirani zaradi neželene pošte (`ovh.ip.spam`) ali vdora (`ovh.ip.antihack`);
- aktivno ublažitev DDoS (`ovh.ip.mitigation`);
- potek storitev in domen (`ovh.service.renewal`, `ovh.service.days_left`), prebran vsakih 6 ur;
- posegi in naloge OVHcloud na vaših strežnikih, kot dogodki.

Odhajajo samo zahteve `GET`, v razmiku 200 ms; med dvema prehodoma najmanj 5 minut.

## Scaleway

Ključ API člana IAM z `InstancesReadOnly` in `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Po coni: primerki (stanje, zaklep, načrtovano vzdrževanje) in strežniki Elastic Metal (stanje, odgovor na ping Scaleway).

## Koliko stane

- Pri ponudniku: branja EC2, STS, Azure Resource Manager in Compute Engine se ne zaračunavajo; pri AWS `DescribeAlarms` spada v brezplačni mesečni obseg zahtev CloudWatch, `metrics: true` pa se zaračuna. Preverite pogoje svojega ponudnika.
- Pri HYPHA: vsak vir, ki ga prebere konektor, šteje kot naprava. Glejte [cenik](/sl/pricing/).
