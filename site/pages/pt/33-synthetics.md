---
id: synthetics
path: /pt/docs/synthetics/
title: Testes sintéticos
nav: Testes sintéticos
section: Observar
order: 33
updated: 2026-11-19
description: Testes sintéticos do HYPHA: HTTP, TCP, TLS, DNS, ICMP, percursos em vários passos, SMTP, IMAP, ida e volta de correio e DNS de correio, a partir da S33D ou dos seus agentes.
lead: O HYPHA exercita os seus sítios, API e correio a intervalos regulares, a partir da S33D ou do interior da sua rede.
---
## Tipos de teste

| Tipo | O que verifica |
|---|---|
| `http` | estado esperado, texto esperado, duração, redirecionamentos, expiração do certificado |
| `multistep` | um percurso de vários pedidos, com asserções e variáveis extraídas de um passo para o seguinte |
| `tcp` | uma porta está aberta |
| `ssl` | o certificado apresentado (cadeia, nome, expiração), incluindo atrás de STARTTLS (SMTP, IMAP, POP3) |
| `dns` | a resposta para um registo (tipo, servidor consultado, valor esperado) |
| `icmp` | resposta a um ping |
| `smtp`, `imap` | banner, capacidades, STARTTLS ou TLS consoante a porta, certificado |
| `mail_roundtrip` | envio autenticado e depois obtenção por IMAP da mensagem; ou através de um eco externo cujo relatório SPF e DKIM é lido |
| `mail_dns` | MX, SPF (único, qualificador final, 10 consultas no máximo), DMARC, DKIM para os seletores indicados, listas de bloqueio |

Intervalo: 30 segundos a 24 horas; 5 minutos no mínimo para `mail_roundtrip` e `mail_dns`.

## Asserções

Os testes `http`, `ssl` e cada passo de um `multistep` aceitam asserções:

| Asserção | Exemplo |
|---|---|
| `status` | igual a 200 |
| `header` | `content-type` contém `json` |
| `body_contains` | o corpo contém `Order confirmed` |
| `json_path` | `$.stock` superior a 0 |
| `latency_ms` | inferior a 800 |

Operadores: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Percursos em vários passos

Cada passo pode extrair um valor (`json_path`, cabeçalho ou expressão regular) e reutilizá-lo mais tarde como `{{name}}` no endereço, nos cabeçalhos ou no corpo. Exemplo: obter um token e chamar depois a API com ele. O resultado detalha a duração, o estado e as asserções de cada passo.

## Localizações

- **S33D**: o teste executa-se a partir dos servidores da S33D, apenas para endereços públicos.
- **Os seus agentes** (localização privada): o teste executa-se a partir da rede de um anfitrião, endereços internos incluídos. Ative `synthetics.enabled: true` no agente; este recebe os seus testes pelo canal de controlo e devolve os resultados. `max_concurrent` limita os testes simultâneos (4 por omissão).

Um teste pode executar-se a partir de várias localizações; a página do teste mostra os resultados por localização, e o monitor pode alertar apenas a partir de um dado número de localizações em falha. Os testes `mail_roundtrip` e `mail_dns` só se executam a partir da S33D.

## Correio

Para um correio monitorizado de ponta a ponta:

1. `smtp` em cada MX (porta 25) e na submissão (587);
2. `imap` na 993;
3. `ssl` com STARTTLS para a expiração do certificado;
4. `mail_roundtrip`: uma caixa de correio dedicada envia a si própria uma mensagem e obtém-na; cada execução só apaga a sua própria mensagem;
5. `mail_dns` em cada um dos seus domínios: SPF, DMARC, DKIM e listas de bloqueio.

A palavra-passe de uma caixa de correio de teste é devolvida ocultada pela API e nunca mostrada.

## Alertas

O modelo **Teste sintético em falha** alerta após N falhas consecutivas (2 por omissão). Os certificados recolhidos pelos testes também aparecem na página **Certificados**.

## O que as fórmulas contam

Os testes executados a partir da S33D são contados por fórmula; os testes executados a partir dos seus agentes nunca são limitados. Consulte os [preços](/pt/pricing/).
