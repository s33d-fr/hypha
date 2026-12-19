---
id: alerts
path: /pt/docs/alerts-and-channels/
title: Alertas, vista Problemas e canais de notificação
nav: Alertas e canais
section: Alertar e agir
order: 41
updated: 2026-12-19
description: "A vista Problemas do HYPHA, a confirmação, as prioridades, os escalonamentos, os canais de notificação (correio eletrónico, notificações push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) e as ferramentas de pedidos: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | ferramentas de pedidos, ligadas em Definições › Gestão de tickets (ver abaixo) |

Cada envio tem 10 segundos para ter êxito e duas novas tentativas. Os segredos de um canal (tokens, chaves, cabeçalhos) nunca voltam a ser mostrados.

As notificações por SMS, previstas para as fórmulas Pro e Entreprise (0,10 € sem IVA cada), ainda não estão abertas.

### Ferramentas de pedidos

Definições › **Gestão de tickets** liga o GLPI, o ServiceNow, o Jira (Cloud ou Data Center, incluindo o Jira Service Management), o iTop, o Znuny (ou o OTRS Community) e o Redmine. O HYPHA abre aí três tipos de pedidos:

- **Problemas**: a ferramenta é acrescentada como canal aos monitores que devem abrir pedidos. Um pedido por monitor e por grupo enquanto não estiver resolvido. Por predefinição, só um alerta abre um; a definição «Aviso e alerta» acrescenta os avisos e a ausência de dados.
- **Incidentes declarados**: a caixa **Incidentes** de uma ferramenta abre aí um pedido para cada incidente declarado (ver [Incidentes](/pt/docs/incidents/)), seja qual for a sua gravidade. Cada mudança de estado escreve aí uma nota; o incidente resolvido resolve o pedido. Os pedidos de um incidente são mostrados na sua página.
- **Manutenções**: com a caixa das manutenções, cada manutenção agendada torna-se uma **mudança** (ver [Inatividade programada](/pt/docs/downtimes/)), com a sua janela. Uma alteração escreve aí uma nota; o fim da janela ou a eliminação da manutenção fecha-a (ServiceNow e iTop: só uma nota, o fecho de uma mudança fica a cargo do seu processo de mudanças). Uma manutenção já terminada quando é criada não abre nada; uma manutenção recorrente abre uma só mudança.

O título leva uma referência estável (`[HYPHA-1a2b3c4d5e]`), escrita também no campo de correlação do ServiceNow e como etiqueta do Jira. As notificações seguintes (lembrete, escalonamento, instabilidade, repetição) escrevem uma nota no pedido aberto. Na recuperação, o HYPHA resolve o pedido e depois relê-o: uma resolução que a ferramenta não aplicou é mostrada como erro.

**Seguimento**: a cada dois minutos, o HYPHA relê cada pedido aberto. O número, o estado e a pessoa atribuída são mostrados no problema, no incidente e em Definições › Gestão de tickets. Um pedido fechado à mão na ferramenta nunca fecha o alerta; uma recuperação que não pôde ser transmitida é recuperada nesta releitura.

Nada se perde quando a ferramenta está inacessível: o pedido de envio aguarda na fila do HYPHA e é repetido após 1, 2, 5, 15, 30 e depois 60 minutos (ou após o prazo pedido pela ferramenta) durante 24 horas. Antes de cada criação, o HYPHA procura a referência na ferramenta: um envio interrompido após a criação retoma o pedido existente em vez de abrir um segundo. **Enviar um teste** abre um pedido, escreve nele uma nota e resolve-o logo a seguir.

| Ferramenta | Acesso | O que o HYPHA faz |
|---|---|---|
| GLPI | endereço da API REST (`apirest.php`), token de aplicação, token de API de um utilizador (Preferences › Remote access keys), de preferência uma conta de serviço com o perfil Technician | pedido (incidente ou requisição), acompanhamentos, solução (estado «Resolvido»); manutenção como mudança, resolvida no fim. Urgência segundo a prioridade do monitor. Opcionais: entidade, categoria ITIL, origem do pedido |
| ServiceNow | endereço da instância, conta e palavra-passe ou cliente OAuth; função itil | incidente, notas de trabalho, estado e código de resolução configuráveis (código vazio: um código ativo da instância); manutenção como pedido de mudança (`change_request`, tipo configurável), nota no fim |
| Jira | endereço do site, token de API (Cloud) ou token de acesso pessoal (Data Center), chave do projeto | pedido do tipo escolhido (tipos opcionais para incidentes e manutenções), comentários, transição para um estado concluído |
| iTop | endereço, conta com o perfil «REST Services User», organização, equipa e agente | pedido de utilizador (ou incidente, classe configurável), registo privado; na recuperação, atribuição à equipa e ao agente (o iTop não resolve um pedido novo) e depois resolução; manutenção como mudança normal, nota no fim, fecho deixado ao processo de mudanças |
| Znuny | endereço terminado em `/otrs`, agente e palavra-passe, utilizador cliente existente, serviço web importado do modelo GenericTicketConnectorREST | pedido na fila escolhida com um artigo interno, artigos internos depois, estado de fecho configurável («closed successful»); manutenção como pedido do tipo escolhido. As releituras passam por uma sessão do Znuny: a palavra-passe nunca aparece num endereço |
| Redmine | endereço, chave de API (serviço web REST ativado), projeto | tarefa do tracker escolhido, notas, estado fechado; manutenção como tarefa datada com a janela |

O GLPI, o iTop, o Znuny e o Redmine aceitam um endereço http para uma ferramenta da sua rede; o ServiceNow e o Jira exigem https. Uma ferramenta numa rede privada só é alcançada quando o espaço de trabalho permite alvos privados (alojamento próprio).

Testado em dezembro de 2026 com o Jira Cloud, uma instância de programador do ServiceNow (conta só com a função itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 e Redmine 6.1.7: em cada um, teste do canal, incidente declarado aberto e depois resolvido, manutenção aberta como mudança e depois fechada, atribuição feita na ferramenta e depois relida. Jira: um alerta real abriu um pedido em 30 segundos, e um pedido fechado à mão foi relido sem fechar o alerta. ServiceNow: «Solution provided» já não existe nessa instância; deixado vazio, o código de resolução é escolhido entre os códigos que a instância aceita.

## Escalonamentos

Nas opções de um monitor: se um grupo continuar fora de OK e não confirmado após um prazo (por exemplo 15 minutos), o HYPHA notifica outros canais, com a sua própria mensagem. Vários passos podem suceder-se.

## Relatórios agendados

**Definições › Relatórios** envia por correio eletrónico, no horário escolhido:

- um **resumo**: disponibilidade dos anfitriões, alertas por prioridade, monitores mais ruidosos, duração dos problemas, SLO, incidentes, anfitriões que apareceram ou desapareceram, atualizações de segurança pendentes, certificados a renovar nos próximos 30 dias;
- o **estado dos SLO**;
- um **painel** apresentado como valores e pequenos gráficos.

Cada relatório tem uma pré-visualização e um botão de envio imediato.
