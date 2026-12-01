---
id: cloud
path: /pt/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud e Scaleway
nav: Clouds
section: Integrações
order: 23
updated: 2026-11-19
description: Conectores cloud só de leitura do HYPHA: instâncias AWS EC2, volumes EBS e alarmes CloudWatch, VM Azure e Resource Health, Compute Engine, servidores OVHcloud, Scaleway Instances e Elastic Metal.
lead: Um agente lê a API do fornecedor com uma conta só de leitura. As instâncias tornam-se recursos no HYPHA, ao lado dos seus anfitriões.
---
## Como funciona

- O conector executa-se num agente à sua escolha: só precisa de acesso de saída à API do fornecedor.
- Ativa-se assim que as suas credenciais estão definidas. Guarde-as num ficheiro `conf.d` reservado ao root (600).
- Cada instância ou servidor torna-se um **recurso cloud**: um anfitrião sem agente, associado ao agente que o consulta, com o seu estado no fornecedor e as suas verificações.
- Se um agente HYPHA também correr dentro da instância, o HYPHA faz a correspondência entre os dois (mesmo número de série ou mesmo endereço público) e mostra uma única linha. A página do anfitrião mostra então «Visto pelos conectores».
- Várias contas ou projetos: uma lista `instances` (consulte [Configuração](/pt/docs/configuration/#several-instances)).
- Cada conector publica `<name>.can_connect`. O catálogo de monitores tem um modelo «conector em falha» por fornecedor.

## AWS

Lê EC2, EBS, os alarmes CloudWatch e a identidade da conta, através de uma política IAM só de leitura:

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

- Instâncias: estado, tipo, endereços, verificações de estado EC2 e eventos agendados (`aws.ec2.status`).
- Volumes EBS em erro (`aws.ebs.volume`), alarmes CloudWatch em alarme (`aws.cloudwatch.alarm`).
- `metrics: true` acrescenta o CPU das instâncias através de `cloudwatch:GetMetricData` (acrescente-o à política). A AWS fatura esta chamada na sua conta: fica desativada por omissão.

## Azure

Um principal de serviço com a função **Reader** em cada subscrição monitorizada:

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

- VM: tamanho, sistema, estado de alimentação, endereços (interfaces e IP públicos).
- Saúde vista pelo Azure (Resource Health): verificação `azure.vm.health`. Uma VM desalocada pelo seu proprietário não é uma avaria.
- Alertas do Azure Monitor disparados: uma verificação por subscrição, de volta ao verde assim que nenhum estiver ativo.

## Google Cloud

Uma conta de serviço com a função **Compute Viewer** (`roles/compute.viewer`) e a sua chave JSON, num ficheiro à parte:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instâncias em todas as zonas do projeto: estado, tipo, endereços (`gcp.instance.status`). Uma instância em reparação pela Google (`REPAIRING`) passa a crítica.

## OVHcloud

Uma aplicação de API OVHcloud e uma chave «consumer» limitada a leituras: direitos `GET` em `/dedicated/server*`, `/ip*` e `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

O que o agente de uma máquina não consegue ver:

- o estado de cada servidor dedicado visto pela OVHcloud (`ovh.dedicated_server.state`);
- endereços IP bloqueados por spam (`ovh.ip.spam`) ou por pirataria (`ovh.ip.antihack`);
- mitigação anti-DDoS em curso (`ovh.ip.mitigation`);
- a expiração dos serviços e dos domínios (`ovh.service.renewal`, `ovh.service.days_left`), lida de 6 em 6 horas;
- intervenções e tarefas da OVHcloud nos seus servidores, como eventos.

Só saem pedidos `GET`, com 200 ms de intervalo; 5 minutos no mínimo entre duas passagens.

## Scaleway

A chave de API de um membro IAM com `InstancesReadOnly` e `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Por zona: instâncias (estado, bloqueio, manutenção agendada) e servidores Elastic Metal (estado, resposta ao ping da Scaleway).

## O que custa

- No fornecedor: as leituras EC2, STS, Azure Resource Manager e Compute Engine não são faturadas; na AWS, `DescribeAlarms` insere-se no volume mensal gratuito de pedidos CloudWatch, e `metrics: true` é faturado. Verifique as condições do seu fornecedor.
- No HYPHA: cada recurso lido por um conector conta como um dispositivo. Consulte os [preços](/pt/pricing/).
