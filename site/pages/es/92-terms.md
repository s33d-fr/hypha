---
id: terms
kind: page
path: /es/terms/
title: Condiciones de venta de HYPHA
updated: 2026-11-19
description: "Condiciones generales de venta del servicio HYPHA alojado de S33D: planes Découverte, Pro y Entreprise, precios, facturación por consumo, pago, cancelación, datos, responsabilidad."
lead: Estas condiciones rigen el uso del servicio HYPHA alojado por S33D en hypha.s33d.fr. Versión del 19 de noviembre de 2026. Esta traducción al español se ofrece para tu comodidad; prevalece la versión francesa.
---
> Traducción ofrecida para tu comodidad. Solo la versión francesa es vinculante.

## 1. Objeto

Estas condiciones generales de venta («Condiciones») rigen la prestación del servicio de monitorización **HYPHA** alojado por S33D y disponible en hypha.s33d.fr (el «Servicio»), en sus planes **Découverte**, **Pro** y **Entreprise**. Crear un espacio de trabajo o suscribirse a un plan supone aceptar las Condiciones vigentes.

El plan **Libre** (el software instalado por el cliente en sus propios servidores) no es un servicio prestado por S33D: se rige por las licencias del software, AGPL v3 para el servidor y la interfaz y Apache 2.0 para el agente, y no por estas Condiciones.

## 2. Proveedor

El Servicio lo presta **S33D**, una SARL francesa con un capital social de 1000 €, inscrita en el Registro Mercantil de Douai con el número 131 908 329, número de IVA intracomunitario FR16131908329, cuyo domicilio social está en 6 Résidence Beauséjour, 59310 Faumont, Francia. Contacto: [contact@s33d.fr](mailto:contact@s33d.fr). Consulta el [aviso legal](/es/legal-notice/).

## 3. Clientes

El Servicio está dirigido a empresas, organizaciones sin ánimo de lucro, instituciones de educación e investigación, administraciones locales y particulares. Las disposiciones específicas para consumidores (apartados 10 y 16) solo se aplican a un cliente que actúe al margen de toda actividad profesional.

## 4. Cuenta y espacio de trabajo

El acceso se realiza con una cuenta S33D. El primer inicio de sesión crea un **espacio de trabajo** con el plan Découverte, cuyo usuario es su **propietario**. Solo el propietario elige el plan y gestiona la facturación; el propietario responde de los miembros que invita. El cliente mantiene confidenciales sus credenciales y claves y revoca cualquier clave comprometida.

## 5. Descripción del Servicio

El Servicio recopila, almacena y muestra los datos de monitorización que el cliente envía mediante sus agentes, conectores y aplicaciones: métricas, registros, trazas, comprobaciones, eventos, inventario. Evalúa monitores, envía notificaciones, redacta explicaciones y postmortems con el modelo de inteligencia artificial de S33D y ejecuta, tras la aprobación del cliente, las acciones remotas que permita la configuración de sus agentes. El contenido de cada plan se describe en la página de [Precios](/es/pricing/) vigente en la fecha de suscripción.

Las funcionalidades anunciadas como «en preparación» o «próximamente» en la página de Precios (SSO SAML, notificaciones por SMS) solo se deben una vez puestas a disposición.

## 6. Precios

Los precios se indican en euros **sin IVA**. Se añade el IVA francés al tipo aplicable (20 %). A un cliente empresarial establecido en otro Estado miembro de la Unión Europea, cuyo número de IVA esté validado, se le factura sin IVA mediante el mecanismo de inversión del sujeto pasivo.

- **Découverte**: gratis, sin método de pago. Está limitado (número de hosts y dispositivos, volumen diario de registros y trazas, pruebas sintéticas, explicaciones de IA, páginas de estado, periodos de retención) según se indica en la página de Precios. Lo que supera un límite se rechaza y se notifica, nunca se factura.
- **Pro**: 2 € sin IVA por host al mes, sin compromiso ni mínimo; 1,50 € sin IVA por host al mes con plan anual (18 € sin IVA por host comprometido al año). Los dispositivos de red y los recursos en la nube, el volumen de registros y trazas por encima de lo incluido, la retención ampliada, las ejecuciones sintéticas por encima de las pruebas incluidas y los SMS se facturan según se indica en la página de Precios.
- **Entreprise**: el precio de Pro, más una cuota de 250 € sin IVA al mes.
- **Descuentos**: organizaciones sin ánimo de lucro e instituciones de educación e investigación: −50 % en los hosts de Pro, con justificante, aplicado por S33D. Administraciones locales: precio de Pro.

