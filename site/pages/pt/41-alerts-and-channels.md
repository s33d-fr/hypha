---
id: alerts
path: /pt/docs/alerts-and-channels/
title: Alertas, vista Problemas e canais de notificação
nav: Alertas e canais
section: Alertar e agir
order: 41
updated: 2026-11-21
description: "A vista Problemas do HYPHA, a confirmação, as prioridades, os escalonamentos e os treze canais de notificação: correio eletrónico, notificações push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Uma única lista do que está mal, ordenada por prioridade, e notificações que chegam ao lugar onde a equipa trabalha.
---
## A vista Problemas

No topo da barra lateral, **Problemas** lista todos os grupos de monitores do espaço de trabalho que não estão OK, ordenados por prioridade e depois por antiguidade. Uma contagem dos problemas não confirmados permanece visível na barra lateral.

Para cada linha: prioridade, estado, monitor, grupo, anfitrião, valor, duração em curso, confirmação, última notificação. Ações:

- **Confirmar**, com um comentário: as renotificações e os escalonamentos param; um regresso a OK apaga a confirmação. A seleção múltipla confirma em lote.
- **Explicar**: a IA da S33D descreve a causa provável (consulte [Explicar e reparar](/pt/docs/explain-and-repair/)).
- **Colocar em inatividade programada** (consulte [Inatividade programada](/pt/docs/downtimes/)).
- **Abrir um incidente**, preenchido previamente com o monitor, o grupo e o seu historial (consulte [Incidentes](/pt/docs/incidents/)).

Filtros: prioridade, estado, confirmado ou não, retido por uma inatividade programada ou por uma dependência, texto livre.

## Prioridades

| Prioridade | Cor | Utilização sugerida |
|---|---|---|
| P1 | vermelho | serviço em baixo para os clientes |
| P2 | laranja | avaria a agravar-se ou a atingir uma funcionalidade |
| P3 | amarelo | degradação a tratar no próprio dia |
| P4 | azul | a agendar |
| P5 | cinzento | informação |

## Canais de notificação

**Definições › Canais de notificação** (função de administrador). Cada canal tem um botão **Enviar um teste**.

| Canal | Definições |
|---|---|
| Correio eletrónico | um ou mais endereços; mensagem HTML simples com o estado, o valor, o limiar, a ligação ao monitor e à explicação, e as últimas linhas de registo do anfitrião |
| Notificações push | todos os membros do espaço de trabalho ou membros selecionados; notificação nos telemóveis e computadores que ativaram, com a ligação ao problema e à sua explicação, e um botão **Confirmar** (consulte [Aplicação móvel](/pt/docs/mobile-app/)) |
| Webhook | endereço e cabeçalhos; corpo JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | endereço do webhook de entrada |
| Telegram | token do bot e identificador da conversa |
| ntfy | servidor, tópico, token opcional |
| PagerDuty | chave de encaminhamento (Events API v2): disparar e depois resolver |
| Opsgenie | chave de API e região (UE ou EUA): criar e depois fechar |
| GLPI | endereço da API REST, token de aplicação e token de API de um utilizador: pedido aberto no alerta, resolvido na recuperação (ver abaixo) |

Cada envio tem 10 segundos para ter êxito e duas novas tentativas. Os segredos de um canal (tokens, chaves, cabeçalhos) nunca voltam a ser mostrados.

As notificações por SMS, previstas para as fórmulas Pro e Entreprise (0,10 € sem IVA cada), ainda não estão abertas.

### Canal GLPI

Um alerta abre um pedido no [GLPI](https://glpi-project.org) através da sua API REST (`apirest.php`); a recuperação resolve-o.

- **Alerta** (ALERT, WARN, sem dados): é aberto um pedido, intitulado com o monitor e o grupo seguidos de uma referência estável (`[HYPHA-1a2b3c4d5e]`); a sua urgência segue a prioridade do monitor (P1 muito alta a P5 muito baixa). Enquanto esse pedido não for resolvido, os lembretes, os escalonamentos e os agravamentos acrescentam-lhe um **acompanhamento** em vez de abrirem outro pedido.
- **Recuperação**: um acompanhamento «recuperado» e depois uma **solução**: o pedido passa a «Resolvido» (o encerramento fica com o GLPI e a sua regra de aprovação).
- **Enviar um teste**: um pedido aberto e resolvido logo a seguir.

Definições: o endereço (`https://your-glpi/apirest.php`, ou o endereço do GLPI, completado automaticamente), o **token de aplicação** (Setup › General › API: ativar a API REST e depois um cliente de API com o seu token) e um **token de API de utilizador** (Preferences › Remote access keys), de preferência uma conta de serviço com o perfil Technician (autorizada a criar pedidos e a acrescentar acompanhamentos e soluções). Opcionais: tipo (incidente ou pedido), entidade, categoria ITIL, origem do pedido (IDs numéricos do GLPI). A API é acedida apenas com tokens: sem nome de utilizador nem palavra-passe. Uma sessão é aberta e depois fechada a cada envio. Um GLPI numa rede privada só é alcançado quando o espaço de trabalho permite alvos privados (alojamento próprio).

Testado com o GLPI 12.0.2 (imagem oficial, MariaDB 11.4): pedido aberto com urgência «muito alta» para um monitor P1, acompanhamento acrescentado pelo lembrete, acompanhamento e solução na recuperação (estado «Resolvido»), teste do canal, token rejeitado (o erro `ERROR_GLPI_LOGIN_USER_TOKEN` mostrado tal como está).

## Escalonamentos

Nas opções de um monitor: se um grupo continuar fora de OK e não confirmado após um prazo (por exemplo 15 minutos), o HYPHA notifica outros canais, com a sua própria mensagem. Vários passos podem suceder-se.

## Relatórios agendados

**Definições › Relatórios** envia por correio eletrónico, no horário escolhido:

- um **resumo**: disponibilidade dos anfitriões, alertas por prioridade, monitores mais ruidosos, duração dos problemas, SLO, incidentes, anfitriões que apareceram ou desapareceram, atualizações de segurança pendentes, certificados a renovar nos próximos 30 dias;
- o **estado dos SLO**;
- um **painel** apresentado como valores e pequenos gráficos.

Cada relatório tem uma pré-visualização e um botão de envio imediato.
