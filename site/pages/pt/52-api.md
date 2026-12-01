---
id: api
path: /pt/docs/api/
title: API do HYPHA
nav: API
section: Administrar
order: 52
updated: 2026-11-19
description: "A API REST do HYPHA: autenticação por chave, receção de dados, OpenTelemetry, eventos de implementação, monitores, inatividades programadas, métricas, registos, ações."
lead: Tudo o que a interface faz passa por uma API JSON. Uma chave de aplicação basta para o automatizar.
---
## Autenticação

| Utilização | Chave | Cabeçalho |
|---|---|---|
| Ler e escrever como a interface | aplicação | `X-Hypha-App-Key: hph_…` |
| Enviar dados | ingestão | `X-Hypha-Api-Key: hph_…` (OTLP: também `Authorization: Bearer hph_…`) |

As chaves são criadas em **Definições › Chaves de API** (consulte [Contas e funções](/pt/docs/accounts-and-roles/#keys)). Uma chave de aplicação atua com a função do seu autor. Endereço de base: `https://hypha.s33d.fr/api/v1` (em alojamento próprio, o seu próprio endereço).

## Convenções

- Corpos e respostas em JSON; carimbos de data/hora em milissegundos Unix (`ts`, `from`, `to`). Sem `from` nem `to`, a última hora.
- Erro: um estado HTTP e `{"error": "short_code", "detail": "readable sentence"}`.
- Uma lista vazia devolve `[]`; um objeto fora do espaço de trabalho devolve 404 `not_found`.
- Paginação: `limit` (100 por omissão, 1000 no máximo) e `cursor` quando o volume o exige.
- Um limite da fórmula atingido devolve 402 `plan_limit` com o pormenor.

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" https://hypha.s33d.fr/api/v1/hosts
```

## Ler

| Rota | Devolve |
|---|---|
| `GET /hosts` | anfitriões, o seu estado e os seus valores nos últimos 2 minutos (`?q=`, `?tag=key:value`) |
| `GET /hosts/{id}` | um anfitrião, o seu agente, as suas últimas verificações |
| `GET /problems` | grupos fora de OK, ordenados por prioridade |
| `GET /monitors`, `GET /monitors/{id}/history` | monitores e o historial de um monitor |
| `POST /metrics/query` | séries de uma ou mais consultas, com fórmulas |
| `GET /logs/search`, `/logs/facets`, `/logs/histogram`, `/logs/patterns` | pesquisa de registos |
| `GET /apm/services`, `/apm/traces`, `/apm/traces/{trace_id}` | serviços, rastreios, pormenores de um rastreio |
| `GET /inventory`, `/inventory/packages?name=openssl&version_lt=3.5.2` | inventário e pesquisa de pacotes em toda a frota |
| `GET /certificates` | certificados recolhidos, ordenados por expiração |
| `GET /usage` | consumo por dia |

Exemplo de consulta de métricas:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/metrics/query \
  -d '{"queries":[{"id":"a","q":"avg:system.cpu.usage{env:prod} by {host}"}],"max_points":300}'
```

## Escrever

| Rota | Efeito |
|---|---|
| `POST /monitors`, `PUT /monitors/{id}`, `DELETE /monitors/{id}` | monitores |
| `POST /monitors/from-template` | monitor a partir de um modelo: `{"template": "disk_forecast", "vars": {…}}` |
| `POST /monitors/{id}/mute` | silenciar até `until` (ms) ou indefinidamente (`null`) |
| `POST /monitors/{id}/groups/ack` | confirmar um grupo, com um comentário |
| `POST /downtimes` | inatividade programada; `{"duration_s": 3600, "scope": {…}}` começa de imediato |
| `POST /incidents`, `POST /incidents/from-alert` | incidentes |
| `POST /synthetics`, `POST /synthetics/{id}/run` | testes sintéticos, execução imediata |
| `POST /dashboards`, `POST /dashboards/import` | painéis |
| `POST /actions`, `POST /actions/{id}/approve` | propor e aprovar uma ação remota |
| `POST /explain` | explicação por IA: `{"kind": "alert", "monitor_id": 6, "group": "host:web-02", "lang": "en"}`; `kind` também pode ser `host`, `log`, `trace` ou `error` |

## Eventos

Um evento aparece na cronologia, sobrepõe-se aos gráficos e pode desencadear um monitor. Exemplo, no fim de uma implementação:

```bash
curl -s -H "X-Hypha-App-Key: $HYPHA_APP_KEY" -H "Content-Type: application/json" \
  https://hypha.s33d.fr/api/v1/events \
  -d '{"title":"Deployed shop-api 2.15.0","source":"deploy","type":"deploy","alert_type":"success",
       "tags":{"service":"shop-api","version":"2.15.0"}}'
```

Os gráficos APM e a página do serviço sobrepõem os eventos `source:deploy`.

## Enviar dados

| Rota | Conteúdo |
|---|---|
| `POST /api/v1/intake/metrics`, `/logs`, `/checks`, `/events`, `/host`… | protocolo do agente (corpo JSON, gzip aceite, 10 MB no máximo) |
| `POST /v1/traces`, `/v1/metrics`, `/v1/logs` | OpenTelemetry (OTLP/HTTP, protobuf ou JSON) |
| `POST /api/v1/intake/rum?token=…` | navegador (script RUM) |

Para as suas próprias aplicações, prefira o OpenTelemetry ou o StatsD através do agente: consulte [Rastreios](/pt/docs/traces/) e [Integrações](/pt/docs/integrations/#your-own-metrics). O servidor aceita carimbos de data/hora de 14 dias no passado a 10 minutos no futuro.

Respostas da receção: `202 {"status":"ok","accepted":N,"dropped":M}`; 401 chave desconhecida; 403 chave revogada ou de aplicação; 413 corpo demasiado grande; 429 taxa; 402 limite da fórmula.

## Páginas públicas

- `GET /api/public/status/{slug}`: o estado de uma página de estado publicada, sem autenticação.
- `GET /api/public/dashboards/{token}`: um painel partilhado só de leitura.
