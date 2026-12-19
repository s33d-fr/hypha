---
id: privacy
kind: page
path: /es/privacy/
title: Política de privacidad de HYPHA
updated: 2026-12-19
description: "Cómo trata S33D los datos personales en el servicio HYPHA: datos de cuenta y facturación, datos de monitorización de los clientes, periodos de retención, encargados del tratamiento, alojamiento en Francia, derechos de los interesados."
lead: HYPHA está alojado por S33D en su propia infraestructura, en Francia. Esta página explica qué datos tratamos, para qué, durante cuánto tiempo, con quién y cómo ejercer tus derechos. Versión del 17 de diciembre de 2026. Esta traducción al español se ofrece para tu comodidad; prevalece la versión francesa.
---
> Traducción ofrecida para tu comodidad. Solo la versión francesa es vinculante.

## 1. Quién trata tus datos

**S33D**, una SARL francesa con un capital social de 1000 €, Registro Mercantil de Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francia. Contacto para cualquier pregunta sobre tus datos: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D actúa en dos calidades:

| Datos | Papel de S33D |
|---|---|
| Cuentas, miembros, facturación, soporte, seguridad y medición del sitio y de la interfaz | **responsable del tratamiento** |
| Datos de monitorización enviados por los clientes (métricas, registros, trazas, inventario, eventos) | **encargado del tratamiento** del cliente, que es el responsable |

Si autoaloja (plan Libre), S33D no recibe ningún dato: todo se queda en el servidor del cliente.

## 2. Datos de los que S33D es responsable

| Datos | Finalidad | Base jurídica | Conservación |
|---|---|---|---|
| Cuenta: identificador, dirección de correo, nombre, fecha del último inicio de sesión | crear y proteger el acceso, vincular a los espacios de trabajo | ejecución del contrato | mientras exista la cuenta; borrado previa solicitud, o en un plazo de 25 horas tras la eliminación de tu cuenta S33D |
| Espacios de trabajo: pertenencia, rol, invitaciones | gestionar los derechos dentro de un espacio de trabajo | ejecución del contrato | mientras exista el espacio de trabajo; tu pertenencia termina con tu cuenta |
| Sesión: cookie `hypha_session`, dirección IP y navegador de la sesión | mantener tu sesión iniciada | ejecución del contrato | 7 días |
| Sesión de las apps de iOS y Android: token de inicio de sesión guardado en el llavero (iOS) o en el almacenamiento cifrado (Android) del dispositivo, dirección IP y versión de la app | mantener la sesión de la app iniciada | ejecución del contrato | 90 días, renovados mientras se use la app; se borra al cerrar sesión |
| Notificaciones en el dispositivo: token del dispositivo (app) o dirección de suscripción (navegador), claves de cifrado de las notificaciones, idioma | enviar las alertas que elegiste | ejecución del contrato | mientras las notificaciones sigan activadas; se borran en cuanto Apple, Google o el editor del navegador indican que el dispositivo ya no existe |
| Registro de auditoría: autor, acción, objeto, fecha, dirección IP, navegador | seguridad, prueba de los cambios | interés legítimo | 13 meses; tus entradas pierden tu nombre, tu dirección IP y tu navegador cuando eliminas tu cuenta |
| Facturación: razón social, correo de facturación, país, número de IVA, suscripción, consumo, facturas | facturar los planes de pago | ejecución del contrato, obligación legal | 10 años para los registros contables |
| Intercambios con el soporte | atender solicitudes | ejecución del contrato, interés legítimo | 3 años tras el último intercambio |
| Registros técnicos del servidor: dirección IP, fecha, página solicitada, navegador | seguridad y buen funcionamiento del servicio | interés legítimo, obligación legal | 1 año como máximo |
| Medición de la interfaz: vistas de página, tiempos de carga, errores de JavaScript, sin parámetros de dirección | corregir lentitudes y errores de la interfaz | interés legítimo | 30 días |
| Medición de la aplicación iOS y Android, tras tu consentimiento: pantallas abiertas, gestos, errores y cierres inesperados, llamadas a hypha.s33d.fr (dirección sin parámetros, estado, duración), número de tu cuenta, modelo del dispositivo y versión del sistema | corregir los problemas de la aplicación | consentimiento, que puedes retirar en cualquier momento en los Ajustes de la aplicación | 30 días |

La cuenta S33D se usa para iniciar sesión en varios servicios de S33D. Si eliges iniciar sesión con Google, Microsoft, Apple, Facebook o GitHub, S33D solo recibe de ese proveedor tu identificador, tu dirección de correo verificada y tu nombre; nunca tiene acceso a tu contraseña.

S33D no vende ningún dato ni les da ningún uso publicitario.

## 3. Datos de monitorización

Los datos que el cliente envía al Servicio pueden contener datos personales: nombres de usuario o direcciones IP en los registros, direcciones de correo, nombres de máquinas, atributos de trazas, direcciones de las páginas vistas por los visitantes de un sitio seguido mediante RUM. Respecto a estos datos:

