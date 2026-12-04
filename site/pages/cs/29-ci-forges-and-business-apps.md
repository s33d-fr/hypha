---
id: ci-forges
path: /cs/docs/ci-forges-and-business-apps/
title: "CI, forges, registry a podnikové aplikace: Jenkins, GitHub, Zot, Odoo"
nav: CI, forges a podnikové aplikace
section: Integrace
order: 29
updated: 2026-11-21
description: "Integrace agenta HYPHA pro Jenkins (API JSON), GitHub a GitHub Enterprise Cloud (konektor pouze pro čtení), registr OCI Zot (rozšíření metrik) a Odoo (zdraví, verze, workery): nastavení, oprávnění, metriky, kontroly, šablony monitorů."
lead: Selhávající buildy, rostoucí fronty, červené workflow, registr a ERP, čtené agentem pouze pro čtení.
---
## Princip

Tyto integrace se řídí pravidly ostatních ([Aplikace a služby](/cs/docs/applications-and-services/)): v režimu `auto` se sonda, jejíž software odpovídá na obvyklé adrese, zapne sama. Adresa nebo účet zadané v konfiguraci vyjadřují záměr a selhání se hlásí od prvního běhu. Jakmile byl software spatřen, kontrola `<name>.can_connect` přejde do kritického stavu, pokud přestane odpovídat. Několik cílů se deklaruje pomocí `instances` ([Konfigurace](/cs/docs/configuration/)). Nikdy se nic nezapisuje: žádný build nebyl spuštěn, žádné workflow znovu spuštěno, žádný obraz odeslán, žádná databáze Odoo otevřena.

Každá integrace má své [šablony monitorů](/cs/docs/monitors/) (rodiny „CI et forges“, „Dépôts et registres“, „Applications métier“) a svůj hotový řídicí panel (**Řídicí panely › Katalog**).

## Jenkins

