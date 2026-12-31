---
id: mobile
path: /es/docs/mobile-app/
title: "HYPHA en tu móvil: aplicación instalable y notificaciones push"
nav: Aplicación móvil
section: Alertar y actuar
order: 47
updated: 2026-12-30
description: Instala HYPHA como aplicación en Android, en iPhone (iOS 16.4 o posterior) o en un ordenador, activa las notificaciones push, recibe una alerta, lee la causa y reconoce el problema desde la notificación.
lead: Una aplicación de guardia, desde las tiendas o desde el navegador. HYPHA se instala desde el navegador, suena en tu móvil, abre el problema con la explicación de su causa y se reconoce con un toque.
---
## Desde el App Store o Google Play

La aplicación HYPHA está en el [App Store](https://apps.apple.com/app/id6844237104) (iPhone) y en [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Muestra los problemas, su causa y los hosts, reconoce una alerta y recibe notificaciones cifradas solo para tu teléfono. A partir de la versión 1.1, la pestaña **Explorar** abre las demás páginas de tu HYPHA: métricas, registros, monitores, incidentes, paneles de control y ajustes.

Al abrirla por primera vez, deja hypha.s33d.fr o toca **Otro servidor** para escribir la dirección de tu propio servidor y luego inicia sesión. El resto de esta página trata de la instalación desde el navegador.

## Instalar HYPHA

La interfaz de HYPHA se instala como una aplicación: un icono en la pantalla de inicio, su propia ventana, que se abre directamente en **Problemas**, y accesos directos a Problemas e Incidentes (pulsación larga en el icono, en Android y en ordenadores).

### Android

1. Abre https://hypha.s33d.fr en Chrome (o Edge, Samsung Internet) e inicia sesión.
2. Menú **⋮** › **Instalar aplicación** (según la versión: **Añadir a la pantalla de inicio**). El botón **Instalar HYPHA** de **Ajustes › Perfil** hace lo mismo cuando el navegador lo ofrece.
3. Abre HYPHA desde su icono.

### iPhone y iPad (iOS 16.4 o posterior)

En iPhone y iPad, las notificaciones solo funcionan en la aplicación añadida a la pantalla de inicio, no en una pestaña de Safari.

1. Abre https://hypha.s33d.fr en **Safari**.
2. Botón **Compartir** › **Añadir a pantalla de inicio** › **Añadir**.
3. Abre HYPHA desde el nuevo icono, inicia sesión y activa después las notificaciones (más abajo).

### Ordenador

En Chrome o Edge, el icono de instalación aparece al final de la barra de direcciones (o menú › **Instalar HYPHA**). Firefox y Safari en escritorio también reciben notificaciones push en una pestaña, sin instalar.

## Activar las notificaciones en un dispositivo

En **Ajustes › Perfil**, bloque **Notificaciones push en este dispositivo**:

1. **Activar las notificaciones en este dispositivo**: el navegador pide permiso; acéptalo.
2. **Enviar una prueba**: en unos segundos llega una «HYPHA · notificación de prueba».

**Mis dispositivos** lista los dispositivos suscritos a tu cuenta (último envío correcto, último error); **Eliminar** da de baja uno. Diez dispositivos como máximo por persona. Un dispositivo pertenece a una persona, no a un espacio de trabajo: recibe los canales de todos los espacios de trabajo que nombren a esa persona. **Cerrar sesión** en HYPHA da de baja el dispositivo, para que un dispositivo compartido deje de recibir tus alertas.

Si las notificaciones se rechazaron una vez, el navegador no vuelve a preguntar: permítelas en los ajustes del sitio (candado de la barra de direcciones, o Ajustes › Notificaciones del móvil) y vuelve después a tu perfil.

## El canal «Notificaciones push»

Un administrador crea el canal en **Ajustes › Canales de notificación** › **Nuevo canal**, tipo **Notificaciones push**:

- **Todos los miembros del espacio de trabajo** o **Miembros seleccionados**;
- cada destinatario recibe en los dispositivos que ha activado; un miembro eliminado del espacio de trabajo deja de recibir;
- asocia el canal a monitores (o escalados) como cualquier otro canal; **Enviar una prueba** te indica a cuántos dispositivos ha llegado la prueba.

## La notificación

- **Título**: estado, prioridad y monitor, por ejemplo «Alerta · P1 · Disco casi lleno»; un recordatorio, un escalado o un monitor oscilante lo indican en primer lugar.
- **Texto**: el host y el mensaje del monitor (400 caracteres como máximo).
- **Tocar la notificación** abre HYPHA en **Problemas**, en el espacio de trabajo del problema, con la **explicación de la causa** de la IA de S33D (cuando está activada para el espacio de trabajo).
- **Reconocer** (Android y ordenadores) reconoce el problema sin abrir la aplicación, con la sesión de tu navegador: no se incluye ningún token en la notificación. Necesitas como mínimo el rol de **miembro** en el espacio de trabajo. Si tu sesión ha caducado, la notificación lo indica: abre HYPHA, vuelve a iniciar sesión y reconoce el problema después. iPhone y iPad no muestran botones en estas notificaciones: tócala y reconoce el problema en **Problemas**.
- La vuelta a OK sustituye la notificación de alerta; un recordatorio hace sonar de nuevo el dispositivo.

## Privacidad y límites

- El mensaje se cifra para el dispositivo (RFC 8291) antes de salir: el servicio push del navegador (Google para Chrome y Android, Apple, Mozilla, Microsoft) lo transporta sin poder leerlo.
- El servicio push conserva un mensaje durante 24 horas mientras el dispositivo está sin conexión. Si una alerta y su recuperación ocurren durante ese tiempo, solo se entrega el último estado.
- En Android, para que la guardia sea fiable, el ahorro de batería no debe frenar el navegador (Ajustes › Aplicaciones › Chrome › Batería › Sin restricciones).
- Sin red, la aplicación muestra una página «HYPHA está sin conexión»; no guarda ningún dato en el dispositivo, solo los archivos de la interfaz, que se renuevan en cada actualización de HYPHA.

## Autoalojado

Las notificaciones push necesitan una clave VAPID específica de tu servidor:

```bash
docker compose exec api python -m hypha vapid-key
```

Añade la línea que se muestra (`HYPHA_VAPID_PRIVATE_KEY=…`) al archivo `.env` y después `docker compose up -d`. Cambiar esta clave obliga a todos los usuarios a volver a activar las notificaciones en sus dispositivos. `HYPHA_VAPID_SUBJECT` (opcional) da a los servicios push el contacto del operador (`mailto:` o `https:`); por defecto, la dirección pública de HYPHA.

La interfaz debe servirse por HTTPS con un certificado en el que confíen los dispositivos (un certificado autofirmado impide el service worker), y el servidor debe llegar por HTTPS a los servicios push de los navegadores (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
