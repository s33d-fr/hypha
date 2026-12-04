---
id: kubernetes
path: /hu/docs/kubernetes/
title: Kubernetes figyelése
nav: Kubernetes
section: Az ügynök telepítése
order: 13
updated: 2026-11-19
description: Figyelj egy Kubernetes-fürtöt a HYPHA-val: ügynök minden csomóponton, API-olvasás csak olvasási jogú fiókkal, ellenőrzések és monitorsablonok.
lead: Két dolgot kell beállítanod: az ügynököt minden csomóponton a rendszerhez, és egyetlen ügynököt, amely csak olvasási jogú fiókkal olvassa a fürt API-ját.
---
## A csomópontok

Telepítsd az ügynököt minden csomóponton, mint bármely [Linux](/hu/docs/agent-linux/) szerveren. Látja a csomópont rendszerét, folyamatait, hálózatát és naplóját. A HYPHA egyelőre nem szállít DaemonSetet: a szándékolt út a csomaggal vagy szkripttel történő telepítés, illetve a megszokott telepítőeszközöd (Ansible, cloud-init).

## A fürt

Fürtönként egyetlen ügynök olvassa az API-t: egy a vezérlősík egyik csomópontján, vagy egy olyan gépen, amely eléri az API-t. Olvassa a csomópontokat, podokat, deploymenteket, statefulseteket, daemonseteket és a figyelmeztető eseményeket. Nincs szüksége metrics-serverre, sem írási jogosultságra.

### 1. Hozd létre a csak olvasási jogú fiókot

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

Ez a szerep nem ad hozzáférést a secretekhez, a configmapekhez, a podnaplókhoz és az `exec` művelethez. Ellenőrizd:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. Add át a tokent az ügynöknek

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. Deklaráld a fürtöt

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

Ezután `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

Egy olyan podban, amelynek szolgáltatásfiókja megkapta ezt a szerepet, az ügynök magától megtalálja az API-t és a csatolt tokent, `url` és `token_file` nélkül.

Több fürt: egy `instances` lista, fürtönként egy elnevezett elemmel (lásd a [Konfiguráció](/hu/docs/configuration/#several-instances) oldalt).

## Mit gyűjt a HYPHA

| Adat | Név |
|---|---|
| Csomópontok, kész csomópontok | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| Csomópont kész, nyomásállapotok, cordon (ellenőrzés) | `kubernetes.node` |
| Futó, függő, hibás, nem ütemezhető podok | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| Konténer-újraindítások | `kubernetes.containers.restarts` |
| Elérhető workload (ellenőrzés, a CrashLoopBackOff állapotú podok megnevezve) | `kubernetes.workload` |
| Kívánt és elérhető replikák | `kubernetes.workload.desired`, `.available` |
| CPU- és memóriakérések csomópontonként | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API elérhető | `kubernetes.can_connect` |

Kubeadm csomóponton add hozzá az `/etc/kubernetes/pki/*.crt` fájlokat a figyelt tanúsítványokhoz (`integrations.x509.paths`): a HYPHA az egyéves lejárat előtt figyelmeztet.

## Monitorsablonok

A katalógus **Kubernetes** családja: elérhetetlen fürt, nem elérhető csomópont, leromlott workload, újraindulgató konténerek, nem ütemezhető podok.
