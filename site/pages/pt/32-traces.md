---
id: traces
path: /pt/docs/traces/
title: Rastreios, OpenTelemetry, erros e RUM
nav: Rastreios e OpenTelemetry
section: Observar
order: 32
updated: 2026-11-19
description: Enviar rastreios, métricas e registos OpenTelemetry para o HYPHA; APM, mapa de serviços, seguimento de erros e monitorização de utilizadores reais (RUM).
lead: O HYPHA fala OpenTelemetry. As suas aplicações enviam os seus rastreios, diretamente ou através do agente do anfitrião, e o HYPHA deriva serviços, latências, erros e um mapa de dependências.
---
## Enviar dados OpenTelemetry

O HYPHA recebe OTLP sobre HTTP, em protobuf ou JSON:

| Sinal | Endereço |
|---|---|
| Rastreios | `https://hypha.s33d.fr/v1/traces` |
| Métricas | `https://hypha.s33d.fr/v1/metrics` |
| Registos | `https://hypha.s33d.fr/v1/logs` |

A chave de ingestão vai no cabeçalho `X-Hypha-Api-Key`, ou `Authorization: Bearer <key>`.

### Através do agente (recomendado)

Ative o relé do agente: as aplicações apontam para o loopback, o agente acrescenta a chave e repete o envio se o servidor estiver inacessível.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### Diretamente

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### O que o HYPHA conserva

- `service.name` dá o serviço; `host.name` associa o rastreio ao anfitrião com o mesmo nome.
- O recurso de um span vem de `http.route`, senão de `url.path`, senão de `db.statement` (200 carateres).
- Um span com o estado OTLP «error» é um erro.
- Métricas OTLP: os gauges e as somas tornam-se pontos (uma soma cumulativa torna-se uma taxa); um histograma dá `.count`, `.sum`, `.avg` e quantis aproximados `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Serviços**: débito, taxa de erros, latência p50, p95 e p99 de cada serviço.
- **Página do serviço**: operações, recursos, gráficos, implementações sobrepostas, registos e monitores associados.
- **Rastreios**: filtre por serviço, operação, estado e duração mínima; um rastreio é mostrado como cascata com os seus spans, atributos, eventos e registos associados.
- **Mapa de serviços**: dependências desenhadas a partir dos spans (um serviço que chama outro, uma base de dados, um serviço externo), coloridas por estado.
- **Catálogo de serviços**: equipa, nível, ligações (runbook, repositório, documentação, chat), monitores, SLO e erros de cada serviço. A ligação do runbook aparece nas notificações dos seus monitores.

Modelos de monitores: erros HTTP 5xx de um serviço, latência p95, novo erro de aplicação.

## Seguimento de erros

A página **Erros** agrupa erros semelhantes em problemas:

- spans de erro que levam um evento `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- linhas de registo de erro que levam um rasto de pilha (Python, Java, Go, Node) ou `error.kind` e `error.stack`;
- erros JavaScript comunicados pelo RUM.

A impressão digital de um problema tem em conta a origem, o serviço, o tipo e as cinco primeiras tramas da pilha, sem números de linha nem valores. Cada problema mostra a sua pilha, o seu histograma e as suas últimas ocorrências com o rastreio ou a linha correspondente. Um problema resolvido que regresse é reaberto e marcado como «regredido». Botões **Resolver**, **Ignorar** e **Explicar**.

## RUM: monitorização de utilizadores reais

Crie uma aplicação na página **RUM** e acrescente depois o seu script às suas páginas:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Atributos opcionais: `data-env`, `data-version`, `data-sample` (parte das sessões seguidas, 0 a 1), `data-full-url` (`true` para conservar o endereço completo, incluindo a query).

O script, sem dependências, recolhe as visualizações de páginas e o seu tempo de carregamento, os web vitals LCP, CLS e INP, os erros JavaScript e os recursos mais lentos do que um segundo. Não define nenhum cookie: a sessão vive no separador (`sessionStorage`) e expira após 30 minutos de inatividade. A página RUM mostra visualizações, sessões, erros, o percentil 75 dos web vitals e as páginas mais lentas.

O token de cliente só abre o envio de eventos RUM: pode figurar numa página pública.
