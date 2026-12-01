---
id: logs
path: /pt/docs/logs/
title: Registos
nav: Registos
section: Observar
order: 31
updated: 2026-11-19
description: Recolher, pesquisar e controlar registos no HYPHA: sintaxe de pesquisa, facetas, padrões, acompanhamento em direto, filtros de exclusão, análise à chegada, ocultação, métricas baseadas em registos.
lead: Todos os registos da frota num só lugar, pesquisados numa só linha, analisados e ocultados à chegada, com controlo sobre o seu volume.
---
## De onde vêm os registos

- **Linux**: o diário do systemd e os ficheiros declarados em `logs.files`.
- **Windows**: registos de eventos (Sistema e Aplicação por omissão; outros canais e filtros: consulte [Windows](/pt/docs/windows/)).
- **Aplicações**: OpenTelemetry (`/v1/logs`), diretamente ou através do relé do agente.
- Uma linha JSON é descodificada pelo agente: `message` ou `msg`, `level` ou `severity`, o resto como atributos.

Consulte a [configuração dos registos](/pt/docs/configuration/#logs).

{{video:2-journaux}}

## Pesquisa

| Sintaxe | Efeito |
|---|---|
| `timeout connection` | linhas que contêm ambas as palavras (E implícito, sem distinção de maiúsculas) |
| `"exact phrase"` | a frase tal como está |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | igualdade de campo; `service:shop*` para um prefixo |
| `@http.status_code:502` | valor de atributo |
| `-service:sshd` | exclusão |
| `status:error OR status:critical` | um ou outro |

Estados: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

A página mostra o histograma por estado e as facetas: estado, serviço, anfitrião, origem e, quando presentes, código HTTP e método. Um clique num valor acrescenta-o à consulta.

- **Direto**: novas linhas chegam de 2 em 2 segundos.
- **Contexto**: as linhas do mesmo anfitrião e serviço em redor de uma linha.
- **Padrões**: mensagens semelhantes agrupadas em modelos (números, identificadores, endereços, caminhos substituídos), contadas, com a sua parte e os seus estados. Um clique filtra pelo padrão.
- **Vistas**: uma pesquisa pode ser guardada e reencontrada no menu Vistas.
- **Explicar**: a partir dos pormenores de uma linha, a IA da S33D descreve o que se passa (consulte [Explicar e reparar](/pt/docs/explain-and-repair/)).

## Análise à chegada

O HYPHA analisa os formatos comuns em atributos, sem sobrescrever um atributo existente:

- registos de acesso do uvicorn, nginx e Apache (formato combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Uma linha info com um código HTTP de 500 ou mais torna-se um erro, de 400 ou mais um aviso. Um estado mais grave já definido nunca é rebaixado.

## Filtros de exclusão e amostragem

Os registos de acesso e as sondas de saúde representam muitas vezes a maior parte do volume. **Definições › Registos** mostra o volume por serviço e por anfitrião, e define filtros aplicados à chegada, antes da escrita:

- **Excluir**: as linhas que correspondem à consulta são descartadas.
- **Amostrar**: uma parte das linhas é conservada (por exemplo 10 %), sorteada de forma estável.
- O primeiro filtro que corresponder decide; reordene arrastando.
- Antes de guardar, a pré-visualização indica as linhas por hora em causa, a sua parte do total e cinco exemplos.
- Os erros e as linhas mais graves nunca são descartados pela amostragem, só por uma exclusão explícita sobre o estado.

A partir da página Registos, **Excluir estas linhas** preenche previamente um filtro com a consulta atual. As linhas descartadas não contam para o seu consumo.

## Ocultação de dados sensíveis

Aplicada à chegada, antes da escrita, à mensagem e aos atributos de texto. Os dados ocultados tornam-se `[masqué:<rule>]`.

| Regra | O que oculta | Estado num novo espaço de trabalho |
|---|---|---|
| `secrets` | Bearer tokens, `password=…`, chaves AWS, GitHub e Slack, chaves HYPHA, JWT, chaves privadas PEM | ativa |
| `credit_card` | números de cartão (verificação de Luhn) | proposta |
| `iban` | IBAN | proposta |
| `email` | endereços de correio eletrónico | proposta |
| `phone_fr` | números de telefone franceses | proposta |
| `ipv4_public` | endereços IPv4 públicos | proposta |
| `fr_nir` | números de segurança social franceses | proposta |

Um administrador ativa as regras e testa um texto de amostra em **Definições › Registos**.

## Métricas baseadas em registos

Uma consulta de registos pode alimentar uma métrica: uma contagem de linhas, ou a distribuição de um atributo (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), por grupo. Estas métricas são traçadas e alvo de alertas como quaisquer outras e subsistem depois de terminada a retenção dos registos.

## Erros de aplicações

Uma linha de erro que leve um rasto de pilha (Python, Java, Go, Node) ou atributos `error.kind` e `error.stack` alimenta a página **Erros**, com os erros dos rastreios e dos navegadores. Consulte [Rastreios](/pt/docs/traces/#error-tracking).

## Retenção

A retenção depende da fórmula: consulte os [preços](/pt/pricing/). Em alojamento próprio, é você que a define.
