---
id: configuration
path: /pt/docs/configuration/
title: Referência de configuração do agente
nav: Configuração do agente
section: Instalar o agente
order: 14
updated: 2026-12-04
description: Todas as chaves de hypha.yaml e de conf.d: chave, servidor, etiquetas, registos, processos, rede, verificações, integrações, SNMP, ações, atualizações.
lead: Um ficheiro principal, acrescentos em conf.d e um comando que verifica tudo antes de reiniciar.
---
## Onde vive a configuração

| Sistema | Ficheiro principal | Acrescentos |
|---|---|---|
| Linux | `/etc/hypha/hypha.yaml` (600) | `/etc/hypha/conf.d/*.yaml` |
| Windows | `C:\ProgramData\Hypha\hypha.yaml` | `C:\ProgramData\Hypha\conf.d\*.yaml` |
| Docker | `/etc/hypha/hypha.yaml` no contentor | `/etc/hypha/conf.d/` montado |

Regras de leitura:

- Os ficheiros `conf.d/*.yaml` são lidos depois do ficheiro principal, por ordem alfabética, e fundidos chave a chave: um objeto é fundido, uma lista substitui a lista, uma chave em falta conserva o seu valor.
- As variáveis `HYPHA_API_KEY` e `HYPHA_URL` prevalecem sobre os ficheiros.
- Um ficheiro ilegível ou inválido pára o agente: nunca uma configuração lida pela metade. Uma chave desconhecida é só um aviso.

Antes de cada reinício:

```bash
sudo hypha-agent check-config
```

O comando mostra a configuração fundida, com os segredos ocultados, e indica o ficheiro de origem de cada erro.

## Chaves gerais

| Chave | Predefinição | Função |
|---|---|---|
| `api_key` | (obrigatória) | chave de ingestão, `hph_` seguido de 40 carateres |
| `url` | `https://hypha.s33d.fr` | servidor de receção; o seu endereço em alojamento próprio |
| `hostname` | nome do sistema | nome do anfitrião no HYPHA |
| `language` | `fr` | Idioma do registo local, de `hypha-agent status` e das restantes comandos: um dos 22 códigos da interface (`en`, `de`, `ja`…); `HYPHA_LANG` substitui-o. Os textos enviados para a HYPHA seguem o idioma de cada utilizador |
| `tags` | `{}` | etiquetas acrescentadas a tudo o que o agente envia; chaves `a-z 0-9 _ . - /` |
| `interval` | `15s` | intervalo das métricas e das verificações (mínimo 1 s) |
| `tls_skip_verify` | `false` | só desativar a verificação de certificados para um servidor em alojamento próprio com certificado interno |
| `proxy` | (vazio) | proxy HTTP; vazio = variáveis `HTTPS_PROXY` e `NO_PROXY` |
| `buffer.dir`, `buffer.max_mb` | `/var/lib/hypha/buffer`, `256` | buffer em disco para os envios falhados; os mais antigos saem para além do limite |

## Registos

```yaml
logs:
  enabled: true
  journald: true                       # Linux: systemd journal
  windows_eventlog: [System, Application]
  files:
    - {path: /var/log/nginx/*.log, service: nginx, source: nginx}
    - {path: /srv/app/logs/*.json, service: shop}
  exclude_patterns: ["GET /health"]    # regular expressions, lines never sent
```

