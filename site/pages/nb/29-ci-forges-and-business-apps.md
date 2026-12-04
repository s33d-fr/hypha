---
id: ci-forges
path: /nb/docs/ci-forges-and-business-apps/
title: "CI, forger, registre og forretningsapplikasjoner: Jenkins, GitHub, Zot, Odoo"
nav: CI, forger og forretningsapplikasjoner
section: Integrasjoner
order: 29
updated: 2026-11-21
description: "Integrasjoner i HYPHA-agenten for Jenkins (JSON API), GitHub og GitHub Enterprise Cloud (skrivebeskyttet kobling), OCI-registeret Zot (metrikk-utvidelsen) og Odoo (helse, versjon, workers): innstillinger, tillatelser, metrikker, kontroller, overvåkingsmaler."
lead: Bygg som feiler, køer som vokser, røde workflows, registeret og ERP-systemet, lest skrivebeskyttet av agenten.
---
## Prinsipp

Disse integrasjonene følger reglene til de andre ([Applikasjoner og tjenester](/nb/docs/applications-and-services/)): i modusen `auto` slår en probe seg på selv hvis programvaren svarer på den vanlige adressen. En adresse eller en konto i konfigurasjonen uttrykker intensjonen, og feil rapporteres fra første kjøring. Når programvaren er oppdaget, blir kontrollen `<name>.can_connect` kritisk hvis den slutter å svare. Flere mål deklareres med `instances` ([Konfigurasjon](/nb/docs/configuration/)). Ingenting skrives noensinne: ingen build startes, ingen workflow kjøres på nytt, ingen image pushes, ingen Odoo-database åpnes.

Hver integrasjon har sine [overvåkingsmaler](/nb/docs/monitors/) (familiene «CI et forges», «Dépôts et registres», «Applications métier») og sitt ferdige dashbord (**Dashbord › Katalog**).

## Jenkins

