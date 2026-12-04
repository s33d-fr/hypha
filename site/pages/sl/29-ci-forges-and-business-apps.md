---
id: ci-forges
path: /sl/docs/ci-forges-and-business-apps/
title: "CI, forge, registri in poslovne aplikacije: Jenkins, GitHub, Zot, Odoo"
nav: CI, forge in poslovne aplikacije
section: Integracije
order: 29
updated: 2026-11-21
description: "Integracije agenta HYPHA za Jenkins (API JSON), GitHub in GitHub Enterprise Cloud (priključek samo za branje), register OCI Zot (razširitev z metrikami) in Odoo (zdravje, različica, delavci): nastavitve, dovoljenja, metrike, preverjanja, predloge monitorjev."
lead: Neuspele izgradnje, rastoče čakalne vrste, rdeči poteki dela, register in ERP, ki jih agent bere samo za branje.
---
## Načelo

Te integracije sledijo pravilom drugih ([Aplikacije in storitve](/sl/docs/applications-and-services/)): v načinu `auto` se sonda, katere programska oprema odgovarja na običajnem naslovu, vklopi sama; naslov ali račun, nastavljen v konfiguraciji, izraža namero, napake pa se javljajo od prvega zagona. Ko je programska oprema enkrat opažena, preverjanje `<name>.can_connect` postane kritično, če preneha odgovarjati. Več ciljev se deklarira z `instances` ([Konfiguracija](/sl/docs/configuration/)). Nikoli se nič ne zapiše: nobena izgradnja ni zagnana, noben potek dela ni ponovno izveden, nobena slika ni potisnjena, nobena zbirka podatkov Odoo ni odprta.

Vsaka integracija ima svoje [predloge monitorjev](/sl/docs/monitors/) (družine „CI et forges“, „Dépôts et registres“, „Applications métier“) in svojo že pripravljeno nadzorno ploščo (**Nadzorne plošče › Katalog**).

## Jenkins

