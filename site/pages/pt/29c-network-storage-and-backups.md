---
id: network-storage-backups
path: /pt/docs/network-storage-backups/
title: "Rede, armazenamento e cópias de segurança de alojamento próprio: Pi-hole, AdGuard Home, Unbound, Caddy, MinIO, Mosquitto, Proxmox Backup Server, Borg, restic"
nav: Rede, armazenamento e cópias de segurança
section: Integrações
order: 29
updated: 2026-11-21
description: Monitorizar serviços de rede e de dados de alojamento próprio com o HYPHA - Pi-hole e AdGuard Home (filtragem DNS), Unbound, Caddy, MinIO, o broker MQTT Mosquitto, Proxmox Backup Server, Borg e restic (idade da última cópia de segurança).
lead: Consultas DNS e bloqueio, servidores a montante, capacidade do armazenamento de objetos, clientes MQTT e, sobretudo, a idade e o estado da última cópia de segurança de cada grupo ou repositório, só de leitura.
---
## Em resumo

| Software | Recolha | Ativação | Espaço de nomes | Testado em |
|---|---|---|---|---|
| Pi-hole | API REST do Pi-hole 6 (`/api`) | auto se `/etc/pihole` existir, ou `password` definida | `pihole.*` | Pi-hole 6.6 (FTL 6.9) |
| AdGuard Home | API `/control` (conta da interface web) | assim que `username` e `password` estão definidos | `adguard.*` | AdGuard Home 1.0.0 |
| Unbound | `unbound-control stats_noreset` | auto se `/etc/unbound/unbound.conf` existir | `unbound.*` | Unbound 1.26.2 (Debian 13) |
| Caddy | API de administração (`:2019`) + perfil OpenMetrics `caddy` | sonda auto em `127.0.0.1:2019`; perfil a declarar | `caddy.*` | Caddy 2.11.9 |
| MinIO | perfis OpenMetrics `minio` e `minio_bucket` | a declarar | `minio.*` | MinIO RELEASE.2025-10-15T17-29-55Z |
| Mosquitto | tópicos `$SYS` sobre MQTT 3.1.1 | auto se `/etc/mosquitto` existir, ou `username` definido | `mosquitto.*` | Mosquitto 2.1.4 |
| Proxmox Backup Server | API (`:8007`), token com a função Audit | assim que o token está definido | `proxmox_backup.*` | PBS 4.2.14 |
| Borg | `borg list --json` (e `borg info`) | assim que um repositório é declarado | `borg.*` | Borg 1.4.4 (servidor 1.4.0) |
| restic | `restic snapshots --json` (e `restic stats`) | assim que um repositório é declarado | `restic.*` | restic 0.18.1, rest-server |

Cada software foi executado num ambiente de teste da S33D, num contentor, com dados reais: consultas DNS reais, cópias de segurança reais e depois falhas provocadas (cópia interrompida, chunk corrompido, servidor a montante parado). As sondas aceitam **instâncias** (`instances:`, uma entrada nomeada por servidor adicional) e **etiquetas fixas** (`tags:`) acrescentadas a todas as suas métricas e verificações. Nunca se escreve nada neste software.

## Pi-hole

O Pi-hole 6 serve uma API REST no seu servidor web (portas 80 e 443 por omissão). Crie uma **palavra-passe de aplicação** (Settings › Web interface / API › Configure app password): dispensa a autenticação de dois fatores e pode ser removida sem tocar na palavra-passe da interface.

```yaml
integrations:
  pihole:
    url: http://127.0.0.1           # or https://127.0.0.1 with insecure: true (self-signed certificate)
    password: "app password"
```

O agente abre uma sessão na primeira recolha, conserva-a enquanto o Pi-hole a aceitar e fecha-a quando pára: o Pi-hole limita o número de sessões abertas. Um Pi-hole sem palavra-passe é lido sem `password`.

