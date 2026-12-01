---
id: kubernetes
path: /pt/docs/kubernetes/
title: Monitorizar o Kubernetes
nav: Kubernetes
section: Instalar o agente
order: 13
updated: 2026-11-19
description: Monitorizar um cluster Kubernetes com o HYPHA: um agente em cada nó, leituras da API com uma conta só de leitura, verificações e modelos de monitores.
lead: Duas coisas a configurar: o agente em cada nó para o sistema, e um único agente que lê a API do cluster com uma conta só de leitura.
---
## Os nós

Instale o agente em cada nó como em qualquer servidor [Linux](/pt/docs/agent-linux/). Vê o sistema, os processos, a rede e o diário do nó. O HYPHA ainda não fornece um DaemonSet: instalar por pacote ou script, ou com a sua ferramenta de implementação habitual (Ansible, cloud-init), é a via prevista.

## O cluster

Um único agente por cluster lê a API: um num nó do plano de controlo, ou numa máquina que alcance a API. Lê nós, pods, deployments, statefulsets, daemonsets e eventos de aviso. Não precisa de metrics-server nem de qualquer permissão de escrita.

### 1. Criar a conta só de leitura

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

Esta função não dá acesso aos secrets, aos configmaps, aos registos dos pods nem ao `exec`. Verifique-o:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Entregar o token ao agente

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Declarar o cluster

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

Depois `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

Num pod cuja conta de serviço detenha esta função, o agente encontra sozinho a API e o token montado, sem `url` nem `token_file`.

Vários clusters: uma lista `instances`, uma entrada nomeada por cluster (consulte [Configuração](/pt/docs/configuration/#several-instances)).

## O que o HYPHA recolhe

| Dado | Nome |
|---|---|
| Nós, nós prontos | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Nó pronto, pressões, cordon (verificação) | `kubernetes.node` |
| Pods em execução, pendentes, falhados, não agendáveis | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Reinícios de contentores | `kubernetes.containers.restarts` |
| Carga de trabalho disponível (verificação, pods em CrashLoopBackOff nomeados) | `kubernetes.workload` |
| Réplicas pretendidas e disponíveis | `kubernetes.workload.desired`, `.available` |
| Pedidos de CPU e de memória por nó | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API acessível | `kubernetes.can_connect` |

Num nó kubeadm, acrescente `/etc/kubernetes/pki/*.crt` aos certificados vigiados (`integrations.x509.paths`): o HYPHA avisa-o antes da sua expiração, ao fim de um ano.

## Modelos de monitores

A família **Kubernetes** do catálogo: cluster inacessível, nó indisponível, carga de trabalho degradada, contentores a reiniciar, pods não agendáveis.
