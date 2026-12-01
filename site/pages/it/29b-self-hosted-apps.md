---
id: self-hosted-apps
path: /it/docs/self-hosted-apps/
title: "App self-hosted: Nextcloud, Jellyfin, Syncthing, Immich, Forgejo, Matrix, Home Assistant, Mastodon"
nav: App self-hosted
section: Integrazioni
order: 29
updated: 2026-11-21
description: "Monitora con HYPHA le applicazioni self-hosted più diffuse: Nextcloud, Jellyfin, Syncthing, Immich, Gitea e Forgejo, Matrix Synapse, Home Assistant e Mastodon, tramite la loro API o le loro metriche Prometheus."
lead: "Otto applicazioni che le persone ospitano da sé, lette tramite la loro interfaccia nativa: salute, utenti, code di job, storage, sincronizzazione, con modelli di monitor e una dashboard pronta per ciascuna."
---
## In sintesi

Ogni applicazione viene letta nel modo più diretto che offre: la sua API quando le metriche Prometheus non coprono l’essenziale (Nextcloud, Jellyfin, Syncthing, Immich), altrimenti un profilo del [lettore OpenMetrics](/it/docs/generic-collection/). Tutto è stato testato sul software reale eseguito in un container in un ambiente di test di S33D (ultima colonna).

| Applicazione | Raccolta | Attivazione | Namespace | Testato su |
|---|---|---|---|---|
| Nextcloud | sonda: `status.php` e API serverinfo | una volta impostato `url` | `nextcloud.*` | Nextcloud 35.0.3 (serverinfo 7.0.0) |
| Jellyfin | sonda: `/health` e API del server | auto su `127.0.0.1:8096` | `jellyfin.*` | Jellyfin 12.4.0 |
| Syncthing | sonda: API REST | auto su `127.0.0.1:8384` | `syncthing.*` | Syncthing 2.1.7 (due dispositivi collegati) |
| Immich | sonda: API del server | una volta impostato `url` | `immich.*` | Immich 3.4.2 |
| Gitea e Forgejo | profilo `gitea` o `forgejo` (`/metrics`) | da dichiarare | `gitea.*` | Gitea 28.4.0, Forgejo 13.0.5 |
| Matrix Synapse | profilo `synapse` (`/_synapse/metrics`) | da dichiarare | `synapse.*` | Synapse 1.165.0 |
| Home Assistant | profilo `homeassistant` (`/api/prometheus`) | da dichiarare | `homeassistant.*` | Home Assistant 2026.11.2 |
| Mastodon | profili `mastodon` e `mastodon_streaming` | da dichiarare | `mastodon.*`, `mastodon_streaming.*` | Mastodon 4.7.6 (web, Sidekiq, streaming) |

Le sonde leggono soltanto: nessuna scrittura, nessun job avviato, nessuna chiamata che farebbe contattare all’applicazione un servizio esterno. Conviene mettere le chiavi in un file leggibile solo dall’agente (`api_key_file`, `token_file`), riletto a ogni raccolta: una chiave modificata viene recepita senza riavviare l’agente. `hypha-agent check-config` le mostra mascherate.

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

Le quattro sonde accettano `instances` (più Nextcloud o Syncthing su una macchina, ciascuno con il suo `name`, tag `instance_name`).

## Nextcloud

La sonda legge `status.php` senza account (installato, modalità manutenzione, aggiornamento del database in sospeso, versione), poi l’API dell’app **serverinfo** (fornita e attiva per impostazione predefinita). La soluzione più semplice è un token proprio di serverinfo, che dà accesso solo a queste statistiche:

```sh
sudo -u www-data php occ config:app:set serverinfo token --value "$(openssl rand -hex 24)"
```

Lo stesso token va in `token_file` (header `NC-Token`). In alternativa, un account amministratore e una password per app (`username`, `password`).