| Métrica | Significado |
|---|---|
| `pihole.queries.total`, `.blocked`, `.cached`, `.forwarded`, `.unique_domains` | nas últimas 24 horas (janela deslizante do FTL) |
| `pihole.queries.percent_blocked` | parte das consultas bloqueadas (%) |
| `pihole.queries.frequency` | consultas por segundo (média recente do FTL) |
| `pihole.queries.by_status` (`status`), `pihole.queries.by_reply` (`reply`) | consultas por tratamento (gravity, cache, forwarded…) e por resposta |
| `pihole.clients.active`, `pihole.clients.total` | clientes |
| `pihole.gravity.domains_blocked`, `pihole.gravity.age` | domínios listados, segundos desde a última atualização das listas |
| `pihole.blocking.enabled` | 1 quando o bloqueio está ativo |
| `pihole.messages`, `pihole.messages.by_type` | avisos do FTL (Tools › Diagnosis) |
| `pihole.updates_available` | componentes (core, web, FTL) para os quais o Pi-hole indica uma versão mais recente |

Verificações: `pihole.can_connect` e `pihole.blocking` (aviso: bloqueio desativado, com o tempo restante; crítica: bloqueio em falha).

## AdGuard Home

O agente lê `/control/status`, `/control/stats` e `/control/filtering/status` com a conta da interface web, em autenticação básica. Nunca chama `/control/version.json` (que consulta os servidores da AdGuard) nem qualquer rota de escrita.

```yaml
integrations:
  adguard:
    url: http://127.0.0.1:3000
    username: admin
    password: "…"
```

| Métrica | Significado |
|---|---|
| `adguard.queries`, `.queries.blocked`, `.queries.percent_blocked` | na janela de estatísticas do AdGuard Home (24 h por omissão) |
| `adguard.queries.safebrowsing`, `.safesearch`, `.parental` | respostas substituídas pela navegação segura, pela pesquisa segura, pelo controlo parental |
| `adguard.processing_time` | tempo médio de processamento (ms) |
| `adguard.upstream.responses`, `adguard.upstream.avg_time` (`upstream`) | respostas e tempo médio (ms) de cada servidor a montante |
| `adguard.filter.rules`, `adguard.filter.age` (`filter`) | regras e idade (s) de cada lista ativa |
| `adguard.filters.enabled`, `.rules`, `.empty`, `.oldest_update_age` | listas ativas, total de regras, listas vazias ou nunca transferidas, atualização mais antiga |
| `adguard.running`, `adguard.protection_enabled`, `adguard.filtering.enabled` | 1/0 |

Verificações: `adguard.can_connect` e `adguard.protection` (aviso: proteção desativada; crítica: servidor DNS parado).

## Unbound

Ative o canal de controlo (o pacote Debian já o faz, num socket Unix) e, de preferência, as estatísticas alargadas:

```text
server:
    extended-statistics: yes
remote-control:
    control-enable: yes
    control-interface: /run/unbound.ctl
```

```yaml
integrations:
  unbound:
    command: unbound-control                   # "docker exec unbound unbound-control" in a container
    # config_file: /etc/unbound/unbound.conf   # passed with -c
```

O agente executa `unbound-control stats_noreset` de 30 em 30 segundos, sem shell: os contadores não são repostos. Os contadores dão uma diferença por intervalo; se outra ferramenta ler `stats` (que repõe), perde-se um único intervalo.

- Contadores: `unbound.num.queries`, `.cachehits`, `.cachemiss`, `.prefetch`, `.expired`, `.recursivereplies`, `unbound.num.answer.rcode` (`rcode`), `unbound.num.query.type` (`query_type`), `unbound.num.answer.secure`, `.bogus`, `unbound.num.rrset.bogus`, `unbound.requestlist.exceeded`, `.overwritten`, `unbound.unwanted.queries`, `.replies`, `unbound.num.query.tcp`, `.tls`, `.https`, `.ipv6`.
- Indicadores: `unbound.cache.hit_rate` (%), `unbound.requestlist.avg`, `.max`, `.current`, `unbound.recursion.time.avg`, `.median` (s), `unbound.time.up`, `unbound.mem.cache.rrset`, `.message`, `unbound.msg.cache.count`, `unbound.rrset.cache.count`, `unbound.infra.cache.count`, `unbound.key.cache.count`.

Verificação `unbound.can_connect`: crítica quando o `unbound-control` falha (Unbound parado, canal de controlo desativado, chaves ilegíveis).

## Caddy

O Caddy serve as suas métricas Prometheus na sua API de administração (`/metrics`, porta 2019). As métricas do servidor HTTP exigem a opção global `metrics`:

```text
{
	metrics
}
```

```yaml
integrations:
  openmetrics:
    - profile: caddy                 # http://127.0.0.1:2019/metrics
  caddy:
    url: http://127.0.0.1:2019       # admin API probe (auto)
```

