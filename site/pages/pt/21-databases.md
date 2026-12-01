---
id: databases
path: /pt/docs/databases/
title: Bases de dados, caches, filas e motores de pesquisa
nav: Bases de dados
section: Integrações
order: 21
updated: 2026-11-20
description: "PostgreSQL e as suas consultas mais dispendiosas (DBM), MySQL e MariaDB, Redis e Valkey, Memcached, MongoDB, RabbitMQ, OpenSearch e Elasticsearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase, SQL Server: definições, permissões e métricas."
lead: Cada integração lê o software com uma conta de monitorização só de leitura, ou através do socket local sempre que possível.
---
## PostgreSQL

Ativa por omissão se o socket `/var/run/postgresql/.s.PGSQL.5432` existir. O agente liga-se através desse socket como utilizador do sistema `postgres` (autenticação `peer`, sem palavra-passe), numa sessão só de leitura.

```yaml
integrations:
  postgres:
    enabled: auto
    # or a monitoring account holding the pg_monitor role:
    # dsn: postgres://hypha:password@127.0.0.1:5432/postgres?sslmode=disable
    dbm: auto
```

Métricas: ligações e a sua parte do máximo, transações confirmadas e revertidas, linhas lidas e escritas, tamanhos das bases de dados, taxa de acertos da cache, bloqueios, consultas em espera, consulta mais longa, sessões inativas em transação, escritor em segundo plano, função de primário ou de réplica, atraso de replicação (`postgresql.replication_delay`, `postgresql.replication.wal_lag_bytes`).

### Consultas mais dispendiosas (DBM)

Se a extensão `pg_stat_statements` existir na base de dados `postgres`, o agente envia as 50 consultas mais dispendiosas (tempo total) de 5 em 5 minutos, com o texto normalizado devolvido pelo PostgreSQL. A página **Bases de dados** ordena-as por tempo total, número de chamadas ou tempo médio, com a taxa de acertos da cache e a tendência de cada consulta.

```sql
-- postgresql.conf: shared_preload_libraries = 'pg_stat_statements' (restart needed if missing)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

O agente procura de novo a extensão uma vez por hora: depois de a criar, reinicie o `hypha-agent` para a ver de imediato.

## MySQL e MariaDB

Sem definições, o agente liga-se como `root` através do socket local `/run/mysqld/mysqld.sock` (autenticação por socket dos pacotes Debian e Ubuntu). Caso contrário, uma conta de monitorização:

```sql
CREATE USER 'hypha'@'127.0.0.1' IDENTIFIED BY '…';
GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'hypha'@'127.0.0.1';
```

```yaml
integrations:
  mysql:
    dsn: "hypha:password@tcp(127.0.0.1:3306)/"
```

Métricas: ligações (atuais, máximo, parte utilizada, recusadas, abortadas), consultas e consultas lentas, comandos por tipo, threads em execução, tabelas temporárias em disco, buffer pool InnoDB, esperas por bloqueios de linhas, tamanhos das bases de dados, atraso e estado da replicação (`mysql.replication`).

## Redis e Valkey

O comando `INFO`, em `127.0.0.1:6379` por omissão, ou um socket Unix.

```yaml
integrations:
  redis:
    address: 127.0.0.1:6379
    # username: hypha   # Redis 6+ ACL
    # password: "…"
```

Métricas: clientes ligados e bloqueados, memória utilizada, limite, fragmentação, taxa de acertos da cache, chaves, chaves expiradas e despejadas, comandos, débito de rede, replicação e réplicas, persistência em disco (`redis.persistence`).

## Memcached

O comando `stats` em `127.0.0.1:11211`: bytes e limite, taxa de acertos dos pedidos get, despejos, ligações e ligações recusadas, itens, threads.

## MongoDB

Um URI de ligação, `mongodb://127.0.0.1:27017` por omissão. Com a autenticação ativa, uma conta com a função `clusterMonitor`:

```yaml
integrations:
  mongodb:
    uri: "mongodb://hypha:password@127.0.0.1:27017/?authSource=admin"
```

Métricas: ligações atuais e disponíveis, operações, filas de leitura e de escrita, cache WiredTiger, memória residente, tamanhos das bases de dados, estado e atraso do conjunto de réplicas.

## RabbitMQ

A API de gestão (`http://127.0.0.1:15672`), com uma conta que tenha a etiqueta `monitoring` (sem conta: `guest`, que o RabbitMQ só aceita a partir da própria máquina).

```yaml
integrations:
  rabbitmq:
    url: http://127.0.0.1:15672
    username: hypha
    password: "…"
```

Métricas: ligações, canais, consumidores, filas, mensagens prontas e não confirmadas, taxas de publicação, de entrega e de confirmação, alarmes dos nós (memória, disco, descritores) através da verificação `rabbitmq.node`, mensagens por fila.

## OpenSearch e Elasticsearch

A API REST do nó local: o agente encontra o endereço em que a porta 9200 escuta, ou usa `url`.

```yaml
integrations:
  opensearch:
    url: https://127.0.0.1:9200
    username: hypha
    password: "…"
    insecure: false     # true only for a self-signed certificate
```

