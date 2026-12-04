---
id: kubernetes
path: /hr/docs/kubernetes/
title: Nadzor Kubernetesa
nav: Kubernetes
section: Instalacija agenta
order: 13
updated: 2026-11-19
description: "Nadzirite Kubernetes klaster s HYPHA: agent na svakom čvoru, čitanje API-ja računom samo za čitanje, provjere i predlošci monitora."
lead: "Dvije stvari za postaviti: agent na svakom čvoru za sustav i jedan agent koji čita API klastera računom samo za čitanje."
---
## Čvorovi

Instalirajte agenta na svaki čvor kao na bilo koji [Linux](/hr/docs/agent-linux/) poslužitelj. Vidi sustav čvora, procese, mrežu i dnevnik. HYPHA za sada ne isporučuje DaemonSet: predviđeni je način instalacija paketom ili skriptom, odnosno vašim uobičajenim alatom za isporuku (Ansible, cloud-init).

## Klaster

API čita jedan agent po klasteru: jedan na čvoru upravljačke ravnine ili na računalu koje dosežu API. Čita čvorove, podove, deployments, statefulsets, daemonsets i događaje upozorenja. Ne treba ni metrics-server ni bilo kakvu dozvolu pisanja.

### 1. Stvorite račun samo za čitanje

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: hypha
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: hypha-lecture
  namespace: hypha
automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: hypha-lecture
rules:
  - apiGroups: [""]
    resources: [nodes, pods, events, namespaces]
    verbs: [get, list, watch]
  - apiGroups: [apps]
    resources: [deployments, statefulsets, daemonsets, replicasets]
    verbs: [get, list, watch]
  - nonResourceURLs: [/version, /healthz, /readyz, /livez]
    verbs: [get]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: hypha-lecture
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: hypha-lecture
subjects:
  - kind: ServiceAccount
    name: hypha-lecture
    namespace: hypha
---
apiVersion: v1
kind: Secret
metadata:
  name: hypha-lecture-jeton
  namespace: hypha
  annotations:
    kubernetes.io/service-account.name: hypha-lecture
type: kubernetes.io/service-account-token
```

Ova uloga ne daje pristup tajnama, configmaps, dnevnicima podova ni `exec`. Provjerite je:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Predajte token agentu

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Navedite klaster

`/etc/hypha/conf.d/20-kubernetes.yaml`:

```yaml
integrations:
  kubernetes:
    enabled: true
    cluster: production            # kube_cluster tag
    url: https://api.k8s.example:6443
    token_file: /etc/hypha/kubernetes.token   # read again on every pass
    ca_file: /etc/kubernetes/pki/ca.crt
```

Zatim `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

U podu čiji servisni račun ima ovu ulogu agent sam pronalazi API i montirani token, bez `url` ili `token_file`.

Više klastera: popis `instances`, jedan imenovani unos po klasteru (pogledajte [Konfiguracija](/hr/docs/configuration/#several-instances)).

## Što HYPHA prikuplja

| Podatak | Naziv |
|---|---|
| Čvorovi, spremni čvorovi | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Čvor spreman, pritisci, cordon (provjera) | `kubernetes.node` |
| Pokrenuti, čekajući, neuspjeli i nerasporedivi podovi | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Restarti spremnika | `kubernetes.containers.restarts` |
| Radno opterećenje dostupno (provjera, podovi u CrashLoopBackOff imenovani) | `kubernetes.workload` |
| Željene i dostupne replike | `kubernetes.workload.desired`, `.available` |
| Zahtjevi CPU-a i memorije po čvoru | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API dostupan | `kubernetes.can_connect` |

Na kubeadm čvoru dodajte `/etc/kubernetes/pki/*.crt` među nadzirane certifikate (`integrations.x509.paths`): HYPHA vas upozorava prije njihova isteka nakon godinu dana.

## Predlošci monitora

Obitelj **Kubernetes** kataloga: klaster nedostupan, čvor nedostupan, degradirano radno opterećenje, spremnici koji se restartiraju, nerasporedivi podovi.
