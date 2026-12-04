---
id: ci-forges
path: /sk/docs/ci-forges-and-business-apps/
title: "CI, forges, registre a podnikové aplikácie: Jenkins, GitHub, Zot, Odoo"
nav: CI, forges a podnikové aplikácie
section: Integrácie
order: 29
updated: 2026-11-21
description: "Integrácie agenta HYPHA pre Jenkins (API JSON), GitHub a GitHub Enterprise Cloud (konektor iba na čítanie), register OCI Zot (rozšírenie metrík) a Odoo (zdravie, verzia, workery): nastavenia, oprávnenia, metriky, kontroly, šablóny monitorov."
lead: Zlyhávajúce buildy, rastúce fronty, červené workflow, register a ERP, čítané agentom iba na čítanie.
---
## Princíp

Tieto integrácie sa riadia pravidlami ostatných ([Aplikácie a služby](/sk/docs/applications-and-services/)): v režime `auto` sa sonda, ktorej softvér odpovedá na zvyčajnej adrese, zapne sama. Adresa alebo účet zadané v konfigurácii vyjadrujú zámer a zlyhania sa hlásia od prvého behu. Keď bol softvér zaznamenaný, kontrola `<name>.can_connect` prejde do kritického stavu, ak prestane odpovedať. Viac cieľov sa deklaruje pomocou `instances` ([Konfigurácia](/sk/docs/configuration/)). Nikdy sa nič nezapisuje: žiadny build nebol spustený, žiadne workflow znova spustené, žiadny obraz odoslaný, žiadna databáza Odoo otvorená.

Každá integrácia má svoje [šablóny monitorov](/sk/docs/monitors/) (rodiny „CI et forges“, „Dépôts et registres“, „Applications métier“) a svoj hotový prístrojový panel (**Prístrojové panely › Katalóg**).

## Jenkins