- Controlli: `nextcloud.can_connect`, `nextcloud.status` (critico in modalità manutenzione, quando il database attende `occ upgrade` o quando l’installazione non è terminata; serverinfo non viene allora interrogato).
- `nextcloud.maintenance`, `nextcloud.needs_db_upgrade`, `nextcloud.info` (tag `version`).
- `nextcloud.users`, `nextcloud.users.disabled`, `nextcloud.users.active` (tag `period`: `5m`, `1h`, `24h`, `7d`, `30d`), `nextcloud.files`, `nextcloud.storages`.
- `nextcloud.shares`, `nextcloud.shares.by_type` (`user`, `group`, `link`, `mail`, `room`, `federated_sent`, `federated_received`), `nextcloud.shares.link_no_password`.
- `nextcloud.storage.free` (spazio libero della cartella dei dati), `nextcloud.database.size` (tag `db_type`).
- PHP: `nextcloud.php.memory_limit`, `nextcloud.php.opcache.hit_rate`, `.opcache.memory.used`, `.memory.free`, `.memory.wasted`, `nextcloud.php.opcache.full`, `nextcloud.php.opcache.oom_restarts`, `nextcloud.php.apcu.hit_rate`, `nextcloud.php.apcu.memory.available`.

I conteggi di file e storage sono quelli che serverinfo mantiene aggiornati tramite il suo job in background (`occ serverinfo:update-storage-statistics` li aggiorna). Gli aggiornamenti delle app non vengono letti: la sonda mantiene i valori predefiniti di serverinfo (`skipApps`, `skipUpdate`) in modo che Nextcloud non sia mai indotto a interrogare l’app store.

Nextcloud 35 (visto nel test) pubblica anche `/metrics` in formato OpenMetrics (utenti attivi, sessioni, job in background), limitato per impostazione predefinita al loopback (`openmetrics_allowed_clients` in `config.php`): il lettore generico può leggerlo, la sonda copre l’essenziale.

## Jellyfin

Senza chiave, la sonda legge `/health` (`Healthy`, `Degraded`, `Unhealthy`) e la versione pubblica. Con una chiave API (**Dashboard › API Keys**), legge anche sessioni, librerie e attività pianificate. Jellyfin 12.4 accetta la chiave solo nell’header `Authorization: MediaBrowser Token="…"` (`X-Emby-Token` e `?api_key=` sono rifiutati): è ciò che invia l’agente.

- Controlli: `jellyfin.can_connect`, `jellyfin.health` (avvertimento se `Degraded`, critico se `Unhealthy`), `jellyfin.scheduled_tasks` (avvertimento quando l’ultima esecuzione di un’attività è fallita, con il suo nome e messaggio).
- `jellyfin.healthy`, `jellyfin.info` (`version`), `jellyfin.pending_restart`, `jellyfin.update_available`.
- Sessioni attive negli ultimi 16 minuti: `jellyfin.sessions.active`, `.sessions.playing`, `.sessions.paused`, `.sessions.transcoding`; `jellyfin.streams` (tag `play_method`: `directplay`, `directstream`, `transcode`).
- `jellyfin.library.items` (tag `type`: `movie`, `series`, `episode`, `song`, `album`, `artist`, `book`…), `jellyfin.library.items_total`.
- `jellyfin.scheduled_tasks.failed`, `jellyfin.scheduled_tasks.running`.

Il `/metrics` di Jellyfin (`EnableMetrics` in `system.xml`) pubblica solo metriche del runtime .NET e delle richieste HTTP: anche in questo caso il lettore generico può leggerlo.

## Syncthing

Senza chiave, la sonda legge `/rest/noauth/health`. Con la chiave della GUI (**Actions › Settings › GUI › API Key**, header `X-API-Key`), legge ogni minuto dispositivi, connessioni, cartelle ed errori. Poiché `/rest/db/status` è costoso per Syncthing, la sonda fa una richiesta per cartella al minuto e si ferma a 100 cartelle.

- Controlli: `syncthing.can_connect`; `syncthing.folder` per cartella (tag `folder`, `folder_label`, `folder_type`): critico in caso di errore (marcatore `.stfolder` mancante, permessi, disco), avvertimento quando i file non possono essere ricevuti o il watcher delle modifiche non funziona, OK quando è in pausa; `syncthing.device` per dispositivo remoto (tag `device`, `device_id` su 7 caratteri): OK connesso o in pausa, avvertimento disconnesso, con la data dell’ultima visione.
- Cartelle: `syncthing.folder.need_files`, `.need_bytes`, `.global_files`, `.global_bytes`, `.local_files`, `.local_bytes`, `.completion` (%), `.pull_errors`, `.error`; `syncthing.folders` (tag `state`: `idle`, `scanning`, `syncing`, `error`, `paused`…).
- Dispositivi: `syncthing.device.connected`, `syncthing.device.last_seen_age` (s, 0 finché connesso), `syncthing.device.transfer.in` e `.transfer.out` (byte); `syncthing.devices` (tag `state`: `connected`, `disconnected`, `paused`).
- `syncthing.transfer.in`, `syncthing.transfer.out`, `syncthing.uptime`, `syncthing.goroutines`, `syncthing.memory.alloc`, `syncthing.memory.sys`, `syncthing.system.errors`, `syncthing.listeners.errors`, `syncthing.discovery.errors`, `syncthing.info` (`version`).

