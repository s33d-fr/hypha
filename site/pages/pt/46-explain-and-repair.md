---
id: explain
path: /pt/docs/explain-and-repair/
title: Explicação de avarias e reparação com um clique
nav: Explicar e reparar
section: Alertar e agir
order: 46
updated: 2026-11-19
description: Como o HYPHA explica uma avaria com as suas provas, na sua língua, com o modelo de IA da S33D, e depois propõe uma ação nomeada que aprova com um clique e que o agente executa.
lead: O HYPHA diz-lhe o que se passa, a causa provável e as suas provas, a correção. Quando a correção é uma ação conhecida, propõe-na - uma pessoa aprova, o agente executa.
---
{{video:4-alerte-expliquee}}

## Explicar

O botão **Explicar** está num alerta (vista Problemas, visão geral, monitores), na página de um anfitrião, nos pormenores de uma linha de registo, num rastreio e num erro de aplicação.

O HYPHA reúne então, dentro do espaço de trabalho e para o objeto em causa:

- o anfitrião: sistema, núcleos, memória, etiquetas, último contacto;
- o monitor: consulta, limiares, estado, valor e as suas dez últimas alterações;
- as verificações do anfitrião que não estão OK;
- os seus registos dos últimos 30 minutos, erros primeiro, mensagens repetidas agrupadas;
- os seus eventos das últimas 24 horas;
- as suas métricas dos últimos 30 minutos, resumidas (CPU, memória, carga, discos, swap, rede);
- os seus processos mais exigentes;
- para um rastreio, os spans de erro e o caminho crítico.

O modelo responde em quatro partes: **O que se passa**, **Causa provável** (com as suas provas: uma linha de registo, um valor medido), **Correção** (comandos para o sistema do anfitrião), **Evitar que se repita**. Não deve inventar nada; se as provas não bastarem, di-lo e indica o que verificar. O painel mostra também o modelo utilizado, a duração e o contexto lido.

### Onde o modelo é executado

- **Serviço alojado**: nos servidores GPU da S33D, em França. Os dados enviados ao modelo não vão para nenhum terceiro.
- **Alojamento próprio**: no seu próprio servidor de modelos de tipo Ollama (`HYPHA_LLM_URL`). Sem servidor de modelos, o botão não aparece.

Limite: 60 explicações por hora por espaço de trabalho; o número mensal depende da fórmula (consulte os [preços](/pt/pricing/)).

## Reparar com um clique

O HYPHA relê a parte **Correção**. Se encontrar uma ação que conheça (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), propõe-a como um botão, por exemplo «Reiniciar shop-worker.service em web-01», com duas condições: o agente do anfitrião aceita essa ação e a unidade ou o serviço existe no anfitrião.

1. Um clique abre uma confirmação: ação, anfitrião, motivo.
2. Se for administrador, a ação é criada e aprovada no mesmo passo. Caso contrário, aguarda a aprovação de um administrador em **Definições › Ações**.
3. O agente recebe-a pelo seu canal de controlo, verifica se é permitida, executa-a e devolve depois o código de saída e a saída.
4. O acompanhamento é em direto: pendente, enviada, em execução, concluída com êxito ou falhada. O agente envia de imediato o estado da unidade.

Uma ação não aprovada expira ao fim de uma hora; uma ação aprovada que o agente não tenha recolhido expira ao fim de 10 minutos. Tudo vai para o [registo de auditoria](/pt/docs/accounts-and-roles/#audit-log).

## O que o agente aceita

As ações estão **desativadas por omissão**. Em cada anfitrião, é você que decide:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Nenhum comando livre: só ações nomeadas (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Uma ação fora da lista, um serviço proibido ou uma ação expirada são recusados pelo agente, com o motivo.
- O próprio serviço do agente nunca é tocado.
- Um script é designado pelo seu nome; o seu caminho vem da configuração do agente, nunca do servidor. Executa-se sem argumentos, a sua saída está limitada a 64 KiB.
- Num contentor, as ações sobre os serviços do anfitrião não estão disponíveis.

Uma ação também pode ser proposta à mão, através do formulário de proposta (ação, unidade ou script, motivo) ou da [API](/pt/docs/api/). O historial e as ações pendentes estão em **Definições › Ações**.
