---
id: slos
path: /es/docs/slos/
title: Objetivos de nivel de servicio (SLO)
nav: SLO
section: Alertar y actuar
order: 44
updated: 2026-11-19
description: Define SLO en HYPHA, a partir de un monitor o de dos consultas de métricas, y sigue el presupuesto de errores y la tasa de consumo.
lead: Un objetivo numérico, un presupuesto de errores y una alerta cuando se agota demasiado deprisa.
---
## Dos formas de medir

- **A partir de un monitor**: la proporción de tiempo que estuvo en OK. Un aviso o la ausencia de datos cuentan como OK, una alerta como mala. El tiempo anterior a la creación del monitor no se cuenta.
- **A partir de dos consultas**: la proporción entre «buenas» y «totales», por ejemplo peticiones sin error entre todas las peticiones. Sin ninguna petición en la ventana, el SLI es del 100 %.

Ajustes: objetivo (por ejemplo, 99,9 %), umbral de aviso opcional, ventana de 7, 30 o 90 días.

## Qué calcula HYPHA

- **SLI**: el valor medido en la ventana.
- **Presupuesto de errores restante**: (SLI − objetivo) ÷ (100 − objetivo), en porcentaje.
- **Tasa de consumo** en 1 hora y 6 horas: 1 significa que el presupuesto se agota exactamente al final de la ventana.
- **Estado**: bueno, aviso, objetivo incumplido.

Una página de SLO representa el SLI acumulado con la línea del objetivo. El widget de panel `slo` y el informe «SLO» reutilizan estos valores.

## Alertas

Un monitor `slo` alerta cuando el presupuesto restante cae por debajo de un umbral, o cuando la tasa de consumo supera un umbral en 1 h o 6 h. Un SLO también puede ser un componente de una [página de estado](/es/docs/status-pages/): un objetivo incumplido se muestra allí como «interrupción parcial».
