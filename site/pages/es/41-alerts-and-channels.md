---
id: alerts
path: /es/docs/alerts-and-channels/
title: Alertas, vista de problemas y canales de notificación
nav: Alertas y canales
section: Alertar y actuar
order: 41
updated: 2026-11-21
description: "La vista de problemas de HYPHA, la confirmación, las prioridades, los escalados y los trece canales de notificación: correo, notificaciones push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Una única lista de lo que falla, ordenada por prioridad, y notificaciones que llegan al lugar donde trabaja el equipo.
---
## La vista de problemas

En la parte superior de la barra lateral, **Problemas** lista todos los grupos de monitores del espacio de trabajo que no están en OK, ordenados por prioridad y después por antigüedad. En la barra lateral permanece visible el recuento de problemas sin confirmar.

Para cada línea: prioridad, estado, monitor, grupo, host, valor, duración en curso, confirmación, última notificación. Acciones:

- **Confirmar**, con un comentario: se detienen las renotificaciones y los escalados; la vuelta a OK borra la confirmación. La selección múltiple confirma en bloque.
- **Explicar**: la IA de S33D describe la causa probable (consulta [Explicar y reparar](/es/docs/explain-and-repair/)).
- **Poner en inactividad programada** (consulta [Periodos de inactividad](/es/docs/downtimes/)).
- **Abrir un incidente**, rellenado previamente con el monitor, el grupo y su historial (consulta [Incidentes](/es/docs/incidents/)).

Filtros: prioridad, estado, confirmado o no, retenido por una inactividad programada o una dependencia, texto libre.

## Prioridades

| Prioridad | Color | Uso sugerido |
|---|---|---|
| P1 | rojo | servicio caído para los clientes |
| P2 | naranja | caída que empeora o que afecta a una funcionalidad |
| P3 | amarillo | degradación que atender durante el día |
| P4 | azul | por planificar |
| P5 | gris | información |

## Canales de notificación

**Ajustes › Canales de notificación** (rol de administrador). Cada canal tiene un botón **Enviar una prueba**.

| Canal | Ajustes |
|---|---|
| Correo | una o varias direcciones; mensaje HTML simple con el estado, el valor, el umbral, el enlace al monitor y a la explicación, y las últimas líneas de registro del host |
| Notificaciones push | todos los miembros del espacio de trabajo o miembros seleccionados; notificación en los móviles y ordenadores que hayan activado, con el enlace al problema y a su explicación, y un botón **Confirmar** (consulta [Aplicación móvil](/es/docs/mobile-app/)) |
| Webhook | dirección y cabeceras; cuerpo JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | dirección del webhook entrante |
| Telegram | token del bot e identificador del chat |
| ntfy | servidor, topic, token opcional |
| PagerDuty | clave de enrutamiento (Events API v2): trigger y después resolve |
| Opsgenie | clave de API y región (UE o EE. UU.): crear y después cerrar |
| GLPI | dirección de la API REST, token de aplicación y token de API de un usuario: ticket abierto en la alerta, resuelto en la recuperación (consulta más abajo) |

Cada envío dispone de 10 segundos para completarse y de dos reintentos. Los secretos de un canal (tokens, claves, cabeceras) no se vuelven a mostrar nunca.

Las notificaciones por SMS, previstas para los planes Pro y Entreprise (0,10 € sin IVA cada una), todavía no están disponibles.

### Canal GLPI

Una alerta abre un ticket en [GLPI](https://glpi-project.org) mediante su API REST (`apirest.php`); la recuperación lo resuelve.

- **Alerta** (ALERT, WARN, sin datos): se abre un ticket, con el título formado por el monitor y el grupo seguidos de una referencia estable (`[HYPHA-1a2b3c4d5e]`); su urgencia sigue la prioridad del monitor (de P1 muy alta a P5 muy baja). Mientras ese ticket no esté resuelto, los recordatorios, los escalados y los empeoramientos añaden un **seguimiento** en él en lugar de abrir otro ticket.
- **Recuperación**: un seguimiento «recuperado» y después una **solución**: el ticket pasa a «Resuelto» (el cierre queda en manos de GLPI y de su regla de aprobación).
- **Enviar una prueba**: un ticket abierto y resuelto de inmediato.

Ajustes: la dirección (`https://your-glpi/apirest.php`, o la dirección de GLPI, completada automáticamente), el **token de aplicación** (Setup › General › API: activa la API REST y después un cliente de API con su token) y un **token de API de usuario** (Preferences › Remote access keys), preferiblemente una cuenta de servicio con el perfil Technician (autorizada a crear tickets y a añadir seguimientos y soluciones). Opcionales: tipo (incidente o solicitud), entidad, categoría ITIL, origen de la solicitud (ID numéricos de GLPI). A la API se accede solo con tokens: sin inicio de sesión ni contraseña. Se abre una sesión y se cierra en cada envío. A un GLPI de una red privada solo se llega cuando el espacio de trabajo permite destinos privados (autoalojamiento).

Probado con GLPI 12.0.2 (imagen oficial, MariaDB 11.4): ticket abierto con urgencia «muy alta» para un monitor P1, seguimiento añadido por el recordatorio, seguimiento y solución en la recuperación (estado «Resuelto»), prueba del canal, token rechazado (el error `ERROR_GLPI_LOGIN_USER_TOKEN` se muestra tal cual).

## Escalados

En las opciones de un monitor: si un grupo sigue sin estar en OK y sin confirmar tras un plazo (por ejemplo, 15 minutos), HYPHA notifica a otros canales, con su propio mensaje. Se pueden encadenar varios pasos.

## Informes programados

**Ajustes › Informes** envía por correo, con la periodicidad elegida:

- un **resumen**: disponibilidad de los hosts, alertas por prioridad, monitores más ruidosos, duración de los problemas, SLO, incidentes, hosts que han aparecido o desaparecido, actualizaciones de seguridad pendientes, certificados que renovar en 30 días;
- el **estado de los SLO**;
- un **panel** representado como valores y pequeños gráficos.

Cada informe tiene una vista previa y un botón de envío inmediato.
