---
id: ci-forges
path: /it/docs/ci-forges-and-business-apps/
title: "CI, forge, registry e applicazioni gestionali: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge e applicazioni gestionali
section: Integrazioni
order: 29
updated: 2026-11-21
description: "Integrazioni dell’agente HYPHA per Jenkins (API JSON), GitHub e GitHub Enterprise Cloud (connettore in sola lettura), il registry OCI Zot (estensione metrics) e Odoo (salute, versione, worker): impostazioni, permessi, metriche, controlli, modelli di monitor."
lead: Build in errore, code che crescono, workflow rossi, il registry e l’ERP, letti in sola lettura dall’agente.
---
## Principio

Queste integrazioni seguono le regole delle altre ([Applicazioni e servizi](/it/docs/applications-and-services/)): in modalità `auto`, una sonda il cui software risponde all’indirizzo abituale si attiva da sola; un indirizzo o un account indicati nella configurazione dichiarano l’intenzione e gli errori vengono segnalati fin dalla prima esecuzione. Una volta visto il software, il suo controllo `<name>.can_connect` diventa critico se smette di rispondere. Più destinazioni si dichiarano con `instances` ([Configurazione](/it/docs/configuration/)). Non viene mai scritto nulla: nessuna build avviata, nessun workflow rieseguito, nessuna immagine pubblicata, nessun database Odoo aperto.

Ogni integrazione ha i suoi [modelli di monitor](/it/docs/monitors/) (famiglie «CI et forges», «Dépôts et registres», «Applications métier») e la sua dashboard pronta all’uso (**Dashboard › Catalogo**).

## Jenkins

