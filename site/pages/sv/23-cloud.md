---
id: cloud
path: /sv/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud och Scaleway
nav: Moln
section: Integrationer
order: 23
updated: 2026-11-19
description: Skrivskyddade molnkopplingar för HYPHA: AWS EC2-instanser, EBS-volymer och CloudWatch-larm, Azure-VM:ar och Resource Health, Compute Engine, OVHcloud-servrar, Scaleway Instances och Elastic Metal.
lead: En agent läser leverantörens API med ett skrivskyddat konto. Instanser blir resurser i HYPHA, bredvid dina värdar.
---
## Så fungerar det

- Kopplingen körs i en agent du väljer: den behöver bara utgående åtkomst till leverantörens API.
- Den slås på så snart dess inloggningsuppgifter är angivna. Förvara dem i en fil i `conf.d` som är reserverad för root (600).
- Varje instans eller server blir en **molnresurs**: en värd utan agent, knuten till agenten som frågar den, med sitt tillstånd hos leverantören och sina kontroller.
- Om en HYPHA-agent också körs inne i instansen matchar HYPHA de två (samma serienummer eller samma publika adress) och visar en enda rad. Värdsidan visar då ”Sedd av kopplingar”.
- Flera konton eller projekt: en lista `instances` (se [Konfiguration](/sv/docs/configuration/#several-instances)).
- Varje koppling publicerar `<name>.can_connect`. Övervakarkatalogen har en mall ”koppling fungerar inte” per leverantör.

## AWS

Läser EC2, EBS, CloudWatch-larm och kontots identitet, via en skrivskyddad IAM-policy:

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

- Instanser: tillstånd, typ, adresser, EC2-statuskontroller och schemalagda händelser (`aws.ec2.status`).
- EBS-volymer med fel (`aws.ebs.volume`), CloudWatch-larm i larmläge (`aws.cloudwatch.alarm`).
- `metrics: true` lägger till instansernas CPU via `cloudwatch:GetMetricData` (lägg till det i policyn). AWS fakturerar det här anropet på ditt konto: det är avstängt som standard.

## Azure

Ett tjänstehuvudnamn (service principal) med rollen **Reader** på varje övervakad prenumeration:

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

- VM:ar: storlek, system, strömtillstånd, adresser (gränssnitt och publika IP-adresser).
- Hälsa så som Azure ser den (Resource Health): kontrollen `azure.vm.health`. En VM som frigjorts av sin ägare är inget avbrott.
- Utlösta Azure Monitor-larm: en kontroll per prenumeration, grön igen så snart inget längre är aktivt.

## Google Cloud

Ett tjänstkonto med rollen **Compute Viewer** (`roles/compute.viewer`) och dess JSON-nyckel, i en separat fil:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instanser i varje zon i projektet: tillstånd, typ, adresser (`gcp.instance.status`). En instans som repareras av Google (`REPAIRING`) blir kritisk.

## OVHcloud

En OVHcloud-API-applikation och en ”consumer”-nyckel begränsad till läsning: `GET`-rättigheter på `/dedicated/server*`, `/ip*` och `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Det en maskins agent inte kan se:

- tillståndet för varje dedikerad server så som OVHcloud ser det (`ovh.dedicated_server.state`);
- IP-adresser som blockerats för spam (`ovh.ip.spam`) eller intrång (`ovh.ip.antihack`);
- pågående anti-DDoS-skydd (`ovh.ip.mitigation`);
- utgångsdatum för tjänster och domäner (`ovh.service.renewal`, `ovh.service.days_left`), läst var 6:e timme;
- OVHclouds insatser och uppgifter på dina servrar, som händelser.

Bara `GET`-förfrågningar skickas, med 200 ms emellan; minst 5 minuter mellan två genomgångar.

## Scaleway

API-nyckeln för en IAM-medlem med `InstancesReadOnly` och `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Per zon: instanser (tillstånd, lås, schemalagt underhåll) och Elastic Metal-servrar (tillstånd, svar på Scalewys ping).

## Vad det kostar

- Hos leverantören: avläsningar av EC2, STS, Azure Resource Manager och Compute Engine faktureras inte; hos AWS ryms `DescribeAlarms` inom den gratis månatliga volymen CloudWatch-förfrågningar, och `metrics: true` faktureras. Kontrollera din leverantörs villkor.
- Hos HYPHA: varje resurs som läses av en koppling räknas som en enhet. Se [priserna](/sv/pricing/).
