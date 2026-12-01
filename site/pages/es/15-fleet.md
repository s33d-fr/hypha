---
id: fleet
path: /es/docs/fleet/
title: Flota de agentes y actualizaciones firmadas
nav: Flota y actualizaciones
section: Instalar el agente
order: 15
updated: 2026-11-19
description: Sigue la versión y el estado de cada agente y actualiza toda una flota desde la interfaz, con binarios firmados y verificados.
lead: Elige una versión de destino en la interfaz y cada agente se actualiza solo tras comprobar la firma del binario.
---
## La página Agentes

**Ajustes › Agentes** lista todos los agentes: host, versión (resaltada si está desactualizada), sistema, último contacto, estado de cada recolector e integración, capacidades (acciones, pruebas sintéticas privadas, actualización automática, dispositivos SNMP) y último error.

## El canal de control

El agente consulta al servidor cada 30 segundos (`control.interval`). Lee su versión de destino, las acciones aprobadas y las pruebas sintéticas que se le han asignado. El servidor nunca se conecta al agente: no se abre ningún puerto en tus máquinas.

## Actualizar una flota

1. Define `auto_update: true` en la configuración de los agentes afectados.
2. En **Ajustes › Agentes**, selecciona un agente, varios o toda la flota de un sistema y elige después la versión de destino.
3. Sigue el estado en directo: descarga, verificación, instalación y, en el siguiente contacto, la versión nueva.

En cada actualización, el agente:

1. descarga `SHA256SUMS` y su firma `SHA256SUMS.sig` desde `<url>/install/`;
2. comprueba la firma **ed25519** con la clave pública integrada en el agente;
3. descarga el binario para su plataforma y comprueba su suma SHA-256;
4. ejecuta el binario nuevo para comprobar su versión y la configuración actual;
5. lo instala y reinicia: en Linux mediante systemd, en Windows mediante un proceso independiente.

Una firma ausente o incorrecta lo detiene todo: el agente conserva su binario y notifica el fallo. Un fallo se reintenta una hora después, tres veces como máximo. El agente nunca vuelve a una versión anterior salvo que lo elijas de forma explícita.

En Linux, `/usr` sigue siendo de solo lectura para el agente: prepara el binario verificado en `/var/lib/hypha` y, en el siguiente arranque de la unidad, se comprueba de nuevo la firma y se instala.

En un contenedor, el agente nunca se actualiza solo: cambia la versión de la imagen.

## Autoalojamiento

El kit de autoalojamiento sirve los binarios firmados y su firma en `/install/` de tu servidor: tus agentes se actualizan desde tus instalaciones, sin acceder a S33D.
