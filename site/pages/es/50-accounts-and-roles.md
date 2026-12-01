---
id: accounts
path: /es/docs/accounts-and-roles/
title: Cuentas, roles, claves y registro de auditoría
nav: Cuentas y roles
section: Administrar
order: 50
updated: 2026-11-19
description: Gestiona los miembros de un espacio de trabajo de HYPHA, sus roles, las claves de ingesta y de aplicación, y el registro de auditoría.
lead: Cuatro roles, dos tipos de claves y un registro de cada cambio.
---
## Espacios de trabajo e inicio de sesión

- En hypha.s33d.fr, inicias sesión con una cuenta S33D (inicio de sesión único). Una cuenta puede pertenecer a varios espacios de trabajo; el selector de la parte superior de la pantalla permite cambiar entre ellos.
- Si autoaloja, las cuentas son locales (usuario y contraseña) y se puede añadir un inicio de sesión con OpenID Connect.
- Una sesión dura 7 días.

## Roles

| Rol | Puede |
|---|---|
| Solo lectura (`viewer`) | verlo todo, pedir una explicación |
| Miembro (`member`) | además: monitores, paneles, inactividades programadas, incidentes, vistas, pruebas sintéticas, SLO, informes, proponer una acción |
| Administrador (`admin`) | además: canales, claves, miembros, enmascaramiento de registros, flota, aprobación de acciones, páginas de estado, uso compartido público de paneles |
| Propietario (`owner`) | todo; solo un propietario puede nombrar a otro propietario |

## Invitar

**Ajustes › Miembros**: una dirección de correo y un rol. La invitación se activa cuando la persona inicia sesión con esa dirección. Un administrador puede cambiar un rol o eliminar a un miembro en cualquier momento.

## Claves

**Ajustes › Claves de API**:

| Clave | Sirve para | Cabecera |
|---|---|---|
| Ingesta | enviar datos: agentes, OpenTelemetry | `X-Hypha-Api-Key` (o `Authorization: Bearer` para OTLP) |
| Aplicación | llamar a la API de la interfaz desde un script | `X-Hypha-App-Key` |

- Una clave empieza por `hph_`, seguido de 40 caracteres. Solo se muestra una vez, al crearla: HYPHA solo conserva su huella.
- Una clave de aplicación actúa con el rol de la persona que la creó.
- Una clave de ingesta no da acceso a la API de la interfaz.
- Una clave se revoca con un clic; los agentes que la usan son rechazados al instante. Para sustituirla, crea la nueva, instálala (`HYPHA_FORCE_CONF=1` al reinstalar) y revoca después la antigua.

## Registro de auditoría

**Ajustes › Auditoría** (administrador): se registra toda escritura hecha a través de la interfaz o de la API: creación, cambio, eliminación, confirmación, inactividad programada, aprobación o rechazo de una acción, envío de prueba, rotación de claves, inicio de sesión, cierre de sesión. Para cada una: fecha, autor, objeto, resumen, estado anterior y posterior, dirección IP. Filtros por periodo, autor, tipo de objeto, acción y texto.

Las entradas se conservan 13 meses.

## Consumo

**Ajustes › Consumo** muestra, día a día, las líneas de registro y su volumen, los puntos de métricas, los spans, los eventos de RUM y las comprobaciones recibidas, así como el número de hosts, dispositivos y series, y los servicios más habladores. Consulta también [Planes y facturación](/es/docs/plans-and-billing/).

## Perfil

**Ajustes › Perfil**: tu cuenta, tu espacio de trabajo, su alojamiento y tus preferencias de idioma (francés o inglés) y de tema (oscuro o claro), guardadas en el navegador.
