---
id: ci-forges
path: /hu/docs/ci-forges-and-business-apps/
title: "CI, forge-ok, registryk és üzleti alkalmazások: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge-ok és üzleti alkalmazások
section: Integrációk
order: 29
updated: 2026-11-21
description: "HYPHA-ügynökintegrációk a Jenkins (JSON API), a GitHub és a GitHub Enterprise Cloud (csak olvasási jogú csatlakozó), a Zot OCI registry (metrikabővítmény) és az Odoo (állapot, verzió, workerek) olvasásához: beállítások, jogosultságok, metrikák, ellenőrzések, monitorsablonok."
lead: Hibás buildek, növekvő sorok, piros workflow-k, a registry és az ERP, az ügynök csak olvassa őket.
---
## Alapelv

Ezek az integrációk a többiek szabályait követik ([Alkalmazások és szolgáltatások](/hu/docs/applications-and-services/)): `auto` módban az a sonda, amelynek a szoftvere a szokásos címén válaszol, magától bekapcsol; a konfigurációban megadott cím vagy fiók a szándékot fejezi ki, és a hibákat az első futástól jelezzük. Miután a szoftvert egyszer láttuk, a `<name>.can_connect` ellenőrzése kritikus lesz, ha nem válaszol többé. Több célpontot az `instances` kulccsal adhatsz meg ([Konfiguráció](/hu/docs/configuration/)). Soha semmi nem íródik: nem indul build, nem fut újra workflow, nem kerül fel image, nem nyílik meg Odoo-adatbázis.

Minden integrációhoz tartoznak [monitorsablonok](/hu/docs/monitors/) („CI et forges”, „Dépôts et registres”, „Applications métier” családok) és egy kész irányítópult (**Irányítópultok › Katalógus**).

## Jenkins

Az ügynök 60 másodpercenként olvassa a Jenkins JSON API-ját: `/api/json` (jobok és legutóbbi buildjeik, mappák és multibranch projektek három szintig), `/queue/api/json` (build-sor), `/computer/api/json` (végrehajtók és csomópontok), és ha a Metrics plugin telepítve van, annak egészségügyi ellenőrzéseit. `auto` módban a sonda bekapcsol, ha egy Jenkins válaszol a `127.0.0.1:8080` címen (`X-Jenkins` fejléc).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

A fiók jogosultságai (mátrixos stratégia): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Opcionális: **Metrics/HealthCheck** (Metrics plugin) az egészségügyi ellenőrzésekhez; **Agent/Connect** a csomópontok szabad helyéhez és válaszidejéhez, amelyet a Jenkins csak ezzel a jogosultsággal mutat. Az Agent/Connect egy build-ügynök csatlakoztatását is lehetővé teszi: csak akkor add meg, ha a csomópontok lemezhelye fontosabb neked ennél a kockázatnál.

