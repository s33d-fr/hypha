---
id: kubernetes
path: /el/docs/kubernetes/
title: Παρακολούθηση του Kubernetes
nav: Kubernetes
section: Εγκατάσταση του agent
order: 13
updated: 2026-11-19
description: Παρακολουθήστε ένα cluster Kubernetes με το HYPHA: agent σε κάθε κόμβο, ανάγνωση του API με λογαριασμό μόνο ανάγνωσης, έλεγχοι και πρότυπα monitors.
lead: Δύο πράγματα να ρυθμίσετε: ο agent σε κάθε κόμβο για το σύστημα, και ένας μοναδικός agent που διαβάζει το API του cluster με λογαριασμό μόνο ανάγνωσης.
---
## Οι κόμβοι

Εγκαταστήστε τον agent σε κάθε κόμβο όπως σε οποιονδήποτε διακομιστή [Linux](/el/docs/agent-linux/). Βλέπει το σύστημα, τις διεργασίες, το δίκτυο και το journal του κόμβου. Το HYPHA δεν διαθέτει ακόμη DaemonSet: η εγκατάσταση με πακέτο ή script, ή με το συνηθισμένο σας εργαλείο ανάπτυξης (Ansible, cloud-init), είναι ο προβλεπόμενος τρόπος.

## Το cluster

Ένας μοναδικός agent ανά cluster διαβάζει το API: ένας σε κόμβο control-plane ή σε μηχάνημα που φτάνει στο API. Διαβάζει κόμβους, pods, deployments, statefulsets, daemonsets και συμβάντα προειδοποίησης. Δεν χρειάζεται ούτε metrics-server ούτε οποιοδήποτε δικαίωμα εγγραφής.

### 1. Δημιουργήστε τον λογαριασμό μόνο ανάγνωσης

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

Αυτός ο ρόλος δεν δίνει πρόσβαση σε secrets, configmaps, αρχεία καταγραφής των pods ή `exec`. Ελέγξτε το:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Δώστε το token στον agent

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Δηλώστε το cluster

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

Στη συνέχεια `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

Σε ένα pod του οποίου ο λογαριασμός υπηρεσίας διαθέτει αυτόν τον ρόλο, ο agent βρίσκει μόνος του το API και το προσαρτημένο token, χωρίς `url` ή `token_file`.

Περισσότερα clusters: μια λίστα `instances`, μία επώνυμη καταχώριση ανά cluster (δείτε [Ρυθμίσεις](/el/docs/configuration/)).

## Τι συλλέγει το HYPHA

| Δεδομένο | Όνομα |
|---|---|
| Κόμβοι, έτοιμοι κόμβοι | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Κόμβος έτοιμος, πιέσεις, cordon (έλεγχος) | `kubernetes.node` |
| Pods σε εκτέλεση, σε αναμονή, αποτυχημένα, μη προγραμματίσιμα | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Επανεκκινήσεις containers | `kubernetes.containers.restarts` |
| Διαθεσιμότητα workload (έλεγχος, με όνομα τα pods σε CrashLoopBackOff) | `kubernetes.workload` |
| Επιθυμητά και διαθέσιμα replicas | `kubernetes.workload.desired`, `.available` |
| Αιτήματα CPU και μνήμης ανά κόμβο | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API προσβάσιμο | `kubernetes.can_connect` |

Σε έναν κόμβο kubeadm, προσθέστε τα `/etc/kubernetes/pki/*.crt` στα παρακολουθούμενα πιστοποιητικά (`integrations.x509.paths`): το HYPHA σας προειδοποιεί πριν από τη λήξη τους, που έρχεται σε ένα έτος.

## Πρότυπα monitors

Η οικογένεια **Kubernetes** του καταλόγου: cluster μη προσβάσιμο, κόμβος μη διαθέσιμος, υποβαθμισμένο workload, containers που επανεκκινούνται, μη προγραμματίσιμα pods.
