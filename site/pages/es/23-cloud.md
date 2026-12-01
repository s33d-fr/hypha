---
id: cloud
path: /es/docs/cloud/
title: AWS, Azure, Google Cloud, OVHcloud y Scaleway
nav: Nubes
section: Integraciones
order: 23
updated: 2026-11-19
description: "Conectores de nube de solo lectura de HYPHA: instancias EC2, volúmenes EBS y alarmas de CloudWatch de AWS, VM y Resource Health de Azure, Compute Engine, servidores de OVHcloud, Instances y Elastic Metal de Scaleway."
lead: Un agente lee la API del proveedor con una cuenta de solo lectura. Las instancias se convierten en recursos de HYPHA, junto a tus hosts.
---
## Cómo funciona

- El conector se ejecuta en un agente de tu elección: solo necesita acceso saliente a la API del proveedor.
- Se activa en cuanto se definen sus credenciales. Guárdalas en un archivo de `conf.d` reservado a root (600).
- Cada instancia o servidor se convierte en un **recurso en la nube**: un host sin agente, asociado al agente que lo consulta, con su estado en el proveedor y sus comprobaciones.
- Si además hay un agente de HYPHA dentro de la instancia, HYPHA hace coincidir ambos (mismo número de serie o misma dirección pública) y muestra una sola línea. La página del host muestra entonces «Visto por conectores».
- Varias cuentas o proyectos: una lista `instances` (consulta [Configuración](/es/docs/configuration/#varias-instancias)).
- Cada conector publica `<name>.can_connect`. El catálogo de monitores tiene una plantilla «conector con fallos» por proveedor.

## AWS

Lee EC2, EBS, las alarmas de CloudWatch y la identidad de la cuenta, mediante una política de IAM de solo lectura:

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

- Instancias: estado, tipo, direcciones, comprobaciones de estado de EC2 y eventos programados (`aws.ec2.status`).
- Volúmenes EBS con error (`aws.ebs.volume`), alarmas de CloudWatch en estado de alarma (`aws.cloudwatch.alarm`).
- `metrics: true` añade la CPU de las instancias mediante `cloudwatch:GetMetricData` (añádelo a la política). AWS factura esta llamada a tu cuenta: por eso está desactivado por defecto.

## Azure

Una entidad de servicio con el rol **Reader** en cada suscripción monitorizada:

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

- VM: tamaño, sistema, estado de energía, direcciones (interfaces e IP públicas).
- Estado de salud según Azure (Resource Health): comprobación `azure.vm.health`. Una VM desasignada por su propietario no es una caída.
- Alertas de Azure Monitor disparadas: una comprobación por suscripción, que vuelve a verde en cuanto no queda ninguna activa.

## Google Cloud

Una cuenta de servicio con el rol **Compute Viewer** (`roles/compute.viewer`) y su clave JSON, en un archivo aparte:

```yaml
integrations:
  gcp:
    credentials_file: /etc/hypha/gcp-readonly.json   # 600, root
    projects: [my-project]
```

Instancias de todas las zonas del proyecto: estado, tipo, direcciones (`gcp.instance.status`). Una instancia que Google está reparando (`REPAIRING`) pasa a crítica.

## OVHcloud

Una aplicación de la API de OVHcloud y una clave «consumer» limitada a lecturas: derechos `GET` en `/dedicated/server*`, `/ip*` y `/domain*`.

```yaml
integrations:
  ovhcloud:
    endpoint: https://eu.api.ovh.com/1.0
    application_key: "…"
    application_secret: "…"
    consumer_key: "…"
    interval: 15m
```

Lo que el agente de una máquina no puede ver:

- el estado de cada servidor dedicado según OVHcloud (`ovh.dedicated_server.state`);
- las direcciones IP bloqueadas por spam (`ovh.ip.spam`) o por intrusión (`ovh.ip.antihack`);
- la mitigación anti-DDoS en curso (`ovh.ip.mitigation`);
- la caducidad de servicios y dominios (`ovh.service.renewal`, `ovh.service.days_left`), leída cada 6 horas;
- las intervenciones y tareas de OVHcloud en tus servidores, como eventos.

Solo salen peticiones `GET`, separadas 200 ms; al menos 5 minutos entre dos pasadas.

## Scaleway

La clave de API de un miembro de IAM con `InstancesReadOnly` y `ElasticMetalReadOnly`:

```yaml
integrations:
  scaleway:
    secret_key: "…"
    zones: [fr-par-1, fr-par-2, nl-ams-1]
```

Por zona: instancias (estado, bloqueo, mantenimiento programado) y servidores Elastic Metal (estado, respuesta al ping de Scaleway).

## Qué cuesta

- En el proveedor: las lecturas de EC2, STS, Azure Resource Manager y Compute Engine no se facturan; en AWS, `DescribeAlarms` entra en el volumen mensual gratuito de peticiones de CloudWatch, y `metrics: true` se factura. Consulta las condiciones de tu proveedor.
- En HYPHA: cada recurso leído por un conector cuenta como un dispositivo. Consulta los [precios](/es/pricing/).
