---
id: incidents
path: /es/docs/incidents/
title: Incidentes y postmortems
nav: Incidentes
section: Alertar y actuar
order: 43
updated: 2026-11-19
description: Declara y sigue un incidente en HYPHA, conserva su cronología, informa al público y haz que la IA de S33D redacte el postmortem.
lead: Declarar, seguir, resolver, aprender. La cronología se rellena sola y la IA escribe el primer borrador del postmortem.
---
## Declarar un incidente

- Desde la vista de problemas: **Abrir un incidente** sobre una alerta. El título, la gravedad (tomada de la prioridad) y el enlace al monitor se rellenan, y la cronología comienza con el historial del grupo.
- Desde la página **Incidentes**: título, gravedad de 1 a 5, responsable, impacto en los clientes.

Cada incidente recibe un número dentro del espacio de trabajo.

## Seguimiento

- El **estado** y la **gravedad** se pueden cambiar; cada cambio pasa a la cronología.
- **Cronología**: notas del equipo, actualizaciones públicas y, mientras el incidente está abierto, cada cambio de estado de los monitores vinculados.
- **Enlaces** a monitores, hosts, servicios.
- **Gráficos** de los monitores vinculados durante la duración del incidente.
- **Notificaciones**: la creación y los cambios de estado van a los canales de incidentes del espacio de trabajo.

## Informar al público

Vincula el incidente a una o varias [páginas de estado](/es/docs/status-pages/): su título, su estado y sus actualizaciones públicas aparecen allí, sin ningún dato interno.

## El postmortem

Pestaña **Postmortem**, botón **Redactar con IA**. HYPHA reúne la cronología, las alertas vinculadas y los registros de error de los hosts afectados durante el incidente, y después el modelo de S33D escribe en Markdown:

- resumen, impacto, cronología;
- causa raíz;
- lo que funcionó y lo que no;
- acciones, en forma de tabla: acción, responsable, fecha límite.

El texto sigue siendo editable. La redacción se registra en la cronología. El número de borradores con IA depende del plan: consulta los [precios](/es/pricing/).