Syncthing 2.1 pubblica anche `/metrics` (chiave richiesta): stati e volumi delle cartelle come codici, senza errori né dispositivi mancanti; la sonda REST li fornisce in parole semplici.

## Immich

Senza chiave, la sonda legge `/api/server/ping` e la versione. Con una chiave API (**Account Settings › API Keys**) che ha i permessi `server.storage`, `server.statistics` e `job.read` (e nient’altro), legge il disco della libreria, il numero di foto e video e le code di job.

- Controlli: `immich.can_connect`, `immich.queues` (avvertimento quando una coda è in pausa o contiene job falliti, con i loro nomi).
- `immich.storage.size`, `.storage.used`, `.storage.available` (byte), `immich.storage.usage` (%).
- `immich.assets` e `immich.usage.by_type` (tag `type`: `photo`, `video`), `immich.usage`, `immich.users`; per account (tag `user`): `immich.user.usage`, `immich.user.assets`, e con una quota `immich.user.quota`, `immich.user.quota_usage` (%).
- `immich.jobs` (tag `queue`: `thumbnail_generation`, `metadata_extraction`, `video_conversion`… e `state`: `active`, `waiting`, `delayed`, `failed`, `paused`), `immich.queue.paused`, `immich.info` (`version`).

Le metriche Prometheus di Immich (`IMMICH_TELEMETRY_INCLUDE=all`, porte 8081 e 8082) forniscono per lo più durate interne e attività delle code, senza il disco né lo stato delle code: anche in questo caso il lettore generico può leggerle. Trabocchetto visto su Immich 3.4.2: con l’indirizzo di ascolto predefinito (`::`), entrambe le porte rispondono «400 Bad Request» a ogni richiesta; impostare `IMMICH_HOST=0.0.0.0` le rende leggibili.

## Gitea e Forgejo

In `app.ini`: `[metrics] ENABLED = true` (oppure `GITEA__metrics__ENABLED=true`, `FORGEJO__metrics__ENABLED=true` in un container). Con `[metrics] TOKEN = …`, il token va in `bearer_token_file`. Forgejo pubblica le stesse famiglie `gitea_*` di Gitea: i profili `gitea` e `forgejo` sono identici e danno gli stessi nomi `gitea.*`, quindi le stesse dashboard e gli stessi monitor (`instance_name` li distingue).

- `gitea.repositories`, `gitea.users` (tag `state`: `active`, `inactive` su Gitea), `gitea.organizations`, `gitea.teams`, `gitea.issues`, `gitea.issues.open`, `gitea.issues.closed`, `gitea.milestones`, `gitea.labels`, `gitea.comments`, `gitea.releases`, `gitea.mirrors`, `gitea.stars`, `gitea.watches`, `gitea.follows`, `gitea.webhooks`, `gitea.hook_tasks`, `gitea.public_keys`, `gitea.oauth_apps`, `gitea.login_sources`, `gitea.projects`, `gitea.projects.boards`, `gitea.attachments`, `gitea.accesses`, `gitea.update_tasks`.
- `gitea.build_info` (tag `version`), `gitea.process.resident_memory`, `gitea.process.cpu_seconds`, `gitea.process.open_fds`, `gitea.go.goroutines`.

Sono conteggi del database (gauge): la salute della forge si segue tramite `openmetrics.can_connect` e un test sintetico HTTP sull’interfaccia web.

## Matrix Synapse

In `homeserver.yaml`: `enable_metrics: true` e un listener dedicato, legato al loopback.

```yaml
listeners:
  - port: 9000
    type: metrics
    bind_addresses: ['127.0.0.1']
```

