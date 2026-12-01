---
id: applications
path: /pt/docs/applications-and-services/
title: "Aplicações e serviços: PHP-FPM, Varnish, Squid, Gunicorn, PowerDNS, OpenLDAP, Keycloak, Nexus, Harbor, Ceph…"
nav: Aplicações e serviços
section: Integrações
order: 27
updated: 2026-11-20
description: Sondas dedicadas do agente HYPHA para PHP-FPM, Gunicorn, Varnish, Squid, Lighttpd, Supervisor, Fluentd, PowerDNS (servidor autoritativo e Recursor), OpenLDAP, Keycloak, Sonatype Nexus, Harbor, ZooKeeper e Ceph: definições, permissões, métricas e verificações.
lead: Cada software é lido pela sua interface nativa (página de estado, socket de administração, comando de estatísticas, API REST), só de leitura.
---
## Princípio

Estas sondas seguem as regras das outras integrações ([Sistema, web e correio](/pt/docs/integrations/)): em modo `auto`, uma sonda cujo software responda no endereço habitual ativa-se sozinha; as que precisam de uma conta, de uma chave ou de um endereço sem valor predefinido só arrancam depois de lhes serem dados. Depois de o software ter sido visto, a sua verificação `<name>.can_connect` passa a crítica se ele deixar de responder. Os contadores cumulativos tornam-se diferenças por intervalo. Vários alvos de uma sonda declaram-se com `instances` ([Configuração](/pt/docs/configuration/)).

Cada sonda tem os seus [modelos de monitores](/pt/docs/monitors/) e o seu painel pronto a usar (**Painéis › Catálogo**).

## PHP-FPM

O agente fala FastCGI diretamente com o socket do pool e lê a sua página de estado: nenhuma página a abrir no servidor web. Sem definições, todos os sockets `/run/php/php*-fpm.sock` ou `/run/php-fpm/*.sock` são lidos, um pool por socket. Na configuração de cada pool:

```ini
pm.status_path = /status
ping.path = /ping
```

```yaml
integrations:
  phpfpm:
    address: 127.0.0.1:9000     # or /run/php/php8.3-fpm.sock; or url: http://127.0.0.1/status
```

Métricas (etiqueta `pool`): processos ativos, inativos e totais, parte ocupada (`php_fpm.processes.usage`), fila de escuta (`php_fpm.listen_queue.size`), pedidos aceites e lentos, limite `pm.max_children` atingido (`php_fpm.processes.max_reached`). Verificações `php_fpm.can_connect` e `php_fpm.can_ping`. Um pool encontrado sem página de estado fica «inativo» (o `hypha-agent status` di-lo), sem alertar.

## Gunicorn

O agente reconhece os masters do Gunicorn em `/proc` (título `gunicorn: master [name]` quando o setproctitle está instalado, senão `--name` ou o módulo WSGI da linha de comandos) e conta os seus workers, ocupados ou inativos (`gunicorn.worker_processes`, etiquetas `app` e `state`). Verificação `gunicorn.is_running`: crítica se uma aplicação já vista (ou listada em `apps`) já não tiver master nem worker.

Os pedidos vêm do StatsD nativo do Gunicorn, recebido pelo agente:

```bash
gunicorn --statsd-host 127.0.0.1:8125 app:app
```

Métricas StatsD do Gunicorn: `gunicorn.requests`, `gunicorn.request.duration`, `gunicorn.request.status.<code>`, `gunicorn.workers`, `gunicorn.log.error`.

```yaml
integrations:
  gunicorn:
    apps: [shop, "api.main:app"]   # optional: expected applications
```

## Varnish

`varnishstat -j` (formas do Varnish 6.5 e posteriores, e anteriores), e a saúde dos backends através de `varnishadm backend.list -j`. Para um Varnish num contentor ou uma instância nomeada:

```yaml
integrations:
  varnish:
    command: "docker exec varnish varnishstat"   # or "varnishstat -n name"
```

