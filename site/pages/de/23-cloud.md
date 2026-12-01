---
id: cloud
path: /de/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud und Scaleway
nav: Clouds
section: Integrationen
order: 23
updated: 2026-11-19
description: "Schreibgeschützte Cloud-Konnektoren von HYPHA: AWS-EC2-Instanzen, EBS-Volumes und CloudWatch-Alarme, Azure-VMs und Resource Health, Compute Engine, OVHcloud-Server, Scaleway Instances und Elastic Metal."
lead: Ein Agent liest die API des Anbieters mit einem schreibgeschützten Konto aus. Instanzen werden in HYPHA zu Ressourcen, neben Ihren Hosts.
---
## So funktioniert es

- Der Konnektor läuft in einem Agent Ihrer Wahl: Er braucht nur ausgehenden Zugriff auf die API des Anbieters.
- Er schaltet sich ein, sobald seine Zugangsdaten gesetzt sind. Legen Sie sie in einer `conf.d`-Datei ab, die root vorbehalten ist (600).
- Jede Instanz und jeder Server wird zu einer **Cloud-Ressource**: ein Host ohne Agent, dem Agent zugeordnet, der ihn abfragt, mit seinem Zustand beim Anbieter und seinen Prüfungen.
- Läuft zusätzlich ein HYPHA-Agent in der Instanz, ordnet HYPHA beide zu (gleiche Seriennummer oder gleiche öffentliche Adresse) und zeigt eine einzige Zeile. Die Host-Seite zeigt dann „Von Konnektoren gesehen“.
- Mehrere Konten oder Projekte: eine Liste `instances` (siehe [Konfiguration](/de/docs/configuration/#mehrere-instanzen)).
- Jeder Konnektor veröffentlicht `<name>.can_connect`. Der Monitor-Katalog enthält pro Anbieter eine Vorlage „Konnektor fehlerhaft“.

## AWS

Liest EC2, EBS, CloudWatch-Alarme und die Kontoidentität über eine schreibgeschützte IAM-Richtlinie:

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

- Instanzen: Zustand, Typ, Adressen, EC2-Statusprüfungen und geplante Ereignisse (`aws.ec2.status`).
- EBS-Volumes im Fehlerzustand (`aws.ebs.volume`), CloudWatch-Alarme im Zustand Alarm (`aws.cloudwatch.alarm`).
- `metrics: true` ergänzt die CPU der Instanzen über `cloudwatch:GetMetricData` (fügen Sie es der Richtlinie hinzu). AWS berechnet diesen Aufruf Ihrem Konto: Er bleibt standardmäßig aus.

## Azure

Ein Service Principal mit der Rolle **Reader** für jedes überwachte Abonnement:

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

- VMs: Größe, System, Betriebszustand, Adressen (Schnittstellen und öffentliche IPs).
- Zustand aus Sicht von Azure (Resource Health): Prüfung `azure.vm.health`. Eine von ihrem Eigentümer freigegebene (deallocated) VM ist keine Störung.
- Ausgelöste Azure-Monitor-Alarme: eine Prüfung pro Abonnement, wieder grün, sobald keiner mehr aktiv ist.

## Google Cloud

Ein Dienstkonto mit der Rolle **Compute Viewer** (`roles/compute.viewer`) und seinem JSON-Schlüssel in einer separaten Datei:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instanzen in jeder Zone des Projekts: Zustand, Typ, Adressen (`gcp.instance.status`). Eine Instanz, die Google gerade repariert (`REPAIRING`), wird kritisch.

## OVHcloud

Eine OVHcloud-API-Anwendung und ein „Consumer“-Schlüssel, der auf Lesezugriffe beschränkt ist: `GET`-Rechte auf `/dedicated/server*`, `/ip*` und `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Was der Agent einer Maschine nicht sehen kann:

- der Zustand jedes Dedicated Servers aus Sicht von OVHcloud (`ovh.dedicated_server.state`);
- wegen Spam (`ovh.ip.spam`) oder Hacking (`ovh.ip.antihack`) gesperrte IP-Adressen;
- laufende Anti-DDoS-Mitigation (`ovh.ip.mitigation`);
- der Ablauf von Diensten und Domains (`ovh.service.renewal`, `ovh.service.days_left`), alle 6 Stunden gelesen;
- Eingriffe und Aufgaben von OVHcloud auf Ihren Servern, als Ereignisse.

Es gehen nur `GET`-Anfragen hinaus, im Abstand von 200 ms; zwischen zwei Durchläufen liegen mindestens 5 Minuten.

## Scaleway

Der API-Schlüssel eines IAM-Mitglieds mit `InstancesReadOnly` und `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Pro Zone: Instanzen (Zustand, Sperre, geplante Wartung) und Elastic-Metal-Server (Zustand, Antwort auf den Ping von Scaleway).

## Was es kostet

- Beim Anbieter: Lesezugriffe auf EC2, STS, Azure Resource Manager und Compute Engine werden nicht berechnet; bei AWS fällt `DescribeAlarms` unter das kostenlose monatliche CloudWatch-Anfragevolumen, und `metrics: true` wird berechnet. Prüfen Sie die Bedingungen Ihres Anbieters.
- Bei HYPHA: Jede von einem Konnektor gelesene Ressource zählt als Gerät. Siehe [Preise](/de/pricing/).
