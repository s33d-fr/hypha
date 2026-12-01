---
id: metrics
path: /pt/docs/metrics/
title: Métricas e painéis
nav: Métricas e painéis
section: Observar
order: 30
updated: 2026-11-20
description: A linguagem de consulta de métricas do HYPHA, as suas fórmulas e funções, o explorador, os painéis, os seus widgets e a partilha pública só de leitura.
lead: Uma consulta curta, fórmulas, funções e uma grelha de widgets que toda a equipa partilha.
---
## A linguagem de consulta

```text
<aggregation>:<metric>{<filters>} by {<keys>}
```

- **Agregações** entre séries: `avg`, `sum`, `min`, `max`, `count`.
- **Filtros**: `key:value`, `!key:value` para excluir, `key:prefix*`, `*` para tudo.
- **Agrupamento**: `by {host}`, `by {host,mount}`.
- **Agregação temporal** (opcional): `.rollup(avg|sum|min|max|last, <seconds>)`.

Exemplos:

```text
avg:system.cpu.usage{env:prod} by {host}
max:system.disk.in_use{role:db} by {host,mount}
sum:nginx.requests{*}.rollup(sum, 300)
```

O HYPHA lê pontos brutos até dois dias, agregados de 5 minutos até 60 dias e depois agregados horários.

### Fórmulas e funções

Cada consulta tem um identificador (`a`, `b`…); uma fórmula combina-as: `a / b * 100`. Funções, numa consulta ou numa fórmula:

| Família | Funções |
|---|---|
| Aritmética | `abs`, `log2`, `log10`, `cumsum`, `per_second`, `rate`, `derivative` |
| Suavização | `moving_avg(x, n)`, `ewma(x, n)`, `median(x, n)` |
| Comparação | `timeshift(x, -86400)` (a mesma curva um dia antes) |
| Seleção | `top(x, 5, 'mean', 'desc')`, `clamp_min`, `clamp_max`, `fill(x, 'zero')` |
| Análise | `forecast(x, 'linear', horizon)`, `anomalies(x, 'agile', 2)`, `outliers(x, 'mad', 3)` |

## O explorador

A página **Métricas** encontra uma métrica, sugere as suas etiquetas, traça a consulta e a fórmula e guarda a vista. Cada métrica pode ter uma unidade e uma descrição (catálogo fornecido para `system.*`, `snmp.*`, `postgresql.*`, `haproxy.*`, `nginx.*`).

## Painéis

Dois painéis vêm integrados: **Vue système** (sistema) e **Vue réseau** (rede), criados com títulos em francês que pode mudar. Os seus ficam dispostos numa grelha de 12 colunas.

Widgets: série temporal, valor de consulta, lista de topo, fluxo de registos, resumo de monitores, nota, mapa de anfitriões, estado de verificação, mapa de calor, distribuição, tabela, variação, gráfico de dispersão, gráfico circular, cronologia de eventos, gráfico de monitor com os seus limiares, valor de monitor, mapa de serviços, mapa de rede, problemas, lista de SLO, imagem, moldura incorporada (mesma origem), grupo.

Funcionalidades dos painéis:

- variáveis de modelo, com valores múltiplos (`$host`, `$env`);
- sobreposições de eventos, por exemplo implementações (`source:deploy`);
- comparação com o período anterior, eixo logarítmico, limiares coloridos;
- clonagem, pastas, atualização automática, modo TV em ecrã inteiro;
- exportação e importação em JSON.

### Catálogo de painéis prontos a usar

**Painéis › Catálogo**: cerca de trinta painéis prontos a usar, ordenados por família, instalados com um clique no espaço de trabalho; um painel instalado torna-se um painel normal (editável, clonável, exportável), e instalar duas vezes dá dois painéis. As suas consultas visam as métricas que o agente publica: um painel fica vazio enquanto a integração não estiver ativa. Os títulos dos painéis estão por agora em francês; qualquer painel pode ser renomeado.

| Família | Painéis |
|---|---|
| Sistema | vista do sistema, vista da rede, sistema em pormenor, hardware (SMART, sensores), Windows (IIS, SQL Server) |
| Bases de dados, pesquisa, filas | PostgreSQL, MySQL e MariaDB, Redis e Valkey, Memcached, MongoDB, OpenSearch e Elasticsearch, RabbitMQ |
| Web, correio, rede, segurança | nginx e Apache, HAProxy, correio (Postfix, Dovecot, rspamd, Exchange), DNS BIND, dispositivos SNMP, certificados e acessos |
| Contentores, virtualização, cloud | Docker, Kubernetes, KVM e VirtualBox, Proxmox VE, Hyper-V, VMware vSphere, clouds (AWS, Azure, Google Cloud, Scaleway, OVHcloud) |
| Recolha genérica | alvos OpenMetrics, node_exporter, servidor Prometheus, plugins, registos recebidos por syslog (consulte [Recolha genérica](/pt/docs/generic-collection/)) |

API: `GET /api/v1/dashboards/catalogue`, `POST /api/v1/dashboards/catalogue/{id}`.

### Partilha pública só de leitura

Um administrador pode publicar um painel através de uma ligação secreta (`/share/?t=…`). A ligação só executa as consultas dos widgets do painel, só de leitura. Pode ser retirada a qualquer momento.

## Enviar as suas métricas

- StatsD: consulte [Integrações](/pt/docs/integrations/#your-own-metrics).
- Páginas `/metrics` em formato Prometheus ou OpenMetrics: consulte [Recolha genérica](/pt/docs/generic-collection/).
- OpenTelemetry: métricas OTLP em `/v1/metrics`, consulte [Rastreios](/pt/docs/traces/).
- Eventos de implementação: consulte [API](/pt/docs/api/#events).
