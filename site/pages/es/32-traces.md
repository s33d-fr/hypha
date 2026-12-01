---
id: traces
path: /es/docs/traces/
title: Trazas, OpenTelemetry, errores y RUM
nav: Trazas y OpenTelemetry
section: Observar
order: 32
updated: 2026-11-19
description: Envía trazas, métricas y registros de OpenTelemetry a HYPHA; APM, mapa de servicios, seguimiento de errores y monitorización de usuarios reales (RUM).
lead: HYPHA habla OpenTelemetry. Tus aplicaciones envían sus trazas, directamente o a través del agente del host, y HYPHA deduce servicios, latencias, errores y un mapa de dependencias.
---
## Enviar datos de OpenTelemetry

HYPHA recibe OTLP por HTTP, en protobuf o JSON:

| Señal | Dirección |
|---|---|
| Trazas | `https://hypha.s33d.fr/v1/traces` |
| Métricas | `https://hypha.s33d.fr/v1/metrics` |
| Registros | `https://hypha.s33d.fr/v1/logs` |

La clave de ingesta va en la cabecera `X-Hypha-Api-Key` o en `Authorization: Bearer <key>`.

### A través del agente (recomendado)

Activa el relé del agente: las aplicaciones apuntan al bucle local, y el agente añade la clave y reintenta si el servidor no está accesible.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### Directamente

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Qué conserva HYPHA

- `service.name` da el servicio; `host.name` asocia la traza al host con el mismo nombre.
- El recurso de un span sale de `http.route` y, si no, de `url.path` y, si no, de `db.statement` (200 caracteres).
- Un span con el estado «error» de OTLP es un error.
- Métricas OTLP: los gauges y las sumas se convierten en puntos (una suma acumulativa se convierte en una tasa); un histograma da `.count`, `.sum`, `.avg` y cuantiles aproximados `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Servicios**: rendimiento, tasa de errores y latencia p50, p95 y p99 de cada servicio.
- **Página de servicio**: operaciones, recursos, gráficos, despliegues superpuestos, registros y monitores vinculados.
- **Trazas**: filtra por servicio, operación, estado y duración mínima; una traza se muestra como una cascada con sus spans, atributos, eventos y registros vinculados.
- **Mapa de servicios**: dependencias dibujadas a partir de los spans (un servicio que llama a otro, a una base de datos o a un servicio externo), coloreadas según el estado.
- **Catálogo de servicios**: equipo, nivel, enlaces (runbook, repositorio, documentación, chat), monitores, SLO y errores de cada servicio. El enlace al runbook aparece en las notificaciones de sus monitores.

Plantillas de monitores: errores HTTP 5xx de un servicio, latencia p95, nuevo error de aplicación.

## Seguimiento de errores

La página **Errores** agrupa errores similares en incidencias:

- spans de error que llevan un evento `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- líneas de registro de error que llevan una traza de pila (Python, Java, Go, Node) o `error.kind` y `error.stack`;
- errores de JavaScript notificados por RUM.

La huella de una incidencia tiene en cuenta el origen, el servicio, el tipo y los cinco primeros frames de la pila, sin números de línea ni valores. Cada incidencia muestra su pila, su histograma y sus últimas apariciones con la traza o la línea correspondiente. Una incidencia resuelta que reaparece se reabre y se marca como «regresión». Botones **Resolver**, **Ignorar** y **Explicar**.

## RUM: monitorización de usuarios reales

Crea una aplicación en la página **RUM** y añade después su script a tus páginas:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Atributos opcionales: `data-env`, `data-version`, `data-sample` (proporción de sesiones seguidas, de 0 a 1), `data-full-url` (`true` para conservar la dirección completa, con la cadena de consulta).

El script, sin dependencias, recopila las vistas de página y su tiempo de carga, los web vitals LCP, CLS e INP, los errores de JavaScript y los recursos que tardan más de un segundo. No establece ninguna cookie: la sesión vive en la pestaña (`sessionStorage`) y caduca tras 30 minutos de inactividad. La página RUM muestra vistas, sesiones, errores, el percentil 75 de los web vitals y las páginas más lentas.

El token de cliente solo permite enviar eventos de RUM: puede aparecer en una página pública.
