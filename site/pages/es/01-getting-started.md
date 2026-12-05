---
id: getting-started
path: /es/docs/getting-started/
title: Primeros pasos con HYPHA
nav: Primeros pasos
section: Empezar
order: 2
updated: 2026-11-19
description: Crea una cuenta de HYPHA, instala el primer agente y recibe la primera alerta en diez minutos.
lead: Una cuenta, un agente y tus primeros datos llegan en menos de un minuto. Calcula diez minutos.
---
## 1. Crea una cuenta

1. Abre [hypha.s33d.fr](https://hypha.s33d.fr) y elige **Iniciar sesión**.
2. Inicia sesión con tu cuenta S33D o crea una: con una dirección de correo o con una cuenta de Google, Microsoft, Apple, Facebook o GitHub.
3. En el primer inicio de sesión, HYPHA crea tu **espacio de trabajo** con el plan Découverte, gratis y sin tarjeta de crédito.

Un espacio de trabajo nuevo incluye:

- un canal de notificación por correo a la dirección de tu cuenta;
- seis monitores vinculados a ese canal: host que no informa, disco casi lleno, memoria saturada, unidad systemd fallida, servicio de Windows detenido y certificado próximo a caducar (de momento sus nombres están en francés; cámbialos como quieras).

Te avisa de una caída frecuente sin configurar nada.

> ¿Tus datos deben quedarse en tus instalaciones? Instala el mismo software en tu servidor: consulta [Autoalojamiento](/es/docs/self-hosting/).

## 2. Instala el agente

Abre **Ajustes › Instalar el agente**. La página te da el comando para tu sistema y puede crear la clave de ingesta por ti (botón **Crear una clave e insertarla**).

En Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

En Windows, en PowerShell ejecutado como administrador:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Detalles por sistema: [Linux](/es/docs/agent-linux/), [Windows](/es/docs/agent-windows/), [macOS](/es/docs/agent-macos/), [Docker](/es/docs/agent-docker/), [Kubernetes](/es/docs/kubernetes/).

## 3. Mira tus datos

En menos de un minuto, el host aparece en **Infraestructura**. El resumen muestra sus métricas; la página del host muestra sus procesos, registros, comprobaciones e inventario.

Mientras no haya ningún agente conectado, el resumen muestra tres pasos que te guían.

## 4. Recibe una alerta

Los seis monitores predeterminados ya vigilan el host. Para ir más lejos:

- **Monitores › Nuevo monitor › Desde una plantilla** ofrece más de 90 plantillas: CPU, memoria, disco lleno en 48 h, certificados, bases de datos, nubes, Kubernetes;
- **Ajustes › Canales de notificación** añade Slack, Teams, Telegram, Discord, PagerDuty, un webhook y otros canales;
- el botón **Enviar una prueba** de cada canal comprueba que llega a su destino.

## 5. Invita a tu equipo

**Ajustes › Miembros** invita a una persona por correo electrónico, con un rol: solo lectura, miembro, administrador o propietario. La invitación se activa en su primer inicio de sesión. Consulta [Cuentas y roles](/es/docs/accounts-and-roles/).

## Siguientes pasos

- Conecta el software del host: [Integraciones](/es/docs/integrations/) y [Bases de datos](/es/docs/databases/).
- Monitoriza dispositivos de red: [SNMP](/es/docs/snmp/).
- Lee una cuenta de AWS, Azure, Google Cloud, OVHcloud o Scaleway: [Nubes](/es/docs/cloud/).
- Entiende una caída y repárala: [Explicar y reparar](/es/docs/explain-and-repair/).