Uma linha JSON é descodificada: `message` ou `msg` torna-se a mensagem, `level` ou `severity` o estado, o resto vai para os atributos. Uma mensagem é truncada a 32 KiB. Para reduzir o volume do lado do servidor, consulte também os [filtros de exclusão](/pt/docs/logs/#exclusion-filters-and-sampling).

## Processos, rede, contentores

```yaml
processes:
  enabled: true
  include: ["^java", "gunicorn"]   # always collected, on top of the top 30 by CPU and by memory
network:
  enabled: true
  # exclude_interfaces: [lo, "docker*", "veth*", "br-*", "virbr*", "cali*", "flannel*", "cni*"]
containers:
  enabled: auto                     # auto = if /var/run/docker.sock exists
```

## Verificações

```yaml
checks:
  systemd_units: [nginx.service]    # followed; a failed unit is ALWAYS reported
  windows_services: [W3SVC]         # followed; a stopped automatic service is reported
  windows_services_exclude: ["^Veeam"]
  launchd_jobs: [com.example.backup]  # macOS: followed; a stopped third-party KeepAlive daemon is reported
  windows_auto_services: auto       # auto, always, never
  http:
    - {name: site, url: "https://example.com/", expect_status: 200, timeout: 5s}
  tcp:
    - {name: db, address: "192.0.2.5:5432", timeout: 3s}
  processes:
    - {name: nginx}
    - {name: gunicorn, match: contains, min: 2}
    - {name: "^php-fpm[0-9.]*$", match: regex, min: 1, max: 1}
```

As verificações HTTP e TCP partem do anfitrião: veem os endereços internos. Para testes agendados com histórico e asserções, consulte os [testes sintéticos](/pt/docs/synthetics/).

## Integrações

Cada integração ativa-se sozinha quando o seu software é detetado (`enabled: auto`), ou é forçada (`true`) ou desativada (`false`). O seu estado aparece em **Definições › Agentes**: ok, ausente, desativada, ou o erro encontrado. Cada uma é descrita nas páginas [Integrações](/pt/docs/integrations/), [Bases de dados](/pt/docs/databases/), [SNMP](/pt/docs/snmp/), [Clouds](/pt/docs/cloud/), [Virtualização](/pt/docs/virtualization/), [Kubernetes](/pt/docs/kubernetes/), [IA e GPU](/pt/docs/ai-and-gpu/) e [Recolha genérica](/pt/docs/generic-collection/) (`integrations.openmetrics`, `integrations.plugins`: listas, que também se somam entre ficheiros `conf.d`).

### Várias instâncias

Para ler vários alvos de uma integração (ovhcloud, mysql, redis, memcached, rabbitmq, mongodb, opensearch, kubernetes, libvirt, proxmox, aws, scaleway, azure, gcp, ollama, phpfpm, varnish, squid, lighttpd, supervisord, pgbouncer, proxysql, clickhouse, couchdb, couchbase, zookeeper, ceph, openldap, powerdns, powerdns_recursor, keycloak, nexus, harbor, fluentd, wazuh, suricata), indique uma lista `instances`. Cada entrada tem um `name` (letras minúsculas, algarismos, `-` e `_`), parte das predefinições da integração e soma-se entre ficheiros `conf.d`. Os seus dados levam a etiqueta `instance_name`.

```yaml
integrations:
  redis:
    instances:
      - {name: sessions, address: "127.0.0.1:6379"}
      - {name: queue, address: "127.0.0.1:6380", password: "…"}
```

## Métricas e rastreios de aplicações

```yaml
statsd:
  enabled: true
  listen: 127.0.0.1:8125     # DogStatsD format: name:value|g|c|ms|h|s|#tag:value
otlp:
  enabled: false
  listen: 127.0.0.1:4318     # OTLP/HTTP: the agent relays to HYPHA, adding the key
```

Escutar fora do loopback desencadeia um aviso: abre a porta à rede.

A receção de syslog (`syslog:`, desativada por omissão) é descrita em [Recolha genérica](/pt/docs/generic-collection/#syslog-reception).

## Canal de controlo, atualizações, ações

```yaml
control:
  enabled: true
  interval: 30s            # the agent polls the server; no port open on the host
auto_update: false         # follow the target version set in Settings › Agents
actions:
  enabled: false
  allow: [restart_service, start_service, stop_service]   # also: run_script, update_agent
  services: ["*"]
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
synthetics:
  enabled: false           # private synthetic test location
  max_concurrent: 4
inventory:
  enabled: true
  interval: 6h
  packages: true
```

As ações estão desativadas por omissão. O próprio serviço do agente nunca é tocado, seja qual for a lista. Um script nomeado deve ter um caminho absoluto, pertencer ao root e não ser gravável nem pelo grupo nem por outros; executa-se sem argumentos e a sua saída está limitada a 64 KiB. Consulte [Explicar e reparar](/pt/docs/explain-and-repair/) e [Frota e atualizações](/pt/docs/fleet/).

## SNMP

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
  traps: {enabled: false, listen: "0.0.0.0:162", community: public}
```

As versões, os perfis e as definições SNMPv3 estão na página [SNMP](/pt/docs/snmp/). Os segredos SNMP ficam na configuração do agente: nunca vão para o servidor.
