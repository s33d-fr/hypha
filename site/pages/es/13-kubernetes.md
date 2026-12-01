---
id: kubernetes
path: /es/docs/kubernetes/
title: Monitorizar Kubernetes
nav: Kubernetes
section: Instalar el agente
order: 13
updated: 2026-11-19
description: "Monitoriza un clúster de Kubernetes con HYPHA: un agente en cada nodo, lecturas de la API con una cuenta de solo lectura, comprobaciones y plantillas de monitores."
lead: "Hay que configurar dos cosas: el agente en cada nodo, para el sistema, y un único agente que lea la API del clúster con una cuenta de solo lectura."
---
## Los nodos

Instala el agente en cada nodo como en cualquier servidor [Linux](/es/docs/agent-linux/). Ve el sistema, los procesos, la red y el diario del nodo. HYPHA aún no ofrece un DaemonSet: lo previsto es instalar mediante paquete o script, o con tu herramienta de despliegue habitual (Ansible, cloud-init).

## El clúster

Un único agente por clúster lee la API: uno en un nodo del plano de control o en una máquina que llegue a la API. Lee nodos, pods, deployments, statefulsets, daemonsets y eventos de aviso. No necesita metrics-server ni ningún permiso de escritura.

### 1. Crea la cuenta de solo lectura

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

Este rol no da acceso a secrets, configmaps, registros de pods ni `exec`. Compruébalo:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Entrega el token al agente

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Declara el clúster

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

Después, `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

En un pod cuya cuenta de servicio tenga este rol, el agente encuentra por sí solo la API y el token montado, sin `url` ni `token_file`.

Varios clústeres: una lista `instances`, con una entrada con nombre por clúster (consulta [Configuración](/es/docs/configuration/#varias-instancias)).

## Qué recopila HYPHA

| Dato | Nombre |
|---|---|
| Nodos, nodos listos | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Nodo listo, presiones, cordon (comprobación) | `kubernetes.node` |
| Pods en ejecución, pendientes, fallidos, no planificables | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Reinicios de contenedores | `kubernetes.containers.restarts` |
| Carga de trabajo disponible (comprobación, con los pods en CrashLoopBackOff indicados por nombre) | `kubernetes.workload` |
| Réplicas deseadas y disponibles | `kubernetes.workload.desired`, `.available` |
| Solicitudes de CPU y memoria por nodo | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API accesible | `kubernetes.can_connect` |

En un nodo kubeadm, añade `/etc/kubernetes/pki/*.crt` a los certificados vigilados (`integrations.x509.paths`): HYPHA te avisa antes de que caduquen, a un año de su emisión.

## Plantillas de monitores

La familia **Kubernetes** del catálogo: clúster inaccesible, nodo no disponible, carga de trabajo degradada, contenedores que se reinician, pods no planificables.
