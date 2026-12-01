---
id: self-hosted-apps
path: /pt/docs/self-hosted-apps/
title: "Aplicações de alojamento próprio: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: Aplicações de alojamento próprio
section: Integrações
order: 29
updated: 2026-11-21
description: "Monitorizar as aplicações de alojamento próprio mais populares com o HYPHA: Nextcloud, Jellyfin, Syncthing, Immich, Gitea e Forgejo, Matrix Synapse, Home Assistant e Mastodon, através da sua API ou das suas métricas Prometheus."
lead: "Oito aplicações que as pessoas alojam elas próprias, lidas pela sua interface nativa: saúde, utilizadores, filas de tarefas, armazenamento, sincronização, com modelos de monitores e um painel pronto a usar para cada uma."
---
## Em resumo

Cada aplicação é lida da forma mais direta que oferece: a sua API quando as suas métricas Prometheus não cobrem o essencial (Nextcloud, Jellyfin, Syncthing, Immich), caso contrário um perfil do [leitor OpenMetrics](/pt/docs/generic-collection/). Tudo foi testado com o software real a correr num contentor num ambiente de teste da S33D (última coluna).

| Aplicação | Recolha | Ativação | Espaço de nomes | Testado em |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` e API serverinfo | assim que `url` está definido | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` e API do servidor | auto em `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: API REST | auto em `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (dois dispositivos ligados) |
| Immich | sonda: API do servidor | assim que `url` está definido | `immich.*` | Immich 3.4.2 |
| Gitea e Forgejo | perfil `gitea` ou `forgejo` (`/metrics`) | a declarar | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | perfil `synapse` (`/_synapse/metrics`) | a declarar | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | perfil `homeassistant` (`/api/prometheus`) | a declarar | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | perfis `mastodon` e `mastodon_streaming` | a declarar | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

As sondas só leem: nenhuma escrita, nenhuma tarefa iniciada, nenhuma chamada que leve a aplicação a contactar um serviço exterior. O melhor é colocar as chaves num ficheiro que só o agente possa ler (`api_key_file`, `token_file`), relido a cada recolha: uma chave alterada é tida em conta sem reiniciar o agente. O `hypha-agent check-config` mostra-as ocultadas.

```yaml
integrations:
  nextcloud: {url: "https://cloud.example", token_file: /etc/hypha/nextcloud.token}
  jellyfin: {api_key_file: /etc/hypha/jellyfin.key}          # default url: http://127.0.0.1:8096
  syncthing: {api_key_file: /etc/hypha/syncthing.key}        # default url: http://127.0.0.1:8384
  immich: {url: "http://127.0.0.1:2283", api_key_file: /etc/hypha/immich.key}
  openmetrics:
    - profile: forgejo                                       # or gitea
      bearer_token_file: /etc/hypha/forgejo-metrics.token
    - profile: synapse
    - profile: homeassistant
      bearer_token_file: /etc/hypha/homeassistant.token
    - {profile: mastodon, name: mastodon-web, url: "http://127.0.0.1:9394/metrics"}
    - {profile: mastodon, name: mastodon-sidekiq, url: "http://127.0.0.1:9395/metrics"}
    - profile: mastodon_streaming
```

As quatro sondas aceitam `instances` (vários Nextcloud ou Syncthing numa máquina, cada um com o seu `name`, etiqueta `instance_name`).

## Nextcloud

A sonda lê `status.php` sem conta (instalado, modo de manutenção, atualização da base de dados pendente, versão) e depois a API da aplicação **serverinfo** (fornecida e ativada por omissão). O mais simples é um token próprio do serverinfo, que só dá acesso a estas estatísticas:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

O mesmo token vai para `token_file` (cabeçalho `NC-Token`). Caso contrário, uma conta de administrador e uma palavra-passe de aplicação (`username`, `password`).