Agent číta API JSON Jenkinsu každých 60 sekúnd: `/api/json` (úlohy a ich posledné buildy, priečinky a projekty multibranch do troch úrovní), `/queue/api/json` (fronta buildov), `/computer/api/json` (exekútory a uzly) a, ak je nainštalovaný plugin Metrics, jeho kontroly zdravia. V režime `auto` sa sonda zapne, keď na `127.0.0.1:8080` odpovedá Jenkins (hlavička `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Oprávnenia účtu (matica): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Voliteľne: **Metrics/HealthCheck** (plugin Metrics) pre jeho kontroly zdravia. **Agent/Connect** pre voľné miesto a čas odozvy uzlov, ktoré Jenkins zobrazuje len s týmto oprávnením. Agent/Connect tiež umožňuje pripojiť build agenta: udeľte ho, iba ak je pre vás voľné miesto na disku uzlov dôležitejšie ako toto riziko.

| Metrika | Význam |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | sledované úlohy, posledný build zlyhal, nestabilné, zakázané, bežiace |
| `jenkins.job.health` (`job`) | zdravie úlohy (0 až 100, počasie Jenkinsu) |
| `jenkins.job.last_build.duration` (`job`) | trvanie posledného dokončeného buildu, v sekundách |
| `jenkins.job.last_success.age` (`job`) | čas od posledného úspešného buildu |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | fronta buildov: čakajúce, blokované, pripravené, označené ako „stuck“, čakanie najstaršieho |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | exekútory, vyťažené, nečinné, podiel vyťažených (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | uzly a uzly offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | voľné miesto a čas odozvy uzla (oprávnenie Agent/Connect) |
| `jenkins.health_check` (`check`) | kontroly pluginu Metrics (1 zdravá, 0 zlyháva) |
| `jenkins.quieting_down` | 1, kým sa pripravuje vypnutie |

Kontroly: `jenkins.can_connect`. `jenkins.job.status` na úlohu (CRIT, keď posledný build zlyhal, WARN, keď je nestabilný alebo prerušený. Úloha, ktorá nikdy nebola zostavená, alebo zakázaná sa nehodnotí). `jenkins.node.status` na uzol (CRIT offline, WARN odpojený správcom). `jenkins.queue` (WARN, keď Jenkins označí buildy ako „stuck“, s dôvodom: „žiadny uzol s požadovaným štítkom“). `jenkins.health` (CRIT, keď zlyhá kontrola pluginu Metrics, WARN počas pripraveného vypnutia).

Šablóny: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Hotový prístrojový panel: **Jenkins**.

Testované na Jenkins 2.580.2 LTS (obraz `jenkins/jenkins:lts-jdk21`, pluginy Folders a Metrics), s účtom s vyššie uvedenými oprávneniami: úspešné, zlyhávajúce, nestabilné a vnorené úlohy, build zablokovaný pre nedostatok uzla s jeho štítkom, nikdy nepripojený uzol (CRIT), zastavený Jenkins (CRIT, potom opäť zelená).

## GitHub

Konektor iba na čítanie k **github.com** alebo **GitHub Enterprise Cloud** (`*.ghe.com`), postavený ako [cloudové konektory](/sk/docs/cloud/): dopytuje sa na neho jediný agent a jeho metriky nesú názov tohto agenta. Každý `interval` (v predvolenom stave 5 minút), pre každý uvedený repozitár:

- predvolená vetva (čítaná znova každých 6 hodín);
- posledných 100 behov GitHub Actions: posledný dokončený beh každého workflow na predvolenej vetve (pull requesty a tagy sa vynechávajú), čakajúce a bežiace behy;
- s tokenom, ktorý to umožňuje: otvorené upozornenia Dependabot, code scanning a secret scanning (najviac 100 od každého druhu);
- kvóta API (`/rate_limit`, ktorá sa do kvóty nepočíta).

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

Bez tokenu je možné čítať len verejné repozitáre a GitHub prideľuje **60 požiadaviek za hodinu** verejnej adrese stroja (dve na repozitár a dopyt): interval je potom najmenej 5 minút a agent varuje, keď by uvedené repozitáre túto kvótu prekročili. S tokenom (5 000 požiadaviek za hodinu) najmenej jedna minúta. Odporúčaný token: **jemne granulárny token** (fine-grained) obmedzený na sledované repozitáre, iba na čítanie: **Actions**, **Metadata** a pre upozornenia **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Druh upozornenia, ktorý token nemôže čítať, sa preskočí a uvedie sa v správe `github.can_connect`.

| Metrika | Význam |
|---|---|
| `github.workflows.failing` (`repo`) | workflow, ktorých posledný beh na predvolenej vetve zlyhal |
| `github.workflow.run.duration` (`repo`, `workflow`) | trvanie posledného dokončeného behu |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | čakajúce behy, bežiace behy, čakanie najstaršieho čakajúceho behu (sekundy) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | otvorené upozornenia podľa závažnosti (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | odhalené tajomstvá, otvorené upozornenia |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | kvóta API |

Kontroly: `github.can_connect`. `github.workflow.status` na workflow (CRIT zlyhalo alebo vypršal časový limit, WARN zrušené alebo čaká na akciu). `github.security` na repozitár (CRIT, keď je otvorené kritické upozornenie alebo odhalené tajomstvo, WARN pre upozornenie vysokej závažnosti). `github.rate_limit` (WARN pod 10 % kvóty, CRIT pri vyčerpaní). Vlastné workflow GitHubu (Dependabot, graf závislostí) sa pomenúvajú svojou cestou (`dependabot/update-graph`).

Šablóny: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Hotový prístrojový panel: **GitHub**.

Testované na verejnom API github.com, bez tokenu, s verejným repozitárom (úspešné workflow, dynamické workflow Dependabot). Token, bezpečnostné upozornenia a GitHub Enterprise Cloud sa riadia dokumentáciou REST API GitHubu (verzia 2022-11-28) a jeho formátmi odpovedí, reprodukovanými v testoch agenta. Na skutočnom účte zatiaľ čítané neboli.

## Zot

Register OCI [Zot](https://zotregistry.dev) publikuje svoje metriky vo formáte Prometheus cez rozšírenie `metrics` (úplný obraz, obraz „minimal“ ho nemá). V `config.json` Zotu:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Potom profil `zot` [čítačky OpenMetrics](/sk/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrika | Význam |
|---|---|
| `zot.http.requests` (`code`, `method`) | požiadavky za sekundu |
| `zot.http.latency` (`method`) | latencia (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | stiahnutia a nahratia obrazov za sekundu |
| `zot.repo.storage` (`repo`) | využité miesto na repozitár, v bajtoch |
| `zot.storage.lock_latency` (`locktype`) | čakanie na zámok úložiska (histogram) |
| `zot.gc.duration` | garbage collection úložiska (súhrn) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | úlohy na pozadí: fronta, vyťažení alebo nečinní workery |

Šablóny: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Hotový prístrojový panel: **Zot**.

Testované na Zot v2.1.23 (obraz `zot-linux-amd64`, v kontajneri): obraz odoslaný a potom stiahnutý, register zastavený (`openmetrics.can_connect` CRIT, potom opäť zelená).

## Odoo

Agent číta Odoo (17 a novšie) každých 30 sekúnd, bez účtu:

- `/web/health`. Od Odoo 18 `?db_server_status=1` navyše overuje, že server PostgreSQL odpovedá: jeho zlyhanie vracia „fail“;
- verziu cez XML-RPC (`/xmlrpc/2/common`, metóda `version`), s návratom k `/web/webclient/version_info`, keď je XML-RPC zakázané alebo odstránené;
- čas odozvy každého z nich;
- keď url ukazuje na samotný stroj: procesy Odoo v `/proc` (hlavný alebo vláknový server, workery, proces gevent pre živé oznámenia) a ich rezidentná pamäť. S nainštalovaným `setproctitle` sa workery HTTP a cron rozlišujú, bez neho (oficiálny obraz) sú to „worker“.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrika | Význam |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` alebo `version_info`) | čas odozvy, v milisekundách |
| `odoo.database.reachable` | 1, keď server PostgreSQL Odoo odpovedá (Odoo 18 a novšie) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesy a rezidentná pamäť podľa roly |
| `odoo.workers` | bežiace workery (viacprocesový režim, `workers` > 0) |

Kontroly: `odoo.can_connect` (s verziou) a `odoo.health` (CRIT, keď `/web/health` vracia „fail“). Samotný PostgreSQL sleduje [integrácia PostgreSQL](/sk/docs/databases/).

Šablóny: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Hotový prístrojový panel: **Odoo**.

Testované na Odoo 19.0 (oficiálny obraz `odoo:19`, viacprocesový režim s dvoma workermi HTTP a jedným cron, PostgreSQL 17): verzia prečítaná cez XML-RPC, zaznamenaných päť procesov (master, traja workery, gevent), spojenia s databázou zakázané (`odoo.health` CRIT, potom opäť zelená), zastavené Odoo (CRIT).
