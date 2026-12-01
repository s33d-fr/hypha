---
id: cloud
path: /el/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud και Scaleway
nav: Clouds
section: Ενσωματώσεις
order: 23
updated: 2026-11-19
description: Συνδέσεις cloud μόνο ανάγνωσης του HYPHA: στιγμιότυπα AWS EC2, τόμοι EBS και συναγερμοί CloudWatch, VM Azure και Resource Health, Compute Engine, διακομιστές OVHcloud, Scaleway Instances και Elastic Metal.
lead: Ένας agent διαβάζει το API του παρόχου με λογαριασμό μόνο ανάγνωσης. Τα στιγμιότυπα γίνονται πόροι στο HYPHA, δίπλα στους hosts σας.
---
## Πώς λειτουργεί

- Ο συνδέτης εκτελείται σε έναν agent της επιλογής σας: χρειάζεται μόνο εξερχόμενη πρόσβαση στο API του παρόχου.
- Ενεργοποιείται μόλις οριστούν τα διαπιστευτήριά του. Κρατήστε τα σε ένα αρχείο `conf.d` που προορίζεται για τον root (600).
- Κάθε στιγμιότυπο ή διακομιστής γίνεται **πόρος cloud**: ένας host χωρίς agent, συνδεδεμένος με τον agent που τον ερωτά, με την κατάστασή του στον πάροχο και τους ελέγχους του.
- Αν ένας agent HYPHA εκτελείται και μέσα στο στιγμιότυπο, το HYPHA αντιστοιχίζει τα δύο (ίδιος σειριακός αριθμός ή ίδια δημόσια διεύθυνση) και εμφανίζει μία μόνο γραμμή. Η σελίδα του host δείχνει τότε «Παρατηρείται από συνδέτες».
- Περισσότεροι λογαριασμοί ή έργα: μια λίστα `instances` (δείτε [Ρυθμίσεις](/el/docs/configuration/)).
- Κάθε συνδέτης δημοσιεύει `<name>.can_connect`. Ο κατάλογος monitors έχει ένα πρότυπο «συνδέτης που αποτυγχάνει» ανά πάροχο.

## AWS

Διαβάζει EC2, EBS, συναγερμούς CloudWatch και την ταυτότητα του λογαριασμού, μέσω πολιτικής IAM μόνο ανάγνωσης:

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

- Στιγμιότυπα: κατάσταση, τύπος, διευθύνσεις, έλεγχοι κατάστασης EC2 και προγραμματισμένα συμβάντα (`aws.ec2.status`).
- Τόμοι EBS σε σφάλμα (`aws.ebs.volume`), συναγερμοί CloudWatch σε κατάσταση συναγερμού (`aws.cloudwatch.alarm`).
- Το `metrics: true` προσθέτει το CPU των στιγμιοτύπων μέσω του `cloudwatch:GetMetricData` (προσθέστε το στην πολιτική). Η AWS χρεώνει αυτή την κλήση στον λογαριασμό σας: παραμένει απενεργοποιημένο από προεπιλογή.

## Azure

Ένα service principal με τον ρόλο **Reader** σε κάθε παρακολουθούμενη συνδρομή:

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

- VM: μέγεθος, σύστημα, κατάσταση τροφοδοσίας, διευθύνσεις (διεπαφές και δημόσιες IP).
- Υγεία όπως τη βλέπει το Azure (Resource Health): έλεγχος `azure.vm.health`. Μια VM που αποδεσμεύτηκε από τον ιδιοκτήτη της δεν είναι διακοπή.
- Ειδοποιήσεις Azure Monitor που ενεργοποιήθηκαν: ένας έλεγχος ανά συνδρομή, που επιστρέφει σε πράσινο μόλις δεν υπάρχει καμία ενεργή.

## Google Cloud

Ένας λογαριασμός υπηρεσίας με τον ρόλο **Compute Viewer** (`roles/compute.viewer`) και το κλειδί JSON του, σε ξεχωριστό αρχείο:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Στιγμιότυπα σε κάθε ζώνη του έργου: κατάσταση, τύπος, διευθύνσεις (`gcp.instance.status`). Ένα στιγμιότυπο που επισκευάζεται από την Google (`REPAIRING`) γίνεται κρίσιμο.

## OVHcloud

Μια εφαρμογή API του OVHcloud και ένα κλειδί «consumer» περιορισμένο σε αναγνώσεις: δικαιώματα `GET` στα `/dedicated/server*`, `/ip*` και `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Όσα δεν μπορεί να δει ο agent ενός μηχανήματος:

- η κατάσταση κάθε αποκλειστικού διακομιστή όπως τη βλέπει το OVHcloud (`ovh.dedicated_server.state`)·
- διευθύνσεις IP αποκλεισμένες για spam (`ovh.ip.spam`) ή hacking (`ovh.ip.antihack`)·
- η σε εξέλιξη άμυνα anti-DDoS (`ovh.ip.mitigation`)·
- η λήξη υπηρεσιών και ονομάτων τομέα (`ovh.service.renewal`, `ovh.service.days_left`), που διαβάζεται κάθε 6 ώρες·
- παρεμβάσεις και εργασίες του OVHcloud στους διακομιστές σας, ως συμβάντα.

Εξέρχονται μόνο αιτήματα `GET`, με απόσταση 200 ms· τουλάχιστον 5 λεπτά ανάμεσα σε δύο διελεύσεις.

## Scaleway

Το κλειδί API ενός μέλους IAM με `InstancesReadOnly` και `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Ανά ζώνη: στιγμιότυπα (κατάσταση, κλείδωμα, προγραμματισμένη συντήρηση) και διακομιστές Elastic Metal (κατάσταση, απάντηση στο ping της Scaleway).

## Τι κοστίζει

- Στον πάροχο: οι αναγνώσεις EC2, STS, Azure Resource Manager και Compute Engine δεν χρεώνονται· στην AWS, το `DescribeAlarms` εμπίπτει στον δωρεάν μηνιαίο όγκο αιτημάτων CloudWatch και το `metrics: true` χρεώνεται. Ελέγξτε τους όρους του παρόχου σας.
- Στο HYPHA: κάθε πόρος που διαβάζεται από έναν συνδέτη μετρά ως συσκευή. Δείτε [τιμές](/el/pricing/).
