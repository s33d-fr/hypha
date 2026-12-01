---
id: metrics
path: /es/docs/metrics/
title: Métricas y paneles
nav: Métricas y paneles
section: Observar
order: 30
updated: 2026-11-20
description: El lenguaje de consulta de métricas de HYPHA, sus fórmulas y funciones, el explorador, los paneles, sus widgets y el uso compartido público de solo lectura.
lead: Una consulta corta, fórmulas, funciones y una cuadrícula de widgets que comparte todo el equipo.
---
## El lenguaje de consulta

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregaciones** entre series: `avg`, `sum`, `min`, `max`, `count`.
- **Filtros**: `key:value`, `!key:value` para excluir, `key:prefix*`, `*` para todo.
- **Agrupación**: `by {host}`, `by {host,mount}`.
- **Agregación temporal** (opcional): `.rollup(avg|sum|min|max|last, <seconds>)`.

Ejemplos:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

HYPHA lee puntos sin procesar hasta dos días, agregados de 5 minutos hasta 60 días y después agregados por hora.

### Fórmulas y funciones

Cada consulta tiene un identificador (`a`, `b`…); una fórmula las combina: `a / b * 100`. Funciones, sobre una consulta o una fórmula:

| Familia | Funciones |
|---|---|
| Aritmética | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Suavizado | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Comparación | `timeshift(x, -86400)` (la misma curva un día antes) |
| Selección | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Análisis | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## El explorador

La página **Métricas** encuentra una métrica, sugiere sus etiquetas, representa la consulta y la fórmula y guarda la vista. Cada métrica puede llevar una unidad y una descripción (catálogo incluido para `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Paneles

Vienen dos paneles integrados: **Vue système** (sistema) y **Vue réseau** (red), creados con títulos en francés que puedes cambiar. Los tuyos se organizan en una cuadrícula de 12 columnas.

Widgets: serie temporal, valor de consulta, lista top, flujo de registros, resumen de monitores, nota, mapa de hosts, estado de comprobación, mapa de calor, distribución, tabla, cambio, gráfico de dispersión, gráfico circular, línea de tiempo de eventos, gráfico de monitor con sus umbrales, valor de monitor, mapa de servicios, mapa de red, problemas, lista de SLO, imagen, marco incrustado (mismo origen), grupo.

Funciones de los paneles:

- variables de plantilla, con varios valores (`$host`, `$env`);
- superposición de eventos, por ejemplo despliegues (`source:deploy`);
- comparación con el periodo anterior, eje logarítmico, umbrales de color;
- clonación, carpetas, actualización automática, modo TV a pantalla completa;
- exportación e importación en JSON.

### Catálogo de paneles listos para usar

**Paneles › Catálogo**: unos treinta paneles listos para usar, ordenados por familia, que se instalan con un clic en el espacio de trabajo; un panel instalado pasa a ser un panel normal (editable, clonable, exportable), e instalarlo dos veces da dos paneles. Sus consultas apuntan a las métricas que publica el agente: un panel permanece vacío hasta que la integración está activa. De momento, los títulos de los paneles están en francés; cualquier panel se puede renombrar.

| Familia | Paneles |
|---|---|
| Sistema | vista del sistema, vista de red, sistema en detalle, hardware (SMART, sensores), Windows (IIS, SQL Server) |
| Bases de datos, búsqueda, colas | PostgreSQL, MySQL y MariaDB, Redis y Valkey, Memcached, MongoDB, OpenSearch y Elasticsearch, RabbitMQ |
| Web, correo, red, seguridad | nginx y Apache, HAProxy, correo (Postfix, Dovecot, rspamd, Exchange), DNS BIND, dispositivos SNMP, certificados y acceso |
| Contenedores, virtualización, nube | Docker, Kubernetes, KVM y VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, nubes (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Recopilación genérica | destinos de OpenMetrics, node_exporter, servidor de Prometheus, plugins, registros recibidos por syslog (consulta [Recopilación genérica](/es/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Uso compartido público de solo lectura

Un administrador puede publicar un panel mediante un enlace secreto (`/share/?t=…`). El enlace solo ejecuta las consultas de los widgets del panel, en solo lectura. Se puede retirar en cualquier momento.

## Envía tus métricas

- StatsD: consulta [Integraciones](/es/docs/integrations/#tus-propias-metricas).
- Páginas `/metrics` en formato Prometheus u OpenMetrics: consulta [Recopilación genérica](/es/docs/generic-collection/).
- OpenTelemetry: métricas OTLP en `/v1/metrics`, consulta [Trazas](/es/docs/traces/).
- Eventos de despliegue: consulta [API](/es/docs/api/#eventos).
