---
id: api
path: /es/docs/api/
title: API de HYPHA
nav: API
section: Administrar
order: 52
updated: 2026-11-19
description: "La API REST de HYPHA: autenticación por clave, ingesta de datos, OpenTelemetry, eventos de despliegue, monitores, inactividades programadas, métricas, registros, acciones."
lead: Todo lo que hace la interfaz pasa por una API JSON. Una clave de aplicación basta para automatizarlo.
---
## Autenticación

| Uso | Clave | Cabecera |
|---|---|---|
| Leer y escribir como la interfaz | aplicación | `X-Hypha-App-Key: hph_…` |
| Enviar datos | ingesta | `X-Hypha-Api-Key: hph_…` (OTLP: también `Authorization: Bearer hph_…`) |

Las claves se crean en **Ajustes › Claves de API** (consulta [Cuentas y roles](/es/docs/accounts-and-roles/#claves)). Una clave de aplicación actúa con el rol de su autor. Dirección base: `https://hypha.s33d.fr/api/v1` (si autoaloja, tu propia dirección).

## Convenciones

- Cuerpos y respuestas en JSON; marcas de tiempo en milisegundos Unix (`ts`, `from`, `to`). Sin `from` ni `to`, la última hora.
- Error: un estado HTTP y `{"error": "short_code", "detail": "readable sentence"}`.
- Una lista vacía devuelve `[]`; un objeto ajeno al espacio de trabajo devuelve 404 `not_found`.
- Paginación: `limit` (100 por defecto, 1000 como máximo) y `cursor` cuando el volumen lo exige.
- Un límite de plan alcanzado devuelve 402 `plan_limit` con el detalle.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Leer

| Ruta | Devuelve |
|---|---|
| `GET /hosts` | hosts, su estado y sus valores de los últimos 2 minutos (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | un host, su agente, sus últimas comprobaciones |
| `GET /problems` | grupos que no están en OK, ordenados por prioridad |
| `GET /monitors`, `GET /monitors/{id}/history` | monitores y el historial de un monitor |
| `POST /metrics/query` | series de una o varias consultas, con fórmulas |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | búsqueda de registros |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | servicios, trazas, detalles de una traza |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventario y búsqueda de paquetes en toda la flota |
| `GET /certificates` | certificados recopilados, ordenados por caducidad |
| `GET /usage` | consumo por día |

Ejemplo de consulta de métricas:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Escribir

| Ruta | Efecto |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitores |
| `POST /monitors/from-template` | monitor a partir de una plantilla: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | silenciar hasta `until` (ms) o de forma indefinida (`null`) |
| `POST /monitors/{id}/groups/ack` | confirmar un grupo, con un comentario |
| `POST /downtimes` | inactividad programada; `{"duration_s": 3600, "scope": {…}}` comienza de inmediato |
| `POST /incidents`, `POST /incidents/from-alert` | incidentes |
| `POST /synthetics`, `POST /synthetics/{id}/run` | pruebas sintéticas, ejecución inmediata |
| `POST /dashboards`, `POST /dashboards/import` | paneles |
| `POST /actions`, `POST /actions/{id}/approve` | proponer y aprobar una acción remota |
| `POST /explain` | explicación de la IA: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` también puede ser `host`, `log`, `trace` o `error` |

## Eventos

Un evento aparece en la cronología, se superpone a los gráficos y puede activar un monitor. Ejemplo, al final de un despliegue:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Los gráficos de APM y la página de servicio superponen los eventos `source:deploy`.

## Enviar datos

| Ruta | Contenido |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protocolo del agente (cuerpo JSON, gzip aceptado, 10 MB como máximo) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf o JSON) |
| `POST /api/v1/intake/rum?token=…` | navegador (script de RUM) |

Para tus propias aplicaciones, prefiere OpenTelemetry o StatsD a través del agente: consulta [Trazas](/es/docs/traces/) e [Integraciones](/es/docs/integrations/#tus-propias-metricas). El servidor acepta marcas de tiempo desde 14 días en el pasado hasta 10 minutos en el futuro.

Respuestas de la ingesta: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 clave desconocida; 403 clave revocada o de aplicación; 413 cuerpo demasiado grande; 429 límite de frecuencia; 402 límite de plan.

## Páginas públicas

- `GET /api/public/status/{slug}`: el estado de una página de estado publicada, sin autenticación.
- `GET /api/public/dashboards/{token}`: un panel compartido en solo lectura.
