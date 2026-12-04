---
id: billing
path: /pt/docs/plans-and-billing/
title: Fórmulas, limites e faturação
nav: Fórmulas e faturação
section: Administrar
order: 51
updated: 2026-11-19
description: Escolher e alterar uma fórmula HYPHA, compreender os limites da Découverte, a faturação por consumo da Pro, o compromisso anual, o IVA, as faturas e o regresso à Découverte.
lead: A página Definições › Fórmula e faturação mostra a sua fórmula, os seus limites, o seu consumo e a estimativa do período. Os preços estão na página Preços.
---
{{video:7-formule-et-consommation}}

## Fórmulas em resumo

| Fórmula | Para | Preço sem IVA |
|---|---|---|
| Libre | alojamento próprio, sem limite | 0 € |
| Découverte | serviço alojado, para experimentar ou para uma pequena frota | 0 €, sem cartão de crédito |
| Pro | serviço alojado, por consumo | 2 € por anfitrião por mês, 1,50 € numa fórmula anual |
| Entreprise | Pro com suporte garantido e contrato RGPD | Pro + 250 € por mês |

Cada fórmula é detalhada na página [Preços](/pt/pricing/), e as regras contratuais nas [condições de venda](/pt/terms/).

## A página Fórmula e faturação

**Definições › Fórmula e faturação** mostra:

- a sua fórmula, o estado da subscrição, o período em curso, o IVA aplicado, a retenção escolhida;
- **Limites e consumo**: anfitriões e dispositivos ativos na última hora, registos e rastreios recebidos hoje, testes executados a partir da S33D, páginas de estado, explicações deste mês;
- os **anfitriões recusados** por um limite nas últimas 24 horas;
- a **estimativa do período em curso**, calculada como a fatura e, na Découverte, o que a Pro custaria este mês com o seu consumo.

Só o **proprietário** do espaço de trabalho escolhe a fórmula e gere a faturação.

## Quando um limite da Découverte é atingido

O HYPHA nunca cobra em silêncio: um limite atingido recusa o que o ultrapassa, comunica-o e não fatura nada.

| Limite | O que acontece |
|---|---|
| 5 anfitriões ativos | os anfitriões já presentes mantêm o seu lugar; mais um anfitrião é recusado e os seus dados não são armazenados. Um anfitrião silencioso durante uma hora liberta o seu lugar. |
| 10 dispositivos ou recursos cloud | mesma regra |
| 500 MB de registos e rastreios por dia | os envios são recusados até à meia-noite UTC; as linhas recusadas são contadas |
| 10 testes executados a partir da S33D, de 5 em 5 minutos no máximo | a criação de mais um teste é recusada; um teste executado pelos seus agentes não é limitado |
| 30 explicações de IA por mês | disponíveis de novo no dia 1 do mês |
| 1 página de estado | a criação de mais uma página é recusada |

Uma faixa na interface e a mensagem devolvida ao agente indicam qual o limite atingido. O agente descarta então o envio recusado sem o armazenar, para não encher o seu buffer.

Retenção na Découverte: registos e rastreios visíveis durante 3 dias, métricas 1 dia em resolução total e 30 dias em resolução de 5 minutos.

## Passar para a Pro

1. **Definições › Fórmula e faturação › Escolher a Pro**.
2. Escolha a faturação mensal (sem compromisso) ou anual (um número de anfitriões comprometidos, pago antecipadamente).
3. Indique o correio eletrónico de faturação, o país e, para uma empresa, a denominação social e o número de IVA da UE.
4. O pagamento faz-se na página segura da Stripe. A fórmula ativa-se assim que a Stripe confirma o pagamento.

## Como a Pro é faturada

- **Anfitriões ao consumo real**, contados à hora, não ao pico: um anfitrião presente meio mês conta como meio anfitrião-mês.
- **Dispositivos de rede e recursos cloud**: 0,50 € sem IVA cada por mês, contados também à hora.
- **Registos e rastreios**: 10 GB de registos e 5 GB de rastreios incluídos por anfitrião por mês, em conjunto para todo o espaço de trabalho; para além disso, 0,10 € sem IVA por GB recebido.
- **Retenção alargada** (opção): 30 dias (+0,05 € sem IVA por GB recebido) ou 90 dias (+0,15 € sem IVA por GB recebido), para os registos e rastreios recebidos a partir do dia da escolha.
- **Testes executados a partir da S33D**: 50 testes incluídos; para além disso, 1 € sem IVA por 10 000 execuções.
- O período mensal vai do dia 1 ao último dia do mês. O consumo é enviado à Stripe de hora a hora; a fatura do mês toma o total.
- **Anual**: os anfitriões comprometidos são pagos antecipadamente (18 € sem IVA por anfitrião por ano); as horas para além do compromisso seguem o preço mensal.

## IVA e faturas

- Os preços não incluem IVA. IVA francês a 20 %.
- Uma empresa de outro país da União Europeia com um número de IVA válido (verificado pela Stripe no VIES): autoliquidação, indicada no fim da fatura.
- Faturas e meio de pagamento: o botão **Pagamento e faturas**, que abre o portal da Stripe.
- O HYPHA nunca vê os seus dados bancários.

## Descontos

- Associações sem fins lucrativos, ensino, investigação: −50 % nos anfitriões Pro, a pedido à S33D com comprovativo; a S33D aplica o desconto ao seu espaço de trabalho.
- Autarquias: preço Pro, pagamento por mandato administrativo público francês possível.

## Alterar ou parar

- **Passar para a Entreprise**: a mensalidade de 250 € sem IVA é acrescentada, proporcional ao mês em curso. **Voltar à Pro** retira-a com um crédito proporcional.
- **Voltar à Découverte**: a subscrição termina no fim do período em curso (ou do compromisso anual). O consumo do período continua a ser faturado e depois aplicam-se os limites da Découverte.