- el **cliente es el responsable del tratamiento**: elige lo que envía, informa a las personas afectadas y atiende sus solicitudes;
- **S33D es el encargado del tratamiento**: solo trata estos datos para prestar el Servicio, según la configuración del cliente, conforme al apartado 13 de las [condiciones de venta](/es/terms/); el plan Entreprise incluye un contrato de encargo de tratamiento de datos firmado;
- las explicaciones y los postmortems los escribe el modelo de IA de S33D, en sus propios servidores en Francia. Los datos enviados al modelo no van a ningún proveedor de IA y no se utilizan para entrenar ningún modelo;
- el cliente dispone de herramientas para limitar lo que envía: enmascaramiento al recibir (regla `secrets` activada por defecto; tarjetas, IBAN, correos, teléfonos, direcciones IP públicas, números de la seguridad social según elija), filtros de exclusión, líneas descartadas por el agente antes de cualquier envío.

### Periodos de retención

El periodo de consulta depende del plan; después, los datos se borran cuando se ejecuta la purga periódica de la base de datos, indicada en la última columna.

| Datos | Découverte | Pro y Entreprise | Borrado como máximo |
|---|---|---|---|
| Registros y trazas | 3 días | 15 días; 30 o 90 días con la opción de retención ampliada | 16 días tras su recepción; con la opción, 31 o 91 días |
| Métricas a resolución completa | 1 día | 15 días | 16 días |
| Métricas de 5 minutos | 30 días | 92 días | 93 días |
| Métricas de una hora | no se muestran | 15 meses | 16 meses |
| Consultas de bases de datos (DBM) | 15 días | 15 días | 16 días |
| Eventos de RUM de los sitios monitorizados | 30 días | 30 días | 31 días |
| Sesiones de los usuarios de los sitios y aplicaciones monitorizados | 30 días después de la última visita | 30 días después de la última visita | 31 días después de la última visita |
| Procesos, conexiones de red, contenedores | 3 días | 3 días | 4 días |
| Resultados de comprobaciones | 30 días | 30 días | 31 días |
| Resultados de pruebas sintéticas | 92 días | 92 días | 93 días |
| Eventos y cambios de estado de alertas | 13 meses | 13 meses | 14 meses |
| Inventario de hardware y software | último informe de cada host | último informe de cada host | al eliminar el host o el espacio de trabajo |

Los ajustes del espacio de trabajo (monitores, paneles, canales, incidentes) se conservan mientras exista el espacio de trabajo. A petición del propietario, el espacio de trabajo y sus datos se borran sin esperar a estos plazos, sin perjuicio de los registros de facturación.

Cuando eliminas tu cuenta S33D, HYPHA borra en un plazo de 25 horas en condiciones normales tu cuenta y cada espacio de trabajo del que eras el único miembro, con sus datos. Un espacio de trabajo compartido sigue siendo de sus demás miembros: si eras su único propietario, el administrador más antiguo pasa a serlo; las claves de API que creaste se eliminan y tu dirección se sustituye por una mención neutra en los incidentes y en el registro de auditoría. Los canales de notificación se quedan como los configuró el espacio de trabajo. Los justificantes de facturación se conservan 10 años, sin razón social, correo electrónico de facturación ni número de IVA.

## 4. Destinatarios y encargados del tratamiento

Los datos solo son accesibles para el personal de S33D que los necesita para el Servicio y para los miembros del espacio de trabajo según su rol. S33D recurre a los siguientes encargados del tratamiento:

| Encargado | Función | Datos | Ubicación |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | pago y facturación de los planes de pago | identidad de facturación, correo, país, número de IVA, método de pago (introducido en Stripe), importes | Irlanda; posibles transferencias a Estados Unidos, amparadas por las cláusulas contractuales tipo de la Comisión Europea |
| OVH SAS | alojamiento de los dos servidores de retransmisión de correo de S33D | correos de notificación y de informes (dirección del destinatario, contenido de la alerta) | Francia |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) y el editor del navegador (Google, Mozilla, Apple, Microsoft) | entrega de las notificaciones al iPhone, iPad, teléfono Android o navegador | token del dispositivo y una notificación cifrada de extremo a extremo que no pueden leer; en iPhone y iPad se muestra un texto genérico («Nueva notificación. Abre HYPHA para leerla.») si el dispositivo no puede descifrarla | Estados Unidos; transferencias cubiertas por las cláusulas contractuales tipo de la Comisión Europea |

Ningún otro encargado recibe datos del Servicio: ninguna herramienta de medición de audiencia, ninguna red publicitaria, ningún proveedor de IA. Las notificaciones por SMS, anunciadas como próximas, llevarán a actualizar esta lista antes de abrirse.

Los canales de notificación que configura el cliente (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooks) y sus herramientas de tickets (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) reciben alertas y, si así lo decide, sus incidentes declarados y sus mantenimientos, siguiendo las instrucciones del cliente; son proveedores del propio cliente. HYPHA también vuelve a leer, en esas herramientas de tickets, el estado y la persona asignada de los tickets que ha abierto. Del mismo modo, los conectores de nube leen las cuentas que designa el cliente, desde sus propios agentes.

