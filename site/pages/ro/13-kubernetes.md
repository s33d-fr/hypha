---
id: kubernetes
path: /ro/docs/kubernetes/
title: Monitorizarea Kubernetes
nav: Kubernetes
section: Instalarea agentului
order: 13
updated: 2026-11-19
description: Monitorizează un cluster Kubernetes cu HYPHA: un agent pe fiecare nod, citirea API-ului cu un cont doar în citire, verificări și șabloane de monitoare.
lead: Două lucruri de configurat: agentul pe fiecare nod, pentru sistem, și un singur agent care citește API-ul clusterului cu un cont doar în citire.
---
## Nodurile

Instalează agentul pe fiecare nod ca pe orice server [Linux](/ro/docs/agent-linux/). Vede sistemul, procesele, rețeaua și jurnalul nodului. HYPHA nu livrează încă un DaemonSet: instalarea prin pachet sau script ori cu unealta ta obișnuită de implementare (Ansible, cloud-init) este calea prevăzută.

## Clusterul

Un singur agent pe cluster citește API-ul: unul pe un nod din planul de control sau pe o mașină care ajunge la API. Citește nodurile, pod-urile, deployment-urile, statefulset-urile, daemonset-urile și evenimentele de avertizare. Nu are nevoie nici de metrics-server, nici de vreo permisiune de scriere.

### 1. Creează contul doar în citire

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

Acest rol nu dă acces la secrete, configmap-uri, jurnalele pod-urilor sau `exec`. Verifică:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Dă tokenul agentului

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Declară clusterul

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

Apoi `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

Într-un pod al cărui cont de serviciu deține acest rol, agentul găsește singur API-ul și tokenul montat, fără `url` sau `token_file`.

Mai multe clustere: o listă `instances`, o intrare cu nume pentru fiecare cluster (vezi [Configurare](/ro/docs/configuration/#several-instances)).

## Ce colectează HYPHA

| Date | Nume |
|---|---|
| Noduri, noduri pregătite | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Nod pregătit, presiuni, cordon (verificare) | `kubernetes.node` |
| Pod-uri în execuție, în așteptare, eșuate, neprogramabile | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Reporniri de containere | `kubernetes.containers.restarts` |
| Workload disponibil (verificare, pod-urile în CrashLoopBackOff sunt numite) | `kubernetes.workload` |
| Replici dorite și disponibile | `kubernetes.workload.desired`, `.available` |
| Cereri de CPU și memorie pe nod | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API accesibil | `kubernetes.can_connect` |

Pe un nod kubeadm, adaugă `/etc/kubernetes/pki/*.crt` la certificatele urmărite (`integrations.x509.paths`): HYPHA te avertizează înainte de expirarea lor, după un an.

## Șabloane de monitoare

Familia **Kubernetes** din catalog: cluster inaccesibil, nod indisponibil, workload degradat, containere care repornesc, pod-uri neprogramabile.
