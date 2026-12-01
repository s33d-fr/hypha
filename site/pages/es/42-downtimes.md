---
id: downtimes
path: /es/docs/downtimes/
title: Periodos de inactividad programada
nav: Inactividad programada
section: Alertar y actuar
order: 42
updated: 2026-11-19
description: Pon monitores, hosts o etiquetas en inactividad programada en HYPHA, una vez o con un calendario, sin perder el historial.
lead: Durante una inactividad programada, HYPHA sigue evaluando y registrando, pero no notifica a nadie.
---
## Qué hace una inactividad programada

- Los monitores cubiertos se evalúan y sus estados se registran; no sale ninguna notificación.
- Los grupos afectados llevan la marca de «inactividad programada» en la vista de problemas.
- Al terminar, un grupo que siga sin estar en OK notifica con normalidad, una sola vez.
- Un evento marca el inicio y el final.
- En una página de estado, un componente en inactividad programada lo indica.

## Ámbito

- **Monitores**: una lista o todos.
- **Etiquetas**: el grupo o el host deben llevar todas las etiquetas indicadas (`env:preprod`, `role:db`).
- **Grupos**: grupos concretos (`host:web-02`).

## Duración y repetición

- Una vez: ahora durante una duración (1 h, 4 h, 1 día o personalizada), o entre dos fechas.
- Cada día, cada semana (días elegidos) o cada mes (día del mes), a una hora determinada, durante una duración, en la zona horaria elegida, hasta una fecha de fin opcional.

## Dónde definirla

- Página **Inactividad programada**: lista (primero las activas), creación con una vista previa de los monitores afectados.
- Una página de host: **Poner en inactividad programada** (1 h, 4 h, 1 día, personalizada).
- Una página de monitor y una línea de la vista de problemas.
- Mediante la API: `POST /api/v1/downtimes` con `{"duration_s": 3600, …}` comienza de inmediato (consulta [API](/es/docs/api/)).
