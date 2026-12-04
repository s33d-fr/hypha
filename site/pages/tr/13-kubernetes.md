---
id: kubernetes
path: /tr/docs/kubernetes/
title: Kubernetes'i izleyin
nav: Kubernetes
section: Ajanı kurun
order: 13
updated: 2026-11-19
description: Bir Kubernetes kümesini HYPHA ile izleyin: her düğümde bir ajan, salt okunur bir hesapla API okuması, kontroller ve izleyici şablonları.
lead: Kurulacak iki şey var: sistem için her düğümdeki ajan ve küme API'sini salt okunur bir hesapla okuyan tek bir ajan.
---
## Düğümler

Ajanı her düğüme, herhangi bir [Linux](/tr/docs/agent-linux/) sunucusundaki gibi kurun. Düğümün sistemini, süreçlerini, ağını ve günlüğünü görür. HYPHA henüz bir DaemonSet sunmaz: paketle veya betikle ya da her zamanki dağıtım aracınızla (Ansible, cloud-init) kurmak amaçlanan yoldur.

## Küme

Küme başına tek bir ajan API'yi okur: bir control-plane düğümündeki veya API'ye ulaşan bir makinedeki ajan. Düğümleri, pod'ları, deployment'ları, statefulset'leri, daemonset'leri ve uyarı olaylarını okur. Ne metrics-server'a ne de herhangi bir yazma iznine ihtiyaç duyar.

### 1. Salt okunur hesabı oluşturun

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

Bu rol secret'lara, configmap'lere, pod günlüklerine veya `exec` komutuna erişim vermez. Denetleyin:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Belirteci ajana verin

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Kümeyi tanımlayın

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

Ardından `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

Hizmet hesabı bu role sahip bir pod'da ajan, API'yi ve bağlanmış belirteci `url` veya `token_file` olmadan kendisi bulur.

Birden çok küme: bir `instances` listesi, her küme için adlandırılmış tek bir girdi (bkz. [Yapılandırma](/tr/docs/configuration/#several-instances)).

## HYPHA'nın topladıkları

| Veri | Ad |
|---|---|
| Düğümler, hazır düğümler | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Düğüm hazır, baskılar, cordon (kontrol) | `kubernetes.node` |
| Çalışan, bekleyen, başarısız, zamanlanamayan pod'lar | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Kapsayıcı yeniden başlatmaları | `kubernetes.containers.restarts` |
| İş yükü kullanılabilir (kontrol, CrashLoopBackOff'taki pod'lar adlandırılır) | `kubernetes.workload` |
| İstenen ve kullanılabilir kopyalar | `kubernetes.workload.desired`, `.available` |
| Düğüm başına CPU ve bellek istekleri | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API'ye ulaşılabiliyor | `kubernetes.can_connect` |

Bir kubeadm düğümünde `/etc/kubernetes/pki/*.crt` dosyalarını izlenen sertifikalara ekleyin (`integrations.x509.paths`): HYPHA, bir yıllık süreleri dolmadan önce sizi uyarır.

## İzleyici şablonları

Kataloğun **Kubernetes** ailesi: küme erişilemez, düğüm kullanılamıyor, bozulmuş iş yükü, yeniden başlayan kapsayıcılar, zamanlanamayan pod'lar.
