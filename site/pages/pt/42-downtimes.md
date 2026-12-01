---
id: downtimes
path: /pt/docs/downtimes/
title: Inatividade programada
nav: Inatividade programada
section: Alertar e agir
order: 42
updated: 2026-11-19
description: Colocar monitores, anfitriões ou etiquetas em inatividade programada no HYPHA, uma só vez ou segundo um horário, sem perder o historial.
lead: Durante uma inatividade programada, o HYPHA continua a avaliar e a registar, mas não notifica ninguém.
---
## O que faz uma inatividade programada

- Os monitores abrangidos são avaliados e os seus estados registados; nenhuma notificação sai.
- Os grupos em causa levam a marca «inatividade programada» na vista Problemas.
- No fim, um grupo que continue fora de OK notifica normalmente, uma só vez.
- Um evento marca o início e o fim.
- Numa página de estado, um componente em inatividade programada di-lo.

## Âmbito

- **Monitores**: uma lista, ou todos.
- **Etiquetas**: o grupo ou o anfitrião tem de levar todas as etiquetas indicadas (`env:preprod`, `role:db`).
- **Grupos**: grupos específicos (`host:web-02`).

## Duração e recorrência

- Uma só vez: agora durante uma duração (1 h, 4 h, 1 dia, ou personalizada), ou entre duas datas.
- Todos os dias, todas as semanas (dias escolhidos) ou todos os meses (dia do mês), a uma hora dada, durante uma duração, no fuso horário escolhido, até uma data de fim opcional.

## Onde a definir

- Página **Inatividade programada**: lista (as ativas primeiro), criação com uma pré-visualização dos monitores afetados.
- Uma página de anfitrião: **Colocar em inatividade programada** (1 h, 4 h, 1 dia, personalizada).
- Uma página de monitor e uma linha da vista Problemas.
- Através da API: `POST /api/v1/downtimes` com `{"duration_s": 3600, …}` começa de imediato (consulte [API](/pt/docs/api/)).
