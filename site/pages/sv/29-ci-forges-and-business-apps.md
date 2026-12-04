---
id: ci-forges
path: /sv/docs/ci-forges-and-business-apps/
title: "CI, forger, register och affärsapplikationer: Jenkins, GitHub, Zot, Odoo"
nav: CI, forger och affärsapplikationer
section: Integrationer
order: 29
updated: 2026-11-21
description: Integrationer i HYPHA-agenten för Jenkins (JSON-API), GitHub och GitHub Enterprise Cloud (skrivskyddad koppling), OCI-registret Zot (metrics-tillägget) och Odoo (hälsa, version, workers): inställningar, behörigheter, mätvärden, kontroller, övervakarmallar.
lead: Misslyckade byggen, växande köer, röda arbetsflöden, registret och affärssystemet, skrivskyddat av agenten.
---
## Princip

Dessa integrationer följer reglerna för de övriga ([Applikationer och tjänster](/sv/docs/applications-and-services/)): i läget `auto` slår en sond på sig själv om programvaran svarar på sin vanliga adress; en adress eller ett konto i konfigurationen anger avsikten, och fel rapporteras från första körningen. När programvaran väl har setts blir kontrollen `<name>.can_connect` kritisk om den slutar svara. Flera mål deklareras med `instances` ([Konfiguration](/sv/docs/configuration/)). Ingenting skrivs någonsin: inget bygge startas, inget arbetsflöde körs om, ingen avbild pushas, ingen Odoo-databas öppnas.

Varje integration har sina [övervakarmallar](/sv/docs/monitors/) (familjerna ”CI et forges”, ”Dépôts et registres”, ”Applications métier”) och sin färdiga instrumentpanel (**Instrumentpaneler › Katalog**).

## Jenkins

