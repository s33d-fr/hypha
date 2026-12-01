---
id: generic-collection
path: /pt/docs/generic-collection/
title: "Recolha genérica: OpenMetrics, plugins e syslog"
nav: OpenMetrics, plugins, syslog
section: Integrações
order: 25
updated: 2026-11-23
description: O leitor OpenMetrics do agente HYPHA e os seus perfis, os plugins (scripts e programas de verificação) executados pelo agente, a receção de syslog de dispositivos de rede.
lead: "Três motores para monitorizar o que não tem integração dedicada: qualquer software que publique as suas métricas em formato OpenMetrics, os seus scripts e programas de verificação, e os registos enviados por syslog."
---
## Leitor OpenMetrics

O agente lê páginas `/metrics` no formato de exposição Prometheus (texto 0.0.4) ou OpenMetrics 1.0 (texto). Uma entrada por alvo, em `integrations.openmetrics`:

```yaml
integrations:
  openmetrics:
    - profile: node_exporter              # http://127.0.0.1:9100/metrics by default
    - name: myapp
      url: https://app.example:8443/metrics
      interval: 30s                       # 30 s by default, at least 10 s
      timeout: 10s
      namespace: myapp                    # prefix of the HYPHA metrics
      metrics: [http_requests_total, "job_*", "re:queue_(depth|age)_.*"]
      exclude_metrics: ["go_*"]
      rename: {http_requests_total: http.requests}
      labels: [code, method]              # labels kept as tags; "*" = all
      tags: {team: payments}
      bearer_token_file: /etc/hypha/myapp.token   # read again at every scrape
      ca_file: /etc/hypha/internal-ca.pem # also cert_file, key_file, insecure
      max_series: 2000
```

As listas de vários ficheiros `conf.d` somam-se: um ficheiro por aplicação. Outros cabeçalhos vão em `headers`; `username` e `password` dão a autenticação básica. Os valores dos cabeçalhos e as palavras-passe nunca são mostrados por `hypha-agent check-config`.

### Como as métricas são traduzidas

| Tipo Prometheus | O que o HYPHA recebe |
|---|---|
| gauge, unknown | o valor tal como está |
| counter | uma taxa por segundo (`byte_per_second` para `_bytes`), nada na primeira leitura nem após uma reposição |
| histogram | `<name>.count` e `<name>.sum` (taxas), `<name>.avg`, percentis `<name>.p50`, `.p95`, `.p99` estimados como `histogram_quantile`; buckets com `histogram_buckets: true` |
| summary | `<name>.count`, `<name>.sum`, `<name>.avg` e cada quantil publicado (`0.5` → `p50`, `0.999` → `p99_9`) |

Nome HYPHA: `<namespace>.<name>` (um counter perde o sufixo `_total`), ou `<namespace>.<rename>`. As etiquetas Prometheus fora de `labels` são descartadas, e as séries que só diferem por elas são **somadas** (por exemplo, `node_cpu_seconds_total` sem a etiqueta `cpu` dá o tempo de todos os núcleos). Cada série leva `instance_name` e `endpoint`.

### Proteção de cardinalidade

Para além de `max_series` séries por alvo (2000 por omissão), o agente conserva as primeiras por ordem alfabética, descarta as restantes, di-lo no estado e no registo do agente, e publica `openmetrics.series.dropped`. O modelo de monitor «Limite de séries OpenMetrics atingido» avisa quando isso se prolonga.

### Perfis integrados

Um perfil traz a porta, o caminho, as métricas selecionadas, os seus nomes e as etiquetas úteis. O que a entrada acrescenta (`metrics`, `rename`, `labels`, `tags`) completa o perfil.

| Perfil | Porta | Métricas (espaço de nomes) |
|---|---|---|
| `node_exporter` | 9100 | `node.load.1`, `node.cpu.seconds` por modo, `node.memory.*`, `node.filesystem.*` por ponto de montagem, `node.network.*` e `node.disk.*` por dispositivo, `node.procs.*`, `node.filefd.*`, `node.hwmon.temperature`, `node.time.offset` |
| `prometheus` | 9090 | `prometheus.tsdb.head_series`, `.tsdb.samples_appended`, `.http.requests` por código, `.http.request_duration.p95`, `.target.interval_length.p99`, `.rule.evaluation_failures`, `.notifications.dropped`, `.config.last_reload_successful`, `.process.resident_memory` |

Mais vinte e nove perfis (Consul, Vault, etcd, Traefik, Kafka através do exportador JMX, GitLab, Argo CD…) são descritos em [Software que expõe Prometheus](/pt/docs/prometheus-software/).

### Verificação e métricas do agente

- `openmetrics.can_connect`: crítica quando o alvo não responde, responde com um erro ou devolve uma exposição ilegível (o formato protobuf não é lido).
- `openmetrics.series`, `openmetrics.series.dropped`, `openmetrics.scrape.duration` por alvo.

## Plugins

Um plugin é um programa ou script de verificação: devolve um código de saída (0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN), uma linha de texto e, depois de `|`, dados de desempenho. O agente executa-o a intervalos regulares e transforma-o numa verificação e em métricas:

```yaml
integrations:
  plugins:
    - name: root-disk
      command: check_disk -w 20% -c 10% -p /
      interval: 60s                        # at least 10 s
      timeout: 30s                         # at most the interval
    - name: local-http
      command: [check_http, -H, 127.0.0.1, -u, /health]
      user: nobody                         # account running the plugin (Linux)
    - name: backup
      command: [/usr/local/bin/check-backup.sh, --max-age, 26h]
      interval: 15m
      tags: {role: web}
```

