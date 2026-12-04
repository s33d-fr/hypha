---
id: ci-forges
path: /ro/docs/ci-forges-and-business-apps/
title: "CI, forge-uri, registry-uri și aplicații de business: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge-uri și aplicații de business
section: Integrări
order: 29
updated: 2026-11-21
description: "Integrări ale agentului HYPHA pentru Jenkins (API JSON), GitHub și GitHub Enterprise Cloud (conector doar în citire), registry-ul OCI Zot (extensia de metrici) și Odoo (stare, versiune, workeri): setări, permisiuni, metrici, verificări, șabloane de monitor."
lead: Build-uri eșuate, cozi care cresc, workflow-uri roșii, registry-ul și ERP-ul, citite doar în citire de agent.
---
## Principiu

Aceste integrări urmează regulile celorlalte ([Aplicații și servicii](/ro/docs/applications-and-services/)): în modul `auto`, o sondă al cărei software răspunde la adresa obișnuită se pornește singură; o adresă sau un cont setat în configurație exprimă intenția, iar eșecurile sunt raportate de la prima rulare. Odată ce software-ul a fost văzut, verificarea sa `<name>.can_connect` devine critică dacă nu mai răspunde. Mai multe ținte se declară cu `instances` ([Configurare](/ro/docs/configuration/)). Nimic nu este scris vreodată: niciun build pornit, niciun workflow rulat din nou, nicio imagine trimisă, nicio bază de date Odoo deschisă.

Fiecare integrare are [șabloanele sale de monitor](/ro/docs/monitors/) (familiile „CI et forges”, „Dépôts et registres”, „Applications métier”) și panoul său de control gata făcut (**Panouri de control › Catalog**).

## Jenkins

