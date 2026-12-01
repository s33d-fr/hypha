---
id: kubernetes
path: /it/docs/kubernetes/
title: Monitorare Kubernetes
nav: Kubernetes
section: Installare l’agente
order: 13
updated: 2026-11-19
description: Monitora un cluster Kubernetes con HYPHA: un agente su ogni nodo, letture dell’API con un account in sola lettura, controlli e modelli di monitor.
lead: Due cose da configurare: l’agente su ogni nodo per il sistema e un solo agente che legge l’API del cluster con un account in sola lettura.
---
## I nodi

Installa l’agente su ogni nodo come su qualsiasi server [Linux](/it/docs/agent-linux/). Vede il sistema, i processi, la rete e il journal del nodo. HYPHA non fornisce ancora un DaemonSet: l’installazione tramite pacchetto o script, o con il tuo strumento di distribuzione abituale (Ansible, cloud-init), è il metodo previsto.

## Il cluster

Un solo agente per cluster legge l’API: uno su un nodo del control plane, o su una macchina che raggiunge l’API. Legge nodi, pod, deployment, statefulset, daemonset ed eventi di tipo warning. Non servono né metrics-server né alcun permesso di scrittura.

### 1. Crea l’account in sola lettura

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

Questo ruolo non dà accesso a secret, configmap, log dei pod né a `exec`. Verificalo:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Consegna il token all’agente

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Dichiara il cluster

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

Poi `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

In un pod il cui service account possiede questo ruolo, l’agente trova da solo l’API e il token montato, senza `url` né `token_file`.

Più cluster: un elenco `instances`, una voce con nome per cluster (vedi [Configurazione](/it/docs/configuration/#piu-istanze)).

## Cosa raccoglie HYPHA

| Dato | Nome |
|---|---|
| Nodi, nodi pronti | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Nodo pronto, pressioni, cordon (controllo) | `kubernetes.node` |
| Pod in esecuzione, in attesa, falliti, non schedulabili | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Riavvii dei container | `kubernetes.containers.restarts` |
| Workload disponibile (controllo, pod in CrashLoopBackOff indicati per nome) | `kubernetes.workload` |
| Repliche desiderate e disponibili | `kubernetes.workload.desired`, `.available` |
| Richieste di CPU e memoria per nodo | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API raggiungibile | `kubernetes.can_connect` |

Su un nodo kubeadm, aggiungi `/etc/kubernetes/pki/*.crt` ai certificati sorvegliati (`integrations.x509.paths`): HYPHA ti avvisa prima della scadenza di un anno.

## Modelli di monitor

La famiglia **Kubernetes** del catalogo: cluster irraggiungibile, nodo non disponibile, workload degradato, container che si riavviano, pod non schedulabili.