| Metrika | Jelentés |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | követett jobok, az utolsó build hibás, instabil, letiltott, fut |
| `jenkins.job.health` (`job`) | a job állapota (0-tól 100-ig, a Jenkins „időjárása”) |
| `jenkins.job.last_build.duration` (`job`) | az utolsó befejezett build időtartama másodpercben |
| `jenkins.job.last_success.age` (`job`) | az utolsó sikeres build óta eltelt idő |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | build-sor: várakozó, blokkolt, kész, „stuck”-nak jelölt, a legrégebbi várakozása |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | végrehajtók, foglalt, tétlen, foglaltsági arány (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | csomópontok és offline csomópontok |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | a csomópont szabad helye és válaszideje (Agent/Connect jogosultság) |
| `jenkins.health_check` (`check`) | a Metrics plugin ellenőrzései (1 egészséges, 0 hibás) |
| `jenkins.quieting_down` | 1, amíg leállítást készítenek elő |

Ellenőrzések: `jenkins.can_connect`; `jenkins.job.status` jobonként (CRIT, ha az utolsó build hibás, WARN, ha instabil vagy megszakított; a soha nem épített vagy letiltott jobot nem ítéljük meg); `jenkins.node.status` csomópontonként (CRIT offline, WARN rendszergazda által offline állapotba tett); `jenkins.queue` (WARN, ha a Jenkins buildeket jelöl „stuck”-nak, az okkal együtt, például hogy nincs a címkének megfelelő csomópont); `jenkins.health` (CRIT, ha egy Metrics plugin ellenőrzés hibás, WARN előkészített leállítás alatt).

Sablonok: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Kész irányítópult: **Jenkins**.

Jenkins 2.580.2 LTS-en teszteltük (`jenkins/jenkins:lts-jdk21` image, Folders és Metrics pluginek), a fenti jogosultságokkal rendelkező fiókkal: sikeres, hibás, instabil és beágyazott jobok, egy olyan build, amely a címkének megfelelő csomópont hiányában elakadt, egy soha nem csatlakozott csomópont (CRIT), leállított Jenkins (CRIT, majd vissza zöldre).

## GitHub

Csak olvasási jogú csatlakozó a **github.com**-hoz vagy a **GitHub Enterprise Cloudhoz** (`*.ghe.com`), a [felhőcsatlakozók](/hu/docs/cloud/) mintájára építve: egyetlen ügynök kérdezi le, és a metrikái ennek az ügynöknek a nevét viselik. Minden `interval` után (alapértelmezés szerint 5 perc), minden megnevezett repóra:

- az alapértelmezett ág (6 óránként újraolvasva);
- a legutóbbi 100 GitHub Actions-futás: az alapértelmezett ágon az egyes workflow-k legutóbbi befejezett futása (a pull requesteket és a tageket kihagyjuk), a sorban álló és a futó futások;
- megfelelő jogú tokennel: a nyitott Dependabot-, kódellenőrzési és titokellenőrzési riasztások (fajtánként legfeljebb 100);
- az API-kvóta (`/rate_limit`, amely nem számít bele a kvótába).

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

Token nélkül csak nyilvános repók olvashatók, és a GitHub **óránként 60 kérést** biztosít a gép nyilvános címének (repónként és lekérdezésenként kettőt): az intervallum ilyenkor legalább 5 perc, és az ügynök figyelmeztet, ha a megnevezett repók túllépnék ezt a kvótát. Tokennel (5000 kérés óránként) legalább egy perc. Ajánlott token: a követett repókra korlátozott, csak olvasási jogú **fine-grained token**: **Actions**, **Metadata**, és a riasztásokhoz **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. A riasztásfajtát, amelyet a token nem olvashat, kihagyjuk, és megnevezzük a `github.can_connect` üzenetben.

| Metrika | Jelentés |
|---|---|
| `github.workflows.failing` (`repo`) | workflow-k, amelyek legutóbbi futása az alapértelmezett ágon hibás volt |
| `github.workflow.run.duration` (`repo`, `workflow`) | a legutóbbi befejezett futás időtartama |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | sorban álló futások, futó futások, a legrégebbi sorban álló futás várakozása (másodperc) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | nyitott riasztások súlyosság szerint (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | kiszivárgott titkok, nyitott riasztások |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API-kvóta |

Ellenőrzések: `github.can_connect`; `github.workflow.status` workflow-nként (CRIT hibás vagy időtúllépett, WARN megszakított vagy beavatkozásra váró); `github.security` repónként (CRIT, ha kritikus riasztás vagy kiszivárgott titok nyitott, WARN magas súlyosságú riasztásnál); `github.rate_limit` (WARN a kvóta 10 %-a alatt, CRIT kimerüléskor). A GitHub saját workflow-it (Dependabot, függőségi gráf) az útvonaluk nevezi meg (`dependabot/update-graph`).

Sablonok: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Kész irányítópult: **GitHub**.

A nyilvános github.com API-n teszteltük, token nélkül, egy nyilvános repóval (sikeres workflow-k, Dependabot dinamikus workflow). A token, a biztonsági riasztások és a GitHub Enterprise Cloud a GitHub REST API dokumentációját (2022-11-28-as verzió) és az ügynök tesztjeiben reprodukált válaszformátumait követik; valódi fiókon még nem olvastuk őket.

## Zot

A [Zot](https://zotregistry.dev) OCI registry a metrikáit Prometheus-formátumban publikálja a `metrics` bővítményén át (teljes image; a „minimal” image-ben nincs meg). A Zot `config.json` fájljában:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Ezután az [OpenMetrics-olvasó](/hu/docs/prometheus-software/) `zot` profilja:

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrika | Jelentés |
|---|---|
| `zot.http.requests` (`code`, `method`) | kérések másodpercenként |
| `zot.http.latency` (`method`) | késleltetés (hisztogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | image-letöltések és -feltöltések másodpercenként |
| `zot.repo.storage` (`repo`) | repónként használt hely bájtban |
| `zot.storage.lock_latency` (`locktype`) | a tárolózár várakozása (hisztogram) |
| `zot.gc.duration` | a tároló szemétgyűjtése (összegzés) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | háttérfeladatok: sor, foglalt vagy tétlen workerek |

Sablonok: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Kész irányítópult: **Zot**.

Zot v2.1.23-on teszteltük (`zot-linux-amd64` image, konténerben): egy image feltöltve, majd letöltve, a registry leállítva (`openmetrics.can_connect` CRIT, majd vissza zöldre).

## Odoo

Az ügynök 30 másodpercenként olvassa az Odoo-t (17-es és újabb), fiók nélkül:

- `/web/health`; az Odoo 18 óta a `?db_server_status=1` azt is ellenőrzi, hogy a PostgreSQL-kiszolgáló válaszol-e: ha nem, „fail” a válasz;
- a verzió XML-RPC-n át (`/xmlrpc/2/common`, `version` metódus), tartalékként a `/web/webclient/version_info`, ha az XML-RPC le van tiltva vagy el van távolítva;
- mindegyik válaszideje;
- ha az url magára a gépre mutat: az Odoo folyamatai a `/proc`-ban (master vagy szálas szerver, workerek, a live notificationökhöz tartozó gevent-folyamat) és a rezidens memóriájuk. Telepített `setproctitle` esetén a HTTP- és a cron-workerek megkülönböztethetők; nélküle (hivatalos image) mind „worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrika | Jelentés |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` vagy `version_info`) | válaszidő ezredmásodpercben |
| `odoo.database.reachable` | 1, ha az Odoo PostgreSQL-kiszolgálója válaszol (Odoo 18-tól) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | folyamatok és rezidens memória szerepenként |
| `odoo.workers` | futó workerek (többfolyamatos mód, `workers` > 0) |

Ellenőrzések: `odoo.can_connect` (a verzióval) és `odoo.health` (CRIT, ha a `/web/health` „fail” választ ad). Magát a PostgreSQL-t a [PostgreSQL-integráció](/hu/docs/databases/) követi.

Sablonok: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Kész irányítópult: **Odoo**.

Odoo 19.0-n teszteltük (hivatalos `odoo:19` image, többfolyamatos mód két HTTP-workerrel és egy cronnal, PostgreSQL 17): a verzió XML-RPC-n át olvasva, öt folyamat látható (master, három worker, gevent), az adatbázis-kapcsolatok letiltva (`odoo.health` CRIT, majd vissza zöldre), leállított Odoo (CRIT).