- Verificações: `nextcloud.can_connect`, `nextcloud.status` (crítica em modo de manutenção, quando a base de dados espera por `occ upgrade` ou quando a instalação está inacabada; o serverinfo não é então consultado).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (etiqueta `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (etiqueta `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (espaço livre da pasta de dados), `nextcloud.database.size` (etiqueta `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

As contagens de ficheiros e de armazenamentos são as que o serverinfo mantém atualizadas através da sua tarefa em segundo plano (`occ serverinfo:update-storage-statistics` atualiza-as). As atualizações de aplicações não são lidas: a sonda conserva as predefinições do serverinfo (`skipApps`, `skipUpdate`) para que o Nextcloud nunca seja levado a consultar a loja de aplicações.

O Nextcloud 35 (visto no teste) também publica `/metrics` em formato OpenMetrics (utilizadores ativos, sessões, tarefas em segundo plano), limitado ao loopback por omissão (`openmetrics_allowed_clients` em `config.php`): o leitor genérico pode lê-lo, a sonda cobre o essencial.

## Jellyfin

Sem chave, a sonda lê `/health` (`Healthy`, `Degraded`, `Unhealthy`) e a versão pública. Com uma chave de API (**Painel › Chaves de API**), lê também as sessões, as bibliotecas e as tarefas agendadas. O Jellyfin 12.4 só aceita a chave no cabeçalho `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` e `?api_key=` são recusados): é isso que o agente envia.

- Verificações: `jellyfin.can_connect`, `jellyfin.health` (aviso se `Degraded`, crítica se `Unhealthy`), `jellyfin.scheduled_tasks` (aviso quando a última execução de uma tarefa falhou, com o seu nome e mensagem).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sessões ativas nos últimos 16 minutos: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (etiqueta `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (etiqueta `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

O `/metrics` do Jellyfin (`EnableMetrics` em `system.xml`) só publica métricas do runtime .NET e dos pedidos HTTP: o leitor genérico também o pode ler.

## Syncthing

Sem chave, a sonda lê `/rest/noauth/health`. Com a chave da GUI (**Ações › Definições › GUI › Chave de API**, cabeçalho `X-API-Key`), lê dispositivos, ligações, pastas e erros de minuto a minuto. Como `/rest/db/status` é dispendioso para o Syncthing, a sonda faz um pedido por pasta por minuto, e pára às 100 pastas.

- Verificações: `syncthing.can_connect`; `syncthing.folder` por pasta (etiquetas `folder`, `folder_label`, `folder_type`): crítica em caso de erro (marcador `.stfolder` em falta, permissões, disco), aviso quando os ficheiros não podem ser recebidos ou o vigilante de alterações falha, OK quando em pausa; `syncthing.device` por dispositivo remoto (etiquetas `device`, `device_id` em 7 carateres): OK ligado ou em pausa, aviso desligado, com a data em que foi visto pela última vez.
- Pastas: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (etiqueta `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Dispositivos: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 enquanto ligado), `syncthing.device.transfer.in` e `.transfer.out` (bytes); `syncthing.devices` (etiqueta `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

O Syncthing 2.1 também publica `/metrics` (chave exigida): estados e volumes das pastas como códigos, sem erros nem dispositivos em falta; a sonda REST fornece-os em palavras claras.

## Immich

Sem chave, a sonda lê `/api/server/ping` e a versão. Com uma chave de API (**Definições da conta › Chaves de API**) que detenha as permissões `server.storage`, `server.statistics` e `job.read` (e nada mais), lê o disco da biblioteca, o número de fotografias e de vídeos e as filas de tarefas.

- Verificações: `immich.can_connect`, `immich.queues` (aviso quando uma fila está em pausa ou contém tarefas falhadas, com os seus nomes).
- `immich.storage.size`, `.storage.used`, `.storage.available` (bytes), `immich.storage.usage` (%).
- `immich.assets` e `immich.usage.by_type` (etiqueta `type`: `photo`, `video`), `immich.usage`, `immich.users`; por conta (etiqueta `user`): `immich.user.usage`, `immich.user.assets`, e com quota `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (etiquetas `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… e `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

As métricas Prometheus do Immich (`IMMICH_TELEMETRY_INCLUDE=all`, portas 8081 e 8082) dão sobretudo durações internas e atividade das filas, sem o disco nem o estado das filas: o leitor genérico também as pode ler. Armadilha vista no Immich 3.4.2: com o endereço de escuta predefinido (`::`), ambas as portas respondem «400 Bad Request» a todos os pedidos; definir `IMMICH_HOST=0.0.0.0` torna-as legíveis.

## Gitea e Forgejo

No `app.ini`: `[metrics] ENABLED = true` (ou `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` num contentor). Com `[metrics] TOKEN = …`, o token vai para `bearer_token_file`. O Forgejo publica as mesmas famílias `gitea_*` que o Gitea: os perfis `gitea` e `forgejo` são idênticos e dão os mesmos nomes `gitea.*`, logo os mesmos painéis e monitores (`instance_name` distingue-os).

- `gitea.repositories`, `gitea.users` (etiqueta `state`: `active`, `inactive` no Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (etiqueta `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

São contagens da base de dados (indicadores): a saúde da forja é seguida através de `openmetrics.can_connect` e de um teste sintético HTTP à interface web.

## Matrix Synapse

No `homeserver.yaml`: `enable_metrics: true` e um listener dedicado, ligado ao loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (etiquetas `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, etiqueta `name`: `federation_sender`, `appservice_sender`…).
- Federação: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Utilizadores: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (espera por uma ligação à base de dados), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

A saúde pública do Synapse é também seguida por um teste sintético HTTP a `/health` (resposta `OK`) do listener de clientes.

## Home Assistant

No `configuration.yaml`: `prometheus:` (a integração Prometheus nativa). A sua rota `/api/prometheus` exige um token de acesso de longa duração (**Perfil › Segurança › Tokens de acesso de longa duração**), definido em `bearer_token_file`.

- Por entidade (etiquetas `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = indisponível), `homeassistant.entity.state_changes`.
- Sensores: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (etiqueta `state`).
- Termóstatos: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (etiqueta `action`).
- `homeassistant.update.available` (1 = uma atualização está à espera), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Uma casa com várias centenas de entidades ultrapassa o limite de 2000 séries de um alvo (pelo menos duas séries por entidade): aumente `max_series` na entrada, ou exclua domínios na configuração da integração Prometheus do Home Assistant (`filter`). Outras famílias (`homeassistant_sensor_unit_*`, tempos de atualização) podem ser acrescentadas através de `metrics` e `rename`.

## Mastodon

Variáveis de ambiente do Mastodon (vistas na 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, e ou `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web e Sidekiq servem cada um o seu `/metrics` em `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 por omissão: uma porta por serviço quando correm na mesma máquina), ou o processo `bin/prometheus_exporter` que os reúne. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` acrescenta as filas do Sidekiq (tamanho, latência), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` os pedidos HTTP. O servidor de streaming publica `/metrics` na sua porta (4000) sem qualquer definição.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (detalhado): `mastodon.http.requests` (etiqueta `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (resumos em s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (com o cabeçalho `X-Request-Start` do proxy inverso).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (etiqueta `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` e `.queue.latency` (s, por `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (etiqueta `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` e `.messages_sent` (etiqueta `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

As métricas do Puma e das filas do Sidekiq são reunidas pelo Mastodon a intervalos: logo após um reinício, faltam durante algum tempo. A saúde pública é também seguida por um teste sintético HTTP a `/health` (resposta `OK`) e a `/api/v1/streaming/health`.

## Modelos de monitores

Em **Monitores › Novo › A partir de um modelo**, família **Applications auto-hébergées** (aplicações de alojamento próprio):

- **Nextcloud**: inacessível, fora de serviço (manutenção, atualização pendente), espaço livre (GiB), OPcache cheia.
- **Jellyfin**: inacessível, em mau estado, tarefas agendadas falhadas, transcodificações simultâneas.
- **Syncthing**: inacessível, pasta com defeito, dispositivo desligado, dispositivo ausente há N horas, pasta atrasada há uma hora.
- **Immich**: inacessível, filas de tarefas bloqueadas (em pausa, falhas), disco da biblioteca, tarefas em espera.
- **Gitea e Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: alvo inacessível (por `instance_name`); atraso no tratamento de eventos, fila de federação e pedidos lentos no Synapse; entidade indisponível, bateria fraca e atualização disponível no Home Assistant; filas do Sidekiq atrasadas, tarefas a repetir e pedidos em espera no Puma para o Mastodon.

## Painéis prontos a usar

**Painéis › Catálogo**, família **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea e Forgejo, Matrix Synapse, Home Assistant, Mastodon (com streaming), instalados com um clique e depois editáveis como qualquer painel.

## O que foi testado

Cada aplicação correu num contentor no ambiente de teste da S33D, com contas e dados de teste criados para a ocasião. O agente leu-a primeiro em modo de ensaio, depois o agente 0.11 da máquina de teste enviou as suas métricas para o HYPHA: todas as verificações e todas as métricas dos painéis prontos a usar foram lá vistas, exceto `synapse.push.processed` e `synapse.push.failed` (sem gateway de push no teste).

Falhas provocadas, vistas e depois repostas: Nextcloud em modo de manutenção (`nextcloud.status` crítica); Jellyfin, Home Assistant e o Sidekiq do Mastodon parados (crítica); segundo Syncthing parado (`syncthing.can_connect` crítica, e no primeiro, dispositivo desligado como aviso com a sua data da última ligação); pasta Syncthing sem o seu marcador `.stfolder` (crítica); fila do Immich em pausa (aviso).

Ainda por ver numa instalação real: transcodificação do Jellyfin, pushes e federação do Synapse entre dois servidores Matrix, uma casa Home Assistant com várias centenas de entidades (o teste tinha 127), Mastodon federado sob carga, quotas do Immich; as tarefas agendadas falhadas do Jellyfin e as tarefas falhadas do Immich só são testadas com respostas reais alteradas nos testes.
