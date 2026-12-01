---
id: explain
path: /es/docs/explain-and-repair/
title: Explicación de caídas y reparación con un clic
nav: Explicar y reparar
section: Alertar y actuar
order: 46
updated: 2026-11-19
description: Cómo HYPHA explica una caída con sus pruebas, en tu idioma, con el modelo de IA de S33D, y después propone una acción con nombre que apruebas con un clic y que ejecuta el agente.
lead: HYPHA te dice qué está pasando, la causa probable y sus pruebas, y la solución. Cuando la solución es una acción conocida, la propone: una persona la aprueba y el agente la ejecuta.
---
{{video:4-alerte-expliquee}}

## Explicar

El botón **Explicar** está en una alerta (vista de problemas, resumen, monitores), en la página de un host, en los detalles de una línea de registro, en una traza y en un error de aplicación.

HYPHA reúne entonces, dentro del espacio de trabajo y para el objeto afectado:

- el host: sistema, núcleos, memoria, etiquetas, último contacto;
- el monitor: consulta, umbrales, estado, valor y sus diez últimos cambios;
- las comprobaciones del host que no están en OK;
- sus registros de los últimos 30 minutos, con los errores primero y los mensajes repetidos agrupados;
- sus eventos de las últimas 24 horas;
- sus métricas de los últimos 30 minutos, resumidas (CPU, memoria, carga, discos, swap, red);
- sus procesos más exigentes;
- en una traza, los spans de error y la ruta crítica.

El modelo responde en cuatro partes: **Qué está pasando**, **Causa probable** (con sus pruebas: una línea de registro, un valor medido), **Solución** (comandos para el sistema del host) y **Cómo evitarlo**. No debe inventar nada; si las pruebas no bastan, lo dice e indica qué comprobar. El panel muestra además el modelo usado, la duración y el contexto leído.

### Dónde se ejecuta el modelo

- **Servicio alojado**: en los servidores GPU de S33D, en Francia. Los datos enviados al modelo no van a ningún tercero.
- **Autoalojamiento**: en tu propio servidor de modelos de tipo Ollama (`HYPHA_LLM_URL`). Sin servidor de modelos, el botón no aparece.

Límite: 60 explicaciones por hora y por espacio de trabajo; el número mensual depende del plan (consulta los [precios](/es/pricing/)).

## Reparar con un clic

HYPHA vuelve a leer la parte **Solución**. Si encuentra una acción que conoce (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), la propone como un botón, por ejemplo «Reiniciar shop-worker.service en web-01», con dos condiciones: que el agente del host acepte esa acción y que la unidad o el servicio exista en el host.

1. Un clic abre una confirmación: acción, host, motivo.
2. Si eres administrador, la acción se crea y se aprueba en el mismo paso. Si no, espera la aprobación de un administrador en **Ajustes › Acciones**.
3. El agente la recibe por su canal de control, comprueba que está permitida, la ejecuta y devuelve el código de salida y la salida.
4. El seguimiento es en directo: pendiente, enviada, en ejecución, correcta o fallida. El agente envía de inmediato el estado de la unidad.

Una acción sin aprobar caduca al cabo de una hora; una acción aprobada que el agente no ha recogido caduca a los 10 minutos. Todo va al [registro de auditoría](/es/docs/accounts-and-roles/#registro-de-auditor-a).

## Qué acepta el agente

Las acciones están **desactivadas por defecto**. En cada host, decides tú:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Ningún comando libre: solo acciones con nombre (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Una acción fuera de la lista, un servicio prohibido o una acción caducada son rechazados por el agente, con el motivo.
- El propio servicio del agente nunca se toca.
- Un script se designa por su nombre; su ruta procede de la configuración del agente, nunca del servidor. Se ejecuta sin argumentos y su salida se limita a 64 KiB.
- En un contenedor, las acciones sobre los servicios del host no están disponibles.

Una acción también se puede proponer a mano, mediante el formulario de propuesta (acción, unidad o script, motivo) o la [API](/es/docs/api/). El historial y las acciones pendientes están en **Ajustes › Acciones**.
