---
id: status-pages
path: /pt/docs/status-pages/
title: Páginas de estado públicas
nav: Páginas de estado
section: Alertar e agir
order: 45
updated: 2026-11-19
description: Publicar uma página de estado com o HYPHA: componentes retirados de monitores, testes sintéticos e SLO, disponibilidade a 90 dias, incidentes e inatividades programadas.
lead: Uma página pública que se mantém atualizada sozinha, sem nunca mostrar o nome de uma máquina nem um valor interno.
---
{{video:6-tableaux-et-statut}}

## Criar uma página

**Definições › Páginas de estado** (função de administrador):

1. um título, uma descrição e um endereço curto (`slug`);
2. componentes, escolhidos entre monitores, testes sintéticos, SLO e anfitriões, organizados em grupos;
3. publicação.

A página fica em `https://hypha.s33d.fr/status/?p=<slug>`. Segue o tema claro ou escuro do visitante.

## O que mostra

- Uma faixa geral: operacional, degradado, falha parcial, falha grave, manutenção.
- Cada componente e a sua barra dos últimos 90 dias; ao passar o rato sobre um dia, aparece a sua disponibilidade.
- Incidentes em curso e depois o historial de 90 dias, com as suas atualizações públicas.
- Inatividades programadas ativas e as dos próximos 7 dias.

## Como o estado é calculado

| Origem | Regra |
|---|---|
| Monitor | OK: operacional · aviso: degradado · alerta: falha parcial, ou falha grave na prioridade P1 |
| Inatividade programada ativa | manutenção |
| Teste sintético | o seu último resultado |
| SLO | objetivo falhado: falha parcial |

A disponibilidade diária é calculada como um SLO de monitor. A página fica em cache durante 30 segundos. Não expõe nenhum nome de anfitrião, valor nem consulta: só os nomes de componentes que escolheu.

O número de páginas depende da fórmula: consulte os [preços](/pt/pricing/).
