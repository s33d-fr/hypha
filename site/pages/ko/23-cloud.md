---
id: cloud
path: /ko/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud, Scaleway 연동
nav: 클라우드
section: 통합
order: 23
updated: 2026-11-19
description: "HYPHA의 읽기 전용 클라우드 커넥터예요. AWS EC2 인스턴스, EBS 볼륨, CloudWatch 알람, Azure VM과 Resource Health, Compute Engine, OVHcloud 서버, Scaleway Instances와 Elastic Metal을 다뤄요."
lead: 에이전트가 읽기 전용 계정으로 공급자의 API를 읽어요. 인스턴스는 내 호스트와 나란히 HYPHA의 리소스가 돼요.
---
## 동작 방식

- 커넥터는 내가 고른 에이전트에서 실행돼요. 필요한 것은 공급자 API로 나가는 접속뿐이에요.
- 자격 증명을 설정하면 바로 켜져요. 자격 증명은 root 전용(600) `conf.d` 파일에 보관하세요.
- 각 인스턴스나 서버는 **클라우드 리소스**가 돼요. 에이전트가 없는 호스트이고, 질의하는 에이전트에 연결되며, 공급자 쪽 상태와 점검을 가져요.
- 인스턴스 안에서도 HYPHA 에이전트가 실행 중이면 HYPHA가 둘을 맞춰 보고(같은 시리얼 번호 또는 같은 공인 주소) 한 줄로 표시해요. 그러면 호스트 페이지에 “커넥터로 확인됨”이라고 나와요.
- 계정이나 프로젝트가 여럿이면 `instances` 목록을 써요([설정](/ko/docs/configuration/#several-instances) 참고).
- 각 커넥터는 `<name>.can_connect`를 게시해요. 모니터 카탈로그에는 공급자별 “커넥터 실패” 템플릿이 있어요.

## AWS

EC2, EBS, CloudWatch 알람, 계정 ID를 읽기 전용 IAM 정책으로 읽어요.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["ec2:DescribeInstances", "ec2:DescribeInstanceStatus", "ec2:DescribeVolumes",
               "cloudwatch:DescribeAlarms", "sts:GetCallerIdentity"],
    "Resource": "*"
  }]
}
```

```yaml
integrations:
  aws:
    access_key_id: AKIA…
    secret_access_key: "…"
    regions: [eu-west-3, eu-central-1]
    interval: 5m
    metrics: false
```

- 인스턴스: 상태, 유형, 주소, EC2 상태 점검과 예정된 이벤트(`aws.ec2.status`).
- 오류 상태의 EBS 볼륨(`aws.ebs.volume`), 알람 상태의 CloudWatch 알람(`aws.cloudwatch.alarm`).
- `metrics: true`로 하면 `cloudwatch:GetMetricData`로 인스턴스 CPU가 추가돼요(정책에 추가하세요). 이 호출은 AWS가 내 계정에 요금을 부과하므로 기본으로 꺼져 있어요.

## Azure

모니터링할 각 구독에서 **읽기 권한자(Reader)** 역할을 가진 서비스 주체를 써요.

```bash
az ad sp create-for-rbac --name hypha-lecture --role Reader --scopes /subscriptions/<subscription-id>
```

```yaml
integrations:
  azure:
    tenant_id: "…"
    client_id: "…"
    client_secret: "…"
    subscriptions: ["<subscription-id>"]
```

- VM: 크기, 시스템, 전원 상태, 주소(인터페이스와 공인 IP).
- Azure가 보는 상태(Resource Health): `azure.vm.health` 점검. 소유자가 할당 취소한 VM은 장애가 아니에요.
- 발생한 Azure Monitor 경보: 구독마다 점검이 하나 있고, 활성 경보가 없어지면 곧바로 초록색으로 돌아가요.

## Google Cloud

**Compute Viewer** 역할(`roles/compute.viewer`)을 가진 서비스 계정과 그 JSON 키를 별도 파일로 써요.

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

프로젝트의 모든 영역에 있는 인스턴스: 상태, 유형, 주소(`gcp.instance.status`). Google이 복구 중인 인스턴스(`REPAIRING`)는 심각이 돼요.

## OVHcloud

OVHcloud API 애플리케이션과 읽기만 허용한 “consumer” 키를 써요. `/dedicated/server*`, `/ip*`, `/domain*`에 대한 `GET` 권한이에요.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

머신의 에이전트가 볼 수 없는 것:

- OVHcloud가 보는 각 전용 서버의 상태(`ovh.dedicated_server.state`).
- 스팸(`ovh.ip.spam`)이나 해킹(`ovh.ip.antihack`)으로 차단된 IP 주소.
- 진행 중인 DDoS 방어(`ovh.ip.mitigation`).
- 서비스와 도메인의 만료(`ovh.service.renewal`, `ovh.service.days_left`). 6시간마다 읽어요.
- 내 서버에 대한 OVHcloud의 작업과 태스크. 이벤트로 다뤄요.

`GET` 요청만 나가고, 200 ms 간격을 두며, 두 번의 조회 사이에는 최소 5분을 둬요.

## Scaleway

`InstancesReadOnly`와 `ElasticMetalReadOnly`를 가진 IAM 멤버의 API 키를 써요.

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

영역마다 인스턴스(상태, 잠금, 예정된 유지보수)와 Elastic Metal 서버(상태, Scaleway의 ping에 대한 응답)를 읽어요.

## 비용

- 공급자 쪽: EC2, STS, Azure Resource Manager, Compute Engine 읽기는 요금이 부과되지 않아요. AWS에서 `DescribeAlarms`는 CloudWatch의 월 무료 요청량 안에 들어가고, `metrics: true`는 요금이 부과돼요. 공급자의 약관을 확인하세요.
- HYPHA 쪽: 커넥터가 읽은 리소스 하나하나가 장치 한 대로 계산돼요. [요금](/ko/pricing/)을 참고하세요.