## 7. Cálculo del consumo

- Un host, dispositivo o recurso en la nube se cuenta por cada hora en la que envía datos, a lo largo del periodo de facturación, no por el pico.
- El volumen de registros y trazas es el volumen recibido y almacenado por el Servicio, en gigabytes decimales. Los volúmenes incluidos (10 GB de registros y 5 GB de trazas por host y mes) se agrupan en todo el espacio de trabajo.
- El consumo del periodo es visible en todo momento en **Ajustes › Plan y facturación**, con una estimación de la factura. Los registros del Servicio son los que prevalecen.

## 8. Pedido y pago

La suscripción se realiza en **Ajustes › Plan y facturación**. El pago lo procesa **Stripe**, con tarjeta o con los medios que Stripe ofrezca en la página de pago; S33D nunca tiene acceso a los datos bancarios del cliente. El plan Entreprise puede pagarse mediante orden de compra o mandato administrativo público francés.

- **Mensual**: el periodo va del día 1 al último día del mes (UTC). El consumo del periodo se factura al final y se carga en el método de pago registrado.
- **Anual**: el número de hosts comprometido se paga por adelantado por doce meses. Los hosts que superan el compromiso se facturan cada mes al precio mensual.
- Las facturas las emite S33D y están disponibles en el portal de pago (**Pago y facturas**).

Si un pago falla, Stripe lo presenta de nuevo. Si todos los intentos fracasan, el espacio de trabajo vuelve a los límites de Découverte hasta que se pague; los importes adeudados siguen siendo exigibles. Todo retraso en el pago de un cliente empresarial genera penalizaciones equivalentes a tres veces el tipo de interés legal francés y la indemnización fija de 40 € por gastos de cobro (artículo L.441-10 del Código de Comercio francés).

## 9. Duración, cambios de plan y cancelación

- El plan mensual es **sin compromiso** y se renueva cada mes.
- El plan anual compromete el número de hosts elegido durante doce meses.
- El paso de Pro a Entreprise surte efecto de inmediato, y la cuota se factura prorrateada en el mes en curso; la vuelta de Entreprise a Pro da un abono prorrateado.
- El cliente cancela en cualquier momento con **Volver a Découverte**. La suscripción termina al final del periodo en curso o al final del compromiso anual. El consumo del periodo sigue siendo exigible; un periodo pagado por adelantado no se reembolsa, salvo conforme al apartado 10.
- Tras la cancelación, el espacio de trabajo continúa en Découverte, con sus límites y periodos de retención.

## 10. Derecho de desistimiento del consumidor

Un cliente consumidor dispone de catorce días desde la suscripción a un plan de pago para desistir, sin necesidad de justificación, escribiendo a [contact@s33d.fr](mailto:contact@s33d.fr) (artículos L.221-18 y siguientes del Código de Consumo francés). Como el Servicio comienza en el momento de la suscripción a petición del cliente, este abona, en caso de desistimiento, el importe correspondiente al Servicio prestado hasta que comunicó su decisión (artículo L.221-25). Los importes pagados por adelantado que superen esa cantidad se reembolsan en un plazo de catorce días.

## 11. Obligaciones de S33D

S33D aplica medios razonables para garantizar la disponibilidad, la seguridad y la confidencialidad del Servicio, que aloja en su propia infraestructura en Francia. El Servicio puede interrumpirse por mantenimiento, fuera del horario laboral cuando sea posible. Salvo pacto en contrario en el plan Entreprise (soporte en francés con tiempos de respuesta garantizados, en los términos acordados con el cliente), S33D tiene una obligación de medios.

Las explicaciones, los postmortems y las acciones propuestas por la inteligencia artificial son ayudas a la decisión: pueden ser incompletas o inexactas y deben comprobarse. Ninguna acción se ejecuta sin la aprobación de un usuario y el permiso de la configuración del agente correspondiente.

## 12. Obligaciones del cliente

El cliente:

