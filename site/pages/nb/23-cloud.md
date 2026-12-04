---
id: cloud
path: /nb/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud og Scaleway
nav: Skyer
section: Integrasjoner
order: 23
updated: 2026-11-19
description: Skrivebeskyttede skykoblinger i HYPHA: AWS EC2-instanser, EBS-volumer og CloudWatch-alarmer, Azure-VM-er og Resource Health, Compute Engine, OVHcloud-servere, Scaleway Instances og Elastic Metal.
lead: En agent leser leverandørens API med en skrivebeskyttet konto. Instansene blir ressurser i HYPHA, ved siden av vertene dine.
---
## Slik fungerer det

- Koblingen kjører i en agent du velger selv: den trenger bare utgående tilgang til leverandørens API.
- Den slår seg på så snart legitimasjonen er satt. Behold den i en `conf.d`-fil forbeholdt root (600).
- Hver instans eller server blir en **skyressurs**: en vert uten agent, knyttet til agenten som spør den, med tilstanden hos leverandøren og kontrollene sine.
- Hvis en HYPHA-agent også kjører inne i instansen, kobler HYPHA de to sammen (samme serienummer eller samme offentlige adresse) og viser én enkelt linje. Vertssiden viser da «Sett av koblinger».
- Flere kontoer eller prosjekter: en `instances`-liste (se [Konfigurasjon](/nb/docs/configuration/#several-instances)).
- Hver kobling publiserer `<name>.can_connect`. Overvåkerkatalogen har en mal «kobling feiler» per leverandør.

## AWS

Leser EC2, EBS, CloudWatch-alarmer og kontoidentiteten, via en skrivebeskyttet IAM-policy:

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

- Instanser: tilstand, type, adresser, EC2-statuskontroller og planlagte hendelser (`aws.ec2.status`).
- EBS-volumer med feil (`aws.ebs.volume`), CloudWatch-alarmer i alarmtilstand (`aws.cloudwatch.alarm`).
- `metrics: true` legger til CPU for instansene via `cloudwatch:GetMetricData` (legg det til i policyen). AWS fakturerer dette kallet på kontoen din: det er av som standard.

## Azure

En tjenesteprinsipal med rollen **Reader** på hvert overvåkede abonnement:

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

- VM-er: størrelse, system, strømtilstand, adresser (grensesnitt og offentlige IP-er).
- Helse slik Azure ser den (Resource Health): kontrollen `azure.vm.health`. En VM som er deallokert av eieren, er ikke et avbrudd.
- Utløste Azure Monitor-alarmer: én kontroll per abonnement, tilbake til grønt så snart ingen er aktiv.

## Google Cloud

En tjenestekonto med rollen **Compute Viewer** (`roles/compute.viewer`) og JSON-nøkkelen dens, i en egen fil:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instanser i alle prosjektets soner: tilstand, type, adresser (`gcp.instance.status`). En instans som repareres av Google (`REPAIRING`), blir kritisk.

## OVHcloud

Et OVHcloud-API-program og en «consumer»-nøkkel begrenset til lesing: `GET`-rettigheter på `/dedicated/server*`, `/ip*` og `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Det agenten på en maskin ikke kan se:

- tilstanden til hver dedikerte server slik OVHcloud ser den (`ovh.dedicated_server.state`);
- IP-adresser blokkert for spam (`ovh.ip.spam`) eller hacking (`ovh.ip.antihack`);
- pågående anti-DDoS-avbøtning (`ovh.ip.mitigation`);
- utløp av tjenester og domener (`ovh.service.renewal`, `ovh.service.days_left`), lest hver 6. time;
- OVHcloud-inngrep og -oppgaver på serverne dine, som hendelser.

Bare `GET`-forespørsler går ut, med 200 ms mellomrom; minst 5 minutter mellom to gjennomganger.

## Scaleway

API-nøkkelen til et IAM-medlem med `InstancesReadOnly` og `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Per sone: instanser (tilstand, lås, planlagt vedlikehold) og Elastic Metal-servere (tilstand, svar på Scalewys ping).

## Hva det koster

- Hos leverandøren: lesinger mot EC2, STS, Azure Resource Manager og Compute Engine faktureres ikke; hos AWS faller `DescribeAlarms` innenfor det gratis månedlige volumet av CloudWatch-forespørsler, og `metrics: true` faktureres. Sjekk leverandørens vilkår.
- Hos HYPHA: hver ressurs lest av en kobling teller som en enhet. Se [priser](/nb/pricing/).
