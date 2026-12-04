---
id: billing
path: /es/docs/plans-and-billing/
title: Planes, límites y facturación
nav: Planes y facturación
section: Administrar
order: 51
updated: 2026-11-19
description: Elige y cambia un plan de HYPHA, y entiende los límites de Découverte, la facturación por consumo de Pro, el compromiso anual, el IVA, las facturas y la vuelta a Découverte.
lead: La página Ajustes › Plan y facturación muestra tu plan, tus límites, tu consumo y la estimación del periodo. Los precios están en la página de Precios.
---
{{video:7-formule-et-consommation}}

## Los planes de un vistazo

| Plan | Para | Precio sin IVA |
|---|---|---|
| Libre | autoalojamiento, sin límite | 0 € |
| Découverte | servicio alojado, para probar o para una flota pequeña | 0 €, sin tarjeta de crédito |
| Pro | servicio alojado, por consumo | 2 € por host al mes, 1,50 € con plan anual |
| Entreprise | Pro con soporte garantizado y contrato RGPD | Pro + 250 € al mes |

Cada plan se detalla en la página de [Precios](/es/pricing/) y las reglas contractuales en las [condiciones de venta](/es/terms/).

## La página Plan y facturación

**Ajustes › Plan y facturación** muestra:

- tu plan, el estado de la suscripción, el periodo en curso, el IVA aplicado y la retención elegida;
- **Límites y consumo**: hosts y dispositivos activos en la última hora, registros y trazas recibidos hoy, pruebas ejecutadas desde S33D, páginas de estado, explicaciones de este mes;
- **hosts rechazados** por un límite en las últimas 24 horas;
- la **estimación del periodo en curso**, calculada como la factura y, en Découverte, lo que costaría Pro este mes con tu consumo.

Solo el **propietario** del espacio de trabajo elige el plan y gestiona la facturación.

## Cuando se alcanza un límite de Découverte

HYPHA nunca cobra en silencio: un límite alcanzado rechaza lo que lo supera, lo notifica y no factura nada.

| Límite | Qué ocurre |
|---|---|
| 5 hosts activos | los hosts ya presentes conservan su sitio; un host más se rechaza y sus datos no se almacenan. Un host en silencio durante una hora libera su sitio. |
| 10 dispositivos o recursos en la nube | misma regla |
| 500 MB de registros y trazas al día | los envíos se rechazan hasta medianoche UTC; las líneas rechazadas se cuentan |
| 10 pruebas ejecutadas desde S33D, cada 5 minutos como máximo | se rechaza crear una prueba más; una prueba ejecutada por tus agentes no tiene límite |
| 30 explicaciones de IA al mes | disponibles de nuevo el día 1 del mes |
| 1 página de estado | se rechaza crear una página más |

Un banner de la interfaz y el mensaje devuelto al agente indican qué límite se ha alcanzado. El agente descarta entonces el envío rechazado sin almacenarlo, para no llenar su búfer.

Retención en Découverte: registros y trazas visibles durante 3 días, métricas 1 día a resolución completa y 30 días a resolución de 5 minutos.

## Pasar a Pro

1. **Ajustes › Plan y facturación › Elegir Pro**.
2. Elige facturación mensual (sin compromiso) o anual (un número de hosts comprometidos, pagado por adelantado).
3. Indica el correo de facturación, el país y, para una empresa, la razón social y el número de IVA intracomunitario.
4. El pago se hace en la página segura de Stripe. El plan se activa en cuanto Stripe confirma el pago.

## Cómo se factura Pro

- **Hosts por consumo real**, contados por horas, no por el pico: un host presente medio mes cuenta como medio host-mes.
- **Dispositivos de red y recursos en la nube**: 0,50 € sin IVA cada uno al mes, contados también por horas.
- **Registros y trazas**: 10 GB de registros y 5 GB de trazas incluidos por host y mes, agrupados en todo el espacio de trabajo; por encima, 0,10 € sin IVA por GB recibido.
- **Retención ampliada** (opción): 30 días (+0,05 € sin IVA por GB recibido) o 90 días (+0,15 € sin IVA por GB recibido), para los registros y trazas recibidos a partir del día de la elección.
- **Pruebas ejecutadas desde S33D**: 50 pruebas incluidas; por encima, 1 € sin IVA por cada 10 000 ejecuciones.
- El periodo mensual va del día 1 al último día del mes. El consumo se envía a Stripe cada hora; la factura del mes recoge el total.
- **Anual**: los hosts comprometidos se pagan por adelantado (18 € sin IVA por host y año); las horas que superan el compromiso siguen el precio mensual.

## IVA y facturas

- Los precios no incluyen IVA. IVA francés del 20 %.
- Una empresa de otro país de la Unión Europea con un número de IVA válido (comprobado por Stripe con VIES): inversión del sujeto pasivo, indicada al pie de la factura.
- Facturas y método de pago: el botón **Pago y facturas**, que abre el portal de Stripe.
- HYPHA nunca ve tus datos bancarios.

## Descuentos

- Organizaciones sin ánimo de lucro, educación, investigación: −50 % en los hosts de Pro, previa solicitud a S33D con justificante; S33D aplica el descuento a tu espacio de trabajo.
- Administraciones locales: precio de Pro, con posibilidad de pago mediante mandato administrativo público francés.

## Cambiar o parar

- **Pasar a Entreprise**: se añade la cuota mensual de 250 € sin IVA, prorrateada en el mes en curso. **Volver a Pro** la elimina con un abono prorrateado.
- **Volver a Découverte**: la suscripción termina al final del periodo en curso (o del compromiso anual). El consumo del periodo se factura igualmente y después se aplican los límites de Découverte.
