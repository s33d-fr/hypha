---
id: kubernetes
path: /ar/docs/kubernetes/
title: مراقبة Kubernetes
nav: Kubernetes
section: تثبيت الوكيل
order: 13
updated: 2026-11-19
description: راقب عنقود Kubernetes بواسطة HYPHA: وكيل على كل عقدة، وقراءات API بحساب للقراءة فقط، وفحوص وقوالب مراقبين.
lead: أمران يجب إعدادهما: الوكيل على كل عقدة للنظام، ووكيل واحد يقرأ API العنقود بحساب للقراءة فقط.
---
## العقد

ثبّت الوكيل على كل عقدة كما على أي خادم [Linux](/ar/docs/agent-linux/). فهو يرى نظام العقدة وعملياتها وشبكتها وسجلها. ولا تقدّم HYPHA بعدُ DaemonSet: والتثبيت عبر الحزمة أو النص البرمجي، أو بأداة النشر المعتادة لديك (Ansible، cloud-init)، هو الطريقة المقصودة.

## العنقود

يقرأ وكيل واحد لكل عنقود الـ API: وكيل على عقدة من مستوى التحكم، أو على جهاز يصل إلى الـ API. ويقرأ العقد، والحاويات (pods)، وdeployments، وstatefulsets، وdaemonsets، وأحداث التحذير. ولا يحتاج إلى metrics-server ولا إلى أي صلاحية كتابة.

### 1. إنشاء حساب القراءة فقط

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

لا يمنح هذا الدور أي وصول إلى secrets أو configmaps أو سجلات pods أو `exec`. تحقق منه:

```bash
kubectl auth can-i list pods -A --as=system:serviceaccount:hypha:hypha-lecture     # yes
kubectl auth can-i get secrets -A --as=system:serviceaccount:hypha:hypha-lecture   # no
```

### 2. إعطاء الرمز للوكيل

```bash
umask 077
kubectl -n hypha get secret hypha-lecture-jeton -o jsonpath='{.data.token}' | base64 -d | sudo tee /etc/hypha/kubernetes.token >/dev/null
```

### 3. التصريح بالعنقود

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

ثم `sudo hypha-agent check-config && sudo systemctl restart hypha-agent`.

في pod يملك حساب خدمته هذا الدور، يعثر الوكيل بنفسه على الـ API وعلى الرمز المربوط، دون `url` ولا `token_file`.

عدة عناقيد: قائمة `instances`، بإدخال مسمّى لكل عنقود (انظر [الإعدادات](/ar/docs/configuration/)).

## ما الذي تجمعه HYPHA

| البيانات | الاسم |
|---|---|
| العقد، والعقد الجاهزة | `kubernetes.nodes`، `kubernetes.nodes.ready` |
| عقدة جاهزة، وضغوط، وcordon (فحص) | `kubernetes.node` |
| pods قيد التشغيل، ومعلقة، وفاشلة، وغير قابلة للجدولة | `kubernetes.pods.running`، `.pending`، `.failed`، `.unschedulable` |
| إعادات تشغيل الحاويات | `kubernetes.containers.restarts` |
| حمل عمل متاح (فحص، مع تسمية pods في CrashLoopBackOff) | `kubernetes.workload` |
| النسخ المطلوبة والمتاحة | `kubernetes.workload.desired`، `.available` |
| طلبات المعالج والذاكرة لكل عقدة | `kubernetes.node.cpu.requests_pct`، `kubernetes.node.mem.requests_pct` |
| إمكانية الوصول إلى API | `kubernetes.can_connect` |

على عقدة kubeadm، أضف `/etc/kubernetes/pki/*.crt` إلى الشهادات المراقَبة (`integrations.x509.paths`): تنبّهك HYPHA قبل انتهاء صلاحيتها البالغة سنة.

## قوالب المراقبين

عائلة **Kubernetes** في الفهرس: عنقود لا يمكن الوصول إليه، وعقدة غير متاحة، وحمل عمل متدهور، وحاويات تُعاد تشغيلها، وpods غير قابلة للجدولة.
