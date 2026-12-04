---
id: ci-forges
path: /hr/docs/ci-forges-and-business-apps/
title: "CI, forgeovi, registri i poslovne aplikacije: Jenkins, GitHub, Zot, Odoo"
nav: CI, forgeovi i poslovne aplikacije
section: Integracije
order: 29
updated: 2026-11-21
description: "Integracije HYPHA agenta za Jenkins (JSON API), GitHub i GitHub Enterprise Cloud (konektor samo za čitanje), Zot OCI registar (proširenje s metrikama) i Odoo (zdravlje, verzija, workeri): postavke, dopuštenja, metrike, provjere, predlošci monitora."
lead: Neuspjeli buildovi, rastući redovi, crveni workflowi, registar i ERP, koje agent čita samo za čitanje.
---
## Načelo

Te integracije slijede pravila ostalih ([Aplikacije i servisi](/hr/docs/applications-and-services/)): u načinu `auto` sonda čiji softver odgovara na uobičajenoj adresi uključuje se sama; adresa ili račun zadani u konfiguraciji izražavaju namjeru, a kvarovi se javljaju od prvog pokretanja. Kad je softver jednom viđen, provjera `<name>.can_connect` postaje kritična ako prestane odgovarati. Više ciljeva deklarira se s `instances` ([Konfiguracija](/hr/docs/configuration/)). Nikad se ništa ne zapisuje: nijedan build nije pokrenut, nijedan workflow nije ponovno izveden, nijedna slika nije poslana, nijedna Odoo baza nije otvorena.

Svaka integracija ima svoje [predloške monitora](/hr/docs/monitors/) (obitelji „CI et forges”, „Dépôts et registres”, „Applications métier”) i gotovu nadzornu ploču (**Nadzorne ploče › Katalog**).

## Jenkins

Agent svakih 60 sekundi čita Jenkins JSON API: `/api/json` (poslovi i njihovi posljednji buildovi, mape i multibranch projekti do tri razine), `/queue/api/json` (red buildova), `/computer/api/json` (izvršitelji i čvorovi) te, kad je instaliran dodatak Metrics, njegove provjere zdravlja. U načinu `auto` sonda se uključuje kad Jenkins odgovori na `127.0.0.1:8080` (zaglavlje `X-Jenkins`).

```yaml
integrations:
  jenkins:
    url: https://ci.example.com     # default http://127.0.0.1:8080
    username: hypha                 # read-only account
    password: 11aa22bb…             # its API token (Profile › Security › API Token)
    jobs: ["prod/*", "deploy-*"]    # optional: full-name patterns; empty = all
    max_jobs: 500                   # jobs published one by one, at most
```

Dopuštenja računa (matrična strategija): **Overall/Read**, **Job/Read**, **Agent/ExtendedRead**. Neobavezno: **Metrics/HealthCheck** (dodatak Metrics) za njegove provjere zdravlja; **Agent/Connect** za slobodan prostor i vrijeme odziva čvorova, koje Jenkins prikazuje samo s tim dopuštenjem. Agent/Connect omogućuje i spajanje build agenta: dodijelite ga samo ako vam je prostor na disku čvorova važniji od tog rizika.

| Metrika | Značenje |
|---|---|
| `jenkins.jobs.total`, `.failing`, `.unstable`, `.disabled`, `.building` | praćeni poslovi, posljednji build neuspio, nestabilan, onemogućen, u tijeku |
| `jenkins.job.health` (`job`) | zdravlje posla (0 do 100, Jenkinsovo „vrijeme”) |
| `jenkins.job.last_build.duration` (`job`) | trajanje posljednjeg dovršenog builda, u sekundama |
| `jenkins.job.last_success.age` (`job`) | vrijeme od posljednjeg uspješnog builda |
| `jenkins.queue.size`, `.blocked`, `.buildable`, `.stuck`, `.oldest_age` | red buildova: na čekanju, blokirani, spremni, označeni „zaglavljenima”, čekanje najstarijeg |
| `jenkins.executors.total`, `.busy`, `.idle`, `.usage` | izvršitelji, zauzeti, slobodni, udio zauzetosti (%) |
| `jenkins.nodes.total`, `.offline`; `jenkins.node.offline`, `.executors` (`node`) | čvorovi i čvorovi izvan mreže |
| `jenkins.node.disk_free`, `.disk_free_percent`, `.temp_free`, `.response_time` (`node`) | slobodan prostor i vrijeme odziva čvora (dopuštenje Agent/Connect) |
| `jenkins.health_check` (`check`) | provjere dodatka Metrics (1 ispravno, 0 neuspješno) |
| `jenkins.quieting_down` | 1 dok se priprema gašenje |