- `synapse.http.requests` (tag `method`, `servlet`), `synapse.http.responses` (`code`), `synapse.http.response_time` (s, `.p50`, `.p95`, `.p99`, `.count`), `synapse.http.in_flight`.
- `synapse.events.persisted`, `synapse.event_processing.lag` (ms, tag `name`: `federation_sender`, `appservice_sender`…).
- Federazione: `synapse.federation.pending_pdus`, `.pending_edus`, `.pending_destinations`, `.sent_transactions`, `.received_pdus`, `.staged_pdus`, `.oldest_staged_pdu`, `.known_servers`.
- Utenti: `synapse.users.mau`, `.mau_max`, `.daily_active`, `.non_deactivated`, `.registrations`, `.logins`.
- `synapse.db.schedule_time` (attesa di una connessione al database), `synapse.push.processed`, `synapse.push.failed`, `synapse.rate_limit.rejected`, `synapse.rate_limit.slept`, `synapse.pushers`, `synapse.notifier.rooms`, `.users`, `.listeners`, `synapse.threadpool.working`, `synapse.background_update.status`, `synapse.background_processes.in_flight`, `synapse.scheduler.running_tasks`, `synapse.appservice.failed_transactions`, `synapse.build_info` (`version`), `synapse.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

La salute pubblica di Synapse si segue anche con un test sintetico HTTP su `/health` (risposta `OK`) del listener client.

## Home Assistant

In `configuration.yaml`: `prometheus:` (l’integrazione Prometheus nativa). La sua route `/api/prometheus` richiede un long-lived access token (**Profile › Security › Long-lived access tokens**), indicato in `bearer_token_file`.

- Per entità (tag `entity`, `domain`, `friendly_name`): `homeassistant.entity.available` (0 = non disponibile), `homeassistant.entity.state_changes`.
- Sensori: `homeassistant.sensor.temperature` (°C), `.sensor.humidity` (%), `.sensor.battery` (%), `.sensor.power` (W), `.sensor.energy` (kWh), `.sensor.co2` (ppm); `homeassistant.binary_sensor.state`, `homeassistant.switch.state`, `homeassistant.light.brightness`, `homeassistant.cover.position`, `homeassistant.lock.state`, `homeassistant.input_boolean.state`, `homeassistant.device_tracker.state`, `homeassistant.alarm.state` (tag `state`).
- Termostati: `homeassistant.climate.current_temperature`, `.climate.target_temperature`, `.climate.action` (tag `action`).
- `homeassistant.update.available` (1 = un aggiornamento è in attesa), `homeassistant.process.resident_memory`, `.cpu_seconds`, `.open_fds`.

Una casa con diverse centinaia di entità supera il limite di 2.000 serie di una destinazione (almeno due serie per entità): alza `max_series` nella voce, oppure escludi dei domini nella configurazione dell’integrazione Prometheus di Home Assistant (`filter`). Altre famiglie (`homeassistant_sensor_unit_*`, tempi di aggiornamento) si possono aggiungere con `metrics` e `rename`.

## Mastodon

Variabili d’ambiente di Mastodon (viste su 4.7.6): `MASTODON_PROMETHEUS_EXPORTER_ENABLED=true`, e `MASTODON_PROMETHEUS_EXPORTER_LOCAL=true` (web e Sidekiq servono ciascuno il proprio `/metrics` su `MASTODON_PROMETHEUS_EXPORTER_PORT`, 9394 per impostazione predefinita: una porta per servizio quando girano sulla stessa macchina), oppure il processo `bin/prometheus_exporter` che li raccoglie. `MASTODON_PROMETHEUS_EXPORTER_SIDEKIQ_DETAILED_METRICS=true` aggiunge le code Sidekiq (dimensione, latenza), `MASTODON_PROMETHEUS_EXPORTER_WEB_DETAILED_METRICS=true` le richieste HTTP. Il server di streaming pubblica `/metrics` sulla sua porta (4000) senza alcuna impostazione.

- Puma: `mastodon.puma.workers`, `.booted_workers`, `.running_threads`, `.busy_threads`, `.thread_pool_capacity`, `.max_threads`, `.request_backlog`.
- HTTP (dettagliato): `mastodon.http.requests` (tag `status`), `mastodon.http.request_duration`, `.sql_duration`, `.redis_duration` (summary in s: `.avg`, `.p50`, `.p90`, `.p99`), `mastodon.http.queue_duration` (con l’header `X-Request-Start` del reverse proxy).
- Sidekiq: `mastodon.sidekiq.jobs`, `.failed_jobs`, `.dead_jobs`, `.restarted_jobs` (tag `queue`), `mastodon.sidekiq.job_duration`, `mastodon.sidekiq.queue.backlog` e `.queue.latency` (s, per `queue`), `mastodon.sidekiq.process.busy`, `.process.concurrency`, `mastodon.sidekiq.stats.enqueued`, `.retry`, `.dead`, `.scheduled`, `.failed`, `.processed`, `.processes`, `.workers`.
- `mastodon.db_pool.busy`, `.size`, `.waiting`, `.dead`, `mastodon.process.rss` (tag `type`), `mastodon.ruby.heap_live_slots`, `mastodon.ruby.major_gc`, `mastodon.collector.working`.
- Streaming: `mastodon_streaming.clients` e `.messages_sent` (tag `type`: `websocket`, `eventsource`), `.channels`, `.redis.subscriptions`, `.redis.messages_received`, `.pg_pool.total`, `.pg_pool.idle`, `.pg_pool.waiting`, `.eventloop.lag`, `.eventloop.lag_p99`, `.process.resident_memory`.

Le metriche di Puma e delle code Sidekiq vengono raccolte da Mastodon a intervalli: subito dopo un riavvio mancano per breve tempo. La salute pubblica si segue anche con un test sintetico HTTP su `/health` (risposta `OK`) e `/api/v1/streaming/health`.

## Modelli di monitor

In **Monitor › Nuovo › Da un modello**, famiglia **Applications auto-hébergées** (app self-hosted):

- **Nextcloud**: irraggiungibile, fuori servizio (manutenzione, aggiornamento in sospeso), spazio libero (GiB), OPcache piena.
- **Jellyfin**: irraggiungibile, non in salute, attività pianificate fallite, transcodifiche simultanee.
- **Syncthing**: irraggiungibile, cartella in errore, dispositivo disconnesso, dispositivo assente da N ore, cartella in ritardo da un’ora.
- **Immich**: irraggiungibile, code di job bloccate (in pausa, errori), disco della libreria, job in attesa.
- **Gitea e Forgejo**, **Synapse**, **Home Assistant**, **Mastodon**: destinazione irraggiungibile (per `instance_name`); ritardo di elaborazione degli eventi, coda di federazione e richieste lente per Synapse; entità non disponibile, batteria scarica e aggiornamento disponibile in Home Assistant; code Sidekiq in ritardo, job da ritentare e richieste in attesa in Puma per Mastodon.

## Dashboard pronte all’uso

**Dashboard › Catalogo**, famiglia **Applications auto-hébergées**: Nextcloud, Jellyfin, Syncthing, Immich, Gitea e Forgejo, Matrix Synapse, Home Assistant, Mastodon (con streaming), installate con un clic, poi modificabili come qualsiasi dashboard.

## Cosa è stato testato

Ogni applicazione girava in un container nell’ambiente di test di S33D, con account e dati di prova creati per l’occasione. L’agente l’ha prima letta in modalità dry-run, poi l’agente 0.11 dell’host di prova ha inviato le sue metriche a HYPHA: ogni controllo e ogni metrica delle dashboard pronte vi è stato visto, tranne `synapse.push.processed` e `synapse.push.failed` (nessun push gateway nel test).

Guasti provocati, osservati, poi rientrati: Nextcloud in modalità manutenzione (`nextcloud.status` critico); Jellyfin, Home Assistant e il Sidekiq di Mastodon fermati (critico); secondo Syncthing fermato (`syncthing.can_connect` critico e, sul primo, dispositivo disconnesso come avvertimento con la sua data di ultima connessione); cartella Syncthing senza il suo marcatore `.stfolder` (critico); coda Immich in pausa (avvertimento).

Ancora da vedere su un’installazione reale: transcodifica Jellyfin, push di Synapse e federazione tra due server Matrix, una casa Home Assistant con diverse centinaia di entità (il test ne aveva 127), Mastodon federato sotto carico, quote di Immich; le attività pianificate fallite di Jellyfin e i job falliti di Immich sono testati solo su risposte reali alterate nei test.