Agent čte API JSON Jenkinse každých 60 sekund: `/api/json` (úlohy a jejich poslední buildy, složky a projekty multibranch do tří úrovní), `/queue/api/json` (fronta buildů), `/computer/api/json` (exekutory a uzly) a, je-li nainstalován plugin Metrics, jeho kontroly zdraví. V režimu `auto` se sonda zapne, když na `127.0.0.1:8080` odpovídá Jenkins (hlavička `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Oprávnění účtu (matice): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Volitelně: **Metrics/HealthCheck** (plugin Metrics) pro jeho kontroly zdraví. **Agent/Connect** pro volné místo a dobu odezvy uzlů, které Jenkins zobrazuje jen s tímto oprávněním. Agent/Connect také umožňuje připojit build agenta: udělte jej, jen pokud je pro vás volné místo na disku uzlů důležitější než toto riziko.

| Metrika | Význam |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | sledované úlohy, poslední build selhal, nestabilní, zakázané, běžící |
| `jenkins.job.health` (`job`) | zdraví úlohy (0 až 100, počasí Jenkinse) |
| `jenkins.job.last_build.duration` (`job`) | doba trvání posledního dokončeného buildu, v sekundách |
| `jenkins.job.last_success.age` (`job`) | doba od posledního úspěšného buildu |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | fronta buildů: čekající, blokované, připravené, označené jako „stuck“, čekání nejstaršího |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | exekutory, vytížené, nečinné, podíl vytížených (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | uzly a uzly offline |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | volné místo a doba odezvy uzlu (oprávnění Agent/Connect) |
| `jenkins.health_check` (`check`) | kontroly pluginu Metrics (1 zdravá, 0 selhává) |
| `jenkins.quieting_down` | 1, zatímco se připravuje vypnutí |

Kontroly: `jenkins.can_connect`. `jenkins.job.status` na úlohu (CRIT, když poslední build selhal, WARN, když je nestabilní nebo přerušený. Úloha, která nikdy nebyla sestavena, nebo zakázaná se nehodnotí). `jenkins.node.status` na uzel (CRIT offline, WARN odpojený správcem). `jenkins.queue` (WARN, když Jenkins označí buildy jako „stuck“, s důvodem: „žádný uzel s požadovaným štítkem“). `jenkins.health` (CRIT, když selže kontrola pluginu Metrics, WARN během připraveného vypnutí).

Šablony: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Hotový řídicí panel: **Jenkins**.

Testováno na Jenkins 2.580.2 LTS (obraz `jenkins/jenkins:lts-jdk21`, pluginy Folders a Metrics), s účtem s výše uvedenými oprávněními: úspěšné, selhávající, nestabilní a vnořené úlohy, build zablokovaný pro nedostatek uzlu s jeho štítkem, nikdy nepřipojený uzel (CRIT), zastavený Jenkins (CRIT, poté opět zelená).

## GitHub

Konektor pouze pro čtení k **github.com** nebo **GitHub Enterprise Cloud** (`*.ghe.com`), postavený jako [cloudové konektory](/cs/docs/cloud/): dotazuje se na něj jediný agent a jeho metriky nesou název tohoto agenta. Každý `interval` (ve výchozím stavu 5 minut), pro každý uvedený repozitář:

- výchozí větev (čtená znovu každých 6 hodin);
- posledních 100 běhů GitHub Actions: poslední dokončený běh každého workflow na výchozí větvi (pull requesty a tagy se vynechávají), čekající a běžící běhy;
- s tokenem, který to umožňuje: otevřená upozornění Dependabot, code scanning a secret scanning (nejvýše 100 od každého druhu);
- kvóta API (`/rate_limit`, která se do kvóty nepočítá).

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

Bez tokenu lze číst jen veřejné repozitáře a GitHub přiděluje **60 požadavků za hodinu** veřejné adrese stroje (dva na repozitář a dotaz): interval je pak nejméně 5 minut a agent varuje, když by uvedené repozitáře tuto kvótu překročily. S tokenem (5 000 požadavků za hodinu) nejméně jedna minuta. Doporučený token: **jemně granulární token** (fine-grained) omezený na sledované repozitáře, pouze pro čtení: **Actions**, **Metadata** a pro upozornění **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Druh upozornění, který token nemůže číst, se přeskočí a uvede se ve zprávě `github.can_connect`.

| Metrika | Význam |
|---|---|
| `github.workflows.failing` (`repo`) | workflow, jejichž poslední běh na výchozí větvi selhal |
| `github.workflow.run.duration` (`repo`, `workflow`) | doba trvání posledního dokončeného běhu |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | čekající běhy, běžící běhy, čekání nejstaršího čekajícího běhu (sekundy) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | otevřená upozornění podle závažnosti (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | odhalená tajemství, otevřená upozornění |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | kvóta API |

Kontroly: `github.can_connect`. `github.workflow.status` na workflow (CRIT selhalo nebo vypršel časový limit, WARN zrušeno nebo čeká na akci). `github.security` na repozitář (CRIT, když je otevřeno kritické upozornění nebo odhalené tajemství, WARN pro upozornění vysoké závažnosti). `github.rate_limit` (WARN pod 10 % kvóty, CRIT při vyčerpání). Vlastní workflow GitHubu (Dependabot, graf závislostí) se pojmenovávají svou cestou (`dependabot/update-graph`).

Šablony: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Hotový řídicí panel: **GitHub**.

Testováno na veřejném API github.com, bez tokenu, s veřejným repozitářem (úspěšná workflow, dynamické workflow Dependabot). Token, bezpečnostní upozornění a GitHub Enterprise Cloud se řídí dokumentací REST API GitHubu (verze 2022-11-28) a jeho formáty odpovědí, reprodukovanými v testech agenta. Na skutečném účtu zatím čteny nebyly.

## Zot

Registr OCI [Zot](https://zotregistry.dev) publikuje své metriky ve formátu Prometheus přes rozšíření `metrics` (úplný obraz, obraz „minimal“ je nemá). V `config.json` Zotu:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Poté profil `zot` [čtečky OpenMetrics](/cs/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrika | Význam |
|---|---|
| `zot.http.requests` (`code`, `method`) | požadavky za sekundu |
| `zot.http.latency` (`method`) | latence (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | stažení a nahrání obrazů za sekundu |
| `zot.repo.storage` (`repo`) | využité místo na repozitář, v bajtech |
| `zot.storage.lock_latency` (`locktype`) | čekání na zámek úložiště (histogram) |
| `zot.gc.duration` | garbage collection úložiště (souhrn) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | úlohy na pozadí: fronta, vytížení nebo nečinní workeři |

Šablony: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Hotový řídicí panel: **Zot**.

Testováno na Zot v2.1.23 (obraz `zot-linux-amd64`, v kontejneru): obraz odeslán a poté stažen, registr zastaven (`openmetrics.can_connect` CRIT, poté opět zelená).

## Odoo

Agent čte Odoo (17 a novější) každých 30 sekund, bez účtu:

- `/web/health`. Od Odoo 18 `?db_server_status=1` navíc ověřuje, že server PostgreSQL odpovídá: jeho selhání vrací „fail“;
- verzi přes XML-RPC (`/xmlrpc/2/common`, metoda `version`), s návratem k `/web/webclient/version_info`, když je XML-RPC zakázáno nebo odstraněno;
- dobu odezvy každého z nich;
- když url ukazuje na samotný stroj: procesy Odoo v `/proc` (hlavní nebo vláknový server, workery, proces gevent pro živá oznámení) a jejich rezidentní paměť. S nainstalovaným `setproctitle` se workery HTTP a cron rozlišují, bez něj (oficiální obraz) jsou to „worker“.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrika | Význam |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` nebo `version_info`) | doba odezvy, v milisekundách |
| `odoo.database.reachable` | 1, když server PostgreSQL Odoo odpovídá (Odoo 18 a novější) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesy a rezidentní paměť podle role |
| `odoo.workers` | běžící workery (vícenásobný režim, `workers` > 0) |

Kontroly: `odoo.can_connect` (s verzí) a `odoo.health` (CRIT, když `/web/health` vrací „fail“). Samotný PostgreSQL sleduje [integrace PostgreSQL](/cs/docs/databases/).

Šablony: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Hotový řídicí panel: **Odoo**.

Testováno na Odoo 19.0 (oficiální obraz `odoo:19`, vícenásobný režim se dvěma workery HTTP a jedním cron, PostgreSQL 17): verze přečtená přes XML-RPC, spatřeno pět procesů (master, tři workery, gevent), spojení s databází zakázána (`odoo.health` CRIT, poté opět zelená), zastavené Odoo (CRIT).
