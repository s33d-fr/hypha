---
id: kubernetes
path: /ko/docs/kubernetes/
title: Kubernetes 모니터링하기
nav: Kubernetes
section: 에이전트 설치
order: 13
updated: 2026-11-19
description: "HYPHA로 Kubernetes 클러스터를 모니터링해요. 노드마다 에이전트, 읽기 전용 계정으로 API 읽기, 점검, 모니터 템플릿을 다뤄요."
lead: 설정할 것은 두 가지예요. 시스템을 보는 노드별 에이전트와, 읽기 전용 계정으로 클러스터 API를 읽는 에이전트 하나예요.
---
## 노드

각 노드에는 일반 [Linux](/ko/docs/agent-linux/) 서버와 똑같이 에이전트를 설치해요. 에이전트는 노드의 시스템, 프로세스, 네트워크, 저널을 봐요. HYPHA는 아직 DaemonSet을 제공하지 않아요. 패키지나 스크립트로 설치하거나, 평소 쓰는 배포 도구(Ansible, cloud-init)로 배포하는 방식을 권장해요.

## 클러스터

API를 읽는 에이전트는 클러스터마다 하나만 있으면 돼요. 컨트롤 플레인 노드나 API에 닿는 머신에 두세요. 이 에이전트는 노드, 파드, 디플로이먼트, 스테이트풀셋, 데몬셋, 경고 이벤트를 읽어요. metrics-server도, 쓰기 권한도 필요 없어요.

### 1. 읽기 전용 계정 만들기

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

이 역할로는 시크릿, 컨피그맵, 파드 로그, `exec`에 접근할 수 없어요. 다음으로 확인해요.

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. 에이전트에 토큰 전달하기

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. 클러스터 선언하기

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

그다음 `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`를 실행해요.

이 역할을 가진 서비스 계정으로 실행되는 파드 안에서는 에이전트가 `url`이나 `token_file` 없이도 API와 마운트된 토큰을 스스로 찾아요.

클러스터가 여러 개면 `instances` 목록에 클러스터마다 이름 붙인 항목을 하나씩 써요([설정](/ko/docs/configuration/#several-instances) 참고).

## HYPHA가 수집하는 항목

| 데이터 | 이름 |
|---|---|
| 노드, Ready 상태의 노드 | `kubernetes.nodes`, `kubernetes.nodes.ready` |
| 노드 Ready, 압박, cordon(점검) | `kubernetes.node` |
| 실행 중, 대기 중, 실패, 스케줄할 수 없는 파드 | `kubernetes.pods.running`, `.pending`, `.failed`, `.unschedulable` |
| 컨테이너 재시작 | `kubernetes.containers.restarts` |
| 워크로드 가용성(점검, CrashLoopBackOff 상태의 파드는 이름을 표시) | `kubernetes.workload` |
| 목표 레플리카 수와 사용 가능한 레플리카 수 | `kubernetes.workload.desired`, `.available` |
| 노드별 CPU와 메모리 요청 | `kubernetes.node.cpu.requests_pct`, `kubernetes.node.mem.requests_pct` |
| API 접속 가능 여부 | `kubernetes.can_connect` |

kubeadm 노드에서는 감시할 인증서(`integrations.x509.paths`)에 `/etc/kubernetes/pki/*.crt`를 추가하세요. 1년 만료 전에 HYPHA가 경고해요.

## 모니터 템플릿

카탈로그의 **Kubernetes** 계열: 클러스터 접속 불가, 노드 사용 불가, 워크로드 성능 저하, 컨테이너 재시작, 스케줄할 수 없는 파드.