- solo instala agentes y conecta conectores en sistemas y cuentas que tiene derecho a monitorizar;
- elige los datos que envía y dispone de los derechos necesarios para tratarlos; utiliza las herramientas de filtrado y enmascaramiento para dejar fuera lo que no desea confiar al Servicio;
- no utiliza el Servicio para sondear o atacar sistemas de terceros ni para ningún uso ilícito;
- hace un uso razonable de las funcionalidades anunciadas como ilimitadas; un uso claramente anómalo (por ejemplo, automatizado con fines ajenos a la monitorización) puede limitarse tras informar al cliente;
- mantiene exacta su información de facturación.

S33D puede suspender un espacio de trabajo cuyo uso ponga en peligro el Servicio o a terceros, tras informar al propietario salvo en caso de urgencia.

## 13. Datos del cliente

El cliente sigue siendo propietario de sus datos. S33D solo los utiliza para prestar el Servicio y ni los vende ni los usa para otros fines. Respecto a los datos personales contenidos en los datos de monitorización, S33D actúa como **encargado del tratamiento** del cliente, en el sentido del artículo 28 del RGPD:

- solo trata estos datos siguiendo las instrucciones del cliente, expresadas mediante su configuración y su uso del Servicio;
- las personas que tienen acceso a ellos están sujetas a confidencialidad;
- aplica las medidas de seguridad descritas en la [documentación](/es/docs/security/);
- solo recurre a otro encargado del tratamiento en las condiciones de la [política de privacidad](/es/privacy/), que los enumera;
- ayuda al cliente a responder a las solicitudes de los interesados y a cumplir sus obligaciones de seguridad;
- notifica al cliente sin dilación indebida cualquier violación de seguridad de datos personales que le afecte, desde que tenga conocimiento de ella;
- al terminar el Servicio, los datos se borran al expirar los periodos de retención; el cliente puede solicitar un borrado anterior;
- pone a disposición la información necesaria para demostrar el cumplimiento de estas obligaciones.

El plan Entreprise incluye un contrato de encargo de tratamiento de datos (DPA) firmado que detalla estos compromisos. El tratamiento de datos personales que S33D realiza como responsable se describe en la [política de privacidad](/es/privacy/).

## 14. Responsabilidad

S33D no responde de los daños indirectos (pérdida de ingresos, de clientes o de datos no respaldados en otro lugar), ni de las consecuencias de una alerta no emitida o de una acción aprobada por el cliente. Frente a un cliente empresarial, la responsabilidad total de S33D derivada del Servicio se limita a los importes pagados por el cliente por el Servicio durante los doce meses anteriores al hecho causante. Estos límites no se aplican en caso de falta grave o dolosa, de daños corporales, ni frente a un consumidor más allá de lo que permita la ley.

## 15. Propiedad intelectual

El software HYPHA se distribuye bajo las licencias AGPL v3 (servidor e interfaz) y Apache 2.0 (agente). Las marcas HYPHA y S33D, los textos y los elementos visuales del sitio siguen siendo propiedad de S33D.

## 16. Reclamaciones y mediación

Toda reclamación debe dirigirse primero a [contact@s33d.fr](mailto:contact@s33d.fr). Conforme al artículo L.612-1 del Código de Consumo francés, un cliente consumidor puede acudir después, de forma gratuita, al mediador de consumo designado por S33D, cuyos datos figuran en las condiciones de venta de [www.s33d.fr](https://www.s33d.fr/cgv), en el plazo de un año desde su reclamación escrita.

## 17. Modificación de las Condiciones y de los precios

S33D puede modificar las Condiciones y los precios. Toda modificación desfavorable se anuncia por correo electrónico al propietario del espacio de trabajo al menos treinta días antes de su entrada en vigor; el cliente puede cancelar antes de esa fecha sin más coste que el consumo ya generado. Los compromisos anuales en curso conservan su precio hasta que terminen.

## 18. Fuerza mayor

Ninguna de las partes responde de un incumplimiento causado por un supuesto de fuerza mayor en el sentido del artículo 1218 del Código Civil francés.

## 19. Ley aplicable y jurisdicción

Las Condiciones se rigen por la ley francesa. A falta de acuerdo amistoso y, en su caso, tras acudir al mediador, todo litigio con un cliente empresarial corresponde a la competencia exclusiva del **Tribunal de Comercio de Douai** (Tribunal de commerce de Douai). Un cliente consumidor puede acudir al tribunal de su lugar de residencia o al previsto por la ley.