Perfil `caddy`: `caddy.http.requests`, `caddy.http.requests_in_flight`, `caddy.http.request_errors` (por `server` e `handler`), `caddy.http.request.duration` (histograma: `.count` por `code` = respostas por código, `.p95`…), `caddy.http.response.duration`, `caddy.http.request.size`, `caddy.http.response.size`, `caddy.reverse_proxy.upstream.healthy` (1/0 por `upstream`), `caddy.config.last_reload_successful`, `caddy.config.last_reload_success_timestamp`, `caddy.process.resident_memory`, `caddy.go.goroutines`.

A sonda `caddy` só lê (GET) `/config/apps/http/servers` (`caddy.servers`, `caddy.routes`) e `/reverse_proxy/upstreams` (`caddy.upstream.requests`: pedidos em curso, `caddy.upstream.fails`: falhas contadas pelas verificações de saúde passivas, `caddy.upstreams`, `caddy.upstreams.failing`). Verificação `caddy.can_connect`. A API de administração nunca deve ser aberta à rede.

## MinIO

O MinIO serve as suas métricas em `/minio/v2/metrics/cluster` (cluster) e `/minio/v2/metrics/bucket` (por bucket). Crie o token Prometheus do MinIO e guarde depois o valor `bearer_token` num ficheiro que só o agente possa ler:

```text
mc admin prometheus generate myalias cluster
```

```yaml
integrations:
  openmetrics:
    - profile: minio                 # http://127.0.0.1:9000/minio/v2/metrics/cluster
      bearer_token_file: /etc/hypha/minio.token
    - profile: minio_bucket          # /minio/v2/metrics/bucket, same token
      bearer_token_file: /etc/hypha/minio.token
```

Sem token, o MinIO responde 403, a menos que `MINIO_PROMETHEUS_AUTH_TYPE=public`. Num cluster, um agente basta (o endpoint do cluster agrega todos os nós; etiqueta `server`).

- Saúde: `minio.cluster.health.status` (1 = saudável), `minio.cluster.nodes.online`, `.offline`, `minio.cluster.drives.online`, `.offline`, `.total`, `minio.cluster.erasure_set.healing_drives`, `.online_drives`, `.status`, `.write_quorum` (`pool`, `set`).
- Capacidade: `minio.cluster.capacity.usable.free`, `.total`, `minio.cluster.capacity.raw.free`, `.total` (bytes).
- Utilização (após a primeira passagem do scanner do MinIO): `minio.cluster.usage.objects`, `.bytes`, `.versions`, `minio.cluster.buckets`; por bucket: `minio.bucket.usage.bytes`, `.objects`, `minio.bucket.requests`, `minio.bucket.traffic.received`, `.sent` (`bucket`).
- API S3: `minio.s3.requests` (`api`), `minio.s3.requests.errors`, `.4xx_errors`, `.5xx_errors`, `.inflight`, `.waiting`, `minio.s3.requests.rejected.auth`, `.invalid`, `.timestamp`, `.header`, `minio.s3.traffic.received`, `.sent`.
- Nós: `minio.node.uptime`, `minio.node.process.resident_memory`, `minio.node.fd.open`, `.limit`.

O MinIO já não publica imagens nem binários da sua edição gratuita: a versão testada foi construída a partir dos seus códigos-fonte oficiais.

## Mosquitto

O agente liga-se ao broker em MQTT 3.1.1, subscreve `$SYS/broker/#` em QoS 0, lê os valores retidos e depois desliga-se: nunca publica. Dê-lhe uma conta que só leia `$SYS`:

```text
# mosquitto_passwd -b /etc/mosquitto/passwd hypha "…"
# ACL (acl_file):
user hypha
topic read $SYS/#
```

```yaml
integrations:
  mosquitto:
    url: mqtt://127.0.0.1:1883       # mqtts://host:8883 over TLS (ca_file, insecure)
    username: hypha
    password: "…"
```

- Indicadores: `mosquitto.clients.connected`, `.disconnected`, `.total`, `.expired`, `mosquitto.subscriptions`, `mosquitto.retained_messages`, `mosquitto.messages.stored`, `mosquitto.store.messages.count`, `.bytes`, `mosquitto.heap.current`, `.maximum`, `mosquitto.connections.sockets`, `mosquitto.uptime`, `mosquitto.load.connections.1min`, `mosquitto.load.messages.received.1min`, `.sent.1min`.
- Contadores (diferença por intervalo): `mosquitto.messages.received`, `.sent`, `mosquitto.publish.messages.received`, `.sent`, `.dropped`, `mosquitto.publish.bytes.received`, `.sent`, `mosquitto.bytes.received`, `.sent`.

