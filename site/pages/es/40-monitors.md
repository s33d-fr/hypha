---
id: monitors
path: /es/docs/monitors/
title: Monitores y plantillas
nav: Monitores
section: Alertar y actuar
order: 40
updated: 2026-12-04
description: Tipos de monitores de HYPHA (métrica, host, comprobación, registros, APM, sintético, anomalía, previsión, valor atípico, compuesto, cambio, evento, proceso, errores, SLO), sus umbrales, opciones y el catálogo de plantillas.
lead: Un monitor evalúa datos cada minuto y cambia de estado. Parte de una plantilla del catálogo, hay más de 90, o escribe la tuya con una vista previa en directo.
---
{{video:5-moniteurs}}

## Estados

| Estado | Significado |
|---|---|
| OK | por debajo de los umbrales |
| Aviso | umbral `warning` superado |
| Alerta | umbral `critical` superado |
| Sin datos | sin datos durante la ventana (`no_data_s`) |

Un monitor agrupado (`by {host}`) tiene un estado por grupo. Cada cambio de estado se registra, notifica a los canales del monitor y crea un evento.

## Tipos

| Tipo | Qué evalúa |
|---|---|
| `metric` | una consulta de métrica en una ventana (media, máximo, mínimo, suma, último valor) |
| `host` | un host cuyo agente no ha enviado nada durante el plazo definido |
| `service_check` | el peor estado reciente de una comprobación (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | el número de líneas de una búsqueda en una ventana, agrupadas por campo o atributo |
| `apm` | tasa de errores, latencia p95 o rendimiento de un servicio |
| `synthetic` | N fallos consecutivos de una prueba sintética |
| `anomaly` | la proporción de puntos fuera de los límites habituales (media móvil, mismas franjas de los últimos 7 días o descomposición estacional) |
| `forecast` | el tiempo que falta para que una curva cruce un umbral, mediante regresión robusta (por ejemplo, disco lleno en 48 h) |
| `outlier` | el grupo que se desvía de los demás (desviación absoluta mediana) |
| `composite` | una expresión lógica sobre otros monitores: `12 && (13 \|\| !14)` |
| `change` | el cambio de una consulta respecto a la misma ventana anterior |
| `event` | el número de eventos de una búsqueda (por ejemplo, traps SNMP) |
| `process` | el número de procesos con un nombre dado en cada host |
| `error_tracking` | incidencias nuevas o regresadas de la página Errores |
| `slo` | el presupuesto de errores restante o la tasa de consumo de un SLO |

El formulario muestra una vista previa en directo: los grupos, su estado, el gráfico y, según el tipo, los límites de anomalía o la previsión.

## Umbrales y opciones

- `critical` y `warning`, con un umbral de recuperación opcional (`critical_recovery`, `warning_recovery`) para evitar oscilaciones alrededor de un valor.
- **Prioridad** de P1 (crítica) a P5 (información).
- **Evaluaciones consecutivas** antes de alertar y antes de volver a OK.
- **Retraso de evaluación** para datos tardíos.
- **Dependencia de host** (activada por defecto): cuando un host deja de responder, las demás alertas de ese host se retienen y no notifican. Un monitor también puede depender de otros monitores.
- **Oscilación (flapping)**: tras más de 5 cambios en 30 minutos, una única notificación de «inestable» y después silencio hasta que las cosas se calmen.
- **Renotificación** mientras dura la alerta y **escalados** a otros canales tras un plazo sin confirmación.
- **Silenciar** hasta una fecha o de forma indefinida.

## El mensaje

El mensaje de notificación admite variables y bloques condicionales:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variables: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` y `{{eta}}` para una previsión. Bloques: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. La mención `@canal-<id>` añade un canal para ese mensaje.

## El catálogo de plantillas

**Monitores › Nuevo monitor › Desde una plantilla**: más de 180 plantillas por familia, cada una con sus variables (etiquetas de destino, umbrales, servicio). De momento, los nombres y las descripciones de las plantillas, y los monitores que crean, están en francés; cualquier monitor se puede renombrar.

| Familia | Ejemplos |
|---|---|
| Sistema | CPU o memoria saturadas, espera de E/S de disco, disco casi lleno, disco lleno en 48 h, inodos, swap, carga anormal, host que no informa, reinicio necesario |
| Servicios | unidad systemd fallida, servicio de Windows detenido, demonio launchd detenido, programa de Supervisor fallido |
| Seguridad | certificado próximo a caducar, actualizaciones de seguridad pendientes, ataque de fuerza bruta por SSH, SSH inaccesible, demonio de Wazuh detenido, agentes de Wazuh desconectados, Suricata en silencio, paquetes descartados por Suricata, alertas de gravedad 1 de Suricata |
| Aplicaciones | errores HTTP 5xx, latencia p95, nuevo error de aplicación |
| Bases de datos, Colas de mensajes, Búsqueda | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (cola de escucha, límite de procesos alcanzado), Varnish (backend enfermo, sesiones descartadas), Squid, Lighttpd, Gunicorn |
| Almacenamiento | ZooKeeper, estado del clúster de Ceph, pool de Ceph casi lleno, Btrfs degradado o sin espacio sin asignar, montaje NFS bloqueado, servidor NFS detenido, retransmisiones NFS |
| Directorio e identidad, DNS | OpenLDAP, Keycloak, PowerDNS y su Recursor (versión vulnerable, SERVFAIL) |
| Repositorios y registros, Registros | Nexus (solo lectura, estado de salud), Harbor (componente caído, disco), Fluentd (búfer lleno, salida bloqueada) |
| Red | interfaz caída, dispositivo inaccesible |
| Correo | cola de Postfix |
| Sintéticas | prueba sintética fallida |
| Kubernetes, Nube, Virtualización | clústeres, nodos, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Recopilación genérica | destino de OpenMetrics inaccesible, límite de series alcanzado, plugin en alerta, recepción de syslog fallida, dispositivo de syslog en silencio, líneas de syslog descartadas, errores graves recibidos por syslog |
| IA y GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: inaccesible, cola, latencia; GPU de NVIDIA demasiado caliente, saturada, memoria llena, defectuosa |

Un espacio de trabajo nuevo recibe seis monitores del catálogo, vinculados a un canal de correo a la dirección de la cuenta: host que no informa, disco casi lleno, memoria saturada, unidad systemd fallida, servicio de Windows detenido, certificado próximo a caducar.
