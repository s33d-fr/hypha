---
id: cloud
path: /sk/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud a Scaleway
nav: Cloudy
section: Integrácie
order: 23
updated: 2026-11-19
description: "Cloudové konektory HYPHA len na čítanie: inštancie AWS EC2, zväzky EBS a alarmy CloudWatch, virtuálne stroje Azure a Resource Health, Compute Engine, servery OVHcloud, Scaleway Instances a Elastic Metal."
lead: Agent číta API poskytovateľa s účtom len na čítanie. Inštancie sa v HYPHA stanú zdrojmi popri vašich hostiteľoch.
---
## Ako to funguje

- Konektor beží v agentovi podľa vášho výberu: potrebuje len odchádzajúci prístup k API poskytovateľa.
- Zapne sa, hneď ako sú nastavené jeho prihlasovacie údaje. Uchovávajte ich v súbore `conf.d` vyhradenom pre root (600).
- Každá inštancia alebo server sa stane **cloudovým zdrojom**: hostiteľom bez agenta, pripojeným k agentovi, ktorý sa na neho dopytuje, s jeho stavom u poskytovateľa a jeho kontrolami.
- Ak vnútri inštancie beží aj agent HYPHA, HYPHA oboch spáruje (rovnaké sériové číslo alebo rovnaká verejná adresa) a zobrazí jediný riadok. Stránka hostiteľa potom ukazuje „Videné konektormi“.
- Niekoľko účtov alebo projektov: zoznam `instances` (pozrite [Konfigurácia](/sk/docs/configuration/#several-instances)).
- Každý konektor publikuje `<name>.can_connect`. Katalóg monitorov obsahuje pre každého poskytovateľa šablónu „konektor zlyháva“.

## AWS

Číta EC2, EBS, alarmy CloudWatch a identitu účtu pomocou zásady IAM len na čítanie:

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

- Inštancie: stav, typ, adresy, kontroly stavu EC2 a plánované udalosti (`aws.ec2.status`).
- Zväzky EBS v chybe (`aws.ebs.volume`), alarmy CloudWatch v stave alarmu (`aws.cloudwatch.alarm`).
- `metrics: true` pridá CPU inštancií cez `cloudwatch:GetMetricData` (pridajte ho do zásady). AWS toto volanie účtuje na váš účet: predvolene zostáva vypnuté.

## Azure

Service principal s rolou **Reader** v každom sledovanom predplatnom:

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

- Virtuálne stroje: veľkosť, systém, stav napájania, adresy (rozhrania a verejné IP).
- Zdravie, ako ho vidí Azure (Resource Health): kontrola `azure.vm.health`. Virtuálny stroj uvoľnený jeho vlastníkom nie je výpadok.
- Spustené výstrahy Azure Monitor: jedna kontrola na predplatné, ktorá sa vráti do zelena, hneď ako žiadna výstraha nie je aktívna.

## Google Cloud

Servisný účet s rolou **Compute Viewer** (`roles/compute.viewer`) a jeho kľúč JSON v samostatnom súbore:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Inštancie vo všetkých zónach projektu: stav, typ, adresy (`gcp.instance.status`). Inštancia opravovaná Googlom (`REPAIRING`) prejde do kritického stavu.

## OVHcloud

Aplikácia API OVHcloud a kľúč „consumer“ obmedzený na čítanie: práva `GET` na `/dedicated/server*`, `/ip*` a `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Čo agent počítača nevidí:

- stav každého dedikovaného servera, ako ho vidí OVHcloud (`ovh.dedicated_server.state`);
- adresy IP zablokované pre spam (`ovh.ip.spam`) alebo hackovanie (`ovh.ip.antihack`);
- prebiehajúce zmierňovanie DDoS (`ovh.ip.mitigation`);
- vypršanie služieb a domén (`ovh.service.renewal`, `ovh.service.days_left`), čítané každých 6 hodín;
- zásahy a úlohy OVHcloud na vašich serveroch ako udalosti.

Odchádzajú len požiadavky `GET`, s odstupom 200 ms; medzi dvoma prechodmi je aspoň 5 minút.

## Scaleway

Kľúč API člena IAM s právami `InstancesReadOnly` a `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Pre každú zónu: inštancie (stav, zámok, plánovaná údržba) a servery Elastic Metal (stav, odpoveď na ping Scaleway).

## Koľko to stojí

- U poskytovateľa: čítania EC2, STS, Azure Resource Manager a Compute Engine sa nespoplatňujú; pri AWS spadá `DescribeAlarms` do bezplatného mesačného objemu požiadaviek CloudWatch a `metrics: true` sa spoplatňuje. Overte si podmienky svojho poskytovateľa.
- U HYPHA: každý zdroj čítaný konektorom sa počíta ako zariadenie. Pozrite [cenník](/sk/pricing/).
