---
id: alerts
path: /es/docs/alerts-and-channels/
title: Alertas, vista de problemas y canales de notificación
nav: Alertas y canales
section: Alertar y actuar
order: 41
updated: 2026-12-19
description: "La vista de problemas de HYPHA, la confirmación, las prioridades, los escalados, los canales de notificación (correo, notificaciones push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) y las herramientas de tickets: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | herramientas de tickets, conectadas en Ajustes › Gestión de tickets (consulta más abajo) |

Cada envío dispone de 10 segundos para completarse y de dos reintentos. Los secretos de un canal (tokens, claves, cabeceras) no se vuelven a mostrar nunca.

Las notificaciones por SMS, previstas para los planes Pro y Entreprise (0,10 € sin IVA cada una), todavía no están disponibles.

### Herramientas de tickets

Ajustes › **Gestión de tickets** conecta GLPI, ServiceNow, Jira (Cloud o Data Center, Jira Service Management incluido), iTop, Znuny (u OTRS Community) y Redmine. HYPHA abre allí tres tipos de tickets:

- **Problemas**: la herramienta se añade como canal a los monitores que deben abrir tickets. Un ticket por monitor y por grupo mientras no esté resuelto. Por defecto solo lo abre una alerta; el ajuste «Advertencia y alerta» añade las advertencias y la ausencia de datos.
- **Incidentes declarados**: la casilla **Incidentes** de una herramienta abre allí un ticket por cada incidente declarado (consulta [Incidentes](/es/docs/incidents/)), sea cual sea su gravedad. Cada cambio de estado escribe una nota; el incidente resuelto resuelve el ticket. Los tickets de un incidente se muestran en su página.
- **Mantenimientos**: con la casilla de los mantenimientos, cada mantenimiento programado se convierte en un **cambio** (consulta [Inactividad programada](/es/docs/downtimes/)), con su ventana. Una modificación escribe una nota; el final de la ventana o la eliminación del mantenimiento lo cierra (ServiceNow e iTop: solo una nota, el cierre de un cambio queda en manos de su proceso de cambios). Un mantenimiento ya terminado al crearse no abre nada; un mantenimiento recurrente abre un solo cambio.

El título lleva una referencia estable (`[HYPHA-1a2b3c4d5e]`), escrita también en el campo de correlación de ServiceNow y como etiqueta de Jira. Las notificaciones siguientes (recordatorio, escalado, inestabilidad, aviso repetido) escriben una nota en el ticket abierto. En la recuperación, HYPHA resuelve el ticket y después lo vuelve a leer: una resolución que la herramienta no ha aplicado se muestra como error.

**Seguimiento del estado**: cada dos minutos, HYPHA vuelve a leer cada ticket abierto. El número, el estado y la persona asignada se muestran en el problema, en el incidente y en Ajustes › Gestión de tickets. Un ticket cerrado a mano en la herramienta nunca cierra la alerta; una recuperación que no se pudo transmitir se recupera en esa relectura.

Nada se pierde cuando la herramienta no responde: la solicitud espera en la cola de HYPHA y se reintenta a los 1, 2, 5, 15, 30 y luego 60 minutos (o en el plazo que pida la herramienta) durante 24 horas. Antes de cada creación, HYPHA busca la referencia en la herramienta: un envío cortado después de la creación retoma el ticket existente en lugar de abrir un segundo. **Enviar una prueba** abre un ticket, escribe una nota en él y lo resuelve de inmediato.

| Herramienta | Acceso | Qué hace HYPHA |
|---|---|---|
| GLPI | dirección de la API REST (`apirest.php`), token de aplicación, token de API de un usuario (Preferences › Remote access keys), preferiblemente una cuenta de servicio con el perfil Technician | ticket (incidente o solicitud), seguimientos, solución (estado «Resuelto»); mantenimiento como cambio, resuelto al final. Urgencia según la prioridad del monitor. Opcionales: entidad, categoría ITIL, origen de la solicitud |
| ServiceNow | dirección de la instancia, cuenta y contraseña o cliente OAuth; rol itil | incidente, notas de trabajo, estado y código de resolución configurables (código vacío: un código activo de la instancia); mantenimiento como solicitud de cambio (`change_request`, tipo configurable), nota al final |
| Jira | dirección del sitio, token de API (Cloud) o token de acceso personal (Data Center), clave del proyecto | ticket del tipo elegido (tipos opcionales para incidentes y mantenimientos), comentarios, transición a un estado terminado |
| iTop | dirección, cuenta con el perfil «REST Services User», organización, equipo y agente | solicitud de usuario (o incidente, clase configurable), registro privado; en la recuperación, asignación al equipo y al agente (iTop no resuelve una solicitud nueva) y después resolución; mantenimiento como cambio normal, nota al final, cierre en manos del proceso de cambios |
| Znuny | dirección terminada en `/otrs`, agente y contraseña, usuario cliente existente, servicio web importado de la plantilla GenericTicketConnectorREST | ticket en la cola elegida con un artículo interno, artículos internos después, estado de cierre configurable («closed successful»); mantenimiento como ticket del tipo elegido. Las relecturas pasan por una sesión de Znuny: la contraseña nunca aparece en una dirección |
| Redmine | dirección, clave de API (servicio web REST activado), proyecto | petición del tracker elegido, notas, estado cerrado; mantenimiento como petición con las fechas de la ventana |

GLPI, iTop, Znuny y Redmine admiten una dirección http para una herramienta de tu red; ServiceNow y Jira exigen https. A una herramienta de una red privada solo se llega cuando el espacio de trabajo permite destinos privados (autoalojamiento).

Probado en diciembre de 2026 con Jira Cloud, una instancia de desarrollador de ServiceNow (cuenta solo con el rol itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 y Redmine 6.1.7: en cada una, prueba del canal, incidente declarado abierto y después resuelto, mantenimiento abierto como cambio y después cerrado, asignación hecha en la herramienta y después releída. Jira: una alerta real abrió un ticket en 30 segundos, y un ticket cerrado a mano se releyó sin cerrar la alerta. ServiceNow: «Solution provided» ya no existe en esa instancia; si se deja vacío, el código de resolución se toma de los códigos que acepta la instancia.

## Escalados

En las opciones de un monitor: si un grupo sigue sin estar en OK y sin confirmar tras un plazo (por ejemplo, 15 minutos), HYPHA notifica a otros canales, con su propio mensaje. Se pueden encadenar varios pasos.

## Informes programados

**Ajustes › Informes** envía por correo, con la periodicidad elegida:

- un **resumen**: disponibilidad de los hosts, alertas por prioridad, monitores más ruidosos, duración de los problemas, SLO, incidentes, hosts que han aparecido o desaparecido, actualizaciones de seguridad pendientes, certificados que renovar en 30 días;
- el **estado de los SLO**;
- un **panel** representado como valores y pequeños gráficos.

Cada informe tiene una vista previa y un botón de envío inmediato.
