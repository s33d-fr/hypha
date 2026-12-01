---
id: logs
path: /es/docs/logs/
title: Registros
nav: Registros
section: Observar
order: 31
updated: 2026-11-19
description: "Recopila, busca y controla los registros en HYPHA: sintaxis de búsqueda, facetas, patrones, seguimiento en directo, filtros de exclusión, análisis al recibir, enmascaramiento, métricas basadas en registros."
lead: Todos los registros de la flota en un solo lugar, con búsquedas de una línea, analizados y enmascarados al recibirlos, y con control de su volumen.
---
## De dónde vienen los registros

- **Linux**: el diario de systemd y los archivos declarados en `logs.files`.
- **Windows**: registros de eventos (System y Application por defecto; otros canales y filtros: consulta [Windows](/es/docs/windows/)).
- **Aplicaciones**: OpenTelemetry (`/v1/logs`), directamente o mediante el relé del agente.
- El agente decodifica una línea JSON: `message` o `msg`, `level` o `severity`, y el resto como atributos.

Consulta la [configuración de registros](/es/docs/configuration/#registros).

{{video:2-journaux}}

## Búsqueda

| Sintaxis | Efecto |
|---|---|
| `timeout connection` | líneas que contienen ambas palabras (AND implícito, sin distinguir mayúsculas) |
| `"exact phrase"` | la frase tal cual |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | igualdad de campo; `service:shop*` para un prefijo |
| `@http.status_code:502` | valor de un atributo |
| `-service:sshd` | exclusión |
| `status:error OR status:critical` | cualquiera de los dos |

Estados: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

La página muestra el histograma por estado y las facetas: estado, servicio, host, origen y, cuando existen, código y método HTTP. Al hacer clic en un valor, se añade a la consulta.

- **En directo**: llegan líneas nuevas cada 2 segundos.
- **Contexto**: las líneas del mismo host y servicio alrededor de una línea.
- **Patrones**: mensajes similares agrupados en plantillas (números, identificadores, direcciones y rutas sustituidos), contados, con su proporción y sus estados. Un clic filtra por el patrón.
- **Vistas**: una búsqueda se puede guardar y volver a encontrar en el menú Vistas.
- **Explicar**: desde los detalles de una línea, la IA de S33D describe lo que está ocurriendo (consulta [Explicar y reparar](/es/docs/explain-and-repair/)).

## Análisis al recibir

HYPHA analiza formatos habituales y los convierte en atributos, sin sobrescribir un atributo existente:

- registros de acceso de uvicorn, nginx y Apache (formato combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Una línea info con un código HTTP de 500 o superior se convierte en error, y de 400 o superior en aviso. Un estado más grave ya establecido nunca se rebaja.

## Filtros de exclusión y muestreo

Los registros de acceso y las sondas de salud suelen representar la mayor parte del volumen. **Ajustes › Registros** muestra el volumen por servicio y por host, y define filtros que se aplican al recibir, antes de escribir:

- **Excluir**: se descartan las líneas que coinciden con la consulta.
- **Muestrear**: se conserva una proporción de las líneas (por ejemplo, el 10 %), elegida de forma estable.
- Decide el primer filtro que coincide; reordénalos arrastrando.
- Antes de guardar, la vista previa da las líneas por hora afectadas, su proporción del total y cinco ejemplos.
- Los errores y las líneas más graves nunca se descartan por muestreo, solo por una exclusión explícita sobre el estado.

Desde la página Registros, **Excluir estas líneas** rellena previamente un filtro con la consulta actual. Las líneas descartadas no cuentan en tu consumo.

## Enmascaramiento de datos sensibles

Se aplica al recibir, antes de escribir, al mensaje y a los atributos de texto. Los datos enmascarados se convierten en `[masqué:<rule>]`.

| Regla | Qué enmascara | Estado en un espacio de trabajo nuevo |
|---|---|---|
| `secrets` | tokens Bearer, `password=…`, claves de AWS, GitHub y Slack, claves de HYPHA, JWT, claves privadas PEM | activada |
| `credit_card` | números de tarjeta (comprobación de Luhn) | ofrecida |
| `iban` | IBAN | ofrecida |
| `email` | direcciones de correo electrónico | ofrecida |
| `phone_fr` | números de teléfono franceses | ofrecida |
| `ipv4_public` | direcciones IPv4 públicas | ofrecida |
| `fr_nir` | números de la seguridad social francesa | ofrecida |

Un administrador activa las reglas y prueba un texto de muestra en **Ajustes › Registros**.

## Métricas basadas en registros

Una consulta de registros puede alimentar una métrica: un recuento de líneas o la distribución de un atributo (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), por grupo. Estas métricas se representan y generan alertas como cualquier otra y se conservan cuando termina la retención de los registros.

## Errores de aplicación

Una línea de error que lleva una traza de pila (Python, Java, Go, Node) o los atributos `error.kind` y `error.stack` alimenta la página **Errores**, junto con los errores de trazas y de navegadores. Consulta [Trazas](/es/docs/traces/#seguimiento-de-errores).

## Retención

La retención depende del plan: consulta los [precios](/es/pricing/). Si autoaloja, la defines tú.
