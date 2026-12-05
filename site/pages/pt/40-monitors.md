---
id: monitors
path: /pt/docs/monitors/
title: Monitores e modelos
nav: Monitores
section: Alertar e agir
order: 40
updated: 2026-12-04
description: Tipos de monitores do HYPHA (métrica, anfitrião, verificação, registos, APM, sintético, anomalia, previsão, valor atípico, composto, variação, evento, processo, erros, SLO), os seus limiares, opções e o catálogo de modelos.
lead: Um monitor avalia dados a cada minuto e muda de estado. Parta de um modelo do catálogo, há mais de 90, ou escreva o seu com uma pré-visualização em direto.
---
{{video:5-moniteurs}}

## Estados

| Estado | Significado |
|---|---|
| OK | abaixo dos limiares |
| Aviso | limiar `warning` ultrapassado |
| Alerta | limiar `critical` ultrapassado |
| Sem dados | nenhum dado na janela (`no_data_s`) |

Um monitor agrupado (`by {host}`) tem um estado por grupo. Cada mudança de estado é registada, notifica os canais do monitor e cria um evento.

## Tipos

| Tipo | O que avalia |
|---|---|
| `metric` | uma consulta de métrica numa janela (média, máximo, mínimo, soma, último valor) |
| `host` | um anfitrião cujo agente não enviou nada durante o prazo definido |
| `service_check` | o pior estado recente de uma verificação (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | o número de linhas de uma pesquisa numa janela, agrupadas por campo ou atributo |
| `apm` | taxa de erros, latência p95 ou débito de um serviço |
| `synthetic` | N falhas consecutivas de um teste sintético |
| `anomaly` | a parte dos pontos fora dos limites habituais (média móvel, mesmos períodos dos últimos 7 dias, ou decomposição sazonal) |
| `forecast` | o tempo até uma curva ultrapassar um limiar, por regressão robusta (por exemplo, disco cheio em 48 h) |
| `outlier` | o grupo que se afasta dos outros (desvio absoluto mediano) |
| `composite` | uma expressão lógica sobre outros monitores: `12 && (13 \|\| !14)` |
| `change` | a variação de uma consulta em comparação com a mesma janela anterior |
| `event` | o número de eventos de uma pesquisa (por exemplo, traps SNMP) |
| `process` | o número de processos com um dado nome em cada anfitrião |
| `error_tracking` | problemas novos ou regredidos da página Erros |
| `slo` | o orçamento de erros restante ou a taxa de consumo de um SLO |

O formulário mostra uma pré-visualização em direto: os grupos, o seu estado, o gráfico e, consoante o tipo, os limites da anomalia ou a previsão.

## Limiares e opções

- `critical` e `warning`, com um limiar de recuperação opcional (`critical_recovery`, `warning_recovery`) para evitar oscilações em torno de um valor.
- **Prioridade** de P1 (crítica) a P5 (informação).
- **Avaliações consecutivas** antes de alertar e antes de voltar a OK.
- **Atraso de avaliação** para dados tardios.
- **Dependência do anfitrião** (ativa por omissão): quando um anfitrião deixa de responder, os outros alertas desse anfitrião ficam retidos e não notificam. Um monitor também pode depender de outros monitores.
- **Oscilação**: para além de 5 mudanças em 30 minutos, uma única notificação «instável» e depois silêncio até as coisas acalmarem.
- **Renotificação** enquanto o alerta durar e **escalonamentos** para outros canais após um prazo sem confirmação.
- **Silenciar** até uma data, ou indefinidamente.

## A mensagem

A mensagem de notificação aceita variáveis e blocos condicionais:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variáveis: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}`, e `{{eta}}` para uma previsão. Blocos: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. A menção `@canal-<id>` acrescenta um canal a essa mensagem.

## O catálogo de modelos

**Monitores › Novo monitor › A partir de um modelo**: mais de 180 modelos por família, cada um com as suas variáveis (etiquetas visadas, limiares, serviço). Os nomes e as descrições dos modelos, e os monitores que criam, estão por agora escritos em francês; qualquer monitor pode ser renomeado.

| Família | Exemplos |
|---|---|
| Sistema | CPU ou memória saturadas, espera de E/S de disco, disco quase cheio, disco cheio em 48 h, inodes, swap, carga anormal, anfitrião sem comunicar, reinício necessário |
| Serviços | unidade systemd em falha, serviço Windows parado, daemon launchd parado, programa Supervisor em falha |
| Segurança | certificado perto de expirar, atualizações de segurança pendentes, ataque de força bruta SSH, SSH inacessível, daemon Wazuh parado, agentes Wazuh desligados, Suricata silencioso, pacotes descartados pelo Suricata, alertas de gravidade 1 do Suricata |
| Aplicações | erros HTTP 5xx, latência p95, novo erro de aplicação |
| Bases de dados, Filas de mensagens, Pesquisa | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (fila de escuta, limite de processos atingido), Varnish (backend doente, sessões descartadas), Squid, Lighttpd, Gunicorn |
| Armazenamento | ZooKeeper, saúde do cluster Ceph, pool Ceph quase cheio, Btrfs degradado ou sem espaço por atribuir, montagem NFS bloqueada, servidor NFS parado, retransmissões NFS |
| Diretório e identidade, DNS | OpenLDAP, Keycloak, PowerDNS e o seu Recursor (versão vulnerável, SERVFAIL) |
| Repositórios e registos, Registos | Nexus (só de leitura, saúde), Harbor (componente em baixo, disco), Fluentd (buffer cheio, saída bloqueada) |
| Rede | interface em baixo, dispositivo inacessível |
| Correio | fila do Postfix |
| Sintéticos | teste sintético em falha |
| Kubernetes, Cloud, Virtualização | clusters, nós, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Recolha genérica | alvo OpenMetrics inacessível, limite de séries atingido, plugin em alerta, receção de syslog em falha, dispositivo syslog silencioso, linhas syslog descartadas, erros graves recebidos por syslog |
| IA e GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: inacessível, fila, latência; GPU NVIDIA demasiado quente, saturada, memória cheia, com defeito |

Um novo espaço de trabalho recebe seis monitores do catálogo, associados a um canal de correio eletrónico para o endereço da conta: anfitrião sem comunicar, disco quase cheio, memória saturada, unidade systemd em falha, serviço Windows parado, certificado perto de expirar.