Verificação `mosquitto.can_connect`: conta recusada (CONNACK 4 ou 5), subscrição recusada pela ACL, ou nenhum tópico `$SYS` recebido (`sys_interval 0`).

## Proxmox Backup Server

Crie um utilizador e um token de API com a função **Audit**, no caminho `/`, para o utilizador E para o token (os direitos de um token são a interseção dos dois):

```text
proxmox-backup-manager user create hypha@pbs
proxmox-backup-manager acl update / Audit --auth-id hypha@pbs
proxmox-backup-manager user generate-token hypha@pbs readonly
proxmox-backup-manager acl update / Audit --auth-id 'hypha@pbs!readonly'
proxmox-backup-manager cert info | grep Fingerprint
```

```yaml
integrations:
  proxmox_backup:
    url: https://127.0.0.1:8007
    token_id: "hypha@pbs!readonly"
    token_secret: "…"                # value returned by generate-token
    fingerprint: "af:c8:fd:…"        # SHA-256 fingerprint of the certificate (or ca_file, or insecure: true)
    # interval: 1m
    # max_groups: 500                # backup groups followed per datastore
```

A subscrição nunca é lida. Em cada recolha:

- Datastores: `proxmox_backup.datastore.total`, `.used`, `.avail`, `.usage` (%), `.days_until_full` (estimativa do PBS), `.chunks`, `.bad_chunks`, `.gc_pending`, `.dedup_factor`, `.groups`, `.last_backup.age` (`datastore`).
- Grupos de cópia de segurança (VM, contentor, anfitrião; todos os namespaces): `proxmox_backup.group.last_backup.age` (segundos desde a última cópia) e `proxmox_backup.group.snapshots`, etiquetas `datastore`, `backup_type`, `backup_id`, `pbs_namespace`.
- Verificações (de 15 em 15 min): `proxmox_backup.datastore.snapshots`, `.snapshots.verify_failed`, `.snapshots.unverified`.
- Tarefas falhadas desde a recolha anterior: `proxmox_backup.tasks.failed` (`pbs_task`) e um evento por tarefa.
- Servidor: `proxmox_backup.node.cpu`, `.memory.used`, `.memory.total`, `.root.used`, `.root.total`, `.uptime`, `.load.1`.

Verificações: `proxmox_backup.can_connect`, `proxmox_backup.datastore` (crítica: datastore em erro), `proxmox_backup.job` (última execução de cada tarefa de verificação, prune, sync e recolha de lixo; crítica em caso de falha), `proxmox_backup.backup` (última tarefa de cópia de cada grupo em 7 dias, relida de 5 em 5 min: crítica em caso de falha, limpa assim que a seguinte tem êxito).

## Borg e restic

O agente executa a ferramenta instalada na máquina, sem shell e **sem bloqueio**: `borg --bypass-lock`, `restic --no-lock`. Uma cópia de segurança, um prune ou uma verificação em curso nunca é incomodada nem atrasada pela monitorização. Cada repositório é relido de 15 em 15 minutos.

```yaml
integrations:
  borg:
    repositories:
      - name: server
        repository: ssh://borg@backup.example/./repo
        passphrase_file: /etc/hypha/borg-server.pass       # root, mode 600 or 400
        rsh: "ssh -i /root/.ssh/borg -o BatchMode=yes"
  restic:
    repositories:
      - name: nas
        repository_file: /etc/hypha/restic-nas.repo        # address with credentials (rest:, s3:…)
        password_file: /etc/hypha/restic-nas.pass
      - name: local
        repository: /srv/restic
        password_file: /etc/hypha/restic-local.pass
    # stats: true      # repository size (borg info, restic stats), re-read every 6 h
    # interval: 15m
    # timeout: 2m
```

