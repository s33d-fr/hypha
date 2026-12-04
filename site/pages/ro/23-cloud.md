---
id: cloud
path: /ro/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud și Scaleway
nav: Cloud-uri
section: Integrări
order: 23
updated: 2026-11-19
description: Conectoarele cloud HYPHA doar în citire: instanțe AWS EC2, volume EBS și alarme CloudWatch, mașini virtuale Azure și Resource Health, Compute Engine, servere OVHcloud, Scaleway Instances și Elastic Metal.
lead: Un agent citește API-ul furnizorului cu un cont doar în citire. Instanțele devin resurse în HYPHA, alături de gazdele tale.
---
## Cum funcționează

- Conectorul rulează într-un agent la alegerea ta: are nevoie doar de acces de ieșire către API-ul furnizorului.
- Se activează imediat ce acreditările lui sunt setate. Păstrează-le într-un fișier `conf.d` rezervat lui root (600).
- Fiecare instanță sau server devine o **resursă cloud**: o gazdă fără agent, atașată agentului care o interoghează, cu starea ei la furnizor și cu verificările ei.
- Dacă în instanță rulează și un agent HYPHA, HYPHA le potrivește pe cele două (același număr de serie sau aceeași adresă publică) și arată o singură linie. Pagina gazdei afișează atunci „Văzută de conectoare”.
- Mai multe conturi sau proiecte: o listă `instances` (vezi [Configurare](/ro/docs/configuration/#several-instances)).
- Fiecare conector publică `<name>.can_connect`. Catalogul de monitoare are un șablon „conector defect” pe furnizor.

## AWS

Citește EC2, EBS, alarmele CloudWatch și identitatea contului, printr-o politică IAM doar în citire:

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

- Instanțe: stare, tip, adrese, verificări de stare EC2 și evenimente programate (`aws.ec2.status`).
- Volume EBS în eroare (`aws.ebs.volume`), alarme CloudWatch în stare de alarmă (`aws.cloudwatch.alarm`).
- `metrics: true` adaugă CPU-ul instanțelor prin `cloudwatch:GetMetricData` (adaugă-l în politică). AWS facturează acest apel contului tău: este dezactivat implicit.

## Azure

Un service principal cu rolul **Reader** pe fiecare abonament monitorizat:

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

- Mașini virtuale: dimensiune, sistem, stare de alimentare, adrese (interfețe și IP-uri publice).
- Starea văzută de Azure (Resource Health): verificarea `azure.vm.health`. O mașină virtuală dealocată de proprietarul ei nu este o pană.
- Alerte Azure Monitor declanșate: o verificare pe abonament, revine pe verde imediat ce niciuna nu mai este activă.

## Google Cloud

Un cont de serviciu cu rolul **Compute Viewer** (`roles/compute.viewer`) și cheia lui JSON, într-un fișier separat:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instanțele din fiecare zonă a proiectului: stare, tip, adrese (`gcp.instance.status`). O instanță reparată de Google (`REPAIRING`) devine critică.

## OVHcloud

O aplicație API OVHcloud și o cheie „consumer” limitată la citire: drepturi `GET` pe `/dedicated/server*`, `/ip*` și `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Ce nu poate vedea agentul unei mașini:

- starea fiecărui server dedicat, așa cum o vede OVHcloud (`ovh.dedicated_server.state`);
- adresele IP blocate pentru spam (`ovh.ip.spam`) sau atac informatic (`ovh.ip.antihack`);
- atenuarea anti-DDoS în curs (`ovh.ip.mitigation`);
- expirarea serviciilor și a domeniilor (`ovh.service.renewal`, `ovh.service.days_left`), citită la fiecare 6 ore;
- intervențiile și sarcinile OVHcloud pe serverele tale, ca evenimente.

Pleacă doar cereri `GET`, la 200 ms distanță; cel puțin 5 minute între două treceri.

## Scaleway

Cheia API a unui membru IAM cu `InstancesReadOnly` și `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Pe zonă: instanțe (stare, blocare, mentenanță programată) și servere Elastic Metal (stare, răspuns la ping-ul Scaleway).

## Cât costă

- La furnizor: citirile EC2, STS, Azure Resource Manager și Compute Engine nu sunt facturate; la AWS, `DescribeAlarms` se încadrează în volumul lunar gratuit de cereri CloudWatch, iar `metrics: true` este facturat. Verifică condițiile furnizorului tău.
- La HYPHA: fiecare resursă citită de un conector se numără ca dispozitiv. Vezi [prețurile](/ro/pricing/).
