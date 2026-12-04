---
id: kubernetes
path: /nb/docs/kubernetes/
title: Overvåk Kubernetes
nav: Kubernetes
section: Installer agenten
order: 13
updated: 2026-11-19
description: Overvåk en Kubernetes-klynge med HYPHA: en agent på hver node, API-lesing med en skrivebeskyttet konto, kontroller og overvåkermaler.
lead: To ting må settes opp: agenten på hver node for systemet, og én enkelt agent som leser klynge-API-et med en skrivebeskyttet konto.
---
## Nodene

Installer agenten på hver node som på en hvilken som helst [Linux](/nb/docs/agent-linux/)-server. Den ser nodens system, prosesser, nettverk og journal. HYPHA leverer ikke et DaemonSet ennå: installasjon med pakke eller skript, eller med det vanlige utrullingsverktøyet ditt (Ansible, cloud-init), er den tiltenkte måten.

## Klyngen

Én enkelt agent per klynge leser API-et: én på en control-plane-node, eller på en maskin som når API-et. Den leser noder, pods, deployments, statefulsets, daemonsets og advarselshendelser. Den trenger verken metrics-server eller noen skrivetillatelse.

### 1. Opprett den skrivebeskyttede kontoen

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

Denne rollen gir ingen tilgang til secrets, configmaps, pod-logger eller `exec`. Kontroller det:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Gi tokenet til agenten

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Deklarer klyngen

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

Deretter `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

I en pod hvis tjenestekonto har denne rollen, finner agenten API-et og det monterte tokenet selv, uten `url` eller `token_file`.

Flere klynger: en `instances`-liste, én navngitt oppføring per klynge (se [Konfigurasjon](/nb/docs/configuration/#several-instances)).

## Hva HYPHA samler inn

| Data | Navn |
|---|---|
| Noder, klare noder | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Node klar, press, cordon (kontroll) | `kubernetes.node` |
| Kjørende, ventende, feilede, ikke-planleggbare pods | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Containeromstarter | `kubernetes.containers.restarts` |
| Workload tilgjengelig (kontroll, pods i CrashLoopBackOff navngis) | `kubernetes.workload` |
| Ønskede og tilgjengelige replikaer | `kubernetes.workload.desired`, `.available` |
| CPU- og minneforespørsler per node | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API nåbart | `kubernetes.can_connect` |

På en kubeadm-node legger du `/etc/kubernetes/pki/*.crt` til de overvåkede sertifikatene (`integrations.x509.paths`): HYPHA varsler deg før det ett år lange sertifikatet utløper.

## Overvåkermaler

Familien **Kubernetes** i katalogen: klynge utilgjengelig, node utilgjengelig, degradert workload, containere som starter på nytt, pods som ikke kan planlegges.