- A frase-passe nunca vai na linha de comandos nem numa variável de ambiente visível: o Borg recebe-a na sua entrada padrão (`BORG_PASSPHRASE_FD=0`), o restic lê ele próprio o seu `--password-file`. Um ficheiro de frase-passe, de palavra-passe ou de endereço aberto ao grupo ou a todos, ou que não pertença ao root, é recusado.
- `env:` passa variáveis sem segredos (por exemplo `AWS_SHARED_CREDENTIALS_FILE` que aponte para um ficheiro só do root); uma palavra-passe dentro de um endereço de repositório é recusada (use `repository_file`).
- Sob o systemd, a ferramenta executa-se na sua própria unidade limitada (512 MiB, meio núcleo, prioridade de E/S baixa, limitada a `timeout`): um repositório grande não pesa sobre o agente. O Borg guarda o seu diretório de trabalho em `/var/lib/hypha/borg`.
- O restic repete durante vários minutos contra um servidor inacessível: a recolha pára em `timeout` e a verificação passa a crítica.

| Métrica | Significado |
|---|---|
| `borg.last_archive.age` | segundos desde o início do último arquivo completo |
| `borg.archives`, `borg.checkpoints` | arquivos completos, checkpoints (`.checkpoint`) |
| `borg.repository.last_modified.age` | segundos desde a última escrita no repositório |
| `borg.repository.unique_csize`, `.unique_size`, `.total_size` | com `stats: true`: tamanho armazenado (deduplicado e comprimido), deduplicado, total |
| `restic.last_snapshot.age` | segundos desde o último snapshot |
| `restic.snapshots`, `restic.host.last_snapshot.age` (`restic_host`) | snapshots, idade do último por máquina |
| `restic.last_snapshot.files`, `.bytes`, `.added`, `.duration` | último snapshot (restic 0.17 ou posterior) |
| `restic.repository.size`, `.uncompressed_size`, `.compression_ratio` | com `stats: true` |

Etiqueta `repository` (o `name` do repositório). Verificações: `borg.can_connect` e `restic.can_connect` (repositório legível, senão crítica: servidor inacessível, frase-passe recusada, ficheiro mal protegido), `borg.backup` (aviso: a última cópia parou a meio, um checkpoint mais recente do que o último arquivo completo; crítica: nenhum arquivo) e `restic.backup` (crítica: nenhum snapshot).

## Modelos de monitores

- **DNS**: Pi-hole inacessível, bloqueio do Pi-hole desativado, listas de bloqueio do Pi-hole antigas, avisos do Pi-hole, AdGuard Home inacessível, proteção do AdGuard Home desativada, listas de filtros antigas ou vazias, Unbound inacessível, respostas SERVFAIL do Unbound, consultas descartadas pelo Unbound, respostas DNSSEC inválidas.
- **Web**: API de administração do Caddy inacessível, upstream do Caddy em baixo, recarregamento da configuração do Caddy falhado, respostas 5xx do Caddy.
- **Armazenamento**: cluster MinIO em mau estado, discos ou nós MinIO offline, discos em recuperação, pouco espaço livre no MinIO, erros 5xx da API S3.
- **Filas de mensagens**: Mosquitto inacessível, mensagens MQTT descartadas, clientes MQTT em falta.
- **Cópias de segurança**: Proxmox Backup Server inacessível, datastore indisponível ou quase cheio, cópia PBS falhada, tarefa PBS falhada, snapshots que falham a verificação, repositório Borg ou restic ilegível, última cópia Borg interrompida, repositório restic sem snapshots, e **última cópia demasiado antiga** para o PBS (por grupo), o Borg e o restic (por repositório), limiares em horas (48 h crítica, 26 h aviso por omissão).

## Painéis prontos a usar

**Painéis › Catálogo**: Pi-hole, AdGuard Home e Unbound (família **DNS**), Caddy (**Web**), MinIO (**Armazenamento**), Mosquitto (**Filas de mensagens**), Proxmox Backup Server, Borg e restic (**Cópias de segurança**).

## Não testado

- Cluster MinIO com vários nós (testado num nó e num disco) e recuperação de discos.
- Proxmox Backup Server: sincronização entre dois servidores, fitas, datastores amovíveis e namespaces (lidos através da API, sem teste real).
- Pi-hole 6 em HTTPS e autenticação de dois fatores; AdGuard Home atrás de um proxy inverso.
- Mosquitto sobre TLS (`mqtts://`); outros brokers MQTT (EMQX, HiveMQ: os seus tópicos `$SYS` diferem).
- Borg 2 (novo formato e novos comandos); repositórios restic em S3 ou SFTP.
