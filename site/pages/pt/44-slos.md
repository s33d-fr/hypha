---
id: slos
path: /pt/docs/slos/
title: Objetivos de nível de serviço (SLO)
nav: SLO
section: Alertar e agir
order: 44
updated: 2026-11-19
description: Definir SLO no HYPHA, a partir de um monitor ou de duas consultas de métricas, e acompanhar o orçamento de erros e a taxa de consumo.
lead: Um objetivo numérico, um orçamento de erros e um alerta quando se esgota depressa demais.
---
## Duas formas de medir

- **A partir de um monitor**: a parte do tempo em que esteve OK. Um aviso ou a ausência de dados contam como OK, um alerta como mau. O tempo anterior à criação do monitor não é contado.
- **A partir de duas consultas**: a razão entre «bons» e «total», por exemplo pedidos sem erro sobre todos os pedidos. Sem nenhum pedido na janela, o SLI é de 100 %.

Definições: objetivo (por exemplo 99,9 %), limiar de aviso opcional, janela de 7, 30 ou 90 dias.

## O que o HYPHA calcula

- **SLI**: o valor medido na janela.
- **Orçamento de erros restante**: (SLI − objetivo) ÷ (100 − objetivo), em percentagem.
- **Taxa de consumo** em 1 hora e em 6 horas: 1 significa que o orçamento se esgota exatamente no fim da janela.
- **Estado**: bom, aviso, objetivo falhado.

Uma página de SLO traça o SLI cumulativo com a linha do objetivo. O widget de painel `slo` e o relatório «SLO» reutilizam estes valores.

## Alertas

Um monitor `slo` alerta quando o orçamento restante desce abaixo de um limiar, ou quando a taxa de consumo ultrapassa um limiar em 1 h ou 6 h. Um SLO também pode ser um componente de uma [página de estado](/pt/docs/status-pages/): um objetivo falhado aparece lá como «falha parcial».
