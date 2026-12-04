---
id: cloud
path: /cs/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud a Scaleway
nav: Cloudy
section: Integrace
order: 23
updated: 2026-11-19
description: "Cloudové konektory HYPHA jen pro čtení: instance AWS EC2, svazky EBS a alarmy CloudWatch, virtuální stroje Azure a Resource Health, Compute Engine, servery OVHcloud, Scaleway Instances a Elastic Metal."
lead: Agent čte API poskytovatele s účtem jen pro čtení. Instance se v HYPHA stanou zdroji vedle vašich hostitelů.
---
## Jak to funguje

- Konektor běží v agentovi podle vašeho výběru: potřebuje jen odchozí přístup k API poskytovatele.
- Zapne se, jakmile jsou nastaveny jeho přihlašovací údaje. Uchovávejte je v souboru `conf.d` vyhrazeném pro root (600).
- Každá instance nebo server se stane **cloudovým zdrojem**: hostitelem bez agenta, připojeným k agentovi, který se na něj dotazuje, s jeho stavem u poskytovatele a jeho kontrolami.
- Pokud uvnitř instance běží i agent HYPHA, HYPHA oba spáruje (stejné sériové číslo nebo stejná veřejná adresa) a zobrazí jediný řádek. Stránka hostitele pak ukazuje „Viděno konektory“.
- Několik účtů nebo projektů: seznam `instances` (viz [Konfigurace](/cs/docs/configuration/#several-instances)).
- Každý konektor publikuje `<name>.can_connect`. Katalog monitorů obsahuje pro každého poskytovatele šablonu „konektor selhává“.

## AWS

Čte EC2, EBS, alarmy CloudWatch a identitu účtu pomocí zásady IAM jen pro čtení:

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

- Instance: stav, typ, adresy, kontroly stavu EC2 a plánované události (`aws.ec2.status`).
- Svazky EBS v chybě (`aws.ebs.volume`), alarmy CloudWatch ve stavu alarmu (`aws.cloudwatch.alarm`).
- `metrics: true` přidá CPU instancí přes `cloudwatch:GetMetricData` (přidejte jej do zásady). AWS toto volání účtuje na váš účet: ve výchozím stavu zůstává vypnuté.

## Azure

Service principal s rolí **Reader** v každém sledovaném předplatném:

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

- Virtuální stroje: velikost, systém, stav napájení, adresy (rozhraní a veřejné IP).
- Zdraví, jak je vidí Azure (Resource Health): kontrola `azure.vm.health`. Virtuální stroj uvolněný jeho vlastníkem není výpadek.
- Spuštěné výstrahy Azure Monitor: jedna kontrola na předplatné, která se vrátí do zelena, jakmile žádná výstraha není aktivní.

## Google Cloud

Servisní účet s rolí **Compute Viewer** (`roles/compute.viewer`) a jeho klíč JSON v samostatném souboru:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instance ve všech zónách projektu: stav, typ, adresy (`gcp.instance.status`). Instance opravovaná Googlem (`REPAIRING`) přejde do kritického stavu.

## OVHcloud

Aplikace API OVHcloud a klíč „consumer“ omezený na čtení: práva `GET` na `/dedicated/server*`, `/ip*` a `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Co agent počítače nevidí:

- stav každého dedikovaného serveru, jak jej vidí OVHcloud (`ovh.dedicated_server.state`);
- adresy IP zablokované pro spam (`ovh.ip.spam`) nebo hackování (`ovh.ip.antihack`);
- probíhající zmírňování DDoS (`ovh.ip.mitigation`);
- vypršení služeb a domén (`ovh.service.renewal`, `ovh.service.days_left`), čteno každých 6 hodin;
- zásahy a úlohy OVHcloud na vašich serverech jako události.

Odcházejí jen požadavky `GET`, s odstupem 200 ms; mezi dvěma průchody je alespoň 5 minut.

## Scaleway

Klíč API člena IAM s právy `InstancesReadOnly` a `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Pro každou zónu: instance (stav, zámek, plánovaná údržba) a servery Elastic Metal (stav, odpověď na ping Scaleway).

## Kolik to stojí

- U poskytovatele: čtení EC2, STS, Azure Resource Manager a Compute Engine se nezpoplatňuje; u AWS spadá `DescribeAlarms` do bezplatného měsíčního objemu požadavků CloudWatch a `metrics: true` se zpoplatňuje. Ověřte si podmínky svého poskytovatele.
- U HYPHA: každý zdroj čtený konektorem se počítá jako zařízení. Viz [ceník](/cs/pricing/).