Agenten läser Jenkins JSON-API var 60:e sekund: `/api/json` (jobb och deras senaste byggen, mappar och multibranch-projekt ner till tre nivåer), `/queue/api/json` (byggkö), `/computer/api/json` (executors och noder) och, när Metrics-pluginet är installerat, dess hälsokontroller. I läget `auto` slås sonden på när en Jenkins svarar på `127.0.0.1:8080` (huvudet `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Kontots behörigheter (matrisstrategi): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Valfritt: **Metrics/HealthCheck** (Metrics-pluginet) för dess hälsokontroller; **Agent/Connect** för nodernas lediga utrymme och svarstid, som Jenkins bara visar med den behörigheten. Agent/Connect tillåter också att ansluta en bygg-agent: ge den bara om nodernas diskutrymme är viktigare för dig än den risken.

| Mätvärde | Betydelse |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | följda jobb, senaste bygget misslyckat, instabilt, inaktiverat, pågår |
| `jenkins.job.health` (`job`) | jobbets hälsa (0 till 100, Jenkins väder) |
| `jenkins.job.last_build.duration` (`job`) | varaktighet för det senaste slutförda bygget, i sekunder |
| `jenkins.job.last_success.age` (`job`) | tid sedan det senaste lyckade bygget |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | byggkön: väntande, blockerade, redo, markerade som ”fastnade”, väntan för det äldsta |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executors, upptagna, lediga, upptagen andel (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | noder och offlinenoder |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | nodens lediga utrymme och svarstid (behörigheten Agent/Connect) |
| `jenkins.health_check` (`check`) | kontroller i Metrics-pluginet (1 frisk, 0 misslyckad) |
| `jenkins.quieting_down` | 1 medan en nedstängning förbereds |

Kontroller: `jenkins.can_connect`; `jenkins.job.status` per jobb (CRIT när det senaste bygget misslyckades, WARN när det är instabilt eller avbrutet; ett jobb som aldrig byggts eller är inaktiverat bedöms inte); `jenkins.node.status` per nod (CRIT offline, WARN kopplad offline av en administratör); `jenkins.queue` (WARN när Jenkins markerar byggen som fastnade, med orsaken: ”det finns inga noder med etiketten…”); `jenkins.health` (CRIT när en kontroll i Metrics-pluginet misslyckas, WARN under en förberedd nedstängning).

Mallar: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Färdig instrumentpanel: **Jenkins**.

Testad på Jenkins 2.580.2 LTS (avbilden `jenkins/jenkins:lts-jdk21`, pluginen Folders och Metrics), med ett konto som har ovanstående behörigheter: lyckade, misslyckade, instabila och nästlade jobb, ett bygge som fastnat på grund av att noden med dess etikett saknas, en nod som aldrig anslutit (CRIT), Jenkins stoppad (CRIT, sedan grönt igen).

## GitHub

Skrivskyddad koppling till **github.com** eller **GitHub Enterprise Cloud** (`*.ghe.com`), byggd som [molnkopplingarna](/sv/docs/cloud/): en enda agent frågar den, och dess mätvärden bär den agentens namn. Vid varje `interval` (som standard 5 minuter), för varje namngivet repositorium:

- standardgrenen (läses om var 6:e timme);
- de senaste 100 körningarna i GitHub Actions: den senaste slutförda körningen av varje arbetsflöde på standardgrenen (pull requests och taggar utelämnas), köade och pågående körningar;
- med en token som tillåter det: öppna larm från Dependabot, code scanning och secret scanning (högst 100 per slag);
- API-kvoten (`/rate_limit`, som inte räknas mot kvoten).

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

Utan token kan bara publika repositorier läsas och GitHub ger **60 förfrågningar per timme** till maskinens publika adress (två per repositorium och per avläsning): intervallet är då minst 5 minuter, och agenten varnar när de namngivna repositorierna skulle överskrida kvoten. Med en token (5 000 förfrågningar per timme), minst en minut. Rekommenderad token: en **fine-grained token** begränsad till de följda repositorierna, skrivskyddad: **Actions**, **Metadata** och för larmen **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Ett slags larm som token inte kan läsa hoppas över och nämns i meddelandet från `github.can_connect`.

| Mätvärde | Betydelse |
|---|---|
| `github.workflows.failing` (`repo`) | arbetsflöden vars senaste körning på standardgrenen misslyckades |
| `github.workflow.run.duration` (`repo`, `workflow`) | varaktighet för den senaste slutförda körningen |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | köade körningar, pågående körningar, väntan för den äldsta köade körningen (sekunder) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | öppna larm per allvarlighetsgrad (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | exponerade hemligheter, öppna larm |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API-kvot |

Kontroller: `github.can_connect`; `github.workflow.status` per arbetsflöde (CRIT misslyckat eller tidsgräns överskriden, WARN avbrutet eller väntar på en åtgärd); `github.security` per repositorium (CRIT när ett kritiskt larm eller en exponerad hemlighet är öppen, WARN för ett larm med hög allvarlighetsgrad); `github.rate_limit` (WARN under 10 % av kvoten, CRIT när den är slut). GitHubs egna arbetsflöden (Dependabot, dependency graph) namnges med sin sökväg (`dependabot/update-graph`).

Mallar: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Färdig instrumentpanel: **GitHub**.

Testad på github.coms publika API, utan token, med ett publikt repositorium (lyckade arbetsflöden, Dependabots dynamiska arbetsflöde). Token, säkerhetslarmen och GitHub Enterprise Cloud följer dokumentationen för GitHub REST API (version 2022-11-28) och dess svarsformat, återskapade i agentens tester; de har ännu inte lästs på ett riktigt konto.

## Zot

OCI-registret [Zot](https://zotregistry.dev) publicerar sina mätvärden i Prometheus-format via sitt tillägg `metrics` (fullständig avbild; avbilden ”minimal” har det inte). I Zots `config.json`:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Sedan profilen `zot` för [OpenMetrics-läsaren](/sv/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Mätvärde | Betydelse |
|---|---|
| `zot.http.requests` (`code`, `method`) | förfrågningar per sekund |
| `zot.http.latency` (`method`) | latens (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | nedladdningar och uppladdningar av avbilder per sekund |
| `zot.repo.storage` (`repo`) | använt utrymme per repositorium, i byte |
| `zot.storage.lock_latency` (`locktype`) | väntan på lagringslås (histogram) |
| `zot.gc.duration` | skräpinsamling i lagringen (sammanfattning) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | bakgrundsuppgifter: kö, upptagna eller lediga workers |

Mallar: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Färdig instrumentpanel: **Zot**.

Testad på Zot v2.1.23 (avbilden `zot-linux-amd64`, i en container): en avbild pushad och sedan hämtad, registret stoppat (`openmetrics.can_connect` CRIT, sedan grönt igen).

## Odoo

Agenten läser Odoo (17 och senare) var 30:e sekund, utan konto:

- `/web/health`; sedan Odoo 18 kontrollerar `?db_server_status=1` också att PostgreSQL-servern svarar: vid fel returneras ”fail”;
- versionen via XML-RPC (`/xmlrpc/2/common`, metoden `version`), med reservväg via `/web/webclient/version_info` när XML-RPC är inaktiverat eller borttaget;
- svarstiden för vardera;
- när url:en pekar på själva maskinen: Odoo-processerna i `/proc` (master eller trådad server, workers, gevent-process för liveaviseringar) och deras residenta minne. Med `setproctitle` installerat skiljs HTTP- och cron-workers åt; utan det (officiell avbild) är de bara ”worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Mätvärde | Betydelse |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` eller `version_info`) | svarstid, i millisekunder |
| `odoo.database.reachable` | 1 när Odoos PostgreSQL-server svarar (Odoo 18 och senare) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | processer och residentminne per roll |
| `odoo.workers` | körande workers (fleraprocessläge, `workers` > 0) |

Kontroller: `odoo.can_connect` (med versionen) och `odoo.health` (CRIT när `/web/health` returnerar ”fail”). PostgreSQL i sig följs av [PostgreSQL-integrationen](/sv/docs/databases/).

Mallar: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Färdig instrumentpanel: **Odoo**.

Testad på Odoo 19.0 (officiell avbild `odoo:19`, fleraprocessläge med två HTTP-workers och en cron, PostgreSQL 17): version läst via XML-RPC, fem processer sedda (master, tre workers, gevent), anslutningar till databasen förbjudna (`odoo.health` CRIT, sedan grönt igen), Odoo stoppat (CRIT).
