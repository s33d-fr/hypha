---
id: kubernetes
path: /cs/docs/kubernetes/
title: Monitorování Kubernetes
nav: Kubernetes
section: Instalace agenta
order: 13
updated: 2026-11-19
description: "Monitorujte cluster Kubernetes pomocí HYPHA: agent na každém uzlu, čtení API s účtem jen pro čtení, kontroly a šablony monitorů."
lead: "Dvě věci k nastavení: agent na každém uzlu pro systém a jeden agent, který čte API clusteru s účtem jen pro čtení."
---
## Uzly

Nainstalujte agenta na každý uzel stejně jako na kterýkoli server s [Linuxem](/cs/docs/agent-linux/). Vidí systém uzlu, procesy, síť a žurnál. HYPHA zatím nedodává DaemonSet: zamýšleným způsobem je instalace balíčkem nebo skriptem, případně vaším obvyklým nástrojem pro nasazení (Ansible, cloud-init).

## Cluster

API čte jediný agent na cluster: jeden na uzlu control plane nebo na počítači, který na API dosáhne. Čte uzly, pody, deploymenty, statefulsety, daemonsety a události typu upozornění. Nepotřebuje ani metrics-server, ani žádné oprávnění k zápisu.

### 1. Vytvoření účtu jen pro čtení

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

Tato role nedává přístup k secretům, configmapám, záznamům podů ani k `exec`. Ověřte to:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Předání tokenu agentovi

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Deklarace clusteru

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

Poté `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

V podu, jehož účet služby má tuto roli, agent najde API i připojený token sám, bez `url` nebo `token_file`.

Více clusterů: seznam `instances`, jedna pojmenovaná položka na cluster (viz [Konfigurace](/cs/docs/configuration/#several-instances)).

## Co HYPHA sbírá

| Data | Název |
|---|---|
| Uzly, připravené uzly | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Uzel připraven, přetížení, cordon (kontrola) | `kubernetes.node` |
| Běžící, čekající, selhané a neplánovatelné pody | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Restarty kontejnerů | `kubernetes.containers.restarts` |
| Dostupnost workloadu (kontrola, pody v CrashLoopBackOff jmenovitě) | `kubernetes.workload` |
| Požadované a dostupné repliky | `kubernetes.workload.desired`, `.available` |
| Požadavky na CPU a paměť na uzel | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API dosažitelné | `kubernetes.can_connect` |

Na uzlu kubeadm přidejte `/etc/kubernetes/pki/*.crt` do sledovaných certifikátů (`integrations.x509.paths`): HYPHA vás upozorní před jejich ročním vypršením.

## Šablony monitorů

Rodina **Kubernetes** v katalogu: cluster nedostupný, uzel nedostupný, zhoršený workload, restartující se kontejnery, neplánovatelné pody.
