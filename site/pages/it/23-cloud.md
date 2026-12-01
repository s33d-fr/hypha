---
id: cloud
path: /it/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud e Scaleway
nav: Cloud
section: Integrazioni
order: 23
updated: 2026-11-19
description: Connettori cloud di HYPHA in sola lettura: istanze AWS EC2, volumi EBS e allarmi CloudWatch, VM Azure e Resource Health, Compute Engine, server OVHcloud, Instances ed Elastic Metal di Scaleway.
lead: Un agente legge l’API del provider con un account in sola lettura. Le istanze diventano risorse in HYPHA, accanto ai tuoi host.
---
## Come funziona

- Il connettore gira in un agente a tua scelta: gli serve solo l’accesso in uscita all’API del provider.
- Si attiva non appena le credenziali sono impostate. Conservale in un file `conf.d` riservato a root (600).
- Ogni istanza o server diventa una **risorsa cloud**: un host senza agente, collegato all’agente che lo interroga, con il suo stato presso il provider e i suoi controlli.
- Se all’interno dell’istanza gira anche un agente HYPHA, HYPHA abbina i due (stesso numero di serie, o stesso indirizzo pubblico) e mostra una sola riga. La pagina dell’host mostra allora «Visto dai connettori».
- Più account o progetti: un elenco `instances` (vedi [Configurazione](/it/docs/configuration/#piu-istanze)).
- Ogni connettore pubblica `<name>.can_connect`. Il catalogo dei monitor ha un modello «connettore in errore» per ogni provider.

## AWS

Legge EC2, EBS, gli allarmi CloudWatch e l’identità dell’account, tramite una policy IAM in sola lettura:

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

- Istanze: stato, tipo, indirizzi, status check EC2 ed eventi pianificati (`aws.ec2.status`).
- Volumi EBS in errore (`aws.ebs.volume`), allarmi CloudWatch in stato di allarme (`aws.cloudwatch.alarm`).
- `metrics: true` aggiunge la CPU delle istanze tramite `cloudwatch:GetMetricData` (aggiungila alla policy). AWS fattura questa chiamata sul tuo account: resta disattivata per impostazione predefinita.

## Azure

Un service principal con il ruolo **Reader** su ogni sottoscrizione monitorata:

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

- VM: dimensione, sistema, stato di alimentazione, indirizzi (interfacce e IP pubblici).
- Salute come vista da Azure (Resource Health): controllo `azure.vm.health`. Una VM deallocata dal suo proprietario non è un guasto.
- Avvisi Azure Monitor scattati: un controllo per sottoscrizione, che torna verde non appena nessuno è attivo.

## Google Cloud

Un service account con il ruolo **Compute Viewer** (`roles/compute.viewer`) e la sua chiave JSON, in un file separato:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Istanze in ogni zona del progetto: stato, tipo, indirizzi (`gcp.instance.status`). Un’istanza in riparazione da parte di Google (`REPAIRING`) diventa critica.

## OVHcloud

Un’applicazione API OVHcloud e una chiave «consumer» limitata alla lettura: diritti `GET` su `/dedicated/server*`, `/ip*` e `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Ciò che l’agente di una macchina non può vedere:

- lo stato di ogni server dedicato come visto da OVHcloud (`ovh.dedicated_server.state`);
- gli indirizzi IP bloccati per spam (`ovh.ip.spam`) o per hacking (`ovh.ip.antihack`);
- la mitigazione anti-DDoS in corso (`ovh.ip.mitigation`);
- la scadenza di servizi e domini (`ovh.service.renewal`, `ovh.service.days_left`), letta ogni 6 ore;
- gli interventi e i task di OVHcloud sui tuoi server, come eventi.

Escono solo richieste `GET`, distanziate di 200 ms; almeno 5 minuti tra due passaggi.

## Scaleway

La chiave API di un membro IAM con `InstancesReadOnly` ed `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Per zona: istanze (stato, lock, manutenzione pianificata) e server Elastic Metal (stato, risposta al ping di Scaleway).

## Quanto costa

- Presso il provider: le letture di EC2, STS, Azure Resource Manager e Compute Engine non sono fatturate; presso AWS, `DescribeAlarms` rientra nel volume mensile gratuito di richieste CloudWatch, mentre `metrics: true` è fatturato. Verifica le condizioni del tuo provider.
- Presso HYPHA: ogni risorsa letta da un connettore conta come dispositivo. Vedi i [prezzi](/it/pricing/).
