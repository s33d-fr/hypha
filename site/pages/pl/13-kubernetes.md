---
id: kubernetes
path: /pl/docs/kubernetes/
title: Monitorowanie Kubernetes
nav: Kubernetes
section: Instalacja agenta
order: 13
updated: 2026-11-19
description: "Monitoruj klaster Kubernetes z HYPHA: agent na każdym węźle, odczyty API z kontem tylko do odczytu, kontrole i szablony monitorów."
lead: "Do skonfigurowania są dwie rzeczy: agent na każdym węźle dla systemu oraz jeden agent, który czyta API klastra z kontem tylko do odczytu."
---
## Węzły

Zainstaluj agenta na każdym węźle tak jak na każdym serwerze [Linux](/pl/docs/agent-linux/). Widzi on system węzła, procesy, sieć i dziennik. HYPHA nie dostarcza jeszcze DaemonSetu: przewidziana jest instalacja z pakietu lub skryptem albo za pomocą Twojego zwykłego narzędzia wdrożeniowego (Ansible, cloud-init).

## Klaster

Jeden agent na klaster czyta API: jeden na węźle control-plane lub na maszynie, która ma dostęp do API. Czyta węzły, pody, deploymenty, statefulsety, daemonsety i zdarzenia ostrzegawcze. Nie potrzebuje ani metrics-server, ani żadnego uprawnienia zapisu.

### 1. Utwórz konto tylko do odczytu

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

Ta rola nie daje dostępu do sekretów, configmap, logów podów ani do `exec`. Sprawdź to:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Przekaż token agentowi

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Zadeklaruj klaster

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

Następnie `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

W podzie, którego konto usługi ma tę rolę, agent sam znajduje API i zamontowany token, bez `url` ani `token_file`.

Kilka klastrów: lista `instances`, po jednym nazwanym wpisie na klaster (zobacz [Konfiguracja](/pl/docs/configuration/#kilka-instancji)).

## Co zbiera HYPHA

| Dane | Nazwa |
|---|---|
| Węzły, węzły gotowe | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Węzeł gotowy, presje, cordon (kontrola) | `kubernetes.node` |
| Pody działające, oczekujące, w błędzie, niemożliwe do zaplanowania | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Restarty kontenerów | `kubernetes.containers.restarts` |
| Workload dostępny (kontrola, pody w CrashLoopBackOff wymienione z nazwy) | `kubernetes.workload` |
| Repliki żądane i dostępne | `kubernetes.workload.desired`, `.available` |
| Żądania CPU i pamięci na węzeł | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API osiągalne | `kubernetes.can_connect` |

Na węźle kubeadm dodaj `/etc/kubernetes/pki/*.crt` do obserwowanych certyfikatów (`integrations.x509.paths`): HYPHA ostrzeże Cię przed upływem ich rocznej ważności.

## Szablony monitorów

Rodzina **Kubernetes** katalogu: klaster nieosiągalny, węzeł niedostępny, workload w stanie degradacji, restartujące się kontenery, pody niemożliwe do zaplanowania.
