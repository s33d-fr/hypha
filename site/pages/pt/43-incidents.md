---
id: incidents
path: /pt/docs/incidents/
title: Incidentes e análises post-mortem
nav: Incidentes
section: Alertar e agir
order: 43
updated: 2026-11-19
description: Declarar e acompanhar um incidente no HYPHA, manter a sua cronologia, informar o público e depois pedir à IA da S33D que redija a análise post-mortem.
lead: Declarar, acompanhar, resolver, aprender. A cronologia preenche-se sozinha e a IA escreve o primeiro rascunho da análise post-mortem.
---
## Declarar um incidente

- A partir da vista Problemas: **Abrir um incidente** sobre um alerta. O título, a gravidade (tirada da prioridade) e a ligação ao monitor ficam preenchidos, e a cronologia começa com o historial do grupo.
- A partir da página **Incidentes**: título, gravidade de 1 a 5, responsável, impacto nos clientes.

Cada incidente recebe um número dentro do espaço de trabalho.

## Acompanhar

- O **estado** e a **gravidade** podem ser alterados; cada alteração entra na cronologia.
- **Cronologia**: notas da equipa, atualizações públicas e, enquanto o incidente estiver aberto, todas as mudanças de estado dos monitores associados.
- **Ligações** a monitores, anfitriões, serviços.
- **Gráficos** dos monitores associados durante a duração do incidente.
- **Notificações**: a criação e as mudanças de estado vão para os canais de incidentes do espaço de trabalho.

## Informar o público

Associe o incidente a uma ou mais [páginas de estado](/pt/docs/status-pages/): o seu título, estado e atualizações públicas aparecem lá, sem qualquer dado interno.

## A análise post-mortem

Separador **Post-mortem**, botão **Redigir com a IA**. O HYPHA reúne a cronologia, os alertas associados e os registos de erro dos anfitriões em causa durante o incidente, e depois o modelo da S33D escreve em Markdown:

- resumo, impacto, cronologia;
- causa raiz;
- o que funcionou, o que não funcionou;
- ações, em tabela: ação, responsável, data-limite.

O texto continua editável. A redação fica registada na cronologia. O número de rascunhos de IA depende da fórmula: consulte os [preços](/pt/pricing/).
