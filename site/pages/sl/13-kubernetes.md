---
id: kubernetes
path: /sl/docs/kubernetes/
title: Nadzor Kubernetes
nav: Kubernetes
section: Namestitev agenta
order: 13
updated: 2026-11-19
description: "Nadzorujte gručo Kubernetes s HYPHA: agent na vsakem vozlišču, branje API z računom samo za branje, preverjanja in predloge monitorjev."
lead: "Dve stvari za nastavitev: agent na vsakem vozlišču za sistem in en sam agent, ki bere API gruče z računom samo za branje."
---
## Vozlišča

Agenta namestite na vsako vozlišče kot na vsak strežnik [Linux](/sl/docs/agent-linux/). Vidi sistem vozlišča, procese, omrežje in dnevnik. HYPHA zaenkrat ne ponuja DaemonSet: predvideni način je namestitev s paketom ali skripto oziroma z vašim običajnim orodjem za uvajanje (Ansible, cloud-init).

## Gruča

API bere en sam agent na gručo: eden na vozlišču nadzorne ravnine ali na stroju, ki doseže API. Bere vozlišča, pode, deployments, statefulsets, daemonsets in opozorilne dogodke. Ne potrebuje ne metrics-server ne nobenega dovoljenja za pisanje.

### 1. Ustvarite račun samo za branje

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

Ta vloga ne daje dostopa do skrivnosti, configmaps, dnevnikov podov ali `exec`. Preverite jo:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Predajte žeton agentu

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Navedite gručo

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

Nato `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

V podu, katerega račun storitve ima to vlogo, agent API in priklopljeni žeton najde sam, brez `url` ali `token_file`.

Več gruč: seznam `instances`, ena poimenovana vrstica na gručo (glejte [Konfiguracija](/sl/docs/configuration/#several-instances)).

## Kaj HYPHA zbira

| Podatek | Ime |
|---|---|
| Vozlišča, pripravljena vozlišča | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Vozlišče pripravljeno, pritiski, cordon (preverjanje) | `kubernetes.node` |
| Delujoči, čakajoči, neuspeli in nerazporedljivi podi | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Ponovni zagoni vsebnikov | `kubernetes.containers.restarts` |
| Delovna obremenitev na voljo (preverjanje, podi v CrashLoopBackOff poimenovani) | `kubernetes.workload` |
| Želene in razpoložljive replike | `kubernetes.workload.desired`, `.available` |
| Zahteve CPU in pomnilnika na vozlišče | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API dosegljiv | `kubernetes.can_connect` |

Na vozlišču kubeadm dodajte `/etc/kubernetes/pki/*.crt` med nadzorovana potrdila (`integrations.x509.paths`): HYPHA vas opozori pred njihovim potekom po enem letu.

## Predloge monitorjev

Družina **Kubernetes** kataloga: gruča nedosegljiva, vozlišče nerazpoložljivo, poslabšana delovna obremenitev, ponovno zagnani vsebniki, nerazporedljivi podi.