Métricas: saúde do cluster (`opensearch.cluster_health`), nós, shards ativos, em inicialização e não atribuídos, tarefas pendentes, heap da JVM e recolha de lixo, utilização do disco, documentos, indexação e pesquisa (taxa, latência), escritas e pesquisas rejeitadas, disjuntores acionados.

## SQL Server

No Windows, através de contadores de desempenho, quando o SQL Server está presente: `mssql.buffer_cache_hit_ratio`, `mssql.batch_requests_per_s`, `mssql.user_connections`.

## PgBouncer

Consola de administração (base de dados `pgbouncer`), com uma conta listada em `stats_users` do `pgbouncer.ini`:

```yaml
integrations:
  pgbouncer:
    dsn: postgres://hypha:password@127.0.0.1:6432/pgbouncer?sslmode=disable
```

Métricas: clientes ativos e em espera, ligações de servidor ativas, inativas, utilizadas, em teste e em início de sessão, espera mais longa (`pgbouncer.pools.maxwait`) por base de dados e utilizador; consultas, transações, bytes recebidos e enviados, tempos médios de consulta e de transação por base de dados; ligações e tamanho do pool por base de dados. Verificações `pgbouncer.can_connect` e `pgbouncer.database` (aviso para uma base de dados em pausa ou desativada).

## ProxySQL

Interface de administração (porta 6032), com a conta `admin-stats_credentials` (lê apenas as tabelas `stats`):

```yaml
integrations:
  proxysql:
    dsn: "stats:password@tcp(127.0.0.1:6032)/"
```

Métricas: transações ativas, ligações de clientes e de servidores (abertas, criadas, abortadas), consultas e consultas lentas, tempo de processamento, memória de buffers, cache de consultas (taxa de acertos), acessos negados; por servidor MySQL atrás do ProxySQL (etiquetas `hostgroup`, `backend`): ligações utilizadas e livres, ligações bem-sucedidas e falhadas, consultas, bytes, latência. Uma verificação `proxysql.backend.status` por servidor: ONLINE OK, OFFLINE_SOFT aviso, SHUNNED e OFFLINE_HARD crítico.

## ClickHouse

Interface HTTP (`http://127.0.0.1:8123`), tabelas `system.metrics`, `system.events` e `system.asynchronous_metrics`. Uma conta só de leitura basta (`readonly = 1`); sem conta, o utilizador `default`. A identidade segue nos cabeçalhos `X-ClickHouse-User` e `X-ClickHouse-Key`, nunca no URL.

```yaml
integrations:
  clickhouse:
    username: hypha
    password: "…"
```

Métricas: consultas em execução, contadas e falhadas (SELECT e INSERT em separado), duração média, linhas e bytes inseridos e lidos, inserções atrasadas e rejeitadas, fusões e mutações, ligações por protocolo, memória rastreada e residente, partes por partição (`clickhouse.part.max_per_partition`), réplicas só de leitura, atraso e fila das réplicas, número de bases de dados, tabelas e partes, tempo de atividade.

## CouchDB

API REST do nó (`/_node/_local/_stats`, `/_system`, `/_active_tasks`). O CouchDB 3 restringe estas páginas a um administrador do servidor: a sonda espera por essa conta.

```yaml
integrations:
  couchdb:
    url: http://127.0.0.1:5984
    username: admin
    password: "…"
```

Métricas: pedidos HTTP (incluindo pedidos em massa e leituras de vistas), respostas por classe de estado, tempo de resposta (média, p95, p99, máximo), leituras e escritas de documentos, bases de dados e ficheiros abertos, replicações em execução, pendentes e falhadas (`couchdb.couch_replicator.jobs.crashed`), tarefas ativas por tipo, memória Erlang e fila de execução.

## Couchbase

API REST do cluster (porta 8091), com uma conta «Read-Only Admin»:

```yaml
integrations:
  couchbase:
    url: http://127.0.0.1:8091
    username: hypha
    password: "…"
```

Métricas: RAM e disco do cluster (totais, utilizados, quotas), nós ativos, equilíbrio; por nó: CPU, memória, operações, itens; por bucket: operações por segundo, itens, memória, disco, quota de RAM utilizada (`couchbase.by_bucket.quota_percent_used`). Uma verificação `couchbase.node.health` por nó: crítica se estiver fora do cluster ou em mau estado, aviso durante o aquecimento.

## Modelos de monitores

As famílias **Bases de dados**, **Filas de mensagens** e **Pesquisa** do catálogo: inacessível, replicação parada ou atrasada, ligações quase saturadas, memória do Redis quase cheia, persistência do Redis em falha, fila do RabbitMQ a crescer, alarme de nó RabbitMQ, cluster OpenSearch degradado, heap da JVM saturada, disco na marca de água, escritas rejeitadas; clientes do PgBouncer em espera e espera demasiado longa, servidor MySQL isolado pelo ProxySQL, demasiadas partes ClickHouse, réplica ClickHouse só de leitura, replicação CouchDB em falha, nó Couchbase em baixo, bucket Couchbase quase cheio.