S33D puede comunicar datos a las autoridades que los soliciten en un marco legal.

## 5. Alojamiento y transferencias

El Servicio y sus datos están alojados en la infraestructura propia de S33D, en Francia. Las únicas transferencias posibles fuera de la Unión Europea son las de Stripe, descritas más arriba, y las que desencadene el cliente al elegir un canal de notificación situado fuera de la Unión.

## 6. Seguridad

S33D cifra los intercambios (HTTPS), solo conserva la huella de las claves de API, registra todo cambio en el registro de auditoría, separa los datos por espacio de trabajo y aplica las medidas descritas en la página de [Seguridad](/es/docs/security/). Ninguna medida elimina todo el riesgo: S33D informa al cliente, sin dilación indebida, de cualquier violación de seguridad de datos personales que le afecte.

## 7. Cookies y almacenamiento del navegador

| Nombre | Tipo | Finalidad | Duración |
|---|---|---|---|
| `__Host-hypha_session` | cookie, necesaria | inicio de sesión en la interfaz | 7 días |
| `__Host-hypha_oidc` | cookie, necesaria | proteger el inicio de sesión con la cuenta S33D | 10 minutos |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | almacenamiento local | idioma, tema, menú y actualización elegidos | hasta que los borres |
| `hypha_rum_sid` | almacenamiento de sesión | medición del rendimiento de la interfaz | 30 minutos de inactividad y cierre de la pestaña |
| `hypha_sid` | cookie, medición de audiencia (tras tu consentimiento) | relacionar las páginas de la interfaz que ves con las solicitudes recibidas por el servidor | 30 minutos de inactividad |

Ninguna cookie publicitaria ni de redes sociales. La página de pago de Stripe establece sus propias cookies, regidas por la política de Stripe.

El script de RUM que el cliente coloca en sus propios sitios establece una cookie `hypha_sid`: un identificador de sesión generado al azar, borrado tras 30 minutos de inactividad, que los registros de acceso del servidor del cliente vuelven a encontrar (la opción `data-cookie="false"` la elimina). Registra las páginas vistas, los clics (nombre del elemento, nunca un valor introducido) y las llamadas de red (dirección sin parámetros, estado, duración), y elimina por defecto los parámetros de la dirección. Los SDK de Android e iOS registran los mismos datos en las aplicaciones del cliente. Las sesiones reconstruidas a partir de los registros de acceso nunca conservan el valor de una cookie: solo una huella calculada con un secreto propio del espacio de trabajo. El cliente informa de esta medición a sus visitantes y obtiene su consentimiento cuando la ley lo exige. Cuando el cliente envía los registros de acceso de sus servidores, la página Audiencia cuenta también las visitas de sus sitios y su procedencia: una huella de la dirección y del navegador, calculada con ese mismo secreto, sirve para ello cuatro días como máximo; después solo quedan números por día. S33D cuenta así las visitas de hypha.s33d.fr.

## 8. Tus derechos

Tienes derecho de acceso, rectificación, supresión, limitación, portabilidad y oposición, y derecho a dar instrucciones sobre el destino de tus datos tras tu fallecimiento. Escribe a [contact@s33d.fr](mailto:contact@s33d.fr); respondemos en el plazo de un mes. Se puede solicitar una prueba de identidad si hay dudas sobre tu identidad.

Para los datos de monitorización, dirígete primero al cliente que usa HYPHA: es el responsable del tratamiento. S33D reenvía al cliente cualquier solicitud que reciba.

Puedes presentar una reclamación ante la CNIL, la autoridad francesa de protección de datos (3 place de Fontenoy, TSA 80715, 75334 París Cedex 07, [cnil.fr](https://www.cnil.fr)), o ante la autoridad de tu país (en España, la Agencia Española de Protección de Datos).

### Eliminar tu cuenta

Tu cuenta de HYPHA es tu cuenta de S33D. Para eliminarla, desde un navegador o desde la app HYPHA (Ajustes, «Eliminar mi cuenta»):

1. abre [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) e inicia sesión;
2. confirma la eliminación.

En un plazo de 25 horas, HYPHA borra tu cuenta, tus sesiones del navegador y de las apps, tus dispositivos registrados para notificaciones, tus claves de API y cada espacio de trabajo del que eras el único miembro, con sus datos. Se conservan los justificantes de facturación, 10 años, sin razón social, correo de facturación ni número de IVA, y las líneas del registro de auditoría, 13 meses como máximo, sin tu nombre, tu dirección IP ni tu navegador. Para borrar parte de tus datos sin eliminar la cuenta, escribe a [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Cambios

Esta política puede cambiar, en particular con nuevas funcionalidades. La fecha de la versión figura en la parte superior de la página; los cambios importantes se anuncian por correo electrónico a los propietarios de los espacios de trabajo.
