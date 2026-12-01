---
id: ci-forges
path: /pt/docs/ci-forges-and-business-apps/
title: "CI, forjas, registos e aplicações de gestão: Jenkins, GitHub, Zot, Odoo"
nav: CI, forjas e aplicações de gestão
section: Integrações
order: 29
updated: 2026-11-21
description: "Integrações do agente HYPHA para o Jenkins (API JSON), o GitHub e o GitHub Enterprise Cloud (conector só de leitura), o registo OCI Zot (extensão de métricas) e o Odoo (saúde, versão, workers): definições, permissões, métricas, verificações, modelos de monitores."
lead: Builds em falha, filas a crescer, workflows a vermelho, o registo e o ERP, lidos só de leitura pelo agente.
---
## Princípio

Estas integrações seguem as regras das outras ([Aplicações e serviços](/pt/docs/applications-and-services/)): em modo `auto`, uma sonda cujo software responda no endereço habitual ativa-se sozinha; um endereço ou uma conta definidos na configuração declaram a intenção, e as falhas são comunicadas desde a primeira execução. Depois de o software ter sido visto, a sua verificação `<name>.can_connect` passa a crítica se ele deixar de responder. Vários alvos declaram-se com `instances` ([Configuração](/pt/docs/configuration/)). Nada é alguma vez escrito: nenhum build iniciado, nenhum workflow relançado, nenhuma imagem enviada, nenhuma base de dados Odoo aberta.

Cada integração tem os seus [modelos de monitores](/pt/docs/monitors/) (famílias «CI et forges», «Dépôts et registres», «Applications métier») e o seu painel pronto a usar (**Painéis › Catálogo**).

## Jenkins

