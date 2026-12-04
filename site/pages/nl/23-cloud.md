---
id: cloud
path: /nl/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud en Scaleway
nav: Clouds
section: Integraties
order: 23
updated: 2026-11-19
description: Cloudconnectors van HYPHA met alleen leesrechten: AWS EC2-instanties, EBS-volumes en CloudWatch-alarmen, Azure-VM’s en Resource Health, Compute Engine, OVHcloud-servers, Scaleway Instances en Elastic Metal.
lead: Een agent leest de API van de aanbieder uit met een account met alleen leesrechten. Instanties worden resources in HYPHA, naast je hosts.
---
## Hoe het werkt

- De connector draait in een agent naar keuze: hij heeft alleen uitgaande toegang tot de API van de aanbieder nodig.
- Hij schakelt zichzelf in zodra zijn inloggegevens zijn ingesteld. Bewaar ze in een bestand in `conf.d` dat voor root is gereserveerd (600).
- Elke instantie of server wordt een **cloudresource**: een host zonder agent, gekoppeld aan de agent die hem bevraagt, met zijn status bij de aanbieder en zijn controles.
- Als er ook een HYPHA-agent in de instantie draait, koppelt HYPHA de twee (zelfde serienummer of zelfde publieke adres) en toont één enkele regel. De hostpagina toont dan “Gezien door connectors”.
- Meerdere accounts of projecten: een lijst `instances` (zie [Configuratie](/nl/docs/configuration/#several-instances)).
- Elke connector publiceert `<name>.can_connect`. De monitorcatalogus heeft per aanbieder een sjabloon “connector werkt niet”.

## AWS

Leest EC2, EBS, CloudWatch-alarmen en de identiteit van het account uit, via een IAM-beleid met alleen leesrechten:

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

- Instanties: status, type, adressen, EC2-statuscontroles en geplande gebeurtenissen (`aws.ec2.status`).
- EBS-volumes met een fout (`aws.ebs.volume`), CloudWatch-alarmen in alarmstatus (`aws.cloudwatch.alarm`).
- `metrics: true` voegt de CPU van instanties toe via `cloudwatch:GetMetricData` (voeg dit toe aan het beleid). AWS brengt deze aanroep op je account in rekening: standaard staat hij uit.

## Azure

Een service principal met de rol **Reader** op elk bewaakt abonnement:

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

- VM’s: grootte, systeem, energiestatus, adressen (interfaces en publieke IP’s).
- Gezondheid zoals Azure die ziet (Resource Health): controle `azure.vm.health`. Een VM die door zijn eigenaar is gedeallokeerd, is geen storing.
- Afgegane Azure Monitor-alarmen: één controle per abonnement, weer groen zodra er geen meer actief is.

## Google Cloud

Een serviceaccount met de rol **Compute Viewer** (`roles/compute.viewer`) en zijn JSON-sleutel, in een apart bestand:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instanties in elke zone van het project: status, type, adressen (`gcp.instance.status`). Een instantie die door Google wordt hersteld (`REPAIRING`) wordt kritiek.

## OVHcloud

Een OVHcloud-API-applicatie en een “consumer”-sleutel die tot leesrechten is beperkt: `GET`-rechten op `/dedicated/server*`, `/ip*` en `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Wat de agent van een machine niet kan zien:

- de status van elke dedicated server zoals OVHcloud die ziet (`ovh.dedicated_server.state`);
- IP-adressen die wegens spam (`ovh.ip.spam`) of hacking (`ovh.ip.antihack`) zijn geblokkeerd;
- lopende anti-DDoS-mitigatie (`ovh.ip.mitigation`);
- het verlopen van services en domeinen (`ovh.service.renewal`, `ovh.service.days_left`), elke 6 uur gelezen;
- interventies en taken van OVHcloud op je servers, als gebeurtenissen.

Er gaan alleen `GET`-verzoeken uit, met 200 ms ertussen; minstens 5 minuten tussen twee doorgangen.

## Scaleway

De API-sleutel van een IAM-lid met `InstancesReadOnly` en `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Per zone: instanties (status, lock, geplande onderhoudswerkzaamheden) en Elastic Metal-servers (status, antwoord op de ping van Scaleway).

## Wat het kost

- Bij de aanbieder: uitlezingen van EC2, STS, Azure Resource Manager en Compute Engine worden niet gefactureerd; bij AWS valt `DescribeAlarms` binnen het gratis maandelijkse volume aan CloudWatch-verzoeken en wordt `metrics: true` wel gefactureerd. Controleer de voorwaarden van je aanbieder.
- Bij HYPHA: elke resource die door een connector wordt uitgelezen, telt als een apparaat. Zie de [prijzen](/nl/pricing/).
