---
id: status-pages
path: /es/docs/status-pages/
title: Páginas de estado públicas
nav: Páginas de estado
section: Alertar y actuar
order: 45
updated: 2026-11-19
description: Publica una página de estado con HYPHA: componentes tomados de monitores, pruebas sintéticas y SLO, disponibilidad a 90 días, incidentes e inactividades programadas.
lead: Una página pública que se mantiene sola al día, sin mostrar nunca el nombre de una máquina ni un valor interno.
---
{{video:6-tableaux-et-statut}}

## Crear una página

**Ajustes › Páginas de estado** (rol de administrador):

1. un título, una descripción y una dirección corta (`slug`);
2. componentes, elegidos entre monitores, pruebas sintéticas, SLO y hosts, organizados en grupos;
3. publicación.

La página está en `https://hypha.s33d.fr/status/?p=<slug>`. Sigue el tema claro u oscuro del visitante.

## Qué muestra

- Un banner global: operativo, degradado, interrupción parcial, interrupción grave, mantenimiento.
- Cada componente y su barra de los últimos 90 días; al pasar el cursor por un día se ve su disponibilidad.
- Incidentes en curso y después el historial de 90 días, con sus actualizaciones públicas.
- Inactividades programadas activas y las de los próximos 7 días.

## Cómo se calcula el estado

| Origen | Regla |
|---|---|
| Monitor | OK: operativo · aviso: degradado · alerta: interrupción parcial, o interrupción grave con prioridad P1 |
| Inactividad programada activa | mantenimiento |
| Prueba sintética | su último resultado |
| SLO | objetivo incumplido: interrupción parcial |

La disponibilidad diaria se calcula como la de un SLO de monitor. La página se almacena en caché durante 30 segundos. No expone ningún nombre de host, valor ni consulta: solo los nombres de componentes que hayas elegido.

El número de páginas depende del plan: consulta los [precios](/es/pricing/).
