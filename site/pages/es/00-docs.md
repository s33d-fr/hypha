---
id: docs
path: /es/docs/
title: Documentación de HYPHA
nav: Resumen
section: Empezar
order: 1
updated: 2026-11-20
description: Documentación de HYPHA, la plataforma de monitorización de S33D: instala el agente, conecta integraciones, sigue métricas, registros y trazas, alerta y repara.
lead: HYPHA monitoriza servidores, aplicaciones, redes y nubes. Te explica la causa de una caída en tu idioma y te propone la reparación, que apruebas con un clic.
---
## Por dónde empezar

<div class="cards">
<a class="card" href="/es/docs/getting-started/"><b>Primeros pasos</b><span>Crea una cuenta, instala el primer agente y recibe la primera alerta.</span></a>
<a class="card" href="/es/docs/videos/"><b>Vídeos</b><span>Siete demos cortas grabadas en la interfaz real.</span></a>
<a class="card" href="/es/docs/agent-linux/"><b>Instalar el agente</b><span>Linux, Windows, Docker y Kubernetes.</span></a>
<a class="card" href="/es/docs/integrations/"><b>Integraciones</b><span>Bases de datos, correo, servidores web, SNMP, nubes e hipervisores.</span></a>
<a class="card" href="/es/docs/monitors/"><b>Monitores</b><span>Umbrales, anomalías, previsiones y más de 90 plantillas listas para usar.</span></a>
<a class="card" href="/es/docs/explain-and-repair/"><b>Explicar y reparar</b><span>La causa de una caída, sus pruebas y la acción aprobada con un clic.</span></a>
<a class="card" href="/es/docs/api/"><b>API</b><span>Claves, ingesta de datos, OpenTelemetry, automatización.</span></a>
<a class="card" href="/es/docs/self-hosting/"><b>Autoalojamiento</b><span>El mismo software en tu servidor; tus datos se quedan contigo.</span></a>
</div>

## Qué hace HYPHA

- **Infraestructura**: hosts Linux y Windows, procesos, red, contenedores, inventario de hardware y software, certificados.
- **Registros**: recopilación, búsqueda de texto completo, facetas, patrones, filtros de exclusión, enmascaramiento de datos sensibles.
- **Trazas**: OpenTelemetry, mapa de servicios, seguimiento de errores, monitorización de usuarios reales (RUM).
- **Red y nubes**: dispositivos SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alertas**: monitores, vista de problemas, doce tipos de canal (incluidas notificaciones push en tu móvil), periodos de inactividad programada, escalados, incidentes, SLO, páginas de estado.
- **Explicar y reparar**: la IA de S33D describe la causa probable con sus pruebas; una acción con nombre se aprueba con un clic y el agente la ejecuta.

## Dos formas de usarlo

| | Servicio alojado | Autoalojado |
|---|---|---|
| Dónde viven los datos | en la infraestructura propia de S33D, en Francia | en tu servidor |
| Planes | Découverte (gratis), Pro, Entreprise | Libre (gratis) |
| Para empezar | una cuenta S33D y después el agente | `docker compose up -d` y después el agente |

Los planes y los precios están en la página de [Precios](/es/pricing/). El servidor se publica bajo la licencia AGPL v3 y el agente bajo la licencia Apache 2.0.

## Vocabulario de HYPHA

- **Espacio de trabajo**: tu organización en HYPHA. Los miembros, las claves, los monitores y los datos pertenecen a un espacio de trabajo.
- **Agente**: el programa `hypha-agent`, instalado en cada máquina. Envía métricas, registros y comprobaciones, y consulta los dispositivos y las API que le indiques.
- **Host**: una máquina monitorizada. Un dispositivo SNMP o un recurso en la nube también aparece como host.
- **Monitor**: una regla que evalúa datos y cambia de estado (OK, aviso, alerta, sin datos).
- **Grupo**: una línea de un monitor, por ejemplo `host:web-02` en un monitor agrupado por host.
