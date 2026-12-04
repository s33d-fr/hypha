---
id: kubernetes
path: /nl/docs/kubernetes/
title: Kubernetes monitoren
nav: Kubernetes
section: De agent installeren
order: 13
updated: 2026-11-19
description: "Monitor een Kubernetes-cluster met HYPHA: een agent op elke node, API-uitlezing met een account met alleen leesrechten, controles en monitorsjablonen."
lead: Twee dingen om in te stellen: de agent op elke node voor het systeem, en één enkele agent die de cluster-API uitleest met een account met alleen leesrechten.
---
## De nodes

Installeer de agent op elke node zoals op elke [Linux](/nl/docs/agent-linux/)-server. Hij ziet het systeem, de processen, het netwerk en het journal van de node. HYPHA levert nog geen DaemonSet: installeren met een pakket of script, of met je gebruikelijke uitrolgereedschap (Ansible, cloud-init), is de bedoelde manier.

## Het cluster

Eén enkele agent per cluster leest de API uit: één op een control-plane-node, of op een machine die de API bereikt. Hij leest nodes, pods, deployments, statefulsets, daemonsets en waarschuwingsgebeurtenissen. Hij heeft geen metrics-server nodig en ook geen schrijfrechten.

### 1. Het account met alleen leesrechten maken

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

Deze rol geeft geen toegang tot secrets, configmaps, podlogboeken of `exec`. Controleer het:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Het token aan de agent geven

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Het cluster declareren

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

Voer daarna `sudo hypha-agent check-config && sudo systemctl restart hypha-agent` uit.

In een pod waarvan het serviceaccount deze rol heeft, vindt de agent de API en het gekoppelde token zelf, zonder `url` of `token_file`.

Meerdere clusters: een lijst `instances`, met per cluster één benoemd item (zie [Configuratie](/nl/docs/configuration/#several-instances)).

## Wat HYPHA verzamelt

| Gegeven | Naam |
|---|---|
| Nodes, gereed zijnde nodes | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Node gereed, druk, cordon (controle) | `kubernetes.node` |
| Draaiende, wachtende, mislukte, niet-plannbare pods | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Herstarts van containers | `kubernetes.containers.restarts` |
| Workload beschikbaar (controle, pods in CrashLoopBackOff genoemd) | `kubernetes.workload` |
| Gewenste en beschikbare replica’s | `kubernetes.workload.desired`, `.available` |
| CPU- en geheugenaanvragen per node | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API bereikbaar | `kubernetes.can_connect` |

Voeg op een kubeadm-node `/etc/kubernetes/pki/*.crt` toe aan de bewaakte certificaten (`integrations.x509.paths`): HYPHA waarschuwt je voordat ze na een jaar verlopen.

## Monitorsjablonen

De familie **Kubernetes** van de catalogus: cluster onbereikbaar, node niet beschikbaar, gedegradeerde workload, herstartende containers, niet-plannbare pods.