Agentul citește API-ul JSON al Jenkins la fiecare 60 de secunde: `/api/json` (joburi și ultimele lor build-uri, foldere și proiecte multibranch până la trei niveluri), `/queue/api/json` (coada de build-uri), `/computer/api/json` (executori și noduri) și, când pluginul Metrics este instalat, verificările sale de sănătate. În modul `auto`, sonda se pornește când un Jenkins răspunde pe `127.0.0.1:8080` (antetul `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Permisiunile contului (strategie matrice): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Opțional: **Metrics/HealthCheck** (pluginul Metrics) pentru verificările sale de sănătate; **Agent/Connect** pentru spațiul liber și timpul de răspuns ale nodurilor, pe care Jenkins le arată doar cu acea permisiune. Agent/Connect permite și conectarea unui agent de build: acordă-o doar dacă spațiul pe disc al nodurilor contează mai mult pentru tine decât acest risc.

| Metrică | Semnificație |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | joburi urmărite, ultimul build eșuat, instabil, dezactivat, în execuție |
| `jenkins.job.health` (`job`) | sănătatea jobului (0 la 100, „vremea” Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | durata ultimului build terminat, în secunde |
| `jenkins.job.last_success.age` (`job`) | timpul scurs de la ultimul build reușit |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | coada de build-uri: în așteptare, blocate, pregătite, marcate „stuck”, așteptarea celui mai vechi |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | executori, ocupați, liberi, ponderea de ocupare (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | noduri și noduri offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | spațiul liber și timpul de răspuns ale nodului (permisiunea Agent/Connect) |
| `jenkins.health_check` (`check`) | verificările pluginului Metrics (1 sănătos, 0 eșuat) |
| `jenkins.quieting_down` | 1 cât timp se pregătește o oprire |

Verificări: `jenkins.can_connect`; `jenkins.job.status` per job (CRIT când ultimul build a eșuat, WARN când este instabil sau întrerupt; un job niciodată construit sau dezactivat nu este judecat); `jenkins.node.status` per nod (CRIT offline, WARN scos din funcțiune de un administrator); `jenkins.queue` (WARN când Jenkins marchează build-uri ca „stuck”, cu motivul, de exemplu că nu există niciun nod cu eticheta cerută); `jenkins.health` (CRIT când o verificare a pluginului Metrics eșuează, WARN în timpul unei opriri pregătite).

Șabloane: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Panou de control gata făcut: **Jenkins**.

Testat pe Jenkins 2.580.2 LTS (imaginea `jenkins/jenkins:lts-jdk21`, pluginurile Folders și Metrics), cu un cont care deține permisiunile de mai sus: joburi reușite, eșuate, instabile și imbricate, un build blocat din lipsa unui nod cu eticheta sa, un nod niciodată conectat (CRIT), Jenkins oprit (CRIT, apoi înapoi pe verde).

## GitHub

Conector doar în citire către **github.com** sau **GitHub Enterprise Cloud** (`*.ghe.com`), construit ca [conectorii cloud](/ro/docs/cloud/): un singur agent îl interoghează, iar metricile sale poartă numele acelui agent. La fiecare `interval` (implicit 5 minute), pentru fiecare depozit numit:

- ramura implicită (citită din nou la fiecare 6 ore);
- ultimele 100 de rulări GitHub Actions: ultima rulare terminată a fiecărui workflow pe ramura implicită (pull request-urile și tag-urile sunt lăsate deoparte), rulările în coadă și cele în execuție;
- cu un token care permite: alertele Dependabot, code scanning și secret scanning deschise (cel mult 100 pe fel);
- cota API (`/rate_limit`, care nu se numără în cotă).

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

Fără token, pot fi citite doar depozitele publice, iar GitHub acordă **60 de solicitări pe oră** adresei publice a mașinii (două per depozit și per interogare): intervalul este atunci de cel puțin 5 minute, iar agentul avertizează când depozitele numite ar depăși această cotă. Cu un token (5.000 de solicitări pe oră), cel puțin un minut. Token recomandat: un **token fine-grained** limitat la depozitele urmărite, doar în citire: **Actions**, **Metadata**, iar pentru alerte **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Un fel de alertă pe care tokenul nu îl poate citi este omis și numit în mesajul `github.can_connect`.

| Metrică | Semnificație |
|---|---|
| `github.workflows.failing` (`repo`) | workflow-uri a căror ultimă rulare pe ramura implicită a eșuat |
| `github.workflow.run.duration` (`repo`, `workflow`) | durata ultimei rulări terminate |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | rulări în coadă, rulări în execuție, așteptarea celei mai vechi rulări în coadă (secunde) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | alerte deschise după severitate (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | secrete expuse, alerte deschise |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | cota API |

Verificări: `github.can_connect`; `github.workflow.status` per workflow (CRIT eșuat sau cu depășire de timp, WARN anulat sau în așteptarea unei acțiuni); `github.security` per depozit (CRIT când o alertă critică sau un secret expus este deschis, WARN pentru o alertă de severitate high); `github.rate_limit` (WARN sub 10 % din cotă, CRIT când este epuizată). Workflow-urile proprii GitHub (Dependabot, graful de dependențe) sunt numite după calea lor (`dependabot/update-graph`).

Șabloane: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Panou de control gata făcut: **GitHub**.

Testat pe API-ul public github.com, fără token, cu un depozit public (workflow-uri reușite, workflow dinamic Dependabot). Tokenul, alertele de securitate și GitHub Enterprise Cloud urmează documentația API-ului REST GitHub (versiunea 2022-11-28) și formatele sale de răspuns, reproduse în testele agentului; nu au fost încă citite pe un cont real.

## Zot

Registry-ul OCI [Zot](https://zotregistry.dev) își publică metricile în format Prometheus prin extensia sa `metrics` (imaginea completă; imaginea „minimal” nu o are). În `config.json` al Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Apoi profilul `zot` al [cititorului OpenMetrics](/ro/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrică | Semnificație |
|---|---|
| `zot.http.requests` (`code`, `method`) | solicitări pe secundă |
| `zot.http.latency` (`method`) | latență (histogramă: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | descărcări și încărcări de imagini pe secundă |
| `zot.repo.storage` (`repo`) | spațiu folosit pe depozit, în octeți |
| `zot.storage.lock_latency` (`locktype`) | așteptarea blocării stocării (histogramă) |
| `zot.gc.duration` | colectarea gunoiului din stocare (rezumat) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | sarcini de fundal: coadă, workeri ocupați sau liberi |

Șabloane: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Panou de control gata făcut: **Zot**.

Testat pe Zot v2.1.23 (imaginea `zot-linux-amd64`, într-un container): o imagine trimisă apoi descărcată, registry-ul oprit (`openmetrics.can_connect` CRIT, apoi înapoi pe verde).

## Odoo

Agentul citește Odoo (17 și ulterior) la fiecare 30 de secunde, fără cont:

- `/web/health`; începând cu Odoo 18, `?db_server_status=1` verifică și că serverul PostgreSQL răspunde: eșecul lui returnează „fail”;
- versiunea prin XML-RPC (`/xmlrpc/2/common`, metoda `version`), cu revenire la `/web/webclient/version_info` când XML-RPC este dezactivat sau eliminat;
- timpul de răspuns al fiecăruia;
- când url-ul indică mașina însăși: procesele Odoo din `/proc` (master sau server cu fire, workeri, procesul gevent pentru notificările live) și memoria lor rezidentă. Cu `setproctitle` instalat, workerii HTTP și cron se deosebesc; fără el (imaginea oficială), toți sunt „worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrică | Semnificație |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` sau `version_info`) | timp de răspuns, în milisecunde |
| `odoo.database.reachable` | 1 când serverul PostgreSQL al Odoo răspunde (Odoo 18 și ulterior) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procese și memorie rezidentă pe rol |
| `odoo.workers` | workeri în execuție (mod multi-proces, `workers` > 0) |

Verificări: `odoo.can_connect` (cu versiunea) și `odoo.health` (CRIT când `/web/health` returnează „fail”). PostgreSQL în sine este urmărit de [integrarea PostgreSQL](/ro/docs/databases/).

Șabloane: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Panou de control gata făcut: **Odoo**.

Testat pe Odoo 19.0 (imaginea oficială `odoo:19`, mod multi-proces cu doi workeri HTTP și unul cron, PostgreSQL 17): versiunea citită prin XML-RPC, cinci procese văzute (master, trei workeri, gevent), conexiunile la baza de date interzise (`odoo.health` CRIT, apoi înapoi pe verde), Odoo oprit (CRIT).