Provjere: `jenkins.can_connect`; `jenkins.job.status` po poslu (CRIT kad posljednji build nije uspio, WARN kad je nestabilan ili prekinut; posao koji nikad nije građen ili je onemogućen ne ocjenjuje se); `jenkins.node.status` po čvoru (CRIT izvan mreže, WARN ako ga je administrator isključio); `jenkins.queue` (WARN kad Jenkins označi buildove kao zaglavljene, s razlogom koji navodi: nema čvora s traženom naljepnicom); `jenkins.health` (CRIT kad provjera dodatka Metrics ne uspije, WARN tijekom pripremljenog gašenja).

Predlošci: **Jenkins injoignable**, **Tâche Jenkins en échec**, **Nœud Jenkins hors ligne**, **Builds bloqués dans la file Jenkins**, **Attente dans la file Jenkins**, **Exécuteurs Jenkins saturés**, **Place libre d'un nœud Jenkins**, **Santé de Jenkins**. Gotova nadzorna ploča: **Jenkins**.

Testirano na Jenkinsu 2.580.2 LTS (slika `jenkins/jenkins:lts-jdk21`, dodaci Folders i Metrics), s računom s gore navedenim dopuštenjima: uspješni, neuspjeli, nestabilni i ugniježđeni poslovi, build zaglavljen zbog nedostatka čvora s traženom naljepnicom, čvor koji se nikad nije spojio (CRIT), Jenkins zaustavljen (CRIT, zatim opet zeleno).

## GitHub

Konektor samo za čitanje prema **github.com** ili **GitHub Enterprise Cloud** (`*.ghe.com`), izgrađen poput [cloud konektora](/hr/docs/cloud/): ispituje ga jedan agent, a njegove metrike nose naziv tog agenta. Svaki `interval` (zadano 5 minuta), za svaki imenovani repozitorij:

- zadana grana (ponovno se čita svakih 6 sati);
- posljednjih 100 pokretanja GitHub Actionsa: posljednje dovršeno pokretanje svakog workflowa na zadanoj grani (pull requestovi i tagovi izostavljaju se), pokretanja u redu i u tijeku;
- s tokenom koji to dopušta: otvoreni alarmi Dependabota, code scanninga i secret scanninga (najviše 100 po vrsti);
- API kvota (`/rate_limit`, koji se ne broji u kvotu).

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

Bez tokena mogu se čitati samo javni repozitoriji, a GitHub javnoj adresi stroja daje **60 zahtjeva na sat** (dva po repozitoriju i po ispitivanju): interval je tada najmanje 5 minuta, a agent upozorava kad bi imenovani repozitoriji premašili tu kvotu. S tokenom (5.000 zahtjeva na sat), najmanje jedna minuta. Preporučeni token: **fine-grained token** ograničen na praćene repozitorije, samo za čitanje: **Actions**, **Metadata**, a za alarme **Dependabot alerts**, **Code scanning alerts**, **Secret scanning alerts**. Vrsta alarma koju token ne može čitati preskače se i navodi u poruci `github.can_connect`.

| Metrika | Značenje |
|---|---|
| `github.workflows.failing` (`repo`) | workflowi čije posljednje pokretanje na zadanoj grani nije uspjelo |
| `github.workflow.run.duration` (`repo`, `workflow`) | trajanje posljednjeg dovršenog pokretanja |
| `github.runs.queued`, `.in_progress`, `.queued.oldest_age` (`repo`) | pokretanja u redu, pokretanja u tijeku, čekanje najstarijeg pokretanja u redu (sekunde) |
| `github.dependabot.alerts`, `github.code_scanning.alerts` (`repo`, `severity`) | otvoreni alarmi po ozbiljnosti (critical, high, medium, low) |
| `github.secret_scanning.alerts` (`repo`) | izložene tajne, otvoreni alarmi |
| `github.rate_limit.limit`, `.remaining`, `.used_percent` | API kvota |

Provjere: `github.can_connect`; `github.workflow.status` po workflowu (CRIT neuspio ili istekao, WARN otkazan ili čeka radnju); `github.security` po repozitoriju (CRIT kad je otvoren kritičan alarm ili izložena tajna, WARN za alarm visoke ozbiljnosti); `github.rate_limit` (WARN ispod 10 % kvote, CRIT kad je iscrpljena). GitHubovi vlastiti workflowi (Dependabot, graf ovisnosti) nazivaju se svojom putanjom (`dependabot/update-graph`).

Predlošci: **Connecteur GitHub en échec**, **Workflow GitHub Actions en échec**, **Exécutions GitHub Actions en file**, **Alertes de sécurité GitHub**, **Quota de l'API GitHub**. Gotova nadzorna ploča: **GitHub**.