Agent vsakih 60 sekund prebere API JSON strežnika Jenkins: `/api/json` (opravila in njihove zadnje izgradnje, mape in večvejni projekti do treh ravni), `/queue/api/json` (čakalna vrsta izgradenj), `/computer/api/json` (izvajalci in vozlišča) ter, kadar je nameščen vtičnik Metrics, njegova preverjanja zdravja. V načinu `auto` se sonda vklopi, ko Jenkins odgovori na `127.0.0.1:8080` (glava `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Dovoljenja računa (matrična strategija): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Neobvezno: **Metrics/HealthCheck** (vtičnik Metrics) za njegova preverjanja zdravja; **Agent/Connect** za prost prostor in odzivni čas vozlišč, ki ju Jenkins pokaže samo s tem dovoljenjem. Agent/Connect omogoča tudi povezavo agenta za izgradnjo: dodelite ga samo, če vam je prostor na disku vozlišč pomembnejši od tega tveganja.

| Metrika | Pomen |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | spremljana opravila, zadnja izgradnja neuspela, nestabilna, onemogočena, v teku |
| `jenkins.job.health` (`job`) | zdravje opravila (0 do 100, vreme Jenkins) |
| `jenkins.job.last_build.duration` (`job`) | trajanje zadnje dokončane izgradnje v sekundah |
| `jenkins.job.last_success.age` (`job`) | čas od zadnje uspešne izgradnje |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | čakalna vrsta izgradenj: čakajoče, blokirane, pripravljene, označene kot „zataknjene“, čakanje najstarejše |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | izvajalci, zasedeni, prosti, zasedeni delež (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | vozlišča in vozlišča brez povezave |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | prost prostor in odzivni čas vozlišča (dovoljenje Agent/Connect) |
| `jenkins.health_check` (`check`) | preverjanja vtičnika Metrics (1 zdravo, 0 neuspešno) |
| `jenkins.quieting_down` | 1, medtem ko se pripravlja zaustavitev |

Preverjanja: `jenkins.can_connect`; `jenkins.job.status` na opravilo (CRIT, kadar zadnja izgradnja ni uspela, WARN, kadar je nestabilna ali prekinjena; opravilo, ki ni bilo nikoli zgrajeno ali je onemogočeno, se ne presoja); `jenkins.node.status` na vozlišče (CRIT brez povezave, WARN, če ga je odklopil skrbnik); `jenkins.queue` (WARN, kadar Jenkins označi izgradnje kot zataknjene, z razlogom, ki ga poda: ni vozlišča z zahtevano nalepko); `jenkins.health` (CRIT, kadar preverjanje vtičnika Metrics ne uspe, WARN med pripravljeno zaustavitvijo).

Predloge: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Že pripravljena nadzorna plošča: **Jenkins**.

Preizkušeno na Jenkins 2.580.2 LTS (slika `jenkins/jenkins:lts-jdk21`, vtičnika Folders in Metrics), z računom z zgornjimi dovoljenji: uspešna, neuspešna, nestabilna in gnezdena opravila, izgradnja, zataknjena zaradi pomanjkanja vozlišča z zahtevano nalepko, vozlišče, ki se ni nikoli povezalo (CRIT), Jenkins ustavljen (CRIT, nato spet zeleno).

## GitHub

Priključek samo za branje do **github.com** ali **GitHub Enterprise Cloud** (`*.ghe.com`), zgrajen kot [priključki za oblak](/sl/docs/cloud/): sprašuje ga en sam agent, njegove metrike pa nosijo ime tega agenta. Vsak `interval` (privzeto 5 minut), za vsak imenovan repozitorij:

- privzeta veja (ponovno prebrana vsakih 6 ur);
- zadnjih 100 zagonov GitHub Actions: zadnji dokončani zagon vsakega poteka dela na privzeti veji (zahtevki za združitev in oznake so izpuščeni), zagoni v čakalni vrsti in tekoči;
- z žetonom, ki to dovoljuje: odprti alarmi Dependabot, pregleda kode in pregleda skrivnosti (največ 100 na vrsto);
- kvota API (`/rate_limit`, ki se ne šteje v kvoto).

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

Brez žetona je mogoče brati samo javne repozitorije in GitHub javnemu naslovu računalnika dodeli **60 zahtev na uro** (dve na repozitorij in na poizvedbo): interval je tedaj najmanj 5 minut, agent pa opozori, kadar bi imenovani repozitoriji presegli to kvoto. Z žetonom (5.000 zahtev na uro) najmanj ena minuta. Priporočeni žeton: **fine-grained žeton**, omejen na spremljane repozitorije, samo za branje: **Actions**, **Metadata** in za alarme **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Vrsta alarmov, ki je žeton ne more brati, se preskoči in je navedena v sporočilu `github.can_connect`.

| Metrika | Pomen |
|---|---|
| `github.workflows.failing` (`repo`) | poteki dela, katerih zadnji zagon na privzeti veji ni uspel |
| `github.workflow.run.duration` (`repo`, `workflow`) | trajanje zadnjega dokončanega zagona |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | zagoni v čakalni vrsti, tekoči zagoni, čakanje najstarejšega zagona v čakalni vrsti (sekunde) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | odprti alarmi po resnosti (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | izpostavljene skrivnosti, odprti alarmi |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | kvota API |

Preverjanja: `github.can_connect`; `github.workflow.status` na potek dela (CRIT neuspel ali presežen čas, WARN preklican ali čaka na ukrep); `github.security` na repozitorij (CRIT, kadar je odprt kritičen alarm ali izpostavljena skrivnost, WARN za alarm visoke resnosti); `github.rate_limit` (WARN pod 10 % kvote, CRIT, kadar je izčrpana). Lastni poteki dela GitHub (Dependabot, graf odvisnosti) so poimenovani po svoji poti (`dependabot/update-graph`).

Predloge: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Že pripravljena nadzorna plošča: **GitHub**.

Preizkušeno na javnem API github.com, brez žetona, z javnim repozitorijem (uspešni poteki dela, dinamični potek dela Dependabot). Žeton, varnostni alarmi in GitHub Enterprise Cloud sledijo dokumentaciji REST API GitHub (različica 2022-11-28) in njenim oblikam odgovorov, reproduciranim v testih agenta; na pravem računu še niso bili prebrani.

## Zot

Register OCI [Zot](https://zotregistry.dev) objavlja svoje metrike v obliki Prometheus prek razširitve `metrics` (polna slika; slika „minimal“ je nima). V `config.json` strežnika Zot:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Nato profil `zot` [bralnika OpenMetrics](/sl/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrika | Pomen |
|---|---|
| `zot.http.requests` (`code`, `method`) | zahteve na sekundo |
| `zot.http.latency` (`method`) | zakasnitev (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | prenosi in nalaganja slik na sekundo |
| `zot.repo.storage` (`repo`) | zasedeni prostor na repozitorij v bajtih |
| `zot.storage.lock_latency` (`locktype`) | čakanje na zaklep shrambe (histogram) |
| `zot.gc.duration` | pobiranje smeti v shrambi (povzetek) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | opravila v ozadju: čakalna vrsta, zasedeni ali prosti delavci |

Predloge: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Že pripravljena nadzorna plošča: **Zot**.

Preizkušeno na Zot v2.1.23 (slika `zot-linux-amd64`, v vsebniku): slika potisnjena in nato prenesena, register ustavljen (`openmetrics.can_connect` CRIT, nato spet zeleno).

## Odoo

Agent bere Odoo (17 in novejši) vsakih 30 sekund, brez računa:

- `/web/health`; od Odoo 18 `?db_server_status=1` preveri tudi, ali strežnik PostgreSQL odgovarja: ob neuspehu vrne „fail“;
- različica prek XML-RPC (`/xmlrpc/2/common`, metoda `version`), z umikom na `/web/webclient/version_info`, kadar je XML-RPC onemogočen ali odstranjen;
- odzivni čas vsakega;
- kadar naslov kaže na sam računalnik: procesi Odoo v `/proc` (glavni ali nitni strežnik, delavci, proces gevent za žive obvestila) in njihov rezidenčni pomnilnik. Z nameščenim `setproctitle` se delavci HTTP in cron razlikujejo; brez njega (uradna slika) so „worker“.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrika | Pomen |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` ali `version_info`) | odzivni čas v milisekundah |
| `odoo.database.reachable` | 1, kadar strežnik PostgreSQL Odoo odgovarja (Odoo 18 in novejši) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesi in rezidenčni pomnilnik po vlogi |
| `odoo.workers` | tekoči delavci (večprocesni način, `workers` > 0) |

Preverjanji: `odoo.can_connect` (z različico) in `odoo.health` (CRIT, kadar `/web/health` vrne „fail“). Samega PostgreSQL spremlja [integracija PostgreSQL](/sl/docs/databases/).

Predloge: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Že pripravljena nadzorna plošča: **Odoo**.

Preizkušeno na Odoo 19.0 (uradna slika `odoo:19`, večprocesni način z dvema delavcema HTTP in enim cron, PostgreSQL 17): različica prebrana prek XML-RPC, opaženih pet procesov (glavni, trije delavci, gevent), povezave z zbirko podatkov prepovedane (`odoo.health` CRIT, nato spet zeleno), Odoo ustavljen (CRIT).
