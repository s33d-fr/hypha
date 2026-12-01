---
id: kubernetes
path: /de/docs/kubernetes/
title: Kubernetes überwachen
nav: Kubernetes
section: Agent installieren
order: 13
updated: 2026-11-19
description: "Einen Kubernetes-Cluster mit HYPHA überwachen: ein Agent auf jedem Node, API-Zugriff mit einem schreibgeschützten Konto, Prüfungen und Monitor-Vorlagen."
lead: Zwei Dinge sind einzurichten, der Agent auf jedem Node für das System und ein einzelner Agent, der die Cluster-API mit einem schreibgeschützten Konto ausliest.
---
## Die Nodes

Installieren Sie den Agent auf jedem Node wie auf jedem [Linux](/de/docs/agent-linux/)-Server. Er sieht das System, die Prozesse, das Netzwerk und das Journal des Nodes. HYPHA liefert noch kein DaemonSet mit: Vorgesehen ist die Installation per Paket oder Skript oder mit Ihrem gewohnten Deployment-Werkzeug (Ansible, cloud-init).

## Der Cluster

Ein einzelner Agent pro Cluster liest die API: einer auf einem Control-Plane-Node oder auf einer Maschine, die die API erreicht. Er liest Nodes, Pods, Deployments, StatefulSets, DaemonSets und Warnungsereignisse. Er braucht weder metrics-server noch irgendeine Schreibberechtigung.

### 1. Das schreibgeschützte Konto anlegen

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

Diese Rolle gewährt keinen Zugriff auf Secrets, ConfigMaps, Pod-Logs oder `exec`. Prüfen Sie das:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Dem Agent den Token übergeben

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Den Cluster deklarieren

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

Danach `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

In einem Pod, dessen Service Account diese Rolle besitzt, findet der Agent die API und den eingebundenen Token von selbst, ohne `url` oder `token_file`.

Mehrere Cluster: eine Liste `instances` mit je einem benannten Eintrag pro Cluster (siehe [Konfiguration](/de/docs/configuration/#mehrere-instanzen)).

## Was HYPHA erfasst

| Daten | Name |
|---|---|
| Nodes, bereite Nodes | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Node bereit, Engpässe, Cordon (Prüfung) | `kubernetes.node` |
| Laufende, ausstehende, fehlgeschlagene, nicht planbare Pods | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Container-Neustarts | `kubernetes.containers.restarts` |
| Workload verfügbar (Prüfung, Pods in CrashLoopBackOff werden benannt) | `kubernetes.workload` |
| Gewünschte und verfügbare Replikate | `kubernetes.workload.desired`, `.available` |
| CPU- und Speicheranforderungen pro Node | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API erreichbar | `kubernetes.can_connect` |

Fügen Sie auf einem kubeadm-Node `/etc/kubernetes/pki/*.crt` zu den überwachten Zertifikaten hinzu (`integrations.x509.paths`): HYPHA warnt Sie vor ihrem Ablauf nach einem Jahr.

## Monitor-Vorlagen

Die Familie **Kubernetes** des Katalogs: Cluster nicht erreichbar, Node nicht verfügbar, beeinträchtigter Workload, neu startende Container, nicht planbare Pods.
