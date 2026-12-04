---
id: kubernetes
path: /sk/docs/kubernetes/
title: Monitorovanie Kubernetes
nav: Kubernetes
section: Inštalácia agenta
order: 13
updated: 2026-11-19
description: "Monitorujte cluster Kubernetes pomocou HYPHA: agent na každom uzle, čítanie API s účtom len na čítanie, kontroly a šablóny monitorov."
lead: "Dve veci na nastavenie: agent na každom uzle pre systém a jeden agent, ktorý číta API clustra s účtom len na čítanie."
---
## Uzly

Nainštalujte agenta na každý uzol rovnako ako na ktorýkoľvek server s [Linuxom](/sk/docs/agent-linux/). Vidí systém uzla, procesy, sieť a žurnál. HYPHA zatiaľ nedodáva DaemonSet: zamýšľaným spôsobom je inštalácia balíčkom alebo skriptom, prípadne vaším obvyklým nástrojom na nasadenie (Ansible, cloud-init).

## Cluster

API číta jediný agent na cluster: jeden na uzle control plane alebo na počítači, ktorý na API dosiahne. Číta uzly, pody, deploymenty, statefulsety, daemonsety a udalosti typu upozornenie. Nepotrebuje ani metrics-server, ani žiadne oprávnenie na zápis.

### 1. Vytvorenie účtu len na čítanie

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

Táto rola nedáva prístup k secretom, configmapám, záznamom podov ani k `exec`. Overte to:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Odovzdanie tokenu agentovi

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Deklarácia clustra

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

Potom `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

V pode, ktorého účet služby má túto rolu, agent nájde API aj pripojený token sám, bez `url` alebo `token_file`.

Viac clusterov: zoznam `instances`, jedna pomenovaná položka na cluster (pozrite [Konfigurácia](/sk/docs/configuration/#several-instances)).

## Čo HYPHA zbiera

| Údaje | Názov |
|---|---|
| Uzly, pripravené uzly | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Uzol pripravený, preťaženia, cordon (kontrola) | `kubernetes.node` |
| Bežiace, čakajúce, zlyhané a neplánovateľné pody | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Reštarty kontajnerov | `kubernetes.containers.restarts` |
| Dostupnosť workloadu (kontrola, pody v CrashLoopBackOff menovite) | `kubernetes.workload` |
| Požadované a dostupné repliky | `kubernetes.workload.desired`, `.available` |
| Požiadavky na CPU a pamäť na uzol | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API dosiahnuteľné | `kubernetes.can_connect` |

Na uzle kubeadm pridajte `/etc/kubernetes/pki/*.crt` do sledovaných certifikátov (`integrations.x509.paths`): HYPHA vás upozorní pred ich ročným vypršaním.

## Šablóny monitorov

Rodina **Kubernetes** v katalógu: cluster nedostupný, uzol nedostupný, zhoršený workload, reštartujúce sa kontajnery, neplánovateľné pody.
