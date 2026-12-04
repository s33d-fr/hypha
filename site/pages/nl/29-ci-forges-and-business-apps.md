---
id: ci-forges
path: /nl/docs/ci-forges-and-business-apps/
title: "CI, forges, registers en bedrijfsapplicaties: Jenkins, GitHub, Zot, Odoo"
nav: CI, forges en bedrijfsapplicaties
section: Integraties
order: 29
updated: 2026-11-21
description: Integraties van de HYPHA-agent voor Jenkins (JSON-API), GitHub en GitHub Enterprise Cloud (alleen-lezen connector), het OCI-register Zot (metrics-extensie) en Odoo (gezondheid, versie, workers): instellingen, rechten, metrieken, controles, monitorsjablonen.
lead: Mislukte builds, groeiende wachtrijen, rode workflows, het register en de ERP, alleen-lezen door de agent.
---
## Principe

Deze integraties volgen de regels van de andere ([Applicaties en diensten](/nl/docs/applications-and-services/)): in de modus `auto` schakelt een probe zichzelf in als de software antwoordt op het gebruikelijke adres; een adres of een account in de configuratie geeft de bedoeling aan, en fouten worden vanaf de eerste run gemeld. Zodra de software is gezien, wordt de controle `<name>.can_connect` kritiek als hij niet meer antwoordt. Meerdere doelen declareer je met `instances` ([Configuratie](/nl/docs/configuration/)). Er wordt nooit iets geschreven: geen build gestart, geen workflow opnieuw uitgevoerd, geen image gepusht, geen Odoo-database geopend.

Elke integratie heeft zijn [monitorsjablonen](/nl/docs/monitors/) (families “CI et forges”, “Dépôts et registres”, “Applications métier”) en zijn kant-en-klare dashboard (**Dashboards › Catalogus**).

## Jenkins