O agente lê a API JSON do Jenkins de 60 em 60 segundos: `/api/json` (tarefas e os seus últimos builds, pastas e projetos multibranch até três níveis), `/queue/api/json` (fila de builds), `/computer/api/json` (executores e nós) e, quando o plugin Metrics está instalado, as suas verificações de saúde. Em modo `auto`, a sonda ativa-se quando um Jenkins responde em `127.0.0.1:8080` (cabeçalho `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Permissões da conta (estratégia de matriz): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Opcionais: **Metrics/HealthCheck** (plugin Metrics) para as suas verificações de saúde; **Agent/Connect** para o espaço livre e o tempo de resposta dos nós, que o Jenkins só mostra com essa permissão. Agent/Connect também permite ligar um agente de build: só a conceda se o espaço em disco dos nós for mais importante para si do que esse risco.

| Métrica | Significado |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | tarefas seguidas, último build falhado, instável, desativado, em curso |
| `jenkins.job.health` (`job`) | saúde da tarefa (0 a 100, a meteorologia do Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | duração do último build concluído, em segundos |
| `jenkins.job.last_success.age` (`job`) | tempo desde o último build bem-sucedido |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | fila de builds: em espera, bloqueados, prontos, marcados «stuck», espera do mais antigo |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executores, ocupados, inativos, parte ocupada (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | nós e nós offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | espaço livre e tempo de resposta do nó (permissão Agent/Connect) |
| `jenkins.health_check` (`check`) | verificações do plugin Metrics (1 saudável, 0 em falha) |
| `jenkins.quieting_down` | 1 enquanto um encerramento é preparado |

Verificações: `jenkins.can_connect`; `jenkins.job.status` por tarefa (CRIT quando o último build falhou, WARN quando instável ou abortado; uma tarefa nunca construída ou desativada não é avaliada); `jenkins.node.status` por nó (CRIT offline, WARN colocado offline por um administrador); `jenkins.queue` (WARN quando o Jenkins marca builds como bloqueados, com o motivo: «there are no nodes with the label…»); `jenkins.health` (CRIT quando uma verificação do plugin Metrics falha, WARN durante um encerramento preparado).

Modelos: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Painel pronto a usar: **Jenkins**.

Testado no Jenkins 2.580.2 LTS (imagem `jenkins/jenkins:lts-jdk21`, plugins Folders e Metrics), com uma conta que detém as permissões acima: tarefas bem-sucedidas, falhadas, instáveis e aninhadas, um build bloqueado por falta de um nó com a sua etiqueta, um nó nunca ligado (CRIT), Jenkins parado (CRIT, depois de volta ao verde).

## GitHub

Conector só de leitura para o **github.com** ou o **GitHub Enterprise Cloud** (`*.ghe.com`), construído como os [conectores cloud](/pt/docs/cloud/): um único agente consulta-o, e as suas métricas levam o nome desse agente. A cada `interval` (5 minutos por omissão), para cada repositório nomeado:

- o ramo predefinido (relido de 6 em 6 horas);
- as últimas 100 execuções do GitHub Actions: a última execução concluída de cada workflow no ramo predefinido (pull requests e tags ficam de fora), execuções em fila e em curso;
- com um token que o permita: alertas Dependabot, code scanning e secret scanning abertos (100 no máximo por tipo);
- a quota da API (`/rate_limit`, que não conta para a quota).

```yaml
integrations:
  github:
    repositories: [my-org/site, my-org/api]
    token: github_pat_…           # optional for a public repository
    # endpoint: https://api.my-company.ghe.com   # GitHub Enterprise Cloud (data residency)
    interval: 5m
    security: auto                # alerts read when the token allows it; false to skip them
    tags: {forge: github}
```

Sem token, só os repositórios públicos podem ser lidos e o GitHub concede **60 pedidos por hora** ao endereço público da máquina (dois por repositório e por consulta): o intervalo é então de 5 minutos no mínimo, e o agente avisa quando os repositórios nomeados excederiam essa quota. Com um token (5000 pedidos por hora), um minuto no mínimo. Token recomendado: um **fine-grained token** limitado aos repositórios seguidos, só de leitura: **Actions**, **Metadata** e, para os alertas, **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Um tipo de alerta que o token não consiga ler é ignorado e nomeado na mensagem de `github.can_connect`.

| Métrica | Significado |
|---|---|
| `github.workflows.failing` (`repo`) | workflows cuja última execução no ramo predefinido falhou |
| `github.workflow.run.duration` (`repo`, `workflow`) | duração da última execução concluída |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | execuções em fila, em curso, espera da execução em fila mais antiga (segundos) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | alertas abertos por gravidade (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | segredos expostos, alertas abertos |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | quota da API |

Verificações: `github.can_connect`; `github.workflow.status` por workflow (CRIT falhado ou expirado, WARN cancelado ou à espera de uma ação); `github.security` por repositório (CRIT quando um alerta crítico ou um segredo exposto está aberto, WARN para um alerta de gravidade alta); `github.rate_limit` (WARN abaixo de 10 % da quota, CRIT quando esgotada). Os workflows do próprio GitHub (Dependabot, grafo de dependências) são nomeados pelo seu caminho (`dependabot/update-graph`).

Modelos: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Painel pronto a usar: **GitHub**.

Testado na API pública do github.com, sem token, com um repositório público (workflows bem-sucedidos, workflow dinâmico do Dependabot). O token, os alertas de segurança e o GitHub Enterprise Cloud seguem a documentação da API REST do GitHub (versão 2022-11-28) e os seus formatos de resposta, reproduzidos nos testes do agente; ainda não foram lidos numa conta real.

## Zot

O registo OCI [Zot](https://zotregistry.dev) publica as suas métricas em formato Prometheus através da sua extensão `metrics` (imagem completa; a imagem «minimal» não a tem). No `config.json` do Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Depois o perfil `zot` do [leitor OpenMetrics](/pt/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Métrica | Significado |
|---|---|
| `zot.http.requests` (`code`, `method`) | pedidos por segundo |
| `zot.http.latency` (`method`) | latência (histograma: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | transferências de imagens recebidas e enviadas por segundo |
| `zot.repo.storage` (`repo`) | espaço utilizado por repositório, em bytes |
| `zot.storage.lock_latency` (`locktype`) | espera de bloqueio do armazenamento (histograma) |
| `zot.gc.duration` | recolha de lixo do armazenamento (resumo) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | tarefas em segundo plano: fila, workers ocupados ou inativos |

Modelos: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Painel pronto a usar: **Zot**.

Testado no Zot v2.1.23 (imagem `zot-linux-amd64`, num contentor): uma imagem enviada e depois obtida, o registo parado (`openmetrics.can_connect` CRIT, depois de volta ao verde).

## Odoo

O agente lê o Odoo (17 e posteriores) de 30 em 30 segundos, sem conta:

- `/web/health`; desde o Odoo 18, `?db_server_status=1` também verifica se o servidor PostgreSQL responde: a sua falha devolve «fail»;
- a versão através de XML-RPC (`/xmlrpc/2/common`, método `version`), recorrendo a `/web/webclient/version_info` quando o XML-RPC está desativado ou removido;
- o tempo de resposta de cada um;
- quando o url aponta para a própria máquina: os processos do Odoo em `/proc` (servidor principal ou com threads, workers, processo gevent para notificações em direto) e a sua memória residente. Com o `setproctitle` instalado, os workers HTTP e cron distinguem-se; sem ele (imagem oficial), são «worker».

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Métrica | Significado |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` ou `version_info`) | tempo de resposta, em milissegundos |
| `odoo.database.reachable` | 1 quando o servidor PostgreSQL do Odoo responde (Odoo 18 e posteriores) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | processos e memória residente por função |
| `odoo.workers` | workers em execução (modo multiprocesso, `workers` > 0) |

Verificações: `odoo.can_connect` (com a versão) e `odoo.health` (CRIT quando `/web/health` devolve «fail»). O próprio PostgreSQL é seguido pela [integração PostgreSQL](/pt/docs/databases/).

Modelos: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Painel pronto a usar: **Odoo**.

Testado no Odoo 19.0 (imagem oficial `odoo:19`, modo multiprocesso com dois workers HTTP e um cron, PostgreSQL 17): versão lida por XML-RPC, cinco processos vistos (master, três workers, gevent), ligações à base de dados proibidas (`odoo.health` CRIT, depois de volta ao verde), Odoo parado (CRIT).