L’agente legge l’API JSON di Jenkins ogni 60 secondi: `/api/json` (job e loro ultime build, cartelle e progetti multibranch fino a tre livelli), `/queue/api/json` (coda delle build), `/computer/api/json` (executor e nodi) e, quando il plugin Metrics è installato, i suoi health check. In modalità `auto`, la sonda si attiva quando un Jenkins risponde su `127.0.0.1:8080` (header `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Permessi dell’account (strategia a matrice): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Facoltativi: **Metrics/HealthCheck** (plugin Metrics) per i suoi health check; **Agent/Connect** per lo spazio libero e il tempo di risposta dei nodi, che Jenkins mostra solo con quel permesso. Agent/Connect consente anche di connettere un agente di build: concedilo solo se lo spazio disco dei nodi conta per te più di questo rischio.

| Metrica | Significato |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | job seguiti, ultima build fallita, instabile, disabilitata, in esecuzione |
| `jenkins.job.health` (`job`) | salute del job (da 0 a 100, il meteo di Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | durata dell’ultima build completata, in secondi |
| `jenkins.job.last_success.age` (`job`) | tempo trascorso dall’ultima build riuscita |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | coda delle build: in attesa, bloccate, pronte, contrassegnate «stuck», attesa della più vecchia |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executor, occupati, inattivi, quota occupata (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | nodi e nodi offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | spazio libero e tempo di risposta dei nodi (permesso Agent/Connect) |
| `jenkins.health_check` (`check`) | controlli del plugin Metrics (1 in salute, 0 in errore) |
| `jenkins.quieting_down` | 1 mentre si prepara un arresto |

Controlli: `jenkins.can_connect`; `jenkins.job.status` per job (CRIT quando l’ultima build è fallita, WARN quando è instabile o interrotta; un job mai eseguito o disabilitato non viene giudicato); `jenkins.node.status` per nodo (CRIT offline, WARN messo offline da un amministratore); `jenkins.queue` (WARN quando Jenkins contrassegna build come bloccate, con il motivo: «there are no nodes with the label…»); `jenkins.health` (CRIT quando un controllo del plugin Metrics fallisce, WARN durante un arresto preparato).

Modelli: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Dashboard pronta: **Jenkins**.

Testato su Jenkins 2.580.2 LTS (immagine `jenkins/jenkins:lts-jdk21`, plugin Folders e Metrics), con un account che ha i permessi sopra indicati: job riusciti, falliti, instabili e annidati, una build bloccata per mancanza di un nodo con la sua label, un nodo mai connesso (CRIT), Jenkins fermo (CRIT, poi di nuovo verde).

## GitHub

Connettore in sola lettura verso **github.com** o **GitHub Enterprise Cloud** (`*.ghe.com`), costruito come i [connettori cloud](/it/docs/cloud/): un solo agente lo interroga e le sue metriche portano il nome di quell’agente. A ogni `interval` (5 minuti per impostazione predefinita), per ogni repository indicato:

- il branch predefinito (riletto ogni 6 ore);
- le ultime 100 esecuzioni di GitHub Actions: l’ultima esecuzione completata di ogni workflow sul branch predefinito (pull request e tag esclusi), le esecuzioni in coda e in corso;
- con un token che lo consente: avvisi aperti di Dependabot, code scanning e secret scanning (al massimo 100 per tipo);
- la quota dell’API (`/rate_limit`, che non conta nella quota).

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

Senza token si possono leggere solo i repository pubblici e GitHub concede **60 richieste all’ora** all’indirizzo pubblico della macchina (due per repository e per interrogazione): l’intervallo è allora di almeno 5 minuti e l’agente avvisa quando i repository indicati supererebbero quella quota. Con un token (5.000 richieste all’ora), almeno un minuto. Token consigliato: un **fine-grained token** limitato ai repository seguiti, in sola lettura: **Actions**, **Metadata** e, per gli avvisi, **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Un tipo di avviso che il token non può leggere viene saltato e nominato nel messaggio di `github.can_connect`.

| Metrica | Significato |
|---|---|
| `github.workflows.failing` (`repo`) | workflow la cui ultima esecuzione sul branch predefinito è fallita |
| `github.workflow.run.duration` (`repo`, `workflow`) | durata dell’ultima esecuzione completata |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | esecuzioni in coda, in corso, attesa della più vecchia in coda (secondi) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | avvisi aperti per gravità (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | segreti esposti, avvisi aperti |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | quota dell’API |

Controlli: `github.can_connect`; `github.workflow.status` per workflow (CRIT fallito o scaduto, WARN annullato o in attesa di un’azione); `github.security` per repository (CRIT quando è aperto un avviso critico o un segreto esposto, WARN per un avviso di gravità alta); `github.rate_limit` (WARN sotto il 10 % della quota, CRIT quando esaurita). I workflow propri di GitHub (Dependabot, dependency graph) sono indicati con il loro percorso (`dependabot/update-graph`).

Modelli: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Dashboard pronta: **GitHub**.

Testato sull’API pubblica di github.com, senza token, con un repository pubblico (workflow riusciti, workflow dinamico Dependabot). Il token, gli avvisi di sicurezza e GitHub Enterprise Cloud seguono la documentazione dell’API REST di GitHub (versione 2022-11-28) e i suoi formati di risposta, riprodotti nei test dell’agente; non sono ancora stati letti su un account reale.

## Zot

Il registry OCI [Zot](https://zotregistry.dev) pubblica le sue metriche in formato Prometheus tramite la sua estensione `metrics` (immagine completa; l’immagine «minimal» non la include). Nel `config.json` di Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Poi il profilo `zot` del [lettore OpenMetrics](/it/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrica | Significato |
|---|---|
| `zot.http.requests` (`code`, `method`) | richieste al secondo |
| `zot.http.latency` (`method`) | latenza (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | download e upload di immagini al secondo |
| `zot.repo.storage` (`repo`) | spazio usato per repository, in byte |
| `zot.storage.lock_latency` (`locktype`) | attesa dei lock dello storage (histogram) |
| `zot.gc.duration` | garbage collection dello storage (summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | attività in background: coda, worker occupati o inattivi |

Modelli: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Dashboard pronta: **Zot**.

Testato su Zot v2.1.23 (immagine `zot-linux-amd64`, in un container): un’immagine pubblicata poi scaricata, registry fermato (`openmetrics.can_connect` CRIT, poi di nuovo verde).

## Odoo

L’agente legge Odoo (17 e successivi) ogni 30 secondi, senza account:

- `/web/health`; da Odoo 18, `?db_server_status=1` verifica anche che il server PostgreSQL risponda: il suo errore restituisce «fail»;
- la versione tramite XML-RPC (`/xmlrpc/2/common`, metodo `version`), con ripiego su `/web/webclient/version_info` quando XML-RPC è disabilitato o rimosso;
- il tempo di risposta di ciascuno;
- quando l’url punta alla macchina stessa: i processi Odoo in `/proc` (server master o con thread, worker, processo gevent per le notifiche live) e la loro memoria residente. Con `setproctitle` installato si distinguono i worker HTTP e cron; senza (immagine ufficiale) sono «worker».

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrica | Significato |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` o `version_info`) | tempo di risposta, in millisecondi |
| `odoo.database.reachable` | 1 quando il server PostgreSQL di Odoo risponde (Odoo 18 e successivi) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | processi e memoria residente per ruolo |
| `odoo.workers` | worker in esecuzione (modalità multiprocesso, `workers` > 0) |

Controlli: `odoo.can_connect` (con la versione) e `odoo.health` (CRIT quando `/web/health` restituisce «fail»). PostgreSQL stesso è seguito dall’[integrazione PostgreSQL](/it/docs/databases/).

Modelli: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Dashboard pronta: **Odoo**.

Testato su Odoo 19.0 (immagine ufficiale `odoo:19`, modalità multiprocesso con due worker HTTP e uno cron, PostgreSQL 17): versione letta tramite XML-RPC, cinque processi visti (master, tre worker, gevent), connessioni al database vietate (`odoo.health` CRIT, poi di nuovo verde), Odoo fermo (CRIT).