De agent leest elke 60 seconden de JSON-API van Jenkins: `/api/json` (jobs en hun laatste builds, mappen en multibranch-projecten tot drie niveaus diep), `/queue/api/json` (buildwachtrij), `/computer/api/json` (executors en nodes) en, wanneer de Metrics-plugin is geïnstalleerd, zijn gezondheidscontroles. In de modus `auto` schakelt de probe in wanneer een Jenkins antwoordt op `127.0.0.1:8080` (header `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Rechten van het account (matrixstrategie): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Optioneel: **Metrics/HealthCheck** (Metrics-plugin) voor zijn gezondheidscontroles; **Agent/Connect** voor de vrije ruimte en de antwoordtijd van nodes, die Jenkins alleen met dat recht toont. Agent/Connect laat ook toe een build-agent te verbinden: geef het alleen als de schijfruimte van nodes je meer waard is dan dat risico.

| Metriek | Betekenis |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | gevolgde jobs, laatste build mislukt, onstabiel, uitgeschakeld, bezig |
| `jenkins.job.health` (`job`) | gezondheid van de job (0 tot 100, het Jenkins-weer) |
| `jenkins.job.last_build.duration` (`job`) | duur van de laatste voltooide build, in seconden |
| `jenkins.job.last_success.age` (`job`) | tijd sinds de laatste geslaagde build |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | buildwachtrij: wachtend, geblokkeerd, klaar, gemarkeerd als “vastgelopen”, wachttijd van de oudste |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executors, bezet, inactief, bezet aandeel (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | nodes en offline nodes |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | vrije ruimte en antwoordtijd van de node (recht Agent/Connect) |
| `jenkins.health_check` (`check`) | controles van de Metrics-plugin (1 gezond, 0 mislukt) |
| `jenkins.quieting_down` | 1 terwijl een afsluiting wordt voorbereid |

Controles: `jenkins.can_connect`; `jenkins.job.status` per job (CRIT als de laatste build mislukte, WARN als onstabiel of afgebroken; een job die nooit is gebouwd of is uitgeschakeld wordt niet beoordeeld); `jenkins.node.status` per node (CRIT offline, WARN door een beheerder offline gehaald); `jenkins.queue` (WARN als Jenkins builds als vastgelopen markeert, met de reden: “er zijn geen nodes met het label…”); `jenkins.health` (CRIT als een controle van de Metrics-plugin mislukt, WARN tijdens een voorbereide afsluiting).

Sjablonen: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Kant-en-klaar dashboard: **Jenkins**.

Getest op Jenkins 2.580.2 LTS (image `jenkins/jenkins:lts-jdk21`, plugins Folders en Metrics), met een account met de bovenstaande rechten: geslaagde, mislukte, onstabiele en geneste jobs, een build die vastliep door het ontbreken van een node met zijn label, een node die nooit verbinding maakte (CRIT), Jenkins gestopt (CRIT, daarna weer groen).

## GitHub

Alleen-lezen connector naar **github.com** of **GitHub Enterprise Cloud** (`*.ghe.com`), gebouwd zoals de [cloudconnectors](/nl/docs/cloud/): één enkele agent bevraagt hem en zijn metrieken dragen de naam van die agent. Bij elk `interval` (standaard 5 minuten), voor elke genoemde repository:

- de standaardbranch (elke 6 uur opnieuw gelezen);
- de laatste 100 runs van GitHub Actions: de laatste voltooide run van elke workflow op de standaardbranch (pull requests en tags blijven buiten beschouwing), wachtende en lopende runs;
- met een token dat het toestaat: open alarmen van Dependabot, code scanning en secret scanning (maximaal 100 per soort);
- het API-quotum (`/rate_limit`, dat niet meetelt voor het quotum).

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

Zonder token kunnen alleen openbare repositories worden gelezen en geeft GitHub **60 verzoeken per uur** aan het openbare adres van de machine (twee per repository en per poll): het interval is dan minimaal 5 minuten, en de agent waarschuwt wanneer de genoemde repositories dat quotum zouden overschrijden. Met een token (5.000 verzoeken per uur) minimaal één minuut. Aanbevolen token: een **fine-grained token** beperkt tot de gevolgde repositories, alleen-lezen: **Actions**, **Metadata** en voor de alarmen **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Een soort alarm die het token niet kan lezen wordt overgeslagen en genoemd in het bericht van `github.can_connect`.

| Metriek | Betekenis |
|---|---|
| `github.workflows.failing` (`repo`) | workflows waarvan de laatste run op de standaardbranch mislukte |
| `github.workflow.run.duration` (`repo`, `workflow`) | duur van de laatste voltooide run |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | wachtende runs, lopende runs, wachttijd van de oudste wachtende run (seconden) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | open alarmen per ernst (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | blootgestelde geheimen, open alarmen |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API-quotum |

Controles: `github.can_connect`; `github.workflow.status` per workflow (CRIT mislukt of time-out, WARN geannuleerd of wachtend op een actie); `github.security` per repository (CRIT als een kritiek alarm of een blootgesteld geheim open is, WARN voor een alarm met hoge ernst); `github.rate_limit` (WARN onder 10 % van het quotum, CRIT als het op is). De eigen workflows van GitHub (Dependabot, dependency graph) worden genoemd met hun pad (`dependabot/update-graph`).

Sjablonen: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Kant-en-klaar dashboard: **GitHub**.

Getest op de openbare API van github.com, zonder token, met een openbare repository (geslaagde workflows, dynamische workflow van Dependabot). Het token, de beveiligingsalarmen en GitHub Enterprise Cloud volgen de documentatie van de GitHub REST API (versie 2022-11-28) en haar antwoordformaten, nagebootst in de tests van de agent; ze zijn nog niet op een echt account gelezen.

## Zot

Het OCI-register [Zot](https://zotregistry.dev) publiceert zijn metrieken in het Prometheus-formaat via zijn extensie `metrics` (volledige image; de “minimal”-image heeft hem niet). In de `config.json` van Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Daarna het profiel `zot` van de [OpenMetrics-lezer](/nl/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metriek | Betekenis |
|---|---|
| `zot.http.requests` (`code`, `method`) | verzoeken per seconde |
| `zot.http.latency` (`method`) | latentie (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | downloads en uploads van images per seconde |
| `zot.repo.storage` (`repo`) | gebruikte ruimte per repository, in bytes |
| `zot.storage.lock_latency` (`locktype`) | wachttijd op opslagvergrendelingen (histogram) |
| `zot.gc.duration` | garbage collection van de opslag (samenvatting) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | achtergrondtaken: wachtrij, bezette of inactieve workers |

Sjablonen: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Kant-en-klaar dashboard: **Zot**.

Getest op Zot v2.1.23 (image `zot-linux-amd64`, in een container): een image gepusht en daarna gepulld, het register gestopt (`openmetrics.can_connect` CRIT, daarna weer groen).

## Odoo

De agent leest Odoo (17 en later) elke 30 seconden, zonder account:

- `/web/health`; sinds Odoo 18 controleert `?db_server_status=1` ook of de PostgreSQL-server antwoordt: bij een storing komt “fail” terug;
- de versie via XML-RPC (`/xmlrpc/2/common`, methode `version`), met terugval op `/web/webclient/version_info` wanneer XML-RPC is uitgeschakeld of verwijderd;
- de antwoordtijd van elk van beide;
- wanneer de url naar de machine zelf wijst: de Odoo-processen in `/proc` (master- of threaded server, workers, gevent-proces voor live meldingen) en hun resident geheugen. Met `setproctitle` geïnstalleerd worden HTTP- en cron-workers van elkaar onderscheiden; zonder (officiële image) zijn het gewoon “worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metriek | Betekenis |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` of `version_info`) | antwoordtijd, in milliseconden |
| `odoo.database.reachable` | 1 wanneer de PostgreSQL-server van Odoo antwoordt (Odoo 18 en later) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | processen en resident geheugen per rol |
| `odoo.workers` | draaiende workers (multiprocesmodus, `workers` > 0) |

Controles: `odoo.can_connect` (met de versie) en `odoo.health` (CRIT wanneer `/web/health` “fail” teruggeeft). PostgreSQL zelf wordt gevolgd door de [PostgreSQL-integratie](/nl/docs/databases/).

Sjablonen: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Kant-en-klaar dashboard: **Odoo**.

Getest op Odoo 19.0 (officiële image `odoo:19`, multiprocesmodus met twee HTTP-workers en één cron, PostgreSQL 17): versie gelezen via XML-RPC, vijf processen gezien (master, drie workers, gevent), verbindingen met de database verboden (`odoo.health` CRIT, daarna weer groen), Odoo gestopt (CRIT).
