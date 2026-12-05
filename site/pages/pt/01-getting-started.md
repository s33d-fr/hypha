---
id: getting-started
path: /pt/docs/getting-started/
title: Começar com o HYPHA
nav: Começar
section: Começar
order: 2
updated: 2026-11-19
description: Criar uma conta HYPHA, instalar o primeiro agente e receber o primeiro alerta, em dez minutos.
lead: Uma conta, um agente, e os primeiros dados chegam em menos de um minuto. Conte com dez minutos.
---
## 1. Criar uma conta

1. Abra [hypha.s33d.fr](https://hypha.s33d.fr) e escolha **Iniciar sessão**.
2. Inicie sessão com a sua conta S33D ou crie uma: endereço de correio eletrónico, ou conta Google, Microsoft, Apple, Facebook ou GitHub.
3. No primeiro início de sessão, o HYPHA cria o seu **espaço de trabalho** na fórmula Découverte, gratuita e sem cartão de crédito.

Um novo espaço de trabalho vem com:

- um canal de notificação por correio eletrónico para o endereço da sua conta;
- seis monitores associados a esse canal: anfitrião sem comunicar, disco quase cheio, memória saturada, unidade systemd em falha, serviço Windows parado, certificado perto de expirar (os nomes estão por agora em francês; mude-os como quiser).

É avisado de uma avaria comum sem configurar nada.

> Os seus dados têm de ficar nas suas instalações? Instale o mesmo software no seu servidor: consulte [Alojamento próprio](/pt/docs/self-hosting/).

## 2. Instalar o agente

Abra **Definições › Instalar o agente**. A página indica o comando para o seu sistema e pode criar a chave de ingestão por si (botão **Criar uma chave e inseri-la**).

No Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

No Windows, numa PowerShell executada como administrador:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Pormenores por sistema: [Linux](/pt/docs/agent-linux/), [Windows](/pt/docs/agent-windows/), [macOS](/pt/docs/agent-macos/), [Docker](/pt/docs/agent-docker/), [Kubernetes](/pt/docs/kubernetes/).

## 3. Ver os seus dados

Em menos de um minuto, o anfitrião aparece em **Infraestrutura**. A visão geral mostra as suas métricas; a página do anfitrião mostra os processos, registos, verificações e inventário.

Enquanto nenhum agente estiver ligado, a visão geral mostra três passos para o guiar.

## 4. Receber um alerta

Os seis monitores predefinidos já vigiam o anfitrião. Para ir mais longe:

- **Monitores › Novo monitor › A partir de um modelo** propõe mais de 90 modelos: CPU, memória, disco cheio em 48 h, certificados, bases de dados, clouds, Kubernetes;
- **Definições › Canais de notificação** acrescenta Slack, Teams, Telegram, Discord, PagerDuty, um webhook e outros canais;
- o botão **Enviar um teste** de cada canal verifica se chega ao destino.

## 5. Convidar a sua equipa

**Definições › Membros** convida uma pessoa por endereço de correio eletrónico, com uma função: só leitura, membro, administrador ou proprietário. O convite fica ativo no primeiro início de sessão da pessoa. Consulte [Contas e funções](/pt/docs/accounts-and-roles/).

## Passos seguintes

- Ligar o software do anfitrião: [Integrações](/pt/docs/integrations/) e [Bases de dados](/pt/docs/databases/).
- Monitorizar dispositivos de rede: [SNMP](/pt/docs/snmp/).
- Ler uma conta AWS, Azure, Google Cloud, OVHcloud ou Scaleway: [Clouds](/pt/docs/cloud/).
- Compreender uma avaria e repará-la: [Explicar e reparar](/pt/docs/explain-and-repair/).