- Código de saída 0, 1, 2, 3: verificação `plugin.check` OK, WARNING, CRITICAL, UNKNOWN, etiquetada `plugin` (o nome da entrada), com o texto do plugin. Qualquer outro código conta como UNKNOWN, um tempo limite como CRITICAL.
- Dados de desempenho (`'label'=value[unit];warn;crit;min;max`): métrica `plugin.perfdata` etiquetada `perf_label`, mais `plugin.perfdata.warn`, `.crit`, `.min`, `.max` quando o plugin os fornece. Unidades convertidas: `s`, `ms`, `us`, `%`, `B`, `KB`, `MB`, `GB`, `TB`, `c`. `perfdata: false` desativa-os.
- `plugin.duration`: duração de cada execução.

Os plugins já escritos para outras ferramentas de monitorização seguem esta convenção e executam-se sem alterações. Pacotes habituais: `monitoring-plugins` (Debian, Ubuntu), `nagios-plugins-all` (EPEL), o repositório aberto `centreon-plugins` (Perl, com `libjson-xs-perl`).

### Segurança

- Os comandos vêm **apenas** dos ficheiros de configuração do anfitrião. O servidor HYPHA não os pode enviar nem alterar.
- No Linux, o agente recusa executar o que quer que seja se um ficheiro que declare plugins, ou o próprio executável, não pertencer ao root ou continuar gravável pelo seu grupo ou por todos (uma verificação UNKNOWN di-lo).
- Execução direta, sem shell: `$`, `*`, `|` ou `;` continuam a ser carateres normais. Um nome de plugin simples é procurado em `/usr/lib/hypha/plugins` e depois nas pastas onde os pacotes acima o instalam (`/usr/lib/nagios/plugins`, `/usr/lib64/nagios/plugins`, `/usr/lib/monitoring-plugins`, `/usr/local/nagios/libexec`, `/usr/lib/centreon/plugins`), nunca no `PATH`.
- Ambiente reduzido (`PATH` do sistema, `LANG=C`), sem as variáveis do agente; saída limitada a 64 KiB; em caso de tempo limite, o plugin e os seus filhos são parados; no máximo quatro plugins em simultâneo.
- No Windows: caminho absoluto obrigatório; proteja a pasta de configuração do agente com as suas permissões (só administradores).

Os agentes anteriores à 0.14.0 liam estas entradas na chave `integrations.nagios`; o agente continua a lê-la e o servidor guarda os seus resultados sob os nomes acima.

## Receção de syslog

O agente pode receber registos dos seus dispositivos (firewalls, switches, routers, NAS, impressoras) e servidores. **Desativada por omissão.**

```yaml
syslog:
  enabled: true
  udp: 0.0.0.0:514                 # empty = no UDP
  tcp: 0.0.0.0:514                 # empty = no TCP
  allowed_sources: [192.0.2.0/24]  # empty = any source
  max_connections: 64
  rate_limit: 2000                 # lines per second, beyond that dropped and counted
  parsers:
    - {match: 192.0.2.10, parser: kv}
  tags: {site: hq}
```

- Formatos: RFC 3164 (BSD) e RFC 5424, carimbos de data/hora ISO 8601 do rsyslog; em TCP, tramas com prefixo de comprimento (octet counting, RFC 6587) ou terminadas por mudança de linha. Uma linha que não corresponda a nenhum formato conserva todo o seu texto.
- O agente não abre nenhuma firewall: autorize a porta você mesmo, e só a partir dos seus dispositivos. A porta 80 é recusada.
- Cada linha torna-se um registo HYPHA: origem `syslog`, serviço = nome da aplicação (senão `syslog`), estado a partir da gravidade (0 `emergency` … 7 `debug`), etiqueta `syslog_host` = nome de anfitrião do cabeçalho, senão o endereço do emissor. Atributos: `syslog.facility`, `syslog.severity`, `syslog.hostname`, `syslog.appname`, `syslog.procid`, `syslog.msgid`, `syslog.timestamp`, `syslog.structured_data`, `network.client.ip`. A hora conservada é a da receção (o relógio de um dispositivo pode estar errado).
- Modelos de análise: `parsers` designa, por endereço, rede ou nome de anfitrião, o modelo que o servidor aplica à chegada (atributo `syslog.parser`). Fornecido: `kv`, que separa os pares `key=value` (`action=deny srcip=203.0.113.9` torna-se `@action`, `@srcip`). Os analisadores habituais (sshd, sudo, acesso HTTP) também se aplicam.
- Métricas: `syslog.messages` por `syslog_host` (0 para um emissor visto nas últimas 24 horas que se calou), `syslog.dropped` por motivo, `syslog.connections`; verificação `syslog.can_receive`.

Os registos recebidos pesquisam-se como os outros: `source:syslog @syslog.hostname:fw01`, `source:syslog status:error`.

Modelos para firewalls e routers (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti): consulte [Dispositivos de rede e de segurança (syslog)](/pt/docs/syslog-devices/).

## Modelos de monitores e painéis

Família **Collecte générique** do catálogo de monitores: alvo OpenMetrics inacessível, limite de séries atingido, plugin em alerta, receção de syslog em falha, dispositivo syslog silencioso, linhas syslog descartadas, erros graves recebidos por syslog.

O [catálogo de painéis](/pt/docs/metrics/#ready-made-dashboard-catalogue) propõe «Cibles OpenMetrics», «node_exporter (système Linux)», «Serveur Prometheus», «Greffons» e «Journaux reçus par syslog».
