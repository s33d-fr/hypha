---
id: cloud
path: /pl/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud i Scaleway
nav: Chmury
section: Integracje
order: 23
updated: 2026-11-19
description: "Konektory chmurowe HYPHA tylko do odczytu: instancje AWS EC2, woluminy EBS i alarmy CloudWatch, maszyny wirtualne Azure i Resource Health, Compute Engine, serwery OVHcloud, Scaleway Instances i Elastic Metal."
lead: Agent czyta API dostawcy kontem tylko do odczytu. Instancje stają się zasobami w HYPHA, obok Twoich hostów.
---
## Jak to działa

- Konektor działa w wybranym przez Ciebie agencie: potrzebuje jedynie wychodzącego dostępu do API dostawcy.
- Włącza się, gdy tylko ustawisz jego dane uwierzytelniające. Trzymaj je w pliku `conf.d` zarezerwowanym dla roota (600).
- Każda instancja lub serwer staje się **zasobem chmurowym**: hostem bez agenta, przypisanym do agenta, który go odpytuje, wraz ze stanem u dostawcy i jego kontrolami.
- Jeśli wewnątrz instancji działa również agent HYPHA, HYPHA dopasowuje oba (ten sam numer seryjny lub ten sam adres publiczny) i pokazuje jeden wiersz. Strona hosta wyświetla wtedy „Widziany przez konektory”.
- Kilka kont lub projektów: lista `instances` (zobacz [Konfiguracja](/pl/docs/configuration/#kilka-instancji)).
- Każdy konektor publikuje `<name>.can_connect`. Katalog monitorów zawiera dla każdego dostawcy szablon „konektor w błędzie”.

## AWS

Czyta EC2, EBS, alarmy CloudWatch i tożsamość konta, przez politykę IAM tylko do odczytu:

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

- Instancje: stan, typ, adresy, kontrole stanu EC2 i zaplanowane zdarzenia (`aws.ec2.status`).
- Woluminy EBS w błędzie (`aws.ebs.volume`), alarmy CloudWatch w stanie alarmu (`aws.cloudwatch.alarm`).
- `metrics: true` dodaje CPU instancji przez `cloudwatch:GetMetricData` (dodaj je do polityki). AWS nalicza opłatę za to wywołanie na Twoim koncie: domyślnie pozostaje wyłączone.

## Azure

Principal usługi z rolą **Reader** w każdej monitorowanej subskrypcji:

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

- Maszyny wirtualne: rozmiar, system, stan zasilania, adresy (interfejsy i publiczne IP).
- Kondycja widziana przez Azure (Resource Health): kontrola `azure.vm.health`. Maszyna wirtualna zdealokowana przez właściciela nie jest awarią.
- Wyzwolone alerty Azure Monitor: jedna kontrola na subskrypcję, wraca do zieleni, gdy tylko żaden nie jest aktywny.

## Google Cloud

Konto usługi z rolą **Compute Viewer** (`roles/compute.viewer`) i jego klucz JSON, w osobnym pliku:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instancje w każdej strefie projektu: stan, typ, adresy (`gcp.instance.status`). Instancja naprawiana przez Google (`REPAIRING`) przechodzi w stan krytyczny.

## OVHcloud

Aplikacja API OVHcloud i klucz „consumer” ograniczony do odczytów: uprawnienia `GET` do `/dedicated/server*`, `/ip*` i `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Czego nie widzi agent na maszynie:

- stanu każdego serwera dedykowanego widzianego przez OVHcloud (`ovh.dedicated_server.state`);
- adresów IP zablokowanych za spam (`ovh.ip.spam`) lub włamania (`ovh.ip.antihack`);
- trwającej mitygacji anty-DDoS (`ovh.ip.mitigation`);
- wygaśnięcia usług i domen (`ovh.service.renewal`, `ovh.service.days_left`), odczyt co 6 godzin;
- interwencji i zadań OVHcloud na Twoich serwerach, jako zdarzeń.

Wychodzą tylko żądania `GET`, w odstępach 200 ms; co najmniej 5 minut między dwoma przebiegami.

## Scaleway

Klucz API członka IAM z uprawnieniami `InstancesReadOnly` i `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Dla każdej strefy: instancje (stan, blokada, zaplanowana konserwacja) i serwery Elastic Metal (stan, odpowiedź na ping Scaleway).

## Ile to kosztuje

- U dostawcy: odczyty EC2, STS, Azure Resource Manager i Compute Engine nie są rozliczane; w AWS `DescribeAlarms` mieści się w bezpłatnej miesięcznej puli żądań CloudWatch, a `metrics: true` jest płatne. Sprawdź warunki swojego dostawcy.
- W HYPHA: każdy zasób odczytany przez konektor liczy się jako urządzenie. Zobacz [cennik](/pl/pricing/).