Métricas: pedidos de clientes, acertos, passagens e falhas da cache, taxa de acertos (`varnish.cache_hit_rate`), objetos, expirações e despejos (`varnish.n_lru_nuked`), sessões descartadas, threads de trabalho, ligações, pedidos e falhas por backend, armazenamento utilizado e livre. Uma verificação `varnish.backend_healthy` por backend (crítica quando falha as suas sondagens). Sem acesso ao segredo do `varnishadm`, a saúde dos backends não é lida e o resto continua.

## Squid

Páginas do gestor de cache servidas pelo Squid na sua própria porta (`http://127.0.0.1:3128/squid-internal-mgr/counters` e `info`); a configuração predefinida (`http_access allow localhost manager`) basta a partir da própria máquina. Um `cachemgr_passwd` indica-se como `password`.

Métricas: pedidos de clientes, acertos, erros, KiB trocados com clientes e servidores, taxa de acertos (`squid.cachemgr.client_http.hit_rate`), pedidos abortados, clientes, descritores de ficheiros utilizados e máximos, armazenamento.

## Lighttpd

Página `mod_status` (`status.status-url = "/server-status"`), lida como `?auto`. Como a porta 80 do anfitrião costuma pertencer ao Apache ou ao nginx, o endereço é indicado:

```yaml
integrations:
  lighttpd:
    url: http://127.0.0.1:8080/server-status
```

Métricas: pedidos e bytes (totais, por segundo), ligações ativas e inativas, tempo de atividade.

## Supervisor

API XML-RPC do Supervisor, através do socket Unix `[unix_http_server]` (encontrado sozinho em `/run/supervisor.sock`, `/var/run/supervisor.sock`…) ou do `[inet_http_server]` (`url: http://127.0.0.1:9001/RPC2`, `username`, `password`). Um socket em `/tmp` é invisível para o agente (`PrivateTmp` da sua unidade systemd): coloque-o em `/run`.

Uma verificação `supervisord.process.status` por programa: RUNNING OK, STARTING UNKNOWN, STOPPED aviso, FATAL, EXITED e BACKOFF crítico, com o motivo indicado pelo Supervisor. Métricas: programas por estado, tempo de atividade de cada um.

## Fluentd

O plugin `monitor_agent` do Fluentd:

```
<source>
  @type monitor_agent
  bind 127.0.0.1
  port 24220
</source>
```

Por plugin (etiquetas `plugin_id`, `type`, `plugin_category`): chunks e bytes em fila, espaço de buffer livre (`fluentd.buffer_available_buffer_space_ratios`), novas tentativas, registos emitidos e escritos, reversões, descargas lentas. Nomeie cada plugin (`@id`): sem isso, o seu identificador muda a cada reinício do Fluentd.

## PowerDNS

API do servidor web integrado, com a chave de API (`webserver=yes`, `api=yes`, `api-key=…`). Duas sondas: `powerdns` (servidor autoritativo, porta 8081) e `powerdns_recursor` (porta 8082).

```yaml
integrations:
  powerdns:
    url: http://127.0.0.1:8081
    api_key: "…"
  powerdns_recursor:
    url: http://127.0.0.1:8082
    api_key: "…"
```

Servidor autoritativo: consultas UDP e TCP, respostas, latência, caches de pacotes e de consultas (taxa de acertos), SERVFAIL, tempos limite, pacotes corrompidos, fila, assinaturas. Recursor: perguntas, consultas de saída, respostas por intervalo de latência, caches e taxa de acertos, SERVFAIL, NXDOMAIN, tempos limite, consultas simultâneas, latência. Verificações `powerdns.authoritative.security_status` e `powerdns.recursor.security_status`: aviso quando o PowerDNS recomenda uma atualização, crítica quando a versão é vulnerável.

## OpenLDAP

Base de dados `cn=Monitor` do slapd: ligações, operações iniciadas e concluídas por tipo, bytes e entradas enviados, threads (`openldap.threads`, etiqueta `status`), esperas de leitura e de escrita, tempo de atividade. A base de dados `monitor` tem de ser declarada no slapd com acesso de leitura para a conta do agente:

```ldif
dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: back_monitor

dn: olcDatabase={2}monitor,cn=config
changetype: add
objectClass: olcDatabaseConfig
olcDatabase: {2}monitor
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" read by * none
```

```yaml
integrations:
  openldap:
    url: "ldapi://%2Frun%2Fslapd%2Fldapi"   # SASL EXTERNAL: root identity of the socket
    # or: url: ldaps://ldap.example:636, bind_dn: "cn=hypha,dc=example,dc=com", password: "…"
```

## Keycloak

Saúde na porta de gestão (`KC_HEALTH_ENABLED=true`, `/health/ready`, base de dados incluída) e sessões através da API de administração. Para as sessões, um cliente confidencial do realm `master` com «Service accounts roles», cuja conta de serviço detenha `view-realm` e `view-users` do cliente `<realm>-realm` de cada realm lido:

```yaml
integrations:
  keycloak:
    url: http://127.0.0.1:9000          # management port
    admin_url: http://127.0.0.1:8080
    client_id: hypha
    client_secret: "…"
    # realms: [customers]               # empty: all the account can see
```

Métricas: `keycloak.health.ready`, sessões ativas e offline por realm e por cliente, utilizadores por realm. Verificações `keycloak.can_connect` (DOWN: crítica, com as verificações em falha) e `keycloak.admin_api`. As métricas JVM e HTTP do Keycloak só são publicadas no formato Prometheus (`/metrics`): leia-as com o [leitor OpenMetrics](/pt/docs/generic-collection/).

## Sonatype Nexus

API REST: disponibilidade (`/service/rest/v1/status`) e capacidade de escrita (`nexus.writable`, crítica quando só de leitura) sem conta; com uma conta cuja função detenha `nx-metrics-all` e `nx-blobstores-read`: verificações de saúde do sistema (`nexus.health`, aviso com os nomes das verificações em falha), heap da JVM, threads, pedidos e respostas HTTP por classe, latência, tamanho e espaço livre dos blob stores.

```yaml
integrations:
  nexus:
    url: http://127.0.0.1:8081
    username: hypha
    password: "…"
```

## Harbor

API v2.0: saúde de cada componente (`harbor.component`, sem necessidade de conta) e do conjunto (`harbor.status`), versão e indicador de só de leitura; com uma conta de administrador: projetos, repositórios, armazenamento consumido, disco do registo (`harbor.disk.usage`).

```yaml
integrations:
  harbor:
    url: https://harbor.example
    username: admin
    password: "…"
```

## ZooKeeper

Comandos de quatro letras `mntr` e `ruok` em `127.0.0.1:2181`. Desde o ZooKeeper 3.5, têm de ser listados em `4lw.commands.whitelist=mntr,ruok,srvr` (`ZOO_4LW_COMMANDS_WHITELIST` na imagem Docker oficial). Métricas: latências, pedidos pendentes, ligações, znodes, watches, efémeros, tamanho dos dados, descritores de ficheiros, seguidores e seguidores sincronizados (no líder), pacotes, função (`zookeeper.server_state`). Verificações `zookeeper.can_connect` e `zookeeper.ruok`.

## Ceph

`ceph status` e `ceph df` em JSON, num nó do cluster com a ferramenta `ceph` e um chaveiro legível; em modo auto, só quando `/etc/ceph/ceph.conf` existe. Um cliente só de leitura basta (`ceph auth get-or-create client.hypha mon 'allow r' mgr 'allow r'`):

```yaml
integrations:
  ceph:
    command: "ceph --id hypha"          # or "docker exec ceph ceph", "cephadm shell -- ceph"
```

Métricas (etiqueta `ceph_fsid`): monitores e quórum, OSD up e in, grupos de colocação por estado e parte active+clean, capacidade e utilização, débito e operações, utilização e espaço disponível de cada pool. Verificação `ceph.overall_status`: HEALTH_WARN como aviso, HEALTH_ERR como crítica, com as verificações de saúde não silenciadas. Basta um agente por cluster.
