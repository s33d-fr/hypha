---
id: accounts
path: /pt/docs/accounts-and-roles/
title: Contas, funções, chaves e registo de auditoria
nav: Contas e funções
section: Administrar
order: 50
updated: 2026-11-19
description: Gerir os membros de um espaço de trabalho HYPHA, as suas funções, as chaves de ingestão e de aplicação, e o registo de auditoria.
lead: Quatro funções, dois tipos de chaves e um registo de cada alteração.
---
## Espaços de trabalho e início de sessão

- Em hypha.s33d.fr, inicia sessão com uma conta S33D (início de sessão único). Uma conta pode pertencer a vários espaços de trabalho; o seletor no topo do ecrã alterna entre eles.
- Em alojamento próprio, as contas são locais (nome de utilizador e palavra-passe), e pode acrescentar-se um início de sessão OpenID Connect.
- Uma sessão dura 7 dias.

## Funções

| Função | Pode |
|---|---|
| Só leitura (`viewer`) | ver tudo, pedir uma explicação |
| Membro (`member`) | também: monitores, painéis, inatividades programadas, incidentes, vistas, testes sintéticos, SLO, relatórios, propor uma ação |
| Administrador (`admin`) | também: canais, chaves, membros, ocultação de registos, frota, aprovação de ações, páginas de estado, partilha pública de painéis |
| Proprietário (`owner`) | tudo; só um proprietário pode nomear outro proprietário |

## Convidar

**Definições › Membros**: um endereço de correio eletrónico e uma função. O convite fica ativo quando a pessoa inicia sessão com esse endereço. Um administrador pode alterar uma função ou remover um membro a qualquer momento.

## Chaves

**Definições › Chaves de API**:

| Chave | Serve para | Cabeçalho |
|---|---|---|
| Ingestão | enviar dados: agentes, OpenTelemetry | `X-Hypha-Api-Key` (ou `Authorization: Bearer` para OTLP) |
| Aplicação | chamar a API da interface a partir de um script | `X-Hypha-App-Key` |

- Uma chave começa por `hph_`, seguido de 40 carateres. É mostrada uma única vez, na criação: o HYPHA só conserva a sua impressão digital.
- Uma chave de aplicação atua com a função da pessoa que a criou.
- Uma chave de ingestão não abre a API da interface.
- Uma chave é revogada com um clique; os agentes que a usam são recusados de imediato. Para a substituir, crie a nova, instale-a (`HYPHA_FORCE_CONF=1` ao reinstalar) e revogue depois a antiga.

## Registo de auditoria

**Definições › Auditoria** (administrador): toda a escrita feita através da interface ou da API fica registada: criação, alteração, eliminação, confirmação, inatividade programada, aprovação ou rejeição de uma ação, envio de teste, rotação de chaves, início de sessão, fim de sessão. Para cada uma: data, autor, objeto, resumo, estado antes e depois, endereço IP. Filtros por período, autor, tipo de objeto, ação e texto.

As entradas são conservadas durante 13 meses.

## Consumo

**Definições › Consumo** mostra, dia a dia, as linhas de registo e o seu volume, os pontos de métricas, os spans, os eventos RUM e as verificações recebidos, bem como o número de anfitriões, dispositivos e séries, e os serviços mais ruidosos. Consulte também [Fórmulas e faturação](/pt/docs/plans-and-billing/).

## Perfil

**Definições › Perfil**: a sua conta, o seu espaço de trabalho, o seu alojamento e as suas preferências de língua (francês ou inglês) e de tema (escuro ou claro), guardadas no navegador.
