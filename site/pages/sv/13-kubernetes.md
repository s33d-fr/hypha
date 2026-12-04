---
id: kubernetes
path: /sv/docs/kubernetes/
title: Övervaka Kubernetes
nav: Kubernetes
section: Installera agenten
order: 13
updated: 2026-11-19
description: "Övervaka ett Kubernetes-kluster med HYPHA: en agent på varje nod, API-avläsning med ett skrivskyddat konto, kontroller och övervakarmallar."
lead: Två saker att ställa in: agenten på varje nod för systemet, och en enda agent som läser klustrets API med ett skrivskyddat konto.
---
## Noderna

Installera agenten på varje nod som på vilken [Linux](/sv/docs/agent-linux/)-server som helst. Den ser nodens system, processer, nätverk och journal. HYPHA levererar ännu ingen DaemonSet: att installera med paket eller skript, eller med ditt vanliga driftsättningsverktyg (Ansible, cloud-init), är det avsedda sättet.

## Klustret

En enda agent per kluster läser API:et: en på en control-plane-nod, eller på en maskin som når API:et. Den läser noder, poddar, deployments, statefulsets, daemonsets och varningshändelser. Den behöver varken metrics-server eller någon skrivbehörighet.

### 1. Skapa det skrivskyddade kontot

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

Den här rollen ger ingen åtkomst till secrets, configmaps, poddloggar eller `exec`. Kontrollera det:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Ge token till agenten

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Deklarera klustret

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

Kör sedan `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

I en pod vars tjänstkonto har den här rollen hittar agenten API:et och den monterade token själv, utan `url` eller `token_file`.

Flera kluster: en lista `instances`, med en namngiven post per kluster (se [Konfiguration](/sv/docs/configuration/#several-instances)).

## Vad HYPHA samlar in

| Data | Namn |
|---|---|
| Noder, redo noder | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Nod redo, tryck, cordon (kontroll) | `kubernetes.node` |
| Körande, väntande, misslyckade, ej schemaläggbara poddar | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Omstarter av containrar | `kubernetes.containers.restarts` |
| Arbetsbelastning tillgänglig (kontroll, poddar i CrashLoopBackOff namnges) | `kubernetes.workload` |
| Önskade och tillgängliga repliker | `kubernetes.workload.desired`, `.available` |
| CPU- och minnesbegäran per nod | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API nåbart | `kubernetes.can_connect` |

På en kubeadm-nod lägger du till `/etc/kubernetes/pki/*.crt` bland de övervakade certifikaten (`integrations.x509.paths`): HYPHA varnar dig innan de går ut efter ett år.

## Övervakarmallar

Familjen **Kubernetes** i katalogen: kluster onåbart, nod otillgänglig, försämrad arbetsbelastning, containrar som startar om, ej schemaläggbara poddar.
