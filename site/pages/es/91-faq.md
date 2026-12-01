---
id: faq
kind: page
path: /es/faq/
title: Preguntas frecuentes sobre HYPHA
updated: 2026-11-19
description: "Respuestas a las preguntas habituales sobre HYPHA: precio, planes, alojamiento de datos, agente, seguridad, IA, autoalojamiento, cancelación."
lead: Respuestas breves a las preguntas que más nos hacen. La documentación tiene los detalles.
---
## El producto

### ¿Qué es HYPHA?

HYPHA es la plataforma de monitorización de S33D: métricas de servidores, registros, trazas, red, nubes, alertas y páginas de estado, todo en un solo lugar. Te dice la causa probable de una caída con sus pruebas, en tu idioma, y después propone la reparación, que apruebas con un clic.

### ¿Qué puede monitorizar?

Servidores Linux y Windows, contenedores Docker, clústeres de Kubernetes, bases de datos (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), servidores web y de correo, conmutadores, NAS, impresoras y SAI por SNMP, cuentas de AWS, Azure, Google Cloud, OVHcloud y Scaleway, hipervisores vSphere, Proxmox, Hyper-V y KVM, sitios y API mediante pruebas sintéticas, y tus aplicaciones mediante OpenTelemetry.

### ¿HYPHA sustituye a nuestras herramientas actuales?

HYPHA cubre la monitorización de infraestructura, los registros, las trazas, las pruebas sintéticas, las alertas, los incidentes y las páginas de estado. Los nombres de sus métricas siguen las convenciones de Datadog y recibe OpenTelemetry y StatsD: tus paneles y tus aplicaciones instrumentadas se adaptan rápidamente.

### ¿En qué idiomas?

La interfaz, la documentación y las explicaciones de caídas existen en francés e inglés.

## Precios y planes

### ¿HYPHA es gratis?

Sí, de dos formas: el plan **Libre** (el software en tu servidor, sin límites) y el plan **Découverte** (alojado por S33D, 5 hosts, sin tarjeta de crédito). El plan **Pro** cuesta 2 € sin IVA por host al mes, o 1,50 € con plan anual. Consulta los [precios](/es/pricing/).

### ¿Cómo se cuentan los hosts?

Por consumo real, por horas, a lo largo del mes, no por el pico. Un servidor que funciona diez días de treinta cuenta como un tercio de host-mes. Un dispositivo SNMP o un recurso en la nube leído por un conector cuesta 0,50 € sin IVA al mes en Pro.

### ¿Qué pasa cuando alcanzo un límite de Découverte?

Lo que lo supera se rechaza y la interfaz te lo indica: un sexto host no se almacena, los registros que superan los 500 MB se rechazan hasta medianoche UTC y las explicaciones vuelven el día 1 del mes. Nunca se factura nada sin pasar a un plan de pago.

### ¿Hay compromiso?

No en el plan mensual: paras cuando quieras y la suscripción se mantiene hasta el final del mes en curso. El plan anual compromete un número de hosts durante un año, pagado por adelantado, a cambio de un descuento del 25 %.

### ¿Los precios incluyen IVA?

No. Se añade el IVA francés del 20 %; una empresa de otro país de la Unión Europea con un número de IVA válido está sujeta a inversión del sujeto pasivo.

### ¿Hay descuentos?

Sí: −50 % en Pro para organizaciones sin ánimo de lucro, educación e investigación, con justificante. Las administraciones locales pagan el precio de Pro y pueden pagar mediante mandato administrativo público francés.

### ¿Cómo se paga?

Con tarjeta, en la página segura de Stripe. S33D nunca ve tus datos bancarios. El plan Entreprise acepta órdenes de compra y mandatos administrativos públicos franceses.

## Datos y seguridad

### ¿Dónde se alojan mis datos?

En la infraestructura propia de S33D, en Francia. Las explicaciones de IA se escriben en los servidores de S33D: nada va a ningún proveedor de IA. Si autoaloja, nada sale de tu servidor.

### ¿Cuánto tiempo se conservan mis datos?

Depende del plan: en Découverte, registros y trazas 3 días, métricas 30 días; en Pro, registros y trazas 15 días (30 o 90 días como opción), métricas hasta 15 meses a resolución de una hora. Consulta la [política de privacidad](/es/privacy/).

### ¿Es seguro el agente?

No abre ningún puerto: envía sus datos por HTTPS y consulta él mismo al servidor. Sus actualizaciones están firmadas y se verifican. Los conectores usan cuentas de solo lectura. Las reparaciones están desactivadas por defecto y, cuando se activan, solo pasan acciones con nombre que tú permites. Consulta [Seguridad](/es/docs/security/).

### ¿Podemos evitar enviar datos sensibles?

Sí. La regla de enmascaramiento `secrets` elimina por defecto tokens, contraseñas y claves de los registros, antes de escribirlos. Otras reglas (tarjetas, IBAN, correos, teléfonos, direcciones IP, números de la seguridad social) se activan con un clic. Los filtros de exclusión descartan líneas enteras y se puede indicar al agente que no envíe nunca algunas líneas.

### ¿Tenemos que dar acceso de administrador a nuestras nubes?

No. Cada conector pide el permiso de lectura más pequeño: rol Reader en Azure, `compute.viewer` en Google, unas pocas acciones `Describe` en AWS, peticiones `GET` en OVHcloud.

## IA y reparación

### ¿Cómo funciona la explicación de una caída?

Sobre una alerta, un host, una línea de registro o una traza, HYPHA reúne registros, métricas, comprobaciones, eventos y procesos, y después el modelo de S33D describe lo que está pasando, la causa probable con sus pruebas, la solución y cómo evitarlo. Calcula entre 5 y 30 segundos.

### ¿La IA actúa por sí sola en mis servidores?

No. Propone una acción con nombre (por ejemplo, reiniciar un servicio). Una persona la aprueba con un clic y el agente solo la ejecuta si la configuración del host lo permite.

## Instalación

### ¿Cómo instalo el agente?

Con un comando en Linux o Windows, que aparece en **Ajustes › Instalar el agente**. También hay paquetes `.deb` y `.rpm` y una imagen de Docker. Consulta [Primeros pasos](/es/docs/getting-started/).

### ¿El agente ralentiza mis servidores?

Su objetivo es usar menos del uno por ciento de un núcleo y menos de 60 MB de memoria; se ejecuta con prioridad baja y systemd lo limita por si se desboca.

### ¿Podemos alojar HYPHA nosotros mismos?

Sí, con Docker Compose: es el plan Libre, gratis y sin límites. Consulta [Autoalojamiento](/es/docs/self-hosting/).

## Cuenta

### ¿Cómo me doy de baja?

Vuelve a Découverte desde **Ajustes › Plan y facturación**: la suscripción termina al final del periodo. Para eliminar tu cuenta y tus datos, escribe a [contact@s33d.fr](mailto:contact@s33d.fr).

### ¿Con quién contacto?

Con S33D, en [contact@s33d.fr](mailto:contact@s33d.fr).