Agenten leser Jenkins JSON API hvert 60. sekund: `/api/json` (jobber og de siste byggene deres, mapper og multibranch-prosjekter ned til tre nivåer), `/queue/api/json` (byggekø), `/computer/api/json` (executors og noder) og, når Metrics-pluginen er installert, helsekontrollene dens. I modusen `auto` slår proben seg på når en Jenkins svarer på `127.0.0.1:8080` (headeren `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Kontotillatelser (matrisestrategi): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Valgfritt: **Metrics/HealthCheck** (Metrics-pluginen) for helsekontrollene. **Agent/Connect** for nodenes ledige plass og svartid, som Jenkins bare viser med den tillatelsen. Agent/Connect gjør det også mulig å koble til en byggeagent: gi den bare hvis nodenes diskplass betyr mer for deg enn den risikoen.

| Metrikk | Betydning |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | sporede jobber, siste bygg feilet, ustabilt, deaktivert, kjører |
| `jenkins.job.health` (`job`) | jobbens helse (0 til 100, Jenkins-været) |
| `jenkins.job.last_build.duration` (`job`) | varigheten av siste fullførte bygg, i sekunder |
| `jenkins.job.last_success.age` (`job`) | tid siden siste vellykkede bygg |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | byggekø: ventende, blokkerte, klare, merket «stuck», ventetid for den eldste |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executors, opptatte, ledige, andel opptatt (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | noder og noder som er offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | nodens ledige plass og svartid (tillatelsen Agent/Connect) |
| `jenkins.health_check` (`check`) | kontroller fra Metrics-pluginen (1 frisk, 0 feiler) |
| `jenkins.quieting_down` | 1 mens en nedstenging forberedes |

Kontroller: `jenkins.can_connect`. `jenkins.job.status` per jobb (CRIT når siste bygg feilet, WARN når det er ustabilt eller avbrutt. En jobb som aldri er bygd eller er deaktivert, vurderes ikke). `jenkins.node.status` per node (CRIT offline, WARN tatt offline av en administrator). `jenkins.queue` (WARN når Jenkins markerer bygg som «stuck», med årsaken: «ingen noder har etiketten…»). `jenkins.health` (CRIT når en kontroll i Metrics-pluginen feiler, WARN under en forberedt nedstenging).

Maler: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Ferdig dashbord: **Jenkins**.

Testet på Jenkins 2.580.2 LTS (imaget `jenkins/jenkins:lts-jdk21`, pluginene Folders og Metrics), med en konto som har tillatelsene ovenfor: vellykkede, feilede, ustabile og nestede jobber, et bygg som sitter fast fordi ingen node har etiketten, en node som aldri har vært tilkoblet (CRIT), Jenkins stoppet (CRIT, så grønn igjen).

## GitHub

Skrivebeskyttet kobling til **github.com** eller **GitHub Enterprise Cloud** (`*.ghe.com`), bygd som [skykoblingene](/nb/docs/cloud/): én enkelt agent poller den, og metrikkene bærer navnet til den agenten. For hvert `interval` (5 minutter som standard), for hvert navngitte repositorium:

- standardgrenen (leses på nytt hver 6. time);
- de siste 100 GitHub Actions-kjøringene: siste fullførte kjøring av hver workflow på standardgrenen (pull requests og tagger utelates), samt køede og kjørende kjøringer;
- med et token som tillater det: åpne varsler fra Dependabot, code scanning og secret scanning (maks. 100 per type);
- API-kvoten (`/rate_limit`, som ikke teller mot kvoten).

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

Uten token kan bare offentlige repositorier leses, og GitHub gir **60 forespørsler per time** til maskinens offentlige adresse (to per repositorium og per polling): intervallet er da minst 5 minutter, og agenten advarer når de navngitte repositoriene ville overskride kvoten. Med et token (5 000 forespørsler per time), minst ett minutt. Anbefalt token: et **fine-grained token** begrenset til de sporede repositoriene, skrivebeskyttet: **Actions**, **Metadata**, og for varsler **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. En varseltype som tokenet ikke kan lese, hoppes over og navngis i meldingen til `github.can_connect`.

| Metrikk | Betydning |
|---|---|
| `github.workflows.failing` (`repo`) | workflows der siste kjøring på standardgrenen feilet |
| `github.workflow.run.duration` (`repo`, `workflow`) | varigheten av siste fullførte kjøring |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | køede kjøringer, kjørende kjøringer, ventetid for den eldste køede kjøringen (sekunder) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | åpne varsler etter alvorlighetsgrad (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | eksponerte hemmeligheter, åpne varsler |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API-kvote |

Kontroller: `github.can_connect`. `github.workflow.status` per workflow (CRIT feilet eller gikk ut på tid, WARN avbrutt eller venter på en handling). `github.security` per repositorium (CRIT når et kritisk varsel eller en eksponert hemmelighet er åpen, WARN for et varsel med høy alvorlighetsgrad). `github.rate_limit` (WARN under 10 % av kvoten, CRIT når den er brukt opp). GitHubs egne workflows (Dependabot, avhengighetsgraf) navngis med stien sin (`dependabot/update-graph`).

Maler: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Ferdig dashbord: **GitHub**.

Testet mot det offentlige github.com-API-et, uten token, med et offentlig repositorium (vellykkede workflows, dynamisk Dependabot-workflow). Tokenet, sikkerhetsvarslene og GitHub Enterprise Cloud følger dokumentasjonen til GitHub REST API (versjon 2022-11-28) og svarformatene dens, gjengitt i agentens tester. De er ikke lest på en ekte konto ennå.

## Zot

OCI-registeret [Zot](https://zotregistry.dev) publiserer metrikkene sine i Prometheus-format via utvidelsen `metrics` (fullt image; «minimal»-imaget har den ikke). I Zots `config.json`:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Deretter profilen `zot` i [OpenMetrics-leseren](/nb/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrikk | Betydning |
|---|---|
| `zot.http.requests` (`code`, `method`) | forespørsler per sekund |
| `zot.http.latency` (`method`) | ventetid (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | nedlastinger og opplastinger av images per sekund |
| `zot.repo.storage` (`repo`) | brukt plass per repositorium, i byte |
| `zot.storage.lock_latency` (`locktype`) | ventetid på lagringslås (histogram) |
| `zot.gc.duration` | garbage collection i lagringen (summary) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | bakgrunnsoppgaver: kø, opptatte eller ledige workers |

Maler: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Ferdig dashbord: **Zot**.

Testet på Zot v2.1.23 (imaget `zot-linux-amd64`, i en container): et image pushet og deretter pullet, registeret stoppet (`openmetrics.can_connect` CRIT, så grønn igjen).

## Odoo

Agenten leser Odoo (17 og nyere) hvert 30. sekund, uten konto:

- `/web/health`. Siden Odoo 18 kontrollerer `?db_server_status=1` også at PostgreSQL-serveren svarer: feilen gir «fail»;
- versjonen via XML-RPC (`/xmlrpc/2/common`, metoden `version`), med `/web/webclient/version_info` som reserve når XML-RPC er slått av eller fjernet;
- svartiden for hver av dem;
- når urlen peker på selve maskinen: Odoo-prosessene i `/proc` (master eller threaded server, workers, gevent-prosess for live-varsler) og det residente minnet deres. Med `setproctitle` installert skilles HTTP- og cron-workers fra hverandre. Uten (offisielt image) heter de «worker».

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrikk | Betydning |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` eller `version_info`) | svartid, i millisekunder |
| `odoo.database.reachable` | 1 når Odoos PostgreSQL-server svarer (Odoo 18 og nyere) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | prosesser og resident minne per rolle |
| `odoo.workers` | kjørende workers (flerprosessmodus, `workers` > 0) |

Kontroller: `odoo.can_connect` (med versjonen) og `odoo.health` (CRIT når `/web/health` returnerer «fail»). PostgreSQL selv følges av [PostgreSQL-integrasjonen](/nb/docs/databases/).

Maler: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Ferdig dashbord: **Odoo**.

Testet på Odoo 19.0 (offisielt image `odoo:19`, flerprosessmodus med to HTTP-workers og én cron, PostgreSQL 17): versjon lest via XML-RPC, fem prosesser sett (master, tre workers, gevent), tilkoblinger til databasen forbudt (`odoo.health` CRIT, så grønn igjen), Odoo stoppet (CRIT).