Testirano na javnom API-ju github.com, bez tokena, s javnim repozitorijem (uspješni workflowi, dinamički workflow Dependabota). Token, sigurnosni alarmi i GitHub Enterprise Cloud slijede dokumentaciju GitHub REST API-ja (verzija 2022-11-28) i njegove formate odgovora, reproducirane u testovima agenta; još nisu čitani na pravom računu.

## Zot

[Zot](https://zotregistry.dev) OCI registar objavljuje svoje metrike u formatu Prometheus preko proširenja `metrics` (puna slika; slika „minimal” ga nema). U Zotovu `config.json`:

```json
"extensions": { "metrics": { "enable": true, "prometheus": { "path": "/metrics" } } }
```

Zatim profil `zot` [OpenMetrics čitača](/hr/docs/prometheus-software/):

```yaml
integrations:
  openmetrics:
    - profile: zot
      url: http://127.0.0.1:5000/metrics      # the http.port
      # headers: {Authorization: "Basic …"}   # when Zot requires an account
```

| Metrika | Značenje |
|---|---|
| `zot.http.requests` (`code`, `method`) | zahtjevi u sekundi |
| `zot.http.latency` (`method`) | latencija (histogram: `.p50`, `.p95`, `.p99`, `.avg`) |
| `zot.repo.downloads`, `zot.repo.uploads` (`repo`) | preuzimanja i slanja slika u sekundi |
| `zot.repo.storage` (`repo`) | zauzeti prostor po repozitoriju, u bajtovima |
| `zot.storage.lock_latency` (`locktype`) | čekanje na zaključavanje pohrane (histogram) |
| `zot.gc.duration` | skupljanje smeća u pohrani (sažetak) |
| `zot.scheduler.queue` (`priority`), `zot.scheduler.workers` (`state`), `.workers_total`, `zot.scheduler.generators` | pozadinski zadaci: red, zauzeti ili slobodni workeri |

Predlošci: **Zot injoignable**, **Tâches en retard dans Zot**, **Verrous du stockage Zot lents**. Gotova nadzorna ploča: **Zot**.

Testirano na Zotu v2.1.23 (slika `zot-linux-amd64`, u spremniku): slika poslana pa preuzeta, registar zaustavljen (`openmetrics.can_connect` CRIT, zatim opet zeleno).

## Odoo

Agent čita Odoo (17 i noviji) svakih 30 sekundi, bez računa:

- `/web/health`; od Odooa 18 `?db_server_status=1` provjerava i odgovara li PostgreSQL poslužitelj: njegov neuspjeh vraća „fail”;
- verzija preko XML-RPC-a (`/xmlrpc/2/common`, metoda `version`), uz povratak na `/web/webclient/version_info` kad je XML-RPC onemogućen ili uklonjen;
- vrijeme odziva svakog;
- kad adresa pokazuje na sam stroj: Odoo procesi u `/proc` (master ili threaded poslužitelj, workeri, gevent proces za žive obavijesti) i njihova rezidentna memorija. S instaliranim `setproctitle` razlikuju se HTTP i cron workeri; bez njega (službena slika) svi su „worker”.

```yaml
integrations:
  odoo:
    url: http://127.0.0.1:8069     # default; or the address served by the proxy
    processes: true                # default: yes when the url points to the machine
```

| Metrika | Značenje |
|---|---|
| `odoo.response_time` (`endpoint`: `health`, `xmlrpc` ili `version_info`) | vrijeme odziva, u milisekundama |
| `odoo.database.reachable` | 1 kad Odoov PostgreSQL poslužitelj odgovara (Odoo 18 i noviji) |
| `odoo.processes`, `odoo.processes.memory` (`role`: `main`, `worker`, `http`, `cron`, `gevent`) | procesi i rezidentna memorija po ulozi |
| `odoo.workers` | workeri u radu (višeprocesni način, `workers` > 0) |

Provjere: `odoo.can_connect` (s verzijom) i `odoo.health` (CRIT kad `/web/health` vrati „fail”). Sam PostgreSQL prati [PostgreSQL integracija](/hr/docs/databases/).

Predlošci: **Odoo injoignable**, **Odoo en défaut**, **Odoo lent**. Gotova nadzorna ploča: **Odoo**.

Testirano na Odoo 19.0 (službena slika `odoo:19`, višeprocesni način s dva HTTP workera i jednim cronom, PostgreSQL 17): verzija pročitana preko XML-RPC-a, viđeno pet procesa (master, tri workera, gevent), veze s bazom zabranjene (`odoo.health` CRIT, zatim opet zeleno), Odoo zaustavljen (CRIT).
